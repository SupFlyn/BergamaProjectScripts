param([Parameter(Mandatory=$true)][string]$Job,[double]$NeedGB=30,[int]$WaitMin=240,[int]$MaxMin=120,[switch]$Site)
# KernelOS-PC, Unreal 5.8.4 (25 Dec 2026), after run_v4.ps1 and turn_v3.ps1: waits for ARCHICAD_BUSY.txt to go and for free memory, takes the render turn, renders ONE job in a fresh Unreal, gives the turn back.
# Own project ue5\BergamaRender58. Stops only the Unreal it started. -Site: puts the full site file of Begum in place, as run_v4 does.
$R=Split-Path $PSScriptRoot -Parent; $env:BGA_ONE="1"; $env:BGA_NORUN="1"
$busy="$R\output\bergama_ue5\ARCHICAD_BUSY.txt"; $mark="$R\output\bergama_ue5\GPU_BUSY_RENDER.txt"; $me="render laptop 58"
$dev="$R\cached\bergama_ue5\dev"; $out="$R\output\bergama_ue5\nil"; foreach($d in "$dev\in","$dev\out","$dev\ran",$out,"$R\logs"){ $null=New-Item -ItemType Directory -Force $d }
$rep="$out\$Job.run.txt"; function Write-Run($x){ $l="$(Get-Date -f 'HH:mm:ss') $x"; $l; Add-Content $rep $l -Encoding utf8 }
$exe="C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"; $pj="$R\ue5\BergamaRender58"; $ulog="$pj\Saved\Logs\BergamaRender58.log"
$ram={ [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1) }
if(-not (Test-Path "$PSScriptRoot\jobs\$Job.py")){ "no job $Job"; exit 1 }
$t=Get-Date; $said=""
$lock=New-Object Threading.Mutex($false,"bga_render_58"); try{ $have=$lock.WaitOne([int]($WaitMin*60000)) }catch [Threading.AbandonedMutexException]{ $have=$true }      # two waiting jobs once started in the same second: only the holder of this lock may look and start
if(-not $have){ Write-Run "HOLD nothing started after $WaitMin min"; exit 3 }
while($true){
  $why=if(Test-Path $busy){"Archicad is busy: $((Get-Content $busy -Raw -ea 0))".Trim()}elseif((Test-Path $mark) -and -not ((Get-Content $mark -Raw) -like "$me*")){"the render turn belongs to: $(Get-Content $mark -Raw)"}elseif(Get-Process UnrealEditor -ea 0){"an Unreal is open"}elseif(Get-ChildItem "$dev\in\*.py"){"another job waits in dev\in"}elseif((& $ram) -lt $NeedGB){"free memory $(& $ram) GB, needed $NeedGB"}else{""}
  if(-not $why){ break }
  if($why -ne $said){ Write-Run "waiting: $why"; $said=$why }
  if(((Get-Date)-$t).TotalMinutes -gt $WaitMin){ Write-Run "HOLD nothing started after $WaitMin min"; $lock.ReleaseMutex(); exit 3 }
  Start-Sleep 10
}
Set-Content $mark "$me $Job, started $(Get-Date -f 'MM/dd/yyyy HH:mm:ss')" -Encoding ascii
$code=0
try{
  if($Site){ $ifc="$R\cached\bergama_ue5\ifc"; $s="$ifc\begum_paved_site_clean.glb"; $full="$ifc\begum_paved_site_full.glb.off"; if(-not (Test-Path $full)){ Copy-Item $s $full }; Copy-Item $full $s -Force }
  $j="$pj\Saved\Autosaves\PackageRestoreData.json"; if(Test-Path $j){ Move-Item $j "$dev\PackageRestoreData_$(Get-Date -f yyyyMMdd_HHmmss).json" }
  if(Test-Path $ulog){ Move-Item $ulog ($ulog -replace '\.log$',"_before_$(Get-Date -f yyyyMMdd_HHmmss).txt") }
  $cv="r.Lumen.DiffuseIndirect.Allow=0,r.Lumen.Reflections.Allow=0,r.Shadow.Virtual.Enable=0,r.Nanite.Streaming.StreamingPoolSize=64,r.RHICmd.ParallelTranslate.Enable=0,r.RDG.ParallelExecute=0,fx.GPUSimulationTextureSizeX=64,fx.GPUSimulationTextureSizeY=64"
  Remove-Item "$dev\out\$Job.txt" -ea 0
  Copy-Item "$PSScriptRoot\jobs\$Job.py" "$dev\in\$Job.py"
  $t=Get-Date; Write-Run "start $Job, free memory $(& $ram) GB, Unreal 5.8"
  $py=("$PSScriptRoot\ue_watch.py" -replace '\\','/')
  $p=Start-Process $exe -ArgumentList "`"$pj\BergamaRender58.uproject`" -ExecCmds=`"py $py`" -dpcvars=`"$cv`" -unattended" -WindowStyle Minimized -PassThru; try{ $p.PriorityClass="BelowNormal" }catch{}
  [long]$pk=0; [int]$g=0; [double]$lo=999; $low=0; $bad=$null
  while(-not $p.HasExited){
    $p.Refresh(); $pk=[math]::Max($pk,$p.WorkingSet64); $m=& $ram; $lo=[math]::Min($lo,$m); $q=[int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)|Select-Object -First 1); $g=[math]::Max($g,$q)
    if($m -lt 2){ $low++ }else{ $low=0 }
    if($low -ge 6){ $bad="free memory under 2 GB for 30 s" }elseif(((Get-Date)-$t).TotalMinutes -gt $MaxMin){ $bad="over $MaxMin minutes" }elseif((Get-Content $ulog -Tail 4000 -ea 0|Select-String 'GPU crash detected|=== Critical error|DXGI_ERROR_DEVICE')){ $bad="crash" }
    if($bad){ Write-Run "FLAG stopped: $bad"; Stop-Process -Id $p.Id -Force -ea 0; $code=9; break }
    Start-Sleep 5
  }
  Write-Run "end after $([math]::Round(((Get-Date)-$t).TotalMinutes,1)) min; Unreal real memory peak $([math]::Round($pk/1GB,1)) GB; graphics peak $g MiB (all programs); lowest free memory $lo GB"
  if((Test-Path "$R\logs\bergama_ue5_log.txt") -and (Get-Item "$R\logs\bergama_ue5_log.txt").LastWriteTime -gt $t){ Get-Content "$R\logs\bergama_ue5_log.txt" -Encoding utf8 | Select-String 'FLAG|^UE |camera |study lights|render |done|queue|MODEL ' | ForEach-Object { Write-Run $_.Line.Substring(0,[Math]::Min(260,$_.Line.Length)) } }
  if(Test-Path "$dev\out\$Job.txt"){ Get-Content "$dev\out\$Job.txt" -Tail 8 -Encoding utf8 | ForEach-Object { Write-Run $_ } }else{ Write-Run "FLAG the job wrote no report"; $code=8 }
  $pics=Get-ChildItem $out -Recurse -Filter *.png | Where-Object LastWriteTime -gt $t
  $pics | ForEach-Object { Write-Run "picture $($_.FullName) $((Get-FileHash $_.FullName).Hash.ToLower())" }
  if(-not $pics){ Write-Run "FLAG no picture: $((Get-Content $ulog -ea 0|Select-String 'Fatal error|Error: |E_OUTOFMEMORY|Out of video'|Select-Object -Last 2).Line -join ' / ')"; $code=10 }
}finally{ Remove-Item "$dev\in\$Job.py" -ea 0; if((Test-Path $mark) -and ((Get-Content $mark -Raw) -like "$me*")){ Remove-Item $mark }; $lock.ReleaseMutex() }
exit $code
