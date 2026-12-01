<#
.SYNOPSIS
    Idle auto-committer and pusher for the FMI-UNIBUC monorepo.

.DESCRIPTION
    Checks for uncommitted or unpushed changes on the main branch.
    If changes have remained idle (no new file edits or diff changes) for at least
    -IdleHours (default: 24h), commits them per course batch using Gemini 4 Hydrogen
    (Medium) via `agy` for contextual commit messages and pushes to origin/main.

    If a preflight guard trips (e.g., file >= 90 MB) or a git operation fails,
    escalates to `agy` (with a bounded retry limit) to diagnose and safely fix
    the issue. If the agent cannot resolve it safely, aborts without destructive
    changes and triggers a Windows notification containing the exact session code
    (`agy -r <conversation_id>`) and failure reason.
#>
[CmdletBinding()]
param(
    [int]$IdleHours = 24,
    [double]$MaxFileMB = 90,
    [double]$MaxBatchMB = 80,
    [int]$MaxFixAttempts = 2,
    [int]$AgentTimeoutSeconds = 180,
    [int]$CommitMsgTimeoutSeconds = 90,
    [switch]$DryRun,
    [switch]$ForceRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot = Split-Path -Parent $PSScriptRoot
$GitDir = Join-Path $RepoRoot '.git'
$LogPath = Join-Path $GitDir 'auto-commit-idle.log'
$StatePath = Join-Path $GitDir 'auto-commit-state.json'
$LastErrorPath = Join-Path $GitDir 'auto-commit-last-error.log'
$AgyModel = 'gemini-4-hydrogen-medium'
$AgyEffort = 'medium'

function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('INFO', 'WARN', 'ERROR')]
        [string]$Level = 'INFO'
    )
    $line = '[{0}] [{1}] {2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Level, $Message
    if ((Test-Path $LogPath) -and ((Get-Item $LogPath).Length -gt 1MB)) {
        $tail = Get-Content -Path $LogPath -Tail 400 -ErrorAction SilentlyContinue
        Set-Content -Path $LogPath -Value $tail -Encoding UTF8
    }
    Add-Content -Path $LogPath -Value $line -Encoding UTF8
    Write-Output $line
}

function Resolve-ToolPath {
    param(
        [string]$CommandName,
        [string[]]$FallbackPaths
    )
    $cmd = Get-Command -Name $CommandName -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd -and $cmd.Source) {
        return $cmd.Source
    }
    foreach ($candidate in $FallbackPaths) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate
        }
    }
    return $null
}

function Format-ProcessArguments {
    param([string[]]$CommandArgs)
    $quoted = foreach ($item in $CommandArgs) {
        if ($null -eq $item -or $item -eq '') { '""'; continue }
        if ($item -notmatch '[\s"]') { $item; continue }
        $escaped = $item -replace '(\\*)"', '$1$1\"'
        $escaped = $escaped -replace '(\\+)$', '$1$1'
        '"' + $escaped + '"'
    }
    return ($quoted -join ' ')
}

function Invoke-External {
    param(
        [Parameter(Mandatory)][string]$FilePath,
        [Parameter(Mandatory)][string[]]$Arguments,
        [Parameter(Mandatory)][string]$WorkingDirectory,
        [int]$TimeoutSeconds = 120
    )
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FilePath
    $psi.Arguments = Format-ProcessArguments -CommandArgs $Arguments
    $psi.WorkingDirectory = $WorkingDirectory
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $psi.StandardErrorEncoding = [System.Text.Encoding]::UTF8

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi

    try {
        [void]$proc.Start()
        $outTask = $proc.StandardOutput.ReadToEndAsync()
        $errTask = $proc.StandardError.ReadToEndAsync()

        $finished = $proc.WaitForExit($TimeoutSeconds * 1000)
        if (-not $finished) {
            try { $proc.Kill() } catch {}
            [System.Threading.Tasks.Task]::WaitAll(@($outTask, $errTask), 2000) | Out-Null
            return [PSCustomObject]@{
                ExitCode = 124
                TimedOut = $true
                StdOut   = if ($outTask.IsCompleted) { $outTask.Result } else { '' }
                StdErr   = "Command timed out after ${TimeoutSeconds}s."
            }
        }
        $proc.WaitForExit()
        [System.Threading.Tasks.Task]::WaitAll(@($outTask, $errTask), 5000) | Out-Null

        return [PSCustomObject]@{
            ExitCode = [int]$proc.ExitCode
            TimedOut = $false
            StdOut   = if ($outTask.IsCompleted) { $outTask.Result } else { '' }
            StdErr   = if ($errTask.IsCompleted) { $errTask.Result } else { '' }
        }
    }
    finally {
        $proc.Dispose()
    }
}

