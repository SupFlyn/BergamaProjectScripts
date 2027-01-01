# night run without Claude, 31 Dec 2026: water calculation, skin, pictures A B W C.  Closes only what it started, deletes nothing
$b='C:\Users\Administrator\Downloads\Bergama'; $o="$b\output\bergama_octane\plugins_2026-12-31"; $sc="$b\Blender_Octane\blender\scripts"; $c='D:\Bergama\cached\water_pair'; $pt='D:\Bergama\cached\pro_tiles'; $turn="$b\Blender_Octane\CARD_TURN.txt"
$py='C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe'; $bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $oc='C:\Program Files\OctaneServerPrime31.12'; $env:PYTHONIOENCODING='utf-8'
New-Item -ItemType Directory -Force "$c\tmp","$pt\tmp" | Out-Null; $env:TEMP="$c\tmp"; $env:TMP=$env:TEMP; $log="$c\run5_log.txt"
function Say($t){ "$(Get-Date -f 'dd HH:mm:ss')  $t" | Out-File $log -Append -Encoding utf8 }
function Word { try { ([string](Get-Content $turn -Raw -EA Stop)).Trim() } catch { '' } }
Add-Type -Name K -Namespace N -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[N.K]::SetThreadExecutionState([uint32]2147483649) | Out-Null      # no sleep while this process lives; no setting is changed
function CardFree { $q=(nvidia-smi --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits) -split ','; ([int]$q[0] -ge 6000) -and ([int]$q[1] -lt 15) -and -not (Get-Process | ? { $_.ProcessName -match '^archicad' }) }
function Stop-Mine($id){ $all=Get-CimInstance Win32_Process; $l=@($id); for($i=0;$i -lt $l.Count;$i++){ $l+=@($all | ? { $_.ParentProcessId -eq $l[$i] -and $_.ProcessId -ne $l[$i] } | % ProcessId) }; $l | % { Stop-Process -Id $_ -Force -EA SilentlyContinue } }
function Bake($tag,$opts,$until){
  if((Get-Date).AddMinutes(15) -gt $until){ Say "no time left for $tag"; return $false }
  Say "calculation $tag starts, stopped at the latest $($until.ToString('HH:mm'))"; $env:TEMP="$pt\tmp"; $env:TMP=$env:TEMP
  $p=Start-Process $bl -ArgumentList "--background --factory-startup --offline-mode --python `"$sc\bergama_pro_tile_v2.py`" -- tag=$tag ground=$c\ground.npz flow=$c\flow.npz $opts" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$pt\$tag.log" -RedirectStandardError "$pt\$tag.err"; $null=$p.Handle; try{ $p.PriorityClass='Normal' }catch{}
  $m=0; while(-not $p.HasExited){ $kids=Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)"; $kids | ? { $_.Name -match 'simulation_solver' } | % { try{ (Get-Process -Id $_.ProcessId).PriorityClass='Normal' }catch{} }; $q=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); if($q -gt $m){$m=$q}
    if((Get-Date) -gt $until){ Stop-Mine $p.Id; Say "FLAG $tag stopped by its time limit" ; break }; Start-Sleep 5 }
  $kids | % { Stop-Process -Id $_.ProcessId -Force -EA SilentlyContinue }; Start-Sleep 5
  Say "calculation $tag ended, most card memory $m MB"; Get-Content "$pt\$tag.txt" -Tail 12 -EA SilentlyContinue | % { Say "   $_" }; $true }
function Skin($tag,$short,$long){ $r=& $py "$o\night_step.py" skin $tag $short $long; $ok=$LASTEXITCODE -eq 0; $r | % { Say "   $_" }; $ok }
function Next-Word($w){ if((Word) -match '^pair'){ Set-Content $turn $w -Encoding ascii; Say "word handed to $w" } }
$bpy_='C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'
function Check-Shared {      # the shared river file must be able to use the result; Blender's own Python, no window, no render
  $k=@"
import sys, numpy as np
sys.path.insert(0, r'$sc')
import bergama_river_piece_v1 as RP
for a in (((800, 800), .02), ((800, 800), .035, (.6, .8))):
    h = RP.open_water(*a); h = np.asarray(h[0] if isinstance(h, tuple) else h, float); d = float(h.max() - h.min())
    print('open_water', a[1:], h.shape, 'range %.3f m' % d)
    assert np.isfinite(h).all(), 'not a number'
    assert d <= .06, 'more than 6 cm from lowest to highest'
assert getattr(RP, 'PRO', None) is True, 'shared file does not take the new water, PRO is %s' % getattr(RP, 'PRO', 'missing')
print('SHARED OK')
"@
  [IO.File]::WriteAllText("$c\check_shared.py",$k); $q=Start-Process $bpy_ -ArgumentList "`"$c\check_shared.py`"" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\check_shared.log" -RedirectStandardError "$c\check_shared.err"; $null=$q.Handle
  if(-not $q.WaitForExit(240000)){ Stop-Process -Id $q.Id -Force; return 'the check of the shared file took over 4 minutes' }
  $l=@(Get-Content "$c\check_shared.log" -EA SilentlyContinue); $l | % { Say "   $_" }; if($l -contains 'SHARED OK'){ return '' }
  $x=[string](Get-Content "$c\check_shared.err" -EA SilentlyContinue | select -Last 1); "check of the shared file: $x" -replace '["\\]',' ' }
