# Second round, night run of the outdoor tests without anyone beside it (Aras 31 Dec: "make the scripts and ready and run them asap"). One picture at a time, time and memory limit per picture, a failed one is tried in two strips, then skipped.
# START with Start-Process from a shell inside the Claude app, not WMI or Task Scheduler: there Octane stops at its sign-in window (until signed in once outside the app)
param($server,$turn,$log="C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\house\night_outdoor_round2.log")
$b='C:\Users\Administrator\Downloads\Bergama'; $sc="$b\Blender_Octane\blender\scripts"; $o="$b\Assets\output\bergama_octane\house"; $py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; Set-Location $sc
function say($t){ "$(Get-Date -Format HH:mm:ss) $t" | Out-File $log -Append -Encoding utf8 }
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'; [void][W.P]::SetThreadExecutionState([uint32]2147483649)      # laptop stays awake while this runs
$script:srv=$null
function used(){ [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) | select -First 1) }
function fresh(){ if($script:srv -and -not $script:srv.HasExited){ Stop-Process -Id $script:srv.Id -Force; Start-Sleep 8 }; foreach($try in 1..3){ $script:srv=Start-Process $server -WindowStyle Minimized -PassThru; $k=0; while($k -lt 30 -and -not (Get-NetTCPConnection -State Listen -OwningProcess $script:srv.Id -ErrorAction SilentlyContinue)){ Start-Sleep 3; $k++ }; if($k -lt 30){ Start-Sleep 5; return }; say "server $($script:srv.Id) does not answer, try $try"; Stop-Process -Id $script:srv.Id -Force; Start-Sleep 8 } }
function tail($w){ (@($w | ? { $_ -notmatch "^\d+of\d+$" } | % { $_ -replace "=","" } | sort) + @($w | ? { $_ -match "^\d+of\d+$" }) | % { "_$_" }) -join "" }
function shot($view,$words){
  if(Get-Process | ? { $_.ProcessName -match '^archicad' }){ say "ARCHICAD OPEN, $view skipped"; return $false }
  fresh; $n=0; while((used) -gt 1900 -and $n -lt 40){ Start-Sleep 15; $n++ }      # up to 10 minutes for the card to get free
  $t0=Get-Date; $m=0; $why=''
  $p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\$(if($view -like 'river*'){'bergama_new_plants_picture_v1.py'}else{'bergama_octane_outdoor_v1.py'})`" -- $view test $(if($view -notlike 'river*'){$words})" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$o\night_$view.out" -RedirectStandardError "$o\night_$view.err"
  while(-not $p.HasExited){ $u=used; if($u -gt $m){$m=$u}; if($u -gt 7600){$why='memory'}; if(((Get-Date)-$t0).TotalMinutes -gt 20){$why='time'}; if($why){ Stop-Process -Id $p.Id -Force; break }; Start-Sleep 2 }
  $f=if($view -like 'river*'){"$o\${view}_plantsnofoam_test_sun.npy"}else{"$o\${view}_test$(tail ($words -split ' ')).txt"}; $ok=(-not $why) -and (Test-Path $f) -and ((Get-Item $f).LastWriteTime -gt $t0) -and -not ($f -like "*.txt" -and (Select-String -Path $f -Pattern "FLAG stopped" -Quiet))
  say "$view $words : $(if($ok){'done'}else{"NO PICTURE $why"}) $([int]((Get-Date)-$t0).TotalSeconds) s, max $m MB"
  if($f -like "*.txt" -and (Test-Path $f)){ Get-Content $f | ? { $_ -match 'FLAG' } | % { say "   $_" } }
  return $ok }
function strips($view,$words){      # left and right half, joined, then colour and brightness
  if(-not ((shot $view "$words 1of2") -contains $true)){ return $false }
  if(-not ((shot $view "$words 2of2") -contains $true)){ return $false }
  $t0=Get-Date; $r=& $py bergama_join_halves_v1.py $view test ($words -split ' ') 2>&1; $r | select -Last 4 | % { say "   $_" }; if($LASTEXITCODE -ne 0){ say "   join failed"; return $false }
  $t="joined$(tail ($words -split ' '))"; & $py bergama_house_tone_v1.py $view $t 2>&1 | select -Last 2 | % { say "   $_" }
  return [bool](Get-ChildItem "$o\${view}_$t*.png" -ErrorAction SilentlyContinue | ? { $_.LastWriteTime -gt $t0 }) }
$L=@(@('begum_outside','720p ooc'),@('begum_southeast','720p ooc'),@('begum_deck','720p ooc'),@('begum_yard','720p ooc'),@('begum_over_yard','720p ooc'),@('hub_v51_south','720p ooc'),@('hub_v53_west','720p ooc'),@('hub_v55_path','720p ooc'),@('hub_v56_north','720p ooc'),@('bazaar_canopy','720p ooc'),@('bazaar_walk','720p ooc'),@('archaeology_canopy','720p ooc'),@('heritage_steps','720p ooc'),@('heritage_quay','720p ooc'),@('heritage_canopy','720p ooc'),@('archaeology_square','720p ooc'),@('n6_yard','720p ooc'),@('river_test','test'),@('river_evening','test'),@('river_evening_high','test'))
# waits for the word "outdoor2" in CARD_TURN.txt, or until round 1, water, edge blocks and dining hall are all gone; no clock times (Aras 31 Dec 18:06: water first, its result in the renders after it)
function word(){ try { ([IO.File]::ReadAllText($turn)).Trim() } catch { '' } }
function before(){ @(Get-CimInstance Win32_Process -Filter "Name like 'powershell%' or Name like 'pwsh%'" | ? { $_.ProcessId -ne $PID -and $_.CommandLine -match 'octane_night_outdoor\.ps1|night_run|night_diagram|dining_night' }).Count }
$n=0; $gone=0; while((word) -ne 'outdoor2' -and $gone -lt 5 -and $n -lt 1500){ Start-Sleep 60; $n++; if((before) -eq 0){$gone++}else{$gone=0} }
$n=0; while((used) -gt 2500 -and $n -lt 60){ Start-Sleep 30; $n++ }
try { say 'START'
  $bad=0
  foreach($q in $L){ try { $v,$w=$q; $have=$false
    if($v -like 'river*'){ if((shot $v $w) -contains $true){ & $py bergama_house_tone_v1.py $v plantsnofoam_test 2>&1 | select -Last 2 | % { say "   $_" } }; continue }
    if($bad -lt 3){ $have=strips $v "720p full ooc"; if($have -contains $true){$bad=0}else{$bad++} }      # the fuller scene in two strips (Aras 31 Dec); after three failures in a row only the plain scenes
    if($have -contains $true){ continue }
    if((shot $v $w) -contains $true){ & $py bergama_house_tone_v1.py $v "test$(tail ($w -split ' '))" 2>&1 | select -Last 2 | % { say "   $_" } } else { [void](strips $v $w) }
  } catch { say "ERROR $v $_" } }
} finally { if($script:srv -and -not $script:srv.HasExited){ Stop-Process -Id $script:srv.Id -Force }; say 'END of round 2' }
