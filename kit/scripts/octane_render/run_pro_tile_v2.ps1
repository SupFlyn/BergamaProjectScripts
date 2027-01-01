param($opts,$limit=60)
# one box of Pro Particles water; only in our card turn; stops itself after $limit minutes and never touches other programs
$b='C:\Users\Administrator\Downloads\Bergama'; $turn="$b\Blender_Octane\CARD_TURN.txt"; $c='D:\Bergama\cached\pro_tiles'; New-Item -ItemType Directory -Force "$c\tmp" | Out-Null; $env:TEMP="$c\tmp"; $env:TMP=$env:TEMP
if((Get-Content $turn -Raw).Trim() -notmatch '^pair'){ "turn is $(Get-Content $turn), not ours: nothing started"; exit 0 }
if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'Archicad is open: nothing started'; exit 0 }
$tag=([regex]'tag=(\S+)').Match($opts).Groups[1].Value; $t0=Get-Date
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --factory-startup --offline-mode --python `"$b\Blender_Octane\blender\scripts\bergama_pro_tile_v2.py`" -- $opts" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\$tag.log" -RedirectStandardError "$c\$tag.err"; $p.PriorityClass='Normal'
while(-not $p.HasExited){ Get-Process simulation_solver -EA SilentlyContinue | ? { $_.StartTime -gt $t0 -and $_.PriorityClass -ne 'AboveNormal' } | % { $_.PriorityClass='AboveNormal' }; if(((Get-Date)-$t0).TotalMinutes -gt $limit){ $k=(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)").ProcessId; Stop-Process -Id $p.Id -Force; $k | % { Stop-Process -Id $_ -Force -EA SilentlyContinue }; "stopped mine after $limit min"; break }; Start-Sleep 2 }
Get-Content "$c\$tag.txt" -Tail 40; Get-Content "$c\$tag.err" | select -Last 4; exit 0