function Invoke-Git {
    param(
        [Parameter(Mandatory)][string[]]$GitArgs,
        [int]$TimeoutSeconds = 120
    )
    return Invoke-External -FilePath $script:GitExe -Arguments $GitArgs -WorkingDirectory $RepoRoot -TimeoutSeconds $TimeoutSeconds
}

function Show-FailureNotification {
    param(
        [Parameter(Mandatory)][string]$ProblemSummary,
        [string]$SessionId = 'none',
        [string]$Details = ''
    )
    $cleanSummary = ($ProblemSummary -replace '\s+', ' ').Trim()
    if ($cleanSummary.Length -gt 220) {
        $cleanSummary = $cleanSummary.Substring(0, 217) + '...'
    }

    $resumeLine = if ($SessionId -and $SessionId -ne 'none') {
        "Session: $SessionId (run: agy -r $SessionId)"
    } else {
        'Session: unavailable (check .git/auto-commit-last-error.log)'
    }

    $report = @(
        "Timestamp: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')"
        "Repository: $RepoRoot"
        "Session Code: $SessionId"
        "Resume Command: $(if ($SessionId -and $SessionId -ne 'none') { "agy -r $SessionId" } else { 'N/A' })"
        "Problem: $ProblemSummary"
        ""
        "--- Details ---"
        $Details
    ) -join "`r`n"
    Set-Content -Path $LastErrorPath -Value $report -Encoding UTF8
    Write-Log -Level 'ERROR' -Message "ABORTED: $cleanSummary | $resumeLine"

    if ($DryRun) {
        Write-Log -Message '[DryRun] Skipping desktop toast popup.'
        return
    }

    $toastShown = $false
    try {
        $appId = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

        $escTitle = [System.Security.SecurityElement]::Escape('FMI-UNIBUC Auto-Commit Aborted')
        $escLine1 = [System.Security.SecurityElement]::Escape($cleanSummary)
        $escLine2 = [System.Security.SecurityElement]::Escape($resumeLine)

        $toastXml = "<toast scenario=`"reminder`"><visual><binding template=`"ToastGeneric`"><text>$escTitle</text><text>$escLine1</text><text>$escLine2</text></binding></visual></toast>"
        $xmlDoc = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xmlDoc.LoadXml($toastXml)
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xmlDoc)
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($appId).Show($toast)
        $toastShown = $true
    }
    catch {
        Write-Log -Level 'WARN' -Message "WinRT toast failed: $($_.Exception.Message)"
    }

    if (-not $toastShown) {
        try {
            Add-Type -AssemblyName System.Windows.Forms
            Add-Type -AssemblyName System.Drawing
            $notify = New-Object System.Windows.Forms.NotifyIcon
            $notify.Icon = [System.Drawing.SystemIcons]::Warning
            $notify.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::Error
            $notify.BalloonTipTitle = 'FMI-UNIBUC Auto-Commit Aborted'
            $notify.BalloonTipText = "$cleanSummary`n$resumeLine"
            $notify.Visible = $true
            $notify.ShowBalloonTip(15000)
            Start-Sleep -Seconds 3
            $notify.Dispose()
        }
        catch {
            Write-Log -Level 'WARN' -Message "Fallback balloon notification failed: $($_.Exception.Message)"
        }
    }
}

