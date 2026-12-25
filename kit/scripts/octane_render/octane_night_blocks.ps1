# Bergama: all remaining blocks in Octane, one after another, needs nobody. 25 Dec 2026
# Scenes and references: cached\bergama_octane\incoming\blocks11. Older scene folders are renamed to <block>_old_2026-12-25, nothing is deleted.
# Log: output\bergama_octane\blocks\NIGHT_LOG.txt (one failed block is noted, the next one starts). Start again: finished blocks are skipped.
$b="$env:USERPROFILE\Downloads\Bergama"; $s="$b\blender\scripts"; $in="$b\cached\bergama_octane\incoming\blocks11"; $e="$b\cached\edge_blocks"; $o="$b\output\bergama_octane\blocks"
$py="$env:LOCALAPPDATA\Python\bin\python.exe"; $bl="$b\blender\blender-5.2.2-windows-x64\blender.exe"; $log="$o\NIGHT_LOG.txt"; $done="$o\night_done"
New-Item -ItemType Directory -Force $done | Out-Null
function Write-Night($t){ "$(Get-Date -Format s) $t" | Out-File $log -Append -Encoding utf8 }
$trial=@{h_old_bridge_boulders='trial_old_bridge_boulders_and_earth_2026-12-25.png'; i2_seat_reeds_boulders='trial_seating_with_reeds_boulders_and_earth_2026-12-25.png'}
# asks Windows to stay awake while this queue runs; the request ends with this process, no setting is changed
Add-Type -Namespace Bga -Name Awake -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
$null=[Bga.Awake]::SetThreadExecutionState([uint32]2147483649)
$k="$o\d1_older_scene_2026-12-25"
if(-not (Test-Path $k)){ New-Item -ItemType Directory $k | Out-Null; Get-ChildItem $o -File -Filter 'd1_gravel_promenade*' | Copy-Item -Destination $k }
foreach($round in 1,2){                                      # second round: only blocks that failed in the first
foreach($n in 'c1_quay_promenade','d2_high_seating','a_low_terrace','j_road_wall','d1_gravel_promenade','h_old_bridge_boulders','i2_seat_reeds_boulders','e1_reed_bank','f1_timber_deck','g_inlet','i1_lawn_seats'){
  if(Test-Path "$done\$n.txt"){ continue }
  try{
    Write-Night "===== $n"
    if(-not (Test-Path "$e\$n\from_blocks11.txt")){
      if(Test-Path "$e\$n"){ Rename-Item "$e\$n" "${n}_old_2026-12-25" -ErrorAction Stop }
      Copy-Item "$in\$n" "$e\$n" -Recurse -ErrorAction Stop
      "scene of blocks11.tar.xz" | Out-File "$e\$n\from_blocks11.txt"
    }
    $kit=[bool](Select-String -Path "$e\$n\scene.json" -Pattern '"kit_|"tree_' -Quiet)
    if($kit){ Copy-Item "$e\e2_boulders_and_earth\meadow_kit.glb" "$e\$n\meadow_kit.glb" }
    $ue="$b\Project Files\scripts\" + $(if($kit){'bergama_ue5_edge_blocks_v1.py'}else{'bergama_ue5_edge_blocks_v1_old_meadow.py'})
    $ref="$in\references\" + $(if($trial[$n]){$trial[$n]}else{"$n.png"})
    Write-Night "Unreal script $ue, reference $ref"
    & $py "$s\bergama_block_bake_v3.py" $n $ue | Out-File "$o\${n}_bake.txt" -Encoding utf8
    Select-String "$o\${n}_bake.txt" -Pattern 'FLAG|bake done' | % { Write-Night "bake: $($_.Line)" }
    if(-not (Select-String "$o\${n}_bake.txt" -Pattern 'bake done' -Quiet)){ throw 'bake did not finish' }
    $mark="$b\output\bergama_ue5\GPU_BUSY_RENDER.txt"
    while((Test-Path "$b\output\bergama_ue5\ARCHICAD_BUSY.txt") -or (Test-Path $mark)){ Start-Sleep 5 }
    "octane blocks $n surfaces, started $(Get-Date -Format s)" | Out-File $mark -Encoding ascii
    try{ & $bl --background --python "$s\bergama_octane_blocks_v3.py" -- $n surfaces | Out-Null } finally { if((Test-Path $mark) -and ((Get-Content $mark -Raw) -like 'octane blocks*')){ Remove-Item $mark -Confirm:$false } }
    foreach($m in 'test','final'){
      $good=$false
      foreach($try in 1,2){                                  # one repeat: the Octane server of Prime sometimes stops answering
        $t0=Get-Date
        $r=powershell -NoProfile -ExecutionPolicy Bypass -File "$s\octane_queue.ps1" -Jobs "${n}:$m" -WaitMin 600
        $r | Select-String ' exit |FLAG|STOPPED|WAITED' | % { Write-Night "$_" }
        $x=Get-Item "$o\${n}_$m.npy" -ErrorAction SilentlyContinue
        $good=($r | Select-String ' exit 0,' -Quiet) -and $x -and ($x.LastWriteTime -gt $t0) -and -not (Select-String "$o\${n}_$m.txt" -Pattern 'FLAG stopped' -Quiet)
        if($good){ break }
        Write-Night "$m of $n failed, try $try"
      }
      if(-not $good){ throw "$m render failed twice" }
      & $py "$s\bergama_block_tone_v4.py" $n $m $ref | % { Write-Night $_ }
    }
    "done" | Out-File "$done\$n.txt"
  }catch{ Write-Night "FAILED ${n}: $_" }
}
}
Write-Night 'QUEUE FINISHED'
