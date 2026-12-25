$ErrorActionPreference='Continue'; $mark='C:\Users\Nil\Downloads\Bergama\output\bergama_ue5\GPU_BUSY_RENDER.txt'
Set-Location 'C:\Users\Nil\Downloads\Bergama\Project Files\scripts'; $py='C:\Users\Nil\AppData\Local\Programs\Python\Python312\python.exe'; $log='C:\Users\Nil\Downloads\Bergama\output\bergama_ue5\nil\river6_convert.txt'
if (Test-Path $mark) { 'a render is running: not started'; exit 5 }
$sw=[Diagnostics.Stopwatch]::StartNew()
foreach($l in @(
 @('bergama_site_light_to_glb_v5.py','..\cached\edge_blocks\geo_river6_full.pkl','..\cached\edge_blocks\geo_canopies.pkl','siteair6','..\..\cached\bga_sweep\sweep_v2_18af_context.json'),
 @('bergama_ue5_bed_split_v1.py','siteair6'),
 @('bergama_ue5_river_banks_v1.py','begum_river4','siteair6','68','-60','170'),
 @('bergama_ue5_bed_split_v1.py','begum_river4'))) {
  "== $($l -join ' ')" | Tee-Object -FilePath $log -Append; & $py -X utf8 @l | Tee-Object -FilePath $log -Append; $e=$LASTEXITCODE; "exit $e after $([int]$sw.Elapsed.TotalSeconds) s" | Tee-Object -FilePath $log -Append; if ($e -ne 0) { exit $e } }
