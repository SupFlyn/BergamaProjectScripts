param([string]$Jobs="life,test",[int]$WaitMin=40)
$b="$env:USERPROFILE\Downloads\Bergama"; $d="$b\blender"; $bl="$d\blender-5.2.2-windows-x64\blender.exe"
$busy="$b\output\bergama_ue5\ARCHICAD_BUSY.txt"; $mark="$b\output\bergama_ue5\GPU_BUSY_RENDER.txt"; $me="octane study corner"
$end=(Get-Date).AddMinutes($WaitMin)
$script:cpu0=0
function Test-Work{ $c=(Get-Process blender,OctaneServer -EA SilentlyContinue | Where-Object { $_.Id -eq $p.Id -or $_.Name -eq 'OctaneServer' } | Measure-Object CPU -Sum).Sum; $w=($c-$script:cpu0) -gt 0.6; $script:cpu0=$c; $w }      # loading thousands of plants keeps the processor busy while the card is idle
foreach($j in $Jobs.Split(',')){
  while((Test-Path $busy) -or (Test-Path $mark)){ if((Get-Date) -gt $end){"WAITED $WaitMin min, turn not free, stopped before $j"; exit 2}; Start-Sleep 10 }
  "$me $j, started $(Get-Date -Format s)" | Out-File $mark -Encoding ascii
  try{
    $a=if($j -like '*:*'){$q=$j.Split(':'); @('--background','--python',"$d\scripts\bergama_octane_blocks_v3.py",'--',$q[0],$q[1])}elseif($j -like '*3*'){@('--background','--python',"$d\scripts\bergama_octane_corner_v3.py",'--')+($j -split '@')}elseif($j -like '*2'){@('--background','--python',"$d\scripts\bergama_octane_corner_v2.py",'--',$j)}elseif($j -eq 'life'){@('--background','--python',"$d\scripts\octane_life_sign.py")}else{@('--background','--python',"$d\scripts\bergama_octane_corner_v1.py",'--',$j)}
    $n=$j.Replace(":","_"); $t=Get-Date; $p=Start-Process $bl -ArgumentList $a -NoNewWindow -PassThru -RedirectStandardOutput "$d\oct_$n.log" -RedirectStandardError "$d\oct_${n}_err.log"; $null=$p.Handle
    $base=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); $peak=$base; $ram=999; $work=Get-Date      # a second Blender beside a render can block the Octane server: idle card for 4 minutes = hung
    while(-not $p.HasExited){ $m=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); if($m -gt $peak){$peak=$m}; if([int](nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits) -gt 15 -or (Test-Work)){$work=Get-Date}elseif(((Get-Date)-$work).TotalMinutes -gt 4){"STOPPED $j (hung, card idle for 4 min)"; $p.Kill()}; $r=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if($r -lt $ram){$ram=$r}
      if($r -lt 15 -or ((Get-Date)-$t).TotalMinutes -gt 60){"STOPPED $j (RAM $r GB or 60 min)"; $p.Kill()}; Start-Sleep 1 }
    "$j exit $($p.ExitCode), $([int]((Get-Date)-$t).TotalSeconds) s, GPU at start $base MiB, peak $peak MiB, lowest free RAM $([math]::Round($ram,1)) GB"
    Select-String "$d\oct_$n.log" -Pattern '^L |^BGA |rror|watermark|demo' | Select-Object -First 80 | % Line; Get-Content "$d\oct_${n}_err.log" -Tail 8
  } finally { if((Test-Path $mark) -and ((Get-Content $mark -Raw) -like "$me*")){Remove-Item $mark -Confirm:$false} }
  if($j -eq 'life' -and -not (Test-Path "$b\output\bergama_octane\test\octane_life_sign.png")){"no life sign picture, stopping"; exit 3}
}
