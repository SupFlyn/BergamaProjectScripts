$ErrorActionPreference='Continue'; $B='C:\Users\Nil\Downloads\Bergama'; $E="$B\Project Files\cached\edge_blocks"
Set-Location "$B\Project Files\scripts"; $py='C:\Users\Nil\AppData\Local\Programs\Python\Python312\python.exe'; $log="$B\output\bergama_ue5\nil\river7_convert.txt"
if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB -lt 8) { 'less than 8 GB free: not started'; exit 5 }
$sw=[Diagnostics.Stopwatch]::StartNew()
foreach($l in @(
 @('bergama_site_light_to_glb_v5.py',"$E\geo_river7_full.pkl","$E\geo_canopies.pkl",'siteair7',"$B\cached\bga_sweep\sweep_v2_18af_context.json"),
 @('bergama_ue5_bed_split_v1.py','siteair7'),
 @('bergama_ue5_river_banks_v2.py','begum_river7','siteair7','68','-60','170'),
 @('bergama_ue5_bed_split_v1.py','begum_river7'),
 @('bergama_ue5_river_banks_v2.py','hub_river7','siteair7','80','-60','230'),
 @('bergama_ue5_bed_split_v1.py','hub_river7'))) {
  "== $($l -join ' ')" | Tee-Object -FilePath $log -Append; & $py -X utf8 @l | Tee-Object -FilePath $log -Append; $x=$LASTEXITCODE; "exit $x after $([int]$sw.Elapsed.TotalSeconds) s" | Tee-Object -FilePath $log -Append; if ($x -ne 0) { exit $x } }
