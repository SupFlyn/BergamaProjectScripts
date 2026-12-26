# Bergama: river water V6 in every block, needs nobody.  26 Dec 2026
# For each block whose own final is done: map of ground and water (Blender), wave simulation (plain Python), render, picture, check picture. Takes turns with Archicad and the block queue.
# Log: output\bergama_octane\water\RIVER_LOG.txt.  Start again: finished blocks are skipped.
param([int]$Hours=14)
$b="$env:USERPROFILE\Downloads\Bergama"; $s="$b\blender\scripts"; $o="$b\output\bergama_octane\blocks"; $w="$b\output\bergama_octane\water"; $py="$env:LOCALAPPDATA\Python\bin\python.exe"; $log="$w\RIVER_LOG.txt"
function Write-River($t){ "$(Get-Date -Format s) $t" | Out-File $log -Append -Encoding utf8 }
$all='c1_quay_promenade','j_road_wall','d2_high_seating','a_low_terrace','b1_seating_steps','d1_gravel_promenade','h_old_bridge_boulders','i2_seat_reeds_boulders','e1_reed_bank','f1_timber_deck','g_inlet','i1_lawn_seats'
$end=(Get-Date).AddHours($Hours); $tries=@{}
function Start-Water($blocks,$job){ powershell -NoProfile -ExecutionPolicy Bypass -File "$s\octane_water.ps1" -Block $blocks -Jobs $job -Mirror 1.0 -WaitMin 800 }
Add-Type -Namespace Bga -Name Awake -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
$null=[Bga.Awake]::SetThreadExecutionState([uint32]2147483649)      # stay awake while this runs; ends with it, no setting is changed
Write-River 'started'
while((Get-Date) -lt $end){
  $open=@($all | ? { -not (Test-Path "$w\river_done\$_.txt") -and [int]$tries[$_] -lt 2 })
  if(-not $open){ break }
  $can=@($open | ? { (Test-Path "$o\$_.blend") -and ($_ -like 'b1*' -or (Test-Path "$o\night_done\$_.txt")) })
  if(-not $can){ Start-Sleep 20; continue }
  $new=@($can | ? { -not (Test-Path "$w\${_}_prep.npz") })
  if($new){
    Start-Water ($new -join ',') 'V6-prep' | Select-String 'exit|STOPPED|WAITED' | % { Write-River "map: $_" }
    foreach($n in $new){ Get-Content "$w\${n}_V6-prep.txt" -EA SilentlyContinue | % { Write-River "map: $_" } }
  }
  # simulations two at a time, not while Archicad works
  $sim=@($can | ? { (Test-Path "$w\${_}_prep.npz") -and -not (Test-Path "$w\${_}_surface.npz") })
  for($i=0;$i -lt $sim.Count;$i+=2){
    while(Test-Path "$b\output\bergama_ue5\ARCHICAD_BUSY.txt"){ Start-Sleep 10 }
    $p=@($sim[$i..([math]::Min($i+1,$sim.Count-1))] | % { $q=Start-Process $py -ArgumentList @("$s\bergama_water_surface_v1.py",$_) -NoNewWindow -PassThru -RedirectStandardOutput "$w\${_}_surface.txt" -RedirectStandardError "$w\${_}_surface_err.txt"; $null=$q.Handle; $q })
    foreach($q in $p){ if(-not $q.WaitForExit(900000)){ $q.Kill(); Write-River 'FLAG a simulation took more than 15 min, stopped' } }
    foreach($n in $sim[$i..([math]::Min($i+1,$sim.Count-1))]){ Get-Content "$w\${n}_surface.txt","$w\${n}_surface_err.txt" -EA SilentlyContinue | % { Write-River "simulation: $_" } }
  }
  $n=$can[0]                                                # one render, then look again what is ready
  $tries[$n]=[int]$tries[$n]+1
  if(-not (Test-Path "$w\${n}_surface.npz")){ Write-River "FAILED ${n}: no simulated surface"; continue }
  Write-River "===== $n"
  $t0=Get-Date
  $r=Start-Water $n 'V6-full'
  $r | % { Write-River "$_" }
  $x=Get-Item "$w\${n}_V6-full.png" -EA SilentlyContinue
  $good=($r | Select-String ' exit 0,' -Quiet) -and $x -and ($x.LastWriteTime -gt $t0) -and -not (Select-String "$w\${n}_V6-full.txt" -Pattern 'FLAG stopped' -Quiet)
  if($good){
    & $py "$s\bergama_water_beside_v1.py" $n | % { Write-River $_ }
    New-Item -ItemType Directory -Force "$w\river_done" | Out-Null; 'done' | Out-File "$w\river_done\$n.txt"
  } else { Write-River "FAILED $n, try $($tries[$n])" }
}
Write-River 'RIVER FINISHED'