function Wait-Card($until,$need){ $n=0; while((Get-Date) -lt $until){ if(CardFree){ $n++ } else { $n=0 }; if($n -ge $need){ return $true }; Start-Sleep 5 }; $false }
function Picture($L,$words,$opts,$skin,$until){
  if((Get-Date).AddMinutes(9) -gt $until){ Say "no time left for picture $L"; return }
  if(-not (Wait-Card $until 4)){ Say "FLAG card not free for picture $L"; return }
  $s=$null; $lim=(Get-Date).AddMinutes(25); if($lim -gt $until){ $lim=$until }; $t0=Get-Date; Say "picture $L starts: $words; $opts"
  try{
    $p=Start-Process $bl -ArgumentList "--background --python `"$sc\bergama_water_pair_picture_v2.py`" -- test `"$skin`" strip=.35 only=right name=$L $opts" -WorkingDirectory $sc -WindowStyle Hidden -PassThru -RedirectStandardOutput "$c\night_$L.log" -RedirectStandardError "$c\night_$L.err"; $null=$p.Handle; try{ $p.PriorityClass='Normal' }catch{}
    while(-not $p.HasExited){ if(-not (Get-NetTCPConnection -LocalPort 50051 -State Listen -EA SilentlyContinue) -and (-not $s -or $s.HasExited)){ $s=Start-Process "$oc\OctaneServer.exe" -WindowStyle Minimized -WorkingDirectory $oc -PassThru; try{ $s.PriorityClass='Normal' }catch{}; Say 'own Octane server started'; Start-Sleep 8 }
      if((Get-Date) -gt $lim){ Stop-Mine $p.Id; Say "FLAG picture $L stopped by its time limit"; break }; Start-Sleep 3 }
  } finally { if($s){ Stop-Process -Id $s.Id -Force -EA SilentlyContinue; Start-Sleep 5 } }
  $txt="$b\Assets\output\bergama_octane\pair_test\pair_test.txt"; Copy-Item $txt "$c\night_$L.txt" -Force -EA SilentlyContinue
  $new=@('sun','sky','seen' | % { Get-Item "$b\Assets\output\bergama_octane\house\river_winter_pairright${L}_test_$_.npy" -EA SilentlyContinue } | ? { $_.LastWriteTime -gt $t0 }).Count
  Get-Content "$c\night_$L.txt" -EA SilentlyContinue | ? { $_ -match 'FLAG|Error|index|contrast|current|pro water|raw ' } | % { Say "   $_" }
  if($new -lt 3){ Say "FLAG picture ${L}: only $new of 3 light groups, no tone step"; return }
  Set-Location $sc; & $py bergama_house_tone_v1.py river_winter "pairright${L}_test" 'like=pairleft_test' | select -Last 1 | % { Say "   $_" }
  & $py "$o\night_step.py" lay $L $words | % { Say "   $_" }
  "`n## Picture ${L}: $words; $opts; $([IO.Path]::GetFileName($skin)) (1 = ours, 2 = this one)" | Out-File "$o\values_v3.txt" -Append -Encoding utf8
  & $py "$o\compare_pair.py" "$o\left.png" "$o\right_v3$L.png" | Out-File "$o\values_v3.txt" -Append -Encoding utf8 }
