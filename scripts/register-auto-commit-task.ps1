<#
.SYNOPSIS
    Registers (or unregisters) the Windows Task Scheduler job for idle auto-commits.

.EXAMPLE
    .\scripts\register-auto-commit-task.ps1
    Registers daily check at 22:00 with a 24h idle threshold.

.EXAMPLE
    .\scripts\register-auto-commit-task.ps1 -IdleHours 168 -RunAt "21:00"
    Registers daily check at 21:00 waiting 7 days (168h) of inactivity before committing.
#>
[CmdletBinding()]
param(
    [string]$TaskName = 'FMI-UNIBUC-Idle-AutoCommit',
    [int]$IdleHours = 24,
    [string]$RunAt = '22:00',
    [switch]$Unregister
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Unregister) {
    $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existing) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Output "Unregistered scheduled task '$TaskName'."
    } else {
        Write-Output "Scheduled task '$TaskName' was not registered."
    }
    exit 0
}

$scriptPath = Join-Path $PSScriptRoot 'auto-commit-idle.ps1'
if (-not (Test-Path -LiteralPath $scriptPath)) {
    throw "Cannot find worker script at $scriptPath"
}

$psExe = "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
$argLine = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$scriptPath`" -IdleHours $IdleHours"

$action = New-ScheduledTaskAction -Execute $psExe -Argument $argLine -WorkingDirectory (Split-Path -Parent $PSScriptRoot)
$trigger = New-ScheduledTaskTrigger -Daily -At $RunAt
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "Checks D:\FMI-UNIBUC daily and auto-commits/pushes changes on main after ${IdleHours}h of inactivity using Gemini 4 Hydrogen (Medium)." `
    -Force | Out-Null

Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State, @{N='NextRunTime';E={($_ | Get-ScheduledTaskInfo).NextRunTime}}