function Invoke-AgyStream {
    param(
        [Parameter(Mandatory)][string]$Prompt,
        [int]$TimeoutSeconds = 120,
        [string]$ResumeSessionId = '',
        [switch]$AllowEditsAndCommands
    )
    if (-not $script:AgyExe) {
        return [PSCustomObject]@{
            Success        = $false
            ConversationId = 'none'
            Response       = ''
            Error          = 'agy executable not found.'
            RawExitCode    = 127
        }
    }

    $agyArgs = @(
        '--output-format', 'stream-json',
        '--model', $AgyModel,
        '--effort', $AgyEffort,
        '--disable-slash-commands',
        '--print-timeout', "${TimeoutSeconds}s"
    )
    if ($AllowEditsAndCommands) {
        $agyArgs += '--dangerously-skip-permissions'
    }
    if ($ResumeSessionId) {
        $agyArgs += @('--resume', $ResumeSessionId)
    }
    $agyArgs += "-p=$Prompt"

    $res = Invoke-External -FilePath $script:AgyExe -Arguments $agyArgs -WorkingDirectory $RepoRoot -TimeoutSeconds ($TimeoutSeconds + 20)

    $convId = if ($ResumeSessionId) { $ResumeSessionId } else { 'none' }
    $finalStatus = ''
    $finalResponse = ''
    $finalError = ''

    foreach ($line in ($res.StdOut -split "`r?`n")) {
        $trimmed = $line.Trim()
        if (-not ($trimmed.StartsWith('{') -and $trimmed.EndsWith('}'))) { continue }
        try {
            $obj = $trimmed | ConvertFrom-Json
            if ($obj.PSObject.Properties['conversation_id'] -and $obj.conversation_id) {
                $convId = [string]$obj.conversation_id
            }
            if ($obj.event -eq 'result' -and $obj.result) {
                if ($obj.result.conversation_id) { $convId = [string]$obj.result.conversation_id }
                if ($obj.result.status) { $finalStatus = [string]$obj.result.status }
                if ($obj.result.response) { $finalResponse = [string]$obj.result.response }
                if ($obj.result.error) { $finalError = [string]$obj.result.error }
            }
        }
        catch {
            # Ignore non-JSON diagnostic lines
        }
    }

    $ok = (-not $res.TimedOut) -and ($res.ExitCode -eq 0) -and ($finalStatus -eq 'SUCCESS')
    if (-not $finalError -and -not $ok) {
        $finalError = if ($res.StdErr.Trim()) { $res.StdErr.Trim() } elseif ($res.TimedOut) { "Timed out after ${TimeoutSeconds}s." } else { "agy exited with code $($res.ExitCode)." }
    }

    return [PSCustomObject]@{
        Success        = $ok
        ConversationId = $convId
        Response       = $finalResponse.Trim()
        Error          = $finalError
        RawExitCode    = $res.ExitCode
    }
}

function Get-SubmodulePaths {
    $paths = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
    $gitmodules = Join-Path $RepoRoot '.gitmodules'
    if (Test-Path $gitmodules) {
        foreach ($line in (Get-Content -Path $gitmodules -Encoding UTF8)) {
            if ($line -match '^\s*path\s*=\s*(.+?)\s*$') {
                $null = $paths.Add(($Matches[1] -replace '\\', '/').TrimEnd('/'))
            }
        }
    }
    return $paths
}

