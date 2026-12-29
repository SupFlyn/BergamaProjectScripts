param($mode,$view='n6_cafe_lib')
if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $s='C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\library_run'; $sc="$b\Blender_Octane\blender\scripts"; Set-Location $sc; $o="$b\Assets\output\bergama_octane\house"; $script=if($view -like "n6_*"){"bergama_octane_house_v2.py"}else{"bergama_octane_rooms_v1.py"}; $m=0; $t0=Get-Date; $idle=0
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\$script`" -- $view $mode" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$s\ht.log" -RedirectStandardError "$s\ht.err"
while(-not $p.HasExited){ $q=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; if([int]$q[1] -gt $m){$m=[int]$q[1]}; if([int]$q[0] -lt 5 -and (Test-Path "$o\$view.blend") -and (Get-Item "$o\$view.blend").LastWriteTime -gt $t0){$idle++}else{$idle=0}; if($idle -gt 120 -or ((Get-Date)-$t0).TotalMinutes -gt 45){ "STUCK, stopped my blender $($p.Id)"; Stop-Process -Id $p.Id -Force; break }; Start-Sleep 3 }
"$view $mode $([int]((Get-Date)-$t0).TotalSeconds) s, max card $m MB"; Get-Content "$o\${view}_$mode.txt" | ? { $_ -match 'FLAG|floor faces|^raw' } | % { $_.Substring(0,[Math]::Min(120,$_.Length)) }
& 'C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe' bergama_house_tone_v1.py $view $mode

