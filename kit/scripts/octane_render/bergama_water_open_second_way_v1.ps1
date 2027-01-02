param([int[]]$Ways=@(1,2,3),[switch]$Trial,[string]$Live2="")
# second way to the open river water for all views, if water_job_open.ps1 brought no result.  Through the queue only; never touches CARD_TURN.txt.  Tries in this order, each through the same checks:
# 1 = the good moments of the normal calculation, one is enough;  2 = the same box with 4 cm cells, 25 minutes at most;  3 = the good moments of the 2 cm calculation of 2 Jan (small box)
# exit 0 = a result passed and is in use, 1 = none, 2 = the normal calculation is running.  -Trial: nothing is put in use, results in result_open2_trial.  Log D:\Bergama\cached\water_pair\job_open2_log.txt
$b='C:\Users\Administrator\Downloads\Bergama'; $o="$b\output\bergama_octane\plugins_2026-12-31"; $sc=$PSScriptRoot; $c='D:\Bergama\cached\water_pair'; $pt='D:\Bergama\cached\pro_tiles'; $turn="$b\Blender_Octane\CARD_TURN.txt"
$py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $oc='C:\Program Files\OctaneServerPrime31.12'; $env:PYTHONIOENCODING='utf-8'
New-Item -ItemType Directory -Force "$c\tmp","$pt\tmp" | Out-Null; $env:TEMP="$c\tmp"; $env:TMP=$env:TEMP; $log="$c\job_open2_log.txt"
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
$env:BGA_PRO_WATER='0'; $live=if($Live2){$Live2}else{"$c\result"}; $res=if($Trial){"$c\result_open2_trial"}else{"$c\result_open2"}; New-Item -ItemType Directory -Force $res | Out-Null; $box='-12.5,-4.5,4,9'; $code=1; $t0=Get-Date; $one=$null
if(-not $Trial -and -not $Live2){ $one=New-Object Threading.Mutex($false,'Local\bergama_water_job_open'); $mine=$false; try{ $mine=$one.WaitOne(0) }catch{ $mine=$true }; if(-not $mine){ Say 'the normal calculation is running, this one ends'; exit 2 } }
function In-Use { try{ $j=Get-Content "$live\pro_water.json" -Raw | ConvertFrom-Json; ($j.use -eq $true) -and ((Get-Item "$live\pro_water.json").LastWriteTime -gt [datetime]'2027-01-02 02:10') -and (Test-Path $j.file) }catch{ $false } }
function Check($tag,$cell,$bx,$dry,$why){      # -> true when every check passes
  $t1=Get-Date; $q=Start-Process $py -ArgumentList "`"$sc\bergama_water_open_result2_v1.py`" $tag $cell $bx `"$res`" $([int]((Get-Date)-$t0).TotalSeconds) `"way=$why`" dry=$dry" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\job_open2_result.log" -RedirectStandardError "$c\job_open2_result.err"; $null=$q.Handle
  if(-not $q.WaitForExit(240000)){ Stop-Process -Id $q.Id -Force; Say '   FLAG the checks took too long'; return $false }
  Get-Content "$c\job_open2_result.log","$c\job_open2_result.err" -EA SilentlyContinue | % { Say "   $_" }
  $f=Get-Item "$res\pro_water.json" -EA SilentlyContinue; if($q.ExitCode -ne 0 -or -not $f -or $f.LastWriteTime -lt $t1){ return $false }
  $j=Get-Content $f.FullName -Raw | ConvertFrom-Json; Say "   use = $($j.use): $($j.why)"; $j.use -eq $true }
function Put-In-Use { $old="$c\result_backup_$(Get-Date -f yyyyMMdd_HHmm)"; if(-not (Test-Path $old)){ Copy-Item $live $old -Recurse }; $new="$live\pro_water_open2_$(Get-Date -f yyyyMMdd_HHmmss).npz"; Copy-Item "$res\pro_water.npz" $new
  $j=Get-Content "$res\pro_water.json" -Raw | ConvertFrom-Json; $j.file=$new; [IO.File]::WriteAllText("$live\pro_water.json.new",($j | ConvertTo-Json -Depth 5)); [IO.File]::Replace("$live\pro_water.json.new","$live\pro_water.json","$live\pro_water_before_open2.json")
  if(-not (In-Use)){ throw 'the result is not readable in its place' }; Say "in use now; the earlier result is in $old" }
try{
  Say "=== second way started, process $PID, ways $($Ways -join ' '), trial $Trial"; $ok=$false
  if(-not $Trial -and (In-Use)){ Say 'a new result is in use already, nothing to do'; $code=0 }
  else{
    foreach($w in $Ways){ if($ok){ break }
      if($w -eq 1){ $n=@(Get-ChildItem $pt -Filter 'open30b_p*.npy' -EA SilentlyContinue).Count; Say "way 1: $n moments of the normal calculation"; if($n){ $ok=[bool](Check 'open30b' .03 $box .15 'way 1, good moments of the 3 cm calculation' | select -Last 1) } }
      if($w -eq 2){ $until=(Get-Date).AddMinutes(25); Say "way 2: 4 cm cells, until $($until.ToString('HH:mm')) at the latest"
        if(Wait-Card $until.AddMinutes(-15) 4){ $opt="box=$box cell=.04 head=.33 reseed=0 every=8"; $k0=Get-Date
          if(Bake 'open40a' "$opt seconds=1 from=.9 pull=.15 inflow=1.5" $until){ & $py "$sc\bergama_water_open_next_v1.py" open40a open40b .0233 2>&1 | % { Say "   $_" } }
          $s=Get-Item "$pt\open40b_start.json" -EA SilentlyContinue; if($s -and $s.LastWriteTime -gt $k0){ [void](Bake 'open40b' "$opt seconds=3 from=1.9 resume=$pt\open40b_start.npy" $until) }
          if(@(Get-ChildItem $pt -Filter 'open40b_p*.npy' -EA SilentlyContinue | ? { $_.LastWriteTime -gt $k0 }).Count){ $ok=[bool](Check 'open40b' .04 $box .15 'way 2, 4 cm cells' | select -Last 1) } else { Say '   no moments calculated' } } else { Say '   the card never got free' } }
      if($w -eq 3){ Say 'way 3: the 2 cm calculation of 2 January'; foreach($dry in .25,.20,.15){ if(-not $ok){ $ok=[bool](Check 'day20c' .02 '9.2,13.9,8.4,12.4' $dry "way 3, small box of 2 January, $dry m clear of dry stones" | select -Last 1) } } } }
    if($ok){ if($Trial){ Say 'trial: a result passes, nothing put in use' } else { Put-In-Use }; $code=0 } else { Say 'no way brought a result that passes' } }
} catch { Say "FLAG $($_.Exception.Message)" }
finally { Say "=== finished, code $code"; if($one){ $one.ReleaseMutex() } }
exit $code