function Get-PendingRepoChanges {
    param([System.Collections.Generic.HashSet[string]]$Submodules)

    $st = Invoke-Git -GitArgs @('-c', 'core.quotePath=false', 'status', '--porcelain=v1', '--untracked-files=all')
    if ($st.ExitCode -ne 0) {
        throw "git status failed: $($st.StdErr)"
    }

    $entries = @()
    $hasConflict = $false

    foreach ($line in ($st.StdOut -split "`r?`n")) {
        if ([string]::IsNullOrWhiteSpace($line) -or $line.Length -lt 4) { continue }
        $xy = $line.Substring(0, 2)
        $rawPath = $line.Substring(3).Trim()
        if ($rawPath.StartsWith('"') -and $rawPath.EndsWith('"')) {
            $rawPath = $rawPath.Substring(1, $rawPath.Length - 2)
        }

        $targetPath = $rawPath
        if ($xy -match '^[RC]' -and $rawPath -match '^.+?\s+->\s+(.+)$') {
            $targetPath = $Matches[1].Trim()
        }
        $normPath = ($targetPath -replace '\\', '/').TrimEnd('/')

        if ($Submodules.Contains($normPath)) {
            Write-Log -Message "Skipping submodule entry '$normPath' (managed in its own repo)."
            continue
        }
        if ($xy -in @('DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU')) {
            $hasConflict = $true
        }

        $fullPath = Join-Path $RepoRoot ($normPath -replace '/', '\')
        $exists = Test-Path -LiteralPath $fullPath -PathType Leaf
        $item = if ($exists) { Get-Item -LiteralPath $fullPath -Force } else { $null }

        $entries += [PSCustomObject]@{
            Status         = $xy
            Path           = $normPath
            FullPath       = $fullPath
            Exists         = $exists
            SizeBytes      = if ($item) { [int64]$item.Length } else { [int64]0 }
            LastWriteUtc   = if ($item) { $item.LastWriteTimeUtc } else { $null }
            IsConflict     = ($xy -in @('DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU'))
        }
    }

    return [PSCustomObject]@{
        Entries     = @($entries)
        HasConflict = $hasConflict
    }
}

function Get-ChangesFingerprintAndNewestTime {
    param([object[]]$Entries)

    $diffRes = Invoke-Git -GitArgs @('diff', 'HEAD')
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine($diffRes.StdOut)

    $newestFileUtc = [datetime]::MinValue
    $hasExistingFile = $false

    foreach ($e in ($Entries | Sort-Object Path)) {
        $mtimeStr = if ($e.LastWriteUtc) { $e.LastWriteUtc.ToString('o') } else { 'deleted' }
        [void]$sb.AppendLine("$($e.Status)|$($e.Path)|$($e.SizeBytes)|$mtimeStr")
        if ($e.LastWriteUtc) {
            $hasExistingFile = $true
            if ($e.LastWriteUtc -gt $newestFileUtc) {
                $newestFileUtc = $e.LastWriteUtc
            }
        }
    }

    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($sb.ToString())
        $hashBytes = $sha.ComputeHash($bytes)
        $hashHex = ([System.BitConverter]::ToString($hashBytes)).Replace('-', '')
    }
    finally {
        $sha.Dispose()
    }

    return [PSCustomObject]@{
        Fingerprint     = $hashHex
        NewestFileUtc   = $newestFileUtc
        HasExistingFile = $hasExistingFile
    }
}

function Test-IdleThresholdReached {
    param(
        [string]$Fingerprint,
        [datetime]$NewestFileUtc,
        [bool]$HasExistingFile
    )
    $nowUtc = (Get-Date).ToUniversalTime()
    $prev = $null
    if (Test-Path $StatePath) {
        try {
            $prev = Get-Content -Raw -Path $StatePath -Encoding UTF8 | ConvertFrom-Json
        }
        catch {
            $prev = $null
        }
    }

    if ($prev -and $prev.Fingerprint -eq $Fingerprint -and $prev.LastActivityUtc) {
        $lastActivityUtc = [datetime]::Parse($prev.LastActivityUtc).ToUniversalTime()
    }
    else {
        # For edits/additions, respect file mtime on disk (so missed schedules don't reset the clock).
        # For deletions-only, anchor idle timer at the moment the deletion was first observed.
        if ($HasExistingFile -and $NewestFileUtc -gt [datetime]::MinValue) {
            $lastActivityUtc = $NewestFileUtc
        } else {
            $lastActivityUtc = $nowUtc
        }
    }

    $stateObj = [PSCustomObject]@{
        Fingerprint     = $Fingerprint
        LastActivityUtc = $lastActivityUtc.ToString('o')
        LastCheckedUtc  = $nowUtc.ToString('o')
    }
    $stateObj | ConvertTo-Json | Set-Content -Path $StatePath -Encoding UTF8

    $idleSpan = $nowUtc - $lastActivityUtc
    return [PSCustomObject]@{
        Ready           = ($idleSpan.TotalHours -ge $IdleHours)
        IdleHoursActual = [math]::Round($idleSpan.TotalHours, 2)
        LastActivityUtc = $lastActivityUtc
    }
}

function Get-CourseGroupName {
    param([string]$RelPath)
    $parts = $RelPath -split '/'
    if ($parts.Count -ge 3 -and $parts[0] -match '^Anul\d+$' -and $parts[1] -match '^Sem\d+$') {
        return "$($parts[0])/$($parts[1])/$($parts[2])"
    }
    if ($parts.Count -ge 2 -and $parts[0] -eq 'scripts') {
        return 'scripts'
    }
    return 'root'
}

