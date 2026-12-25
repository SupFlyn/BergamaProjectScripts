# Bergama: water renders, each takes and gives back the turn on the graphics card (same marks as octane_queue.ps1), before the block queue.  -Jobs "V1-shore,V1-open"
param([string]$Jobs,[string]$Block="e2_boulders_and_earth",[string]$Mirror="2.0",[int]$WaitMin=60)
$b="$env:USERPROFILE\Downloads\Bergama"; $d="$b\blender"; $bl="$d\blender-5.2.2-windows-x64\blender.exe"; $py="$env:LOCALAPPDATA\Python\bin\python.exe"
$busy="$b\output\bergama_ue5\ARCHICAD_BUSY.txt"; $mark="$b\output\bergama_ue5\GPU_BUSY_RENDER.txt"; $me="octane water"; $end=(Get-Date).AddMinutes($WaitMin)
$script:cpu0=0
function Test-Work{ $c=(Get-Process blender,OctaneServer -EA SilentlyContinue | Where-Object { $_.Id -eq $p.Id -or $_.Name -eq 'OctaneServer' } | Measure-Object CPU -Sum).Sum; $w=($c-$script:cpu0) -gt 0.6; $script:cpu0=$c; $w }      # loading thousands of plants keeps the processor busy while the card is idle
foreach($j in $Jobs.Split(',')){
  while((Test-Path $busy) -or (Test-Path $mark)){ if((Get-Date) -gt $end){"WAITED $WaitMin min, stopped before $j"; exit 2}; Start-Sleep -Milliseconds 500 }
  "$me $j, started $(Get-Date -Format s)" | Out-File $mark -Encoding ascii
  try{
    $t=Get-Date; $p=Start-Process $bl -ArgumentList @('--background','--python',"$d\scripts\bergama_octane_water_v1.py",'--',$Block,$j) -NoNewWindow -PassThru -RedirectStandardOutput "$d\oct_water_$j.log" -RedirectStandardError "$d\oct_water_${j}_err.log"; $null=$p.Handle; $peak=0; $work=Get-Date
    while(-not $p.HasExited){ $m=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); if($m -gt $peak){$peak=$m}; if([int](nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits) -gt 15 -or (Test-Work)){$work=Get-Date}elseif(((Get-Date)-$work).TotalMinutes -gt 4){"STOPPED $j (hung, card idle for 4 min)"; $p.Kill()}; $r=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
      if($r -lt 15 -or ((Get-Date)-$t).TotalMinutes -gt 40){"STOPPED $j"; $p.Kill()}; Start-Sleep 1 }
    "$j exit $($p.ExitCode), $([int]((Get-Date)-$t).TotalSeconds) s, peak $peak MiB"
  } finally { if((Test-Path $mark) -and ((Get-Content $mark -Raw) -like "$me*")){Remove-Item $mark -Confirm:$false} }
  Get-Content "$b\output\bergama_octane\water\${Block}_$j.txt" -EA SilentlyContinue | Select-String 'FLAG|Error|File|level|body|mask|raw'
  & $py "$d\scripts\bergama_water_tone_v1.py" $Block $j $Mirror
}