$res="$c\result"; $try="$c\result_new"; New-Item -ItemType Directory -Force $try | Out-Null; $env:BGA_PRO_WATER='0'; $t0=Get-Date; $box='box=9.2,13.9,8.4,12.4'
Say "=== run 5 started, process $PID"
function Sheets($tag,$cell){ Get-ChildItem $pt -Filter "${tag}_p*.npy" | ? { $_.LastWriteTime -gt $t0 } | sort Name | % { $n='{0:d3}' -f ([int]$_.BaseName.Substring($_.BaseName.Length-3)+96); $r=& $py "$sc\bergama_pro_skin_v1.py" $_.FullName $cell '9.2,13.9,8.4,12.4' "$pt\${tag}_$n.npz"; Say "   $n $r" } }
function Judge($tag){ $f=@(Get-ChildItem $pt -Filter "${tag}_*.npz" | ? { $_.Name -match '_\d{3}\.npz$' -and $_.LastWriteTime -gt $t0 } | sort Name | % FullName)
  $r=& $py "$o\water_result.py" "out=$try" ([int]((Get-Date)-$t0).TotalSeconds) '9.2,13.9,8.4,12.4' $f 2>&1; $r | % { Say "   $_" }
  $j=Get-Content "$try\pro_water.json" -Raw | ConvertFrom-Json; if(-not $j.use){ return $false }
  $env:BGA_PRO_WATER="$try\pro_water.json"; $why=Check-Shared | select -Last 1; $env:BGA_PRO_WATER='0'; if($why){ Say "FLAG $why"; return $false }
  $old="$c\result_backup_$(Get-Date -f yyyyMMdd_HHmm)"; Copy-Item $res $old -Recurse; Copy-Item "$try\pro_water.npz" "$res\pro_water.npz.new"; Move-Item "$res\pro_water.npz.new" "$res\pro_water.npz" -Force
  $j.file="$res\pro_water.npz"; [IO.File]::WriteAllText("$res\pro_water.json.new",($j | ConvertTo-Json)); Move-Item "$res\pro_water.json.new" "$res\pro_water.json" -Force; Say "new result in place, the old one is in $old"; $true }
try{
  $hard=$t0.AddMinutes(60); $ok=$false; $skin="$c\skin_night.npz"; $what='2.5 cm cells of 31 Dec'
  if(Bake 'day20c' "$box cell=.02 seconds=2 from=.75 every=6 resume=$pt\day20c_start.npy pull=.25 reseed=0" $t0.AddMinutes(40)){ Sheets 'day20c' .02; $ok=Judge 'day20c'; if(Skin 'day20c' '.035' '.06'){ $what='2 cm cells' } }
  Say "result used by the other renders: $(if($ok){'new'}else{'still the one of 31 Dec'}); picture from $what"
  $end=(Get-Date).AddMinutes(60)
  for($i=0;$i -lt 2;$i++){ $b0=Get-Date; Picture 'B2' "$what, more cloud contrast" 'index=1.333 sky=1.5 current=.6' $skin $end; if((Test-Path "$o\right_v3B2.png") -and (Get-Item "$o\right_v3B2.png").LastWriteTime -gt $b0){ break }; if($i -eq 0){ Say 'picture failed, second try in 20 minutes'; Start-Sleep 1200 } }
} catch { Say "FLAG $($_ | Out-String)" }
finally { Next-Word 'outdoor'; Say '=== run 5 finished' }