function Split-IntoCourseBatches {
    param([object[]]$Entries)

    $maxBatchBytes = [int64]($MaxBatchMB * 1MB)
    $groups = @($Entries | Group-Object { Get-CourseGroupName -RelPath $_.Path } | Sort-Object Name)

    $batches = @()
    foreach ($grp in $groups) {
        $current = @()
        [int64]$currentBytes = 0
        $partIdx = 1

        foreach ($item in ($grp.Group | Sort-Object Path)) {
            if ($current.Count -gt 0 -and ($currentBytes + $item.SizeBytes) -gt $maxBatchBytes) {
                $batches += [PSCustomObject]@{
                    Scope   = $grp.Name
                    Part    = $partIdx
                    Entries = $current
                }
                $partIdx++
                $current = @()
                $currentBytes = 0
            }
            $current += $item
            $currentBytes += $item.SizeBytes
        }

        if ($current.Count -gt 0) {
            $batches += [PSCustomObject]@{
                Scope   = $grp.Name
                Part    = $partIdx
                Entries = @($current)
            }
        }
    }
    return $batches
}

function Get-CommitMessage {
    param(
        [string]$Scope,
        [object[]]$Entries
    )
    $contextPath = Join-Path $GitDir 'auto-commit-context.txt'
    $paths = @($Entries | ForEach-Object { $_.Path })
    $fallbackScope = ($Scope -replace '^Anul(\d+)/Sem(\d+)/', 'anul$1-sem$2/').ToLower()
    $fallbackMsg = "chore($fallbackScope): auto-commit $($paths.Count) idle file(s)"

    $diffStat = (Invoke-Git -GitArgs (@('diff', 'HEAD', '--stat', '--') + $paths)).StdOut
    $diffFull = (Invoke-Git -GitArgs (@('diff', 'HEAD', '--') + $paths)).StdOut
    if ($diffFull.Length -gt 6000) {
        $diffFull = $diffFull.Substring(0, 6000) + "`n... [diff truncated]"
    }

    $untrackedList = ($Entries | Where-Object { $_.Status -eq '??' } | ForEach-Object { "- $($_.Path) ($($_.SizeBytes) bytes)" }) -join "`n"
    $deletedList = ($Entries | Where-Object { $_.Status -match 'D' } | ForEach-Object { "- $($_.Path)" }) -join "`n"

    $ctx = @(
        "Generate a git commit message for the FMI-UNIBUC university monorepo."
        "Scope: $Scope (use conventional commit prefix like feat($fallbackScope): ..., fix(...): ..., or docs(...): ...)"
        "Rules:"
        "- Output ONLY the commit message text (no markdown fences, no commentary)."
        "- Keep the subject line <= 72 characters."
        "- Optionally add a concise 1-3 bullet body if multiple distinct updates exist."
        ""
        "Changed paths ($($paths.Count)):"
        ($paths | ForEach-Object { "- $_" }) -join "`n"
        ""
        "Untracked files:"
        $(if ($untrackedList) { $untrackedList } else { '(none)' })
        ""
        "Deleted files:"
        $(if ($deletedList) { $deletedList } else { '(none)' })
        ""
        "Diff stat:"
        $diffStat
        ""
        "Diff preview:"
        $diffFull
    ) -join "`r`n"

    Set-Content -Path $contextPath -Value $ctx -Encoding UTF8

    $prompt = 'Read .git/auto-commit-context.txt and reply with ONLY the git commit message following the rules inside it.'
    $agyRes = Invoke-AgyStream -Prompt $prompt -TimeoutSeconds $CommitMsgTimeoutSeconds

    Remove-Item -LiteralPath $contextPath -Force -ErrorAction SilentlyContinue

    if ($agyRes.Success -and $agyRes.Response) {
        $msg = $agyRes.Response -replace '^```[a-zA-Z]*\r?\n', '' -replace '\r?\n```$', ''
        $msg = $msg.Trim()
        if ($msg.Length -ge 8 -and $msg -notmatch '^(Error|I cannot|Sorry)') {
            return $msg
        }
    }

    Write-Log -Level 'WARN' -Message "Using fallback commit message for '$Scope' (agy status=$($agyRes.Success), err=$($agyRes.Error))."
    return $fallbackMsg
}

