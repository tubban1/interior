# Interior Night Factory - Windows Task Scheduler installer.
# Current logged-on user only; does not modify the original task22 worktree.
param(
    [ValidateSet("Install", "Status", "Remove")]
    [string]$Command = "Status"
)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Name = "InteriorNightFactory-Windows"
$Python = "C:\Python314\python.exe"
$Worker = Join-Path $Root "tools\night_factory\worker.py"
if ($Command -eq "Remove") {
    $old = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
    if ($old) { Unregister-ScheduledTask -TaskName $Name -Confirm:$false }
    Write-Output "REMOVED $Name"
    exit 0
}
if ($Command -eq "Status") {
    $task = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
    if (!$task) { Write-Output "NOT_INSTALLED $Name"; exit 2 }
    Write-Output ("STATE=" + $task.State)
    Write-Output ("USER=" + $task.Principal.UserId)
    Write-Output ("REPETITION=" + $task.Triggers[0].Repetition.Interval)
    Get-ScheduledTaskInfo -TaskName $Name | Select-Object LastRunTime,LastTaskResult,NextRunTime | Format-List
    exit 0
}
if (!(Test-Path $Python) -or !(Test-Path $Worker)) {
    throw "Missing Python or Night Factory worker"
}
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$trigger = New-ScheduledTaskTrigger -Daily -At "00:30"
$trigger.Repetition = New-CimInstance -Namespace "Root\Microsoft\Windows\TaskScheduler" -ClassName "MSFT_TaskRepetitionPattern" -ClientOnly -Property @{ Interval = "PT30M"; Duration = "PT8H"; StopAtDurationEnd = $false }
$action = New-ScheduledTaskAction -Execute $Python -Argument ('"' + $Worker + '" tick --host windows --timeout-seconds 7200 --max-per-night 12') -WorkingDirectory $Root
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 5)
Register-ScheduledTask -TaskName $Name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Interior candidate GLB production 00:30-08:30 W. Europe, no auto-publish" -Force | Out-Null
$verify = Get-ScheduledTask -TaskName $Name
if ($verify.Triggers[0].Repetition.Interval -ne "PT30M") { throw "Unexpected interval" }
Write-Output ("INSTALLED " + $Name + " RUNAS " + $verify.Principal.UserId)
Write-Output ("START=" + $verify.Triggers[0].StartBoundary + " PERIOD=" + $verify.Triggers[0].Repetition.Interval + " DURATION=" + $verify.Triggers[0].Repetition.Duration)
Write-Output ("EXECUTE=" + $verify.Actions[0].Execute)
Write-Output ("ARGUMENTS=" + $verify.Actions[0].Arguments)
