param($view,$mode,$words="")
$w=@($words -split " " | ? { $_ }); $tail=(@($w | ? { $_ -notmatch "^\d+of\d+$" } | % { $_ -replace "=","" } | sort) + @($w | ? { $_ -match "^\d+of\d+$" }) | % { "_$_" }) -join ""
if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $s='C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\library_run'; $sc="$b\Blender_Octane\blender\scripts"; Set-Location $sc; $o="$b\Assets\output\bergama_octane\house"; $m=0; $t0=Get-Date; $idle=0; $cpu=0
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\bergama_octane_outdoor_v1.py`" -- $view $mode $words" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$s\out.log" -RedirectStandardError "$s\out.err"
while(-not $p.HasExited){ $q=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; if([int]$q[1] -gt $m){$m=[int]$q[1]}; $p.Refresh(); $c=$p.TotalProcessorTime.TotalSeconds; if([int]$q[0] -lt 5 -and $c-$cpu -lt 0.5){$idle++}else{$idle=0}; $cpu=$c; if($idle -gt 70 -or ((Get-Date)-$t0).TotalMinutes -gt 45){ "STUCK, stopped my blender $($p.Id)"; Stop-Process -Id $p.Id -Force; break }; Start-Sleep 3 }
"$view $mode $words $([int]((Get-Date)-$t0).TotalSeconds) s, max card $m MB"; Get-Content "$o\${view}_$mode$tail.txt" | ? { $_ -match 'FLAG|strip|scene built|normal memory|added|wall faces|people|plants|camera|effect|^raw' } | % { $_.Substring(0,[Math]::Min(120,$_.Length)) }
if($words -notmatch "\dof\d"){ & 'C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe' bergama_house_tone_v1.py $view "$mode$tail" }