function Invoke-AgentRecovery {
    param(
        [Parameter(Mandatory)][string]$ErrorReason,
        [string]$CommandDetails = '',
        [object[]]$OversizedFiles = @()
    )
    $errCtxPath = Join-Path $GitDir 'auto-commit-error-context.txt'
    $oversizedText = if ($OversizedFiles.Count -gt 0) {
        ($OversizedFiles | ForEach-Object { "- $($_.Path) ($([math]::Round($_.SizeBytes / 1MB, 2)) MB)" }) -join "`n"
    } else {
        '(none)'
    }

    $stShort = (Invoke-Git -GitArgs @('status', '--short', '--branch')).StdOut
    $logRecent = (Invoke-Git -GitArgs @('log', '-n', '5', '--oneline')).StdOut

    $brief = @(
        "You are recovering an automated scheduled commit+push on branch 'main' in D:\FMI-UNIBUC."
        ""
        "Failure encountered:"
        $ErrorReason
        ""
        "Command / Error Details:"
        $CommandDetails
        ""
        "Oversized files (>= ${MaxFileMB} MB):"
        $oversizedText
        ""
        "Current git status:"
        $stShort
        ""
        "Recent commits:"
        $logRecent
        ""
        "STRICT RULES:"
        "1. NEVER delete files from C:\ and NEVER delete the user's coursework source/files on disk in D:\FMI-UNIBUC."
        "2. NEVER force-push (git push --force) and NEVER discard uncommitted work (git reset --hard, git clean -fd)."
        "3. Do NOT modify or commit inside external submodules registered in .gitmodules."
        "4. Safe fixes you CAN apply: add oversized/generated/dataset/binary paths to .gitignore (resetting any oversized unpushed local commits ONLY if they are unpushed on top of origin/main and keeping working tree files untouched), split large pushes into smaller per-course commits, run safe non-destructive git pull --rebase if remote moved ahead, or fix staging issues."
        "5. Verify when done that monorepo working tree changes are resolved and origin/main..main has 0 unpushed commits."
        "6. If you cannot resolve this safely within your attempt budget, STOP without destructive changes and clearly state the exact remaining blocker."
    ) -join "`r`n"

    Set-Content -Path $errCtxPath -Value $brief -Encoding UTF8

    $sessionId = 'none'
    $lastAgentText = $ErrorReason
    $submodules = Get-SubmodulePaths

    for ($attempt = 1; $attempt -le $MaxFixAttempts; $attempt++) {
        Write-Log -Level 'WARN' -Message "Starting agent recovery attempt $attempt/$MaxFixAttempts (session=$sessionId)..."
        if ($attempt -eq 1) {
            $prompt = 'Read .git/auto-commit-error-context.txt carefully, diagnose the git commit/push issue, apply a safe fix if possible, and commit/push main cleanly.'
            $res = Invoke-AgyStream -Prompt $prompt -TimeoutSeconds $AgentTimeoutSeconds -AllowEditsAndCommands
        }
        else {
            $prompt = 'Previous verification still found uncommitted monorepo changes or unpushed commits on main. Re-check git status and origin/main..main, finish safely if possible, or stop and explain the exact blocker.'
            $res = Invoke-AgyStream -Prompt $prompt -TimeoutSeconds $AgentTimeoutSeconds -ResumeSessionId $sessionId -AllowEditsAndCommands
        }

        if ($res.ConversationId -and $res.ConversationId -ne 'none') {
            $sessionId = $res.ConversationId
        }
        if ($res.Response) {
            $lastAgentText = $res.Response
        }
        elseif ($res.Error) {
            $lastAgentText = $res.Error
        }

        $pendingAfter = Get-PendingRepoChanges -Submodules $submodules
        $aheadRes = Invoke-Git -GitArgs @('rev-list', '--count', 'origin/main..main')
        $aheadCount = if ($aheadRes.ExitCode -eq 0) { [int]($aheadRes.StdOut.Trim()) } else { -1 }

        if (-not $pendingAfter.HasConflict -and @($pendingAfter.Entries).Count -eq 0 -and $aheadCount -eq 0) {
            Remove-Item -LiteralPath $errCtxPath -Force -ErrorAction SilentlyContinue
            Write-Log -Message "Agent recovery succeeded on attempt $attempt (session=$sessionId)."
            return $true
        }

        Write-Log -Level 'WARN' -Message "After attempt ${attempt}: remainingEntries=$(@($pendingAfter.Entries).Count), ahead=$aheadCount, agentSuccess=$($res.Success)."
    }

    Remove-Item -LiteralPath $errCtxPath -Force -ErrorAction SilentlyContinue
    Show-FailureNotification -ProblemSummary $lastAgentText -SessionId $sessionId -Details ("Initial trigger: $ErrorReason`r`n`r`n$CommandDetails")
    return $false
}

