if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $sc="$b\Blender_Octane\blender\scripts"; $r="$b\Assets\output\bergama_octane\library_run"; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $s='C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\library_run'
$k=$args[0]; $v=$args[1]; $scr=if($args[2]){$args[2]}else{'bergama_octane_water_v5.py'}; $mir=if($args[3]){$args[3]}else{'0.85'}      # optional: script, mirror strength
while((Get-Content "$r\sample.log" -Tail 1) -notmatch 'QUEUE END'){ Start-Sleep 3 }
$t=Get-Date; $p=Start-Process $bl -ArgumentList "--background --python $scr -- $k V7-$v" -WorkingDirectory $sc -WindowStyle Hidden -PassThru -RedirectStandardOutput "$s\w5.log" -RedirectStandardError "$s\w5.err"
"blender $($p.Id)"; $max=0; $full=0
while(-not $p.HasExited){ Start-Sleep 3; $g=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; $max=[Math]::Max($max,[int]$g[1]); if([int]$g[0] -lt 5 -and [int]$g[1] -gt 7000){$full++}else{$full=0}; if($full -gt 40 -or ((Get-Date)-$t).TotalMinutes -gt 40){ "STUCK"; Stop-Process -Id $p.Id; break } }
"$([int]((Get-Date)-$t).TotalSeconds) s, card $max MB"
Get-Content "$b\Assets\output\bergama_octane\water\$($k)_V7-$v.txt" | % { $_.Substring(0,[Math]::Min(400,$_.Length)) }
& $bl --background --factory-startup --python "$sc\bergama_run_in_blender_v1.py" -- bergama_water_tone_v2.py $k "V7-$v" $mir 0.05 | Select-String 'V7|shade|Error|Trace'



