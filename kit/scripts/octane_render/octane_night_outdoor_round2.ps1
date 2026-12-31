# Second round, night run of the outdoor tests without anyone beside it (Aras 31 Dec: "make the scripts and ready and run them asap"). One picture at a time, time and memory limit per picture, a failed one is tried in two strips, then skipped.
param($server,$log="C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\house\night_outdoor_round2.log")
$b='C:\Users\Administrator\Downloads\Bergama'; $sc="$b\Blender_Octane\blender\scripts"; $o="$b\Assets\output\bergama_octane\house"; $py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; Set-Location $sc
function say($t){ "$(Get-Date -Format HH:mm:ss) $t" | Out-File $log -Append -Encoding utf8 }
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'; [void][W.P]::SetThreadExecutionState([uint32]2147483649)      # laptop stays awake while this runs
$script:srv=$null
function used(){ [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) | select -First 1) }
function fresh(){ if($script:srv -and -not $script:srv.HasExited){ Stop-Process -Id $script:srv.Id -Force; Start-Sleep 8 }; $script:srv=Start-Process $server -WindowStyle Hidden -PassThru; Start-Sleep 15 }
function tail($w){ (@($w | ? { $_ -notmatch "^\d+of\d+$" } | % { $_ -replace "=","" } | sort) + @($w | ? { $_ -match "^\d+of\d+$" }) | % { "_$_" }) -join "" }
function shot($view,$words){
  if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ say "ARCHICAD OPEN, $view skipped"; return $false }
  fresh; $n=0; while((used) -gt 1900 -and $n -lt 40){ Start-Sleep 15; $n++ }      # up to 10 minutes for the card to get free
  $t0=Get-Date; $m=0; $why=''
  $p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\$(if($view -like 'river*'){'bergama_new_plants_picture_v1.py'}else{'bergama_octane_outdoor_v1.py'})`" -- $view test $(if($view -notlike 'river*'){$words})" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$o\night_$view.out" -RedirectStandardError "$o\night_$view.err"
  while(-not $p.HasExited){ $u=used; if($u -gt $m){$m=$u}; if($u -gt 7600){$why='memory'}; if(((Get-Date)-$t0).TotalMinutes -gt 20){$why='time'}; if($why){ Stop-Process -Id $p.Id -Force; break }; Start-Sleep 2 }
  $f=if($view -like 'river*'){"$o\${view}_plantsnofoam_test_sun.npy"}else{"$o\${view}_test$(tail ($words -split ' ')).txt"}; $ok=(-not $why) -and (Test-Path $f) -and ((Get-Item $f).LastWriteTime -gt $t0)
  say "$view $words : $(if($ok){'done'}else{"NO PICTURE $why"}) $([int]((Get-Date)-$t0).TotalSeconds) s, max $m MB"
  if($f -like "*.txt" -and (Test-Path $f)){ Get-Content $f | ? { $_ -match 'FLAG' } | % { say "   $_" } }
  return $ok }
$L=@(@('heritage_quay','720p ooc'),@('heritage_canopy','720p ooc'),@('archaeology_square','720p ooc'),@('begum_yard','720p ooc'),@('begum_over_yard','720p ooc'),@('hub_square','720p ooc'),@('hub_garden','720p ooc'),@('hub_canopy','720p ooc'),@('hub_corner','720p ooc'),@('n6_yard','720p ooc'),@('river_test','test'),@('river_evening','test'),@('river_evening_high','test'))
# second round: waits until the others are through: the first round has ended, then 20 minutes in which no Blender works and the card is free
$n=0; while(-not (Select-String -Path ($log -replace '_round2','') -Pattern 'END, card' -Quiet) -and $n -lt 720){ Start-Sleep 60; $n++ }
function busy(){ $x=0; Get-Process blender -ErrorAction SilentlyContinue | % { $x+=$_.CPU }; $x }
$idle=0; $n=0; $c0=busy; while($idle -lt 20 -and $n -lt 1200){ Start-Sleep 60; $c1=busy; if([math]::Abs($c1-$c0) -lt 5 -and (used) -lt 2500){$idle++}else{$idle=0}; $c0=$c1; $n++ }
try { say 'START'
  foreach($q in $L){ try { $v,$w=$q
    if((shot $v $w) -contains $true){ & $py bergama_house_tone_v1.py $v $(if($v -like 'river*'){'plantsnofoam_test'}else{"test$(tail ($w -split ' '))"}) 2>&1 | select -Last 2 | % { say "   $_" } }
    elseif($v -notlike 'river*'){ $a=shot $v "$w 1of2"; $c=shot $v "$w 2of2"
      if(($a -contains $true) -and ($c -contains $true)){ & $py bergama_join_halves_v1.py $v test ($w -split ' ') 2>&1 | select -Last 3 | % { say "   $_" }; & $py bergama_house_tone_v1.py $v "joined$(tail ($w -split ' '))" 2>&1 | select -Last 2 | % { say "   $_" } } }
  } catch { say "ERROR $v $_" } }
} finally { if($script:srv -and -not $script:srv.HasExited){ Stop-Process -Id $script:srv.Id -Force }; say 'END of round 2' }
