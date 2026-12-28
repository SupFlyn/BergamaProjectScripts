if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $r="$b\Assets\output\bergama_octane\library_run"; $sc="$b\Blender_Octane\blender\scripts"; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $bp='C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'; $Q="$r\sample.log"
function Say($x){ "$(Get-Date -Format HH:mm:ss) $x" | Out-File $Q -Append -Encoding utf8 }
Say "QUEUE START"
$k=$args[0]; foreach($once in 1){ if(Test-Path "$r\sample_stop.txt"){ Say "STOPPED before $k"; break }
  $st=$args[1..9] | ? { $_ } | % { $k+$_ }
  $old=$st | ? { Test-Path "$r\done\$_.txt" }; if($old){ $m="$r\old_mark_$(Get-Date -Format HHmmss)"; New-Item -ItemType Directory $m -Force | Out-Null; $old | % { Move-Item "$r\done\$_.txt" $m } }
  $p=Start-Process $bp -ArgumentList ("bergama_night_v2.py `"$bl`" "+($st -join ' ')) -WorkingDirectory $sc -WindowStyle Hidden -PassThru -RedirectStandardOutput "$r\sample_$k.log" -RedirectStandardError "$r\sample_$k.err"; Say "$k driver $($p.Id): $($st -join ' ')"
  $full=0; $idle=0; $max=0; $stuck=$false
  while(-not $p.HasExited){ Start-Sleep 5; $v=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; $m=[int]$v[1]; if($m -gt $max){$max=$m}
    if([int]$v[0] -lt 5 -and $m -gt 7000){$full++}else{$full=0}
    $c=Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id) and Name='blender.exe'" | select -First 1
    if($c){ $cpu=($c.KernelModeTime+$c.UserModeTime)/1e7; $age=((Get-Date)-$c.CreationDate).TotalSeconds; if($age -gt 120 -and $cpu -lt 6){$idle++}else{$idle=0} }
    if($full -ge 30 -or $idle -ge 6){ $stuck=$true; break } }
  if($stuck){ Say "STUCK $k (card full $full, blender waiting $idle, max $max MB)"; break }
  $miss=$st | ? { -not (Test-Path "$r\done\$_.txt") }; Say "$k END max card $max MB$(if($miss){' MISSING '+($miss -join ' ')}else{' ok'})"; if($miss){ break } }
Say "QUEUE END"

