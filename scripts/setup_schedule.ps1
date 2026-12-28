<#
    Creates (or updates) the twice-daily scheduled tasks on this machine.

    Usage:
        powershell -ExecutionPolicy Bypass -File scripts\setup_schedule.ps1
        powershell -ExecutionPolicy Bypass -File scripts\setup_schedule.ps1 -Morning 07:30 -Evening 19:00
        powershell -ExecutionPolicy Bypass -File scripts\setup_schedule.ps1 -Remove
#>
param(
    [string]$Morning = "09:00",
    [string]$Evening = "18:00",
    [string]$Prefix  = "JobTracker",
    [switch]$Remove
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $PSScriptRoot
$bat  = Join-Path $here "run_update.bat"

$names = @("${Prefix}_AM", "${Prefix}_PM")
$allNames = $names + @("${Prefix}_OnLogon")

if ($Remove) {
    foreach ($n in $allNames) {
        try {
            Unregister-ScheduledTask -TaskName $n -Confirm:$false
            Write-Host "removed $n"
        } catch { Write-Host "$n not present" }
    }
    return
}

if (-not (Test-Path $bat)) { throw "run_update.bat not found in the project root" }

# Laptop-safe settings. Without these the task will not run on battery, is
# killed if you unplug mid-run, and a run missed while asleep is lost forever.
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2) `
    -RestartCount 2 `
    -RestartInterval (New-TimeSpan -Minutes 15)

$action = New-ScheduledTaskAction -Execute $bat -WorkingDirectory $here

foreach ($pair in @(@($names[0], $Morning), @($names[1], $Evening))) {
    $name = $pair[0]
    $time = $pair[1]
    $trigger = New-ScheduledTaskTrigger -Daily -At $time
    try { Unregister-ScheduledTask -TaskName $name -Confirm:$false } catch {}
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger `
        -Settings $settings -Description "Local job tracker ($time daily)" | Out-Null
    $info = Get-ScheduledTaskInfo -TaskName $name
    Write-Host ("{0,-24} {1}  next: {2}" -f $name, $time, $info.NextRunTime)
}

# A powered-off machine cannot be woken by a timer, so also fire shortly after
# logon. run_update.py's window guard keeps this to two runs a day regardless
# of how often you boot.
$logonName = "${Prefix}_OnLogon"
# scope to this user: a bare -AtLogOn covers all users and needs admin
$me = "$env:USERDOMAIN\$env:USERNAME"
$logonTrigger = New-ScheduledTaskTrigger -AtLogOn -User $me
$logonTrigger.Delay = "PT3M"    # let the network come up first
try { Unregister-ScheduledTask -TaskName $logonName -Confirm:$false } catch {}
Register-ScheduledTask -TaskName $logonName -Action $action -Trigger $logonTrigger `
    -Settings $settings -Description "Local job tracker (catch-up on logon)" | Out-Null
Write-Host ("{0,-24} {1}" -f $logonName, "at logon +3 min (catch-up)")

Write-Host ""
Write-Host "Done. Check the Telegram connection with:  python -m job_tracker.telegram_send --check"
