param([switch]$Queue)
# job A: open river water for all views, calculated with Pro Particles.  Start: powershell -NoProfile -ExecutionPolicy Bypass -File water_job_open.ps1 [-Queue]
# without -Queue it waits for the word "water" in CARD_TURN.txt and writes "queue" back, always: from then on the queue owns the card; with -Queue it starts at once and never touches that file.  Ends by itself after 47 minutes at the latest
# exit 0 = the result passed every check and is in use; 1 = not, the earlier result stays (reason in result_open\pro_water.json and in the log); 2 = already running.  Safe to start again: a finished result or first part is used again.  Log D:\Bergama\cached\water_pair\job_open_log.txt
$b='C:\Users\Administrator\Downloads\Bergama'; $o="$b\output\bergama_octane\plugins_2026-12-31"; $sc="$b\Blender_Octane\blender\scripts"; $c='D:\Bergama\cached\water_pair'; $pt='D:\Bergama\cached\pro_tiles'; $turn="$b\Blender_Octane\CARD_TURN.txt"
$py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $oc='C:\Program Files\OctaneServerPrime31.12'; $env:PYTHONIOENCODING='utf-8'
New-Item -ItemType Directory -Force "$c\tmp","$pt\tmp" | Out-Null; $env:TEMP="$c\tmp"; $env:TMP=$env:TEMP; $log="$c\job_open_log.txt"
function Say($t){ "$(Get-Date -f 'dd HH:mm:ss')  $t" | Out-File $log -Append -Encoding utf8 }
function Word { try { ([string](Get-Content $turn -Raw -EA Stop)).Trim() } catch { '' } }
Add-Type -Name K -Namespace N -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[N.K]::SetThreadExecutionState([uint32]2147483649) | Out-Null      # no sleep while this process lives; no setting is changed
function CardFree { $q=(nvidia-smi --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits) -split ','; ([int]$q[0] -ge 6000) -and ([int]$q[1] -lt 15) -and -not (Get-Process | ? { $_.ProcessName -match '^archicad' }) }
function Stop-Mine($id){ $all=Get-CimInstance Win32_Process; $l=@($id); for($i=0;$i -lt $l.Count;$i++){ $l+=@($all | ? { $_.ParentProcessId -eq $l[$i] -and $_.ProcessId -ne $l[$i] } | % ProcessId) }; $l | % { Stop-Process -Id $_ -Force -EA SilentlyContinue } }
function Wait-Card($until,$need){ $n=0; while((Get-Date) -lt $until){ if(CardFree){ $n++ } else { $n=0 }; if($n -ge $need){ return $true }; Start-Sleep 5 }; $false }
function Bake($tag,$opts,$until){
  if((Get-Date).AddMinutes(5) -gt $until){ Say "no time left for $tag"; return $false }
  Say "calculation $tag starts, stopped at the latest $($until.ToString('HH:mm'))"; $env:TEMP="$pt\tmp"; $env:TMP=$env:TEMP
  $p=Start-Process $bl -ArgumentList "--background --factory-startup --offline-mode --python `"$sc\bergama_pro_tile_v2.py`" -- tag=$tag ground=$c\ground.npz flow=$c\flow.npz $opts" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$pt\$tag.log" -RedirectStandardError "$pt\$tag.err"; $null=$p.Handle; try{ $p.PriorityClass='Normal' }catch{}
  $m=0; while(-not $p.HasExited){ $kids=Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)"; $kids | ? { $_.Name -match 'simulation_solver' } | % { try{ (Get-Process -Id $_.ProcessId).PriorityClass='Normal' }catch{} }; $q=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); if($q -gt $m){$m=$q}
    if((Get-Date) -gt $until){ Stop-Mine $p.Id; Say "FLAG $tag stopped by its time limit" ; break }; Start-Sleep 5 }
  $kids | % { Stop-Process -Id $_.ProcessId -Force -EA SilentlyContinue }; Start-Sleep 5
  Say "calculation $tag ended, most card memory $m MB"; Get-Content "$pt\$tag.txt" -Tail 12 -EA SilentlyContinue | % { Say "   $_" }; $true }
$env:BGA_PRO_WATER='0'; $live="$c\result"; $res="$c\result_open"; New-Item -ItemType Directory -Force $res | Out-Null; $box='-12.5,-4.5,4,9'; $code=1; $pat='^water( (\S+))?$'; $next='queue'; $began=$false
$one=New-Object Threading.Mutex($false,'Local\bergama_water_job_open'); $mine=$false; try{ $mine=$one.WaitOne(0) }catch{ $mine=$true }; if(-not $mine){ Say 'already running, this second start ends'; exit 2 }
function In-Use { try{ $j=Get-Content "$live\pro_water.json" -Raw | ConvertFrom-Json; ($j.use -eq $true) -and (@($j.box).Count -eq 4) -and ([double]$j.box[0] -eq -12.5) -and ([double]$j.box[3] -eq 9) -and (Test-Path $j.file) }catch{ $false } }
try{
  if(In-Use){ Say 'the open water is already in use, nothing to do'; $code=0 }
  else{
    if(-not $Queue){ Say "=== waits for the word water, process $PID"; $last=(Get-Date).AddHours(18); while((Word) -notmatch $pat -and (Get-Date) -lt $last){ Start-Sleep 10 }
      if((Word) -notmatch $pat){ throw 'the word water never came' }; $began=$true;  } else { Say "=== started by the queue, process $PID" }
    $t0=Get-Date; $calc=$t0.AddMinutes(43); Say "calculation ends at the latest $($calc.ToString('HH:mm')), then the checks"
    if(-not (Wait-Card $calc 4)){ throw 'the card never got free' }
    $opt="box=$box cell=.03 head=.33 reseed=0 every=8"; $start="$pt\open30b_start.npy"
    if((Test-Path $start) -and (Test-Path "$pt\open30b_start.json")){ Say 'the first part is there from an earlier start' }
    elseif(Bake 'open30a' "$opt seconds=1 from=.9 pull=.15 inflow=1.5" $calc){ & $py "$o\water_open_next.py" open30a open30b .0233 2>&1 | % { Say "   $_" } }
    if(-not (Test-Path "$pt\open30b_start.json")){ throw 'no start for the second part' }
    [void](Bake 'open30b' "$opt seconds=3 from=.6 resume=$start" $calc)
    if(@(Get-ChildItem $pt -Filter 'open30b_p*.npy' | ? { $_.LastWriteTime -gt $t0 }).Count -lt 3){ throw 'fewer than 3 moments calculated' }
    $q=Start-Process $py -ArgumentList "`"$o\water_open_result.py`" open30b .03 $box $res $([int]((Get-Date)-$t0).TotalSeconds)" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\job_open_result.log" -RedirectStandardError "$c\job_open_result.err"; $null=$q.Handle
    if(-not $q.WaitForExit(200000)){ Stop-Process -Id $q.Id -Force; throw 'the checks took too long' }
    Get-Content "$c\job_open_result.log","$c\job_open_result.err" -EA SilentlyContinue | % { Say "   $_" }
    $f=Get-Item "$res\pro_water.json"; $j=Get-Content $f.FullName -Raw | ConvertFrom-Json
    if($q.ExitCode -ne 0 -or $f.LastWriteTime -lt $t0 -or $j.use -ne $true){ throw "result not put in use: $($j.why)" }
    $old="$c\result_backup_$(Get-Date -f yyyyMMdd_HHmm)"; Copy-Item $live $old -Recurse; $new="$live\pro_water_open_$(Get-Date -f yyyyMMdd_HHmm).npz"; Copy-Item "$res\pro_water.npz" $new      # own name, so a render that reads the old one is not disturbed
    $j.file=$new; [IO.File]::WriteAllText("$live\pro_water.json.new",($j | ConvertTo-Json -Depth 5)); [IO.File]::Replace("$live\pro_water.json.new","$live\pro_water.json","$live\pro_water_before_open.json")
    if(-not (In-Use)){ throw 'the result is not readable in its place' }; Say "the open water is in use now; the earlier result is in $old"; $code=0 }
} catch { Say "FLAG $($_.Exception.Message)" }
finally { if($began -and (Word) -match $pat){ Set-Content $turn $next -Encoding ascii; Say "word handed to $next" }; Say "=== finished, code $code"; $one.ReleaseMutex() }
exit $code
