# night run without Claude, 31 Dec 2026: water calculation, skin, pictures A B W C.  Closes only what it started, deletes nothing
$b='C:\Users\Administrator\Downloads\Bergama'; $o="$b\output\bergama_octane\plugins_2026-12-31"; $sc="$b\Blender_Octane\blender\scripts"; $c='D:\Bergama\cached\water_pair'; $pt='D:\Bergama\cached\pro_tiles'; $turn="$b\Blender_Octane\CARD_TURN.txt"
$py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $oc='C:\Program Files\OctaneServerPrime31.12'; $env:PYTHONIOENCODING='utf-8'
New-Item -ItemType Directory -Force "$c\tmp","$pt\tmp" | Out-Null; $env:TEMP="$c\tmp"; $env:TMP=$env:TEMP; $log="$c\run9_log.txt"
function Say($t){ "$(Get-Date -f 'dd HH:mm:ss')  $t" | Out-File $log -Append -Encoding utf8 }
function Word { try { ([string](Get-Content $turn -Raw -EA Stop)).Trim() } catch { '' } }
Add-Type -Name K -Namespace N -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[N.K]::SetThreadExecutionState([uint32]2147483649) | Out-Null      # no sleep while this process lives; no setting is changed
function CardFree { $q=(nvidia-smi --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits) -split ','; ([int]$q[0] -ge 6000) -and ([int]$q[1] -lt 15) -and -not (Get-Process | ? { $_.ProcessName -match '^archicad' }) }
function Stop-Mine($id){ $all=Get-CimInstance Win32_Process; $l=@($id); for($i=0;$i -lt $l.Count;$i++){ $l+=@($all | ? { $_.ParentProcessId -eq $l[$i] -and $_.ProcessId -ne $l[$i] } | % ProcessId) }; $l | % { Stop-Process -Id $_ -Force -EA SilentlyContinue } }
function Wait-Card($until,$need){ $n=0; while((Get-Date) -lt $until){ if(CardFree){ $n++ } else { $n=0 }; if($n -ge $need){ return $true }; Start-Sleep 5 }; $false }
function Picture($L,$words,$opts,$skin,$until){
  if((Get-Date).AddMinutes(5.5) -gt $until){ Say "no time left for picture $L"; return }
  if(-not (Wait-Card $until 4)){ Say "FLAG card not free for picture $L"; return }
  $s=$null; $lim=(Get-Date).AddMinutes(25); if($lim -gt $until){ $lim=$until }; $t0=Get-Date; Say "picture $L starts: $words; $opts"
  try{
    $p=Start-Process $bl -ArgumentList "--background --python `"$sc\bergama_water_pair_picture_v4.py`" -- test `"$skin`" strip=.35 only=right name=$L $opts" -WorkingDirectory $sc -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\night_$L.log" -RedirectStandardError "$c\night_$L.err"; $null=$p.Handle; try{ $p.PriorityClass='Normal' }catch{}
    while(-not $p.HasExited){ if(-not (Get-NetTCPConnection -LocalPort 50051 -State Listen -EA SilentlyContinue) -and (-not $s -or $s.HasExited)){ $s=Start-Process "$oc\OctaneServer.exe" -WindowStyle Minimized -WorkingDirectory $oc -PassThru; try{ $s.PriorityClass='Normal' }catch{}; Say 'own Octane server started'; Start-Sleep 8 }
      if((Get-Date) -gt $lim){ Stop-Mine $p.Id; Say "FLAG picture $L stopped by its time limit"; break }; Start-Sleep 3 }
  } finally { if($s){ Stop-Process -Id $s.Id -Force -EA SilentlyContinue; Start-Sleep 5 } }
  $txt="$b\Assets\output\bergama_octane\pair_test\pair_test.txt"; Copy-Item $txt "$c\night_$L.txt" -Force -EA SilentlyContinue
  $new=@('sun','sky','seen' | % { Get-Item "$b\Assets\output\bergama_octane\house\river_winter_pairright${L}_test_$_.npy" -EA SilentlyContinue } | ? { $_.LastWriteTime -gt $t0 }).Count
  Get-Content "$c\night_$L.txt" -EA SilentlyContinue | ? { $_ -match 'FLAG|Error|index|contrast|current|pro water|raw ' } | % { Say "   $_" }
  if($new -lt 3){ Say "FLAG picture ${L}: only $new of 3 light groups, no tone step"; return }
  Set-Location $sc; $h="$b\Assets\output\bergama_octane\house\river_winter_pairright${L}_test"; Copy-Item "${h}_sun.npy" "${h}_sun_before_dots.npy" -Force; & $py bergama_pro_dots_v1.py "${h}_sun_before_dots.npy" "${h}_sun.npy" | % { Say "   $_" }
  & $py bergama_house_tone_v1.py river_winter "pairright${L}_test" 'like=pairleft_test' | select -Last 1 | % { Say "   $_" }
  & $py "$o\water_lay_v5.py" $L $words | % { Say "   $_" }
  "`n## Picture ${L}: $words; $opts; $([IO.Path]::GetFileName($skin)) (1 = ours, 2 = this one)" | Out-File "$o\values_v3.txt" -Append -Encoding utf8
  & $py "$o\compare_pair.py" "$o\left_no_dots.png" "$o\right_v5$L.png" | Out-File "$o\values_v3.txt" -Append -Encoding utf8 }
$env:BGA_PRO_WATER='0'; $skin="$c\skin_v6w.npz"; Say "=== run 9 waits for the word water, process $PID"; $last=(Get-Date).AddHours(12); while((Word) -notmatch '^water( diagram)?$' -and (Get-Date) -lt $last){ Start-Sleep 10 }; $until=(Get-Date).AddMinutes(15); $next=if((Word) -match 'diagram'){'diagram'}else{'outdoor'}; Say "word: $(Word), next: $next"
try{
  if((Word) -notmatch '^water( diagram)?$'){ Say 'the word water never came' } elseif((Get-Date).AddMinutes(6) -gt $until){ Say 'less than 6 minutes left, no second picture' } else { Picture 'S20' 'our own surface in the back' 'index=1.333 sky=1.0 current=.6' $skin $until }
} catch { Say "FLAG $($_ | Out-String)" }
finally { if((Word) -match '^water( diagram)?$'){ Set-Content $turn $next -Encoding ascii; Say "word handed to $next" }; Say '=== run 9 finished' }
