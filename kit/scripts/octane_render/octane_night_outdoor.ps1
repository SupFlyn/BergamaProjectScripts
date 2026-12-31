# Night run of the outdoor tests without anyone beside it (Aras 31 Dec: "make the scripts and ready and run them asap"). One picture at a time, time and memory limit per picture, a failed one is tried in two strips, then skipped. Writes "interior" into CARD_TURN.txt at the end, also after an error.
# START with Start-Process from a shell inside the Claude app, not WMI or Task Scheduler: there Octane stops at its sign-in window (until signed in once outside the app)
param($server,$turn,$log="C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\house\night_outdoor.log")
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
  $p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList "--background --python `"$sc\bergama_octane_outdoor_v1.py`" -- $view test $words" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$o\night_$view.out" -RedirectStandardError "$o\night_$view.err"
  while(-not $p.HasExited){ $u=used; if($u -gt $m){$m=$u}; if($u -gt 7600){$why='memory'}; if(((Get-Date)-$t0).TotalMinutes -gt 20){$why='time'}; if($why){ Stop-Process -Id $p.Id -Force; break }; Start-Sleep 2 }
  $f="$o\${view}_test$(tail ($words -split ' ')).txt"; $ok=(-not $why) -and (Test-Path $f) -and ((Get-Item $f).LastWriteTime -gt $t0) -and -not ($f -like "*.txt" -and (Select-String -Path $f -Pattern "FLAG stopped" -Quiet))
  say "$view $words : $(if($ok){'done'}else{"NO PICTURE $why"}) $([int]((Get-Date)-$t0).TotalSeconds) s, max $m MB"
  if(Test-Path $f){ Get-Content $f | ? { $_ -match 'FLAG' } | % { say "   $_" } }
  return $ok }
$L=@(@('begum_outside','480p ooc'),@('begum_southeast','480p ooc'),@('begum_deck','480p ooc'),@('bazaar_canopy','480p ooc'),@('bazaar_walk','480p ooc'),@('archaeology_canopy','480p ooc'),@('heritage_steps','720p full ooc'),@('bazaar_walk','480p onego ooc'))
try { say 'START'
  foreach($q in $L){ try { $v,$w=$q
    if((shot $v $w) -contains $true){ & $py bergama_house_tone_v1.py $v "test$(tail ($w -split ' '))" 2>&1 | select -Last 2 | % { say "   $_" } }
    elseif($w -notmatch 'onego'){ $a=shot $v "$w 1of2"; $c=shot $v "$w 2of2"
      if(($a -contains $true) -and ($c -contains $true)){ & $py bergama_join_halves_v1.py $v test ($w -split ' ') 2>&1 | select -Last 3 | % { say "   $_" }; & $py bergama_house_tone_v1.py $v "joined$(tail ($w -split ' '))" 2>&1 | select -Last 2 | % { say "   $_" } } }
  } catch { say "ERROR $v $_" } }
} finally { if($script:srv -and -not $script:srv.HasExited){ Stop-Process -Id $script:srv.Id -Force }; Set-Content $turn 'interior'; say 'END, card handed to interior' }