# --- Main Execution ---
$script:GitExe = Resolve-ToolPath -CommandName 'git' -FallbackPaths @("$env:ProgramFiles\Git\cmd\git.exe", "${env:ProgramFiles(x86)}\Git\cmd\git.exe")
$script:AgyExe = Resolve-ToolPath -CommandName 'agy' -FallbackPaths @("$env:LOCALAPPDATA\agy\bin\agy.exe")

if (-not $script:GitExe) {
    Show-FailureNotification -ProblemSummary 'git executable not found.'
    exit 1
}

if (Test-Path (Join-Path $GitDir 'index.lock')) {
    Write-Log -Level 'WARN' -Message 'git index.lock exists; another git process is running. Skipping.'
    exit 0
}

if ((Test-Path (Join-Path $GitDir 'MERGE_HEAD')) -or (Test-Path (Join-Path $GitDir 'rebase-merge')) -or (Test-Path (Join-Path $GitDir 'rebase-apply'))) {
    Show-FailureNotification -ProblemSummary 'Repository has an in-progress merge or rebase on disk. Resolve manually before auto-committing.'
    exit 1
}

$branchRes = Invoke-Git -GitArgs @('rev-parse', '--abbrev-ref', 'HEAD')
$branch = $branchRes.StdOut.Trim()
if ($branchRes.ExitCode -ne 0 -or $branch -ne 'main') {
    Write-Log -Level 'WARN' -Message "Active branch is '$branch' (expected 'main'). Skipping auto-commit."
    exit 0
}

$submodules = Get-SubmodulePaths
$pending = Get-PendingRepoChanges -Submodules $submodules
$pendingEntries = @($pending.Entries)
$aheadRes = Invoke-Git -GitArgs @('rev-list', '--count', 'origin/main..main')
$aheadCount = if ($aheadRes.ExitCode -eq 0) { [int]($aheadRes.StdOut.Trim()) } else { 0 }

if ($pendingEntries.Count -eq 0 -and $aheadCount -eq 0) {
    if (Test-Path $StatePath) { Remove-Item -LiteralPath $StatePath -Force -ErrorAction SilentlyContinue }
    Write-Log -Message 'Repository is clean and up to date with origin/main.'
    exit 0
}

if ($pending.HasConflict) {
    $ok = Invoke-AgentRecovery -ErrorReason 'Merge conflict detected in working tree on main.'
    exit $(if ($ok) { 0 } else { 1 })
}

# Check idle threshold whenever there are working tree edits
if ($pendingEntries.Count -gt 0 -and -not $ForceRun) {
    $fp = Get-ChangesFingerprintAndNewestTime -Entries $pendingEntries
    $idleInfo = Test-IdleThresholdReached -Fingerprint $fp.Fingerprint -NewestFileUtc $fp.NewestFileUtc -HasExistingFile $fp.HasExistingFile
    if (-not $idleInfo.Ready) {
        Write-Log -Message "Changes idle for $($idleInfo.IdleHoursActual)h (< ${IdleHours}h threshold). Waiting."
        exit 0
    }
    Write-Log -Message "Idle threshold reached ($($idleInfo.IdleHoursActual)h >= ${IdleHours}h). Preparing commit batches."
}
elseif ($aheadCount -gt 0 -and $pendingEntries.Count -eq 0) {
    Write-Log -Message "Found $aheadCount unpushed local commit(s) on main."
}

