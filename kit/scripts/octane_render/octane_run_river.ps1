param($view,$mode,$looks='clear,tone,bed,all,sun')
if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $s="$b\Assets\output\bergama_octane\library_run"; $sc="$b\Blender_Octane\blender\scripts"; Set-Location $sc; $o="$b\Assets\output\bergama_octane\house"; $m=0; $t0=Get-Date; $idle=0
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\bergama_octane_river_test_v1.py`" -- $view $mode $looks" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$s\river.log" -RedirectStandardError "$s\river.err"
while(-not $p.HasExited){ $q=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; if([int]$q[1] -gt $m){$m=[int]$q[1]}; if([int]$q[0] -lt 5){$idle++}else{$idle=0}; if($idle -gt 300 -or ((Get-Date)-$t0).TotalMinutes -gt 75){ "STUCK, stopped my blender $($p.Id)"; Stop-Process -Id $p.Id -Force; break }; Start-Sleep 3 }
"$view $mode $([int]((Get-Date)-$t0).TotalSeconds) s, max card $m MB"; Get-Content "$o\${view}_$mode.txt" | ? { $_ -match 'FLAG|flow|river:|photon|look|scene|^raw' } | % { $_.Substring(0,[Math]::Min(260,$_.Length)) }
$ref=if($looks -match 'all'){'all'}else{($looks -split ',')[0]}
foreach($l in ($looks -split ',')){ if(Test-Path "$o\${view}_${l}_${mode}_sun.npy"){ & 'C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe' bergama_house_tone_v1.py $view "${l}_$mode" "like=${ref}_$mode" | Select-String 'picture|FLAG|Error' } }
