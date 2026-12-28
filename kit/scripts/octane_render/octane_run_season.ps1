param($season,$share,$spp,$limit)
if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ 'ARCHICAD OPEN: nothing started'; exit 3 }
$b='C:\Users\Administrator\Downloads\Bergama'; $s='C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\library_run'; $sc="$b\Blender_Octane\blender\scripts"; Set-Location $sc; $m=0; $t0=Get-Date; $idle=0; $a="$season $share $spp"
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\bergama_octane_season_v1.py`" -- $a" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$s\se.log" -RedirectStandardError "$s\se.err"
while(-not $p.HasExited){ $q=(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits) -split ','; if([int]$q[1] -gt $m){$m=[int]$q[1]}; if([int]$q[0] -lt 5){$idle++}else{$idle=0}; if($idle -gt 100 -or ((Get-Date)-$t0).TotalMinutes -gt $limit){ "STUCK, stopped my blender $($p.Id)"; Stop-Process -Id $p.Id -Force; break }; Start-Sleep 3 }
"$a $([int]((Get-Date)-$t0).TotalSeconds) s, max card $m MB"; Get-Content "$b\Assets\output\bergama_octane\water_diagram\$season.txt" | % { $_.Substring(0,[Math]::Min(260,$_.Length)) }