# Guard against oversized files before staging
$maxBytes = [int64]($MaxFileMB * 1MB)
$oversized = @($pendingEntries | Where-Object { $_.Exists -and $_.SizeBytes -ge $maxBytes })
if ($oversized.Count -gt 0) {
    if ($DryRun) {
        $oversizedNames = @($oversized | ForEach-Object { $_.Path }) -join ', '
        Write-Log -Level 'WARN' -Message "[DryRun] Oversized files detected (>= ${MaxFileMB} MB): $oversizedNames. Would invoke agent recovery."
        exit 0
    }
    $ok = Invoke-AgentRecovery -ErrorReason "Detected $($oversized.Count) file(s) >= ${MaxFileMB} MB." -OversizedFiles $oversized
    exit $(if ($ok) { 0 } else { 1 })
}

if ($DryRun) {
    $batches = @(Split-IntoCourseBatches -Entries $pendingEntries)
    Write-Log -Message "[DryRun] Would process $($batches.Count) batch(es) and push to origin/main (currently ahead=$aheadCount)."
    foreach ($b in $batches) {
        Write-Log -Message "[DryRun]   Batch '$($b.Scope)' part $($b.Part): $(@($b.Entries).Count) file(s)"
    }
    exit 0
}

# If prior unpushed commits exist, push them first (or escalate on failure)
if ($aheadCount -gt 0) {
    $pushPrior = Invoke-Git -GitArgs @('push', 'origin', 'main') -TimeoutSeconds 180
    if ($pushPrior.ExitCode -ne 0) {
        $ok = Invoke-AgentRecovery -ErrorReason 'Failed to push existing unpushed commits on main.' -CommandDetails "$($pushPrior.StdOut)`n$($pushPrior.StdErr)"
        exit $(if ($ok) { 0 } else { 1 })
    }
    Write-Log -Message "Pushed $aheadCount existing local commit(s) to origin/main."
}

# Commit and push each course batch step by step
$batches = @(Split-IntoCourseBatches -Entries $pendingEntries)
$msgFile = Join-Path $GitDir 'auto-commit-msg.txt'

try {
    foreach ($batch in $batches) {
        $paths = @($batch.Entries | ForEach-Object { $_.Path })
        $commitMsg = Get-CommitMessage -Scope $batch.Scope -Entries $batch.Entries

        $addRes = Invoke-Git -GitArgs (@('add', '-A', '--') + $paths)
        if ($addRes.ExitCode -ne 0) {
            $ok = Invoke-AgentRecovery -ErrorReason "git add failed for batch '$($batch.Scope)'." -CommandDetails "$($addRes.StdOut)`n$($addRes.StdErr)"
            exit $(if ($ok) { 0 } else { 1 })
        }

        Set-Content -Path $msgFile -Value $commitMsg -Encoding UTF8
        $commitRes = Invoke-Git -GitArgs @('commit', '-F', $msgFile)
        if ($commitRes.ExitCode -ne 0) {
            $ok = Invoke-AgentRecovery -ErrorReason "git commit failed for batch '$($batch.Scope)'." -CommandDetails "$($commitRes.StdOut)`n$($commitRes.StdErr)"
            exit $(if ($ok) { 0 } else { 1 })
        }

        $pushRes = Invoke-Git -GitArgs @('push', 'origin', 'main') -TimeoutSeconds 180
        if ($pushRes.ExitCode -ne 0) {
            $ok = Invoke-AgentRecovery -ErrorReason "git push origin main failed after committing '$($batch.Scope)'." -CommandDetails "$($pushRes.StdOut)`n$($pushRes.StdErr)"
            exit $(if ($ok) { 0 } else { 1 })
        }

        $firstLine = ($commitMsg -split "`r?`n")[0]
        Write-Log -Message "Committed & pushed '$($batch.Scope)' (part $($batch.Part)): $firstLine"
    }
}
finally {
    Remove-Item -LiteralPath $msgFile -Force -ErrorAction SilentlyContinue
}

if (Test-Path $StatePath) { Remove-Item -LiteralPath $StatePath -Force -ErrorAction SilentlyContinue }
Write-Log -Message 'All idle changes committed and pushed cleanly.'
exit 0
