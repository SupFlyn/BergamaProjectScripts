# Starts the render queue at every sign-in and every 5 minutes if it is not on (a second start ends by itself). Run once, no administrator needed. Undo: Unregister-ScheduledTask 'Bergama render queue'
$py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\pythonw.exe'; $f="$PSScriptRoot\bergama_render_queue_v1.py"; $me="$env:USERDOMAIN\$env:USERNAME"
$a=New-ScheduledTaskAction -Execute $py -Argument "`"$f`" run" -WorkingDirectory $PSScriptRoot
$t=@((New-ScheduledTaskTrigger -AtLogOn -User $me),(New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)))
$s=New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -Priority 4
Register-ScheduledTask 'Bergama render queue' -Action $a -Trigger $t -Settings $s -Principal (New-ScheduledTaskPrincipal -UserId $me -LogonType Interactive) -Force | Select TaskName,State
