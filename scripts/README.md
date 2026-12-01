# Automation Scripts

[← Back to Root](../README.md)

## Idle Auto-Commit Scheduler (`FMI-UNIBUC-Idle-AutoCommit`)

Version-controlled Windows Task Scheduler automation that watches `main` and prevents large uncommitted backlogs from building up again.

| File | Purpose |
| :--- | :--- |
| [auto-commit-idle.ps1](./auto-commit-idle.ps1) | Checks whether `main` has uncommitted changes whose newest activity is at least `-IdleHours` old (default `24h`), commits per course batch with `agy` (`gemini-4-hydrogen-medium`), and pushes to `origin/main`. |
| [register-auto-commit-task.ps1](./register-auto-commit-task.ps1) | Idempotently registers (or unregisters) the daily Windows Task Scheduler job under your interactive Windows user with `StartWhenAvailable` enabled. |

### How It Works

1. **Daily Check & Catch-up:** Runs daily at `22:00` (and automatically on startup/wake if a run was missed while the laptop was off).
2. **Idle Window Guard:** Tracks a snapshot fingerprint (`.git/auto-commit-state.json`) and newest modified timestamp. If edits happened within the last `IdleHours` (default `24`, or pass `168` for 7 days), it exits cleanly and waits.
3. **Safety Guards:**
   - Only runs when `HEAD` is on `main` and no merge/rebase/`index.lock` is active.
   - Skips submodule directories declared in [`.gitmodules`](../.gitmodules).
   - Blocks files `>= 90 MB` and splits pushes into `<= 80 MB` course batches.
4. **Hybrid AI Messages & Error Escalation:**
   - Generates conventional commit messages per course via `agy` (`gemini-4-hydrogen-medium`, effort `medium`), falling back to a path-based message if offline.
   - If a file exceeds `90 MB` or `git add` / `commit` / `push` fails, escalates to `agy` (bounded to `2` attempts, `180s` timeout each) to apply a safe fix (e.g., `.gitignore` updates, batch splitting).
   - If recovery cannot resolve the problem safely, aborts without destructive changes and sends a Windows notification with the problem summary and exact resume command (`agy -r <conversation_id>`), plus full details in `.git/auto-commit-last-error.log`.

### Usage

```powershell
# Register (default: daily at 22:00, commit after 24h idle)
.\scripts\register-auto-commit-task.ps1

# Optional: wait 7 days (168 hours) of inactivity instead
.\scripts\register-auto-commit-task.ps1 -IdleHours 168

# Dry-run check without modifying git or popping notifications
.\scripts\auto-commit-idle.ps1 -DryRun -ForceRun

# Unregister the scheduled task
.\scripts\register-auto-commit-task.ps1 -Unregister
```
