param([string]$Job="n1_begum_hall_dusk",[string]$Engine="")
# v2 (25 Dec 2026): memory counters 64 bit (v1 stopped above 2 GB and left Unreal running without the guard); if the watching itself fails, its Unreal is stopped
# v3 (25 Dec 2026): renderer without parallel command lists (Unreal 5.9 closed with 'No command list slot was available' in the N6 title picture); a run without a new picture is a FLAG, not OK
# v4 (25 Dec 2026): the models in the scene with author and licence (lines MODEL) and the sky photo go into the run log
# renders ONE job in a fresh Unreal, minimised, below normal priority; stops only the Unreal it started. Log: Bergama\output\bergama_ue5\nil\<job>.run.txt
$R=Split-Path $PSScriptRoot -Parent; $env:USERPROFILE=Split-Path (Split-Path $R -Parent) -Parent; $env:BGA_ONE="1"      # the scripts look in <home>\Downloads\Bergama
$dev="$R\cached\bergama_ue5\dev"; $out="$R\output\bergama_ue5\nil"; foreach($d in "$dev\in","$dev\out","$dev\ran",$out,"$R\logs"){ $null=New-Item -ItemType Directory -Force $d }
$rep="$out\$Job.run.txt"; function Write-Run($x){ $l="$(Get-Date -f 'HH:mm:ss') $x"; $l; Add-Content $rep $l -Encoding utf8 }
if(-not (Test-Path "$PSScriptRoot\jobs\$Job.py")){ "no job $Job"; exit 1 }
if(Get-Process UnrealEditor -ea 0){ Write-Run "HOLD an Unreal is already open: nothing started"; exit 3 }
if(Get-ChildItem "$dev\in\*.py"){ Write-Run "HOLD another job waits in dev\in"; exit 3 }
if(-not $Engine){ $Engine=(Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ea 0).InstalledDirectory }; if(-not $Engine){ $Engine="C:\Program Files\Epic Games\UE_5.9" }
$exe="$Engine\Engine\Binaries\Win64\UnrealEditor.exe"; if(-not (Test-Path $exe)){ Write-Run "FLAG no Unreal at $exe"; exit 1 }
$ifc="$R\cached\bergama_ue5\ifc"; $site="$ifc\begum_paved_site_clean.glb"; $full="$ifc\begum_paved_site_full.glb.off"
if(-not (Test-Path $full)){ Copy-Item $site $full }; Copy-Item $(if($Job -like '*_light'){ "$ifc\begum_paved_site_small.glb.off" }else{ $full }) $site -Force
$pj="$R\ue5\BergamaRender"; $j="$pj\Saved\Autosaves\PackageRestoreData.json"; if(Test-Path $j){ Move-Item $j "$dev\PackageRestoreData_$(Get-Date -f yyyyMMdd_HHmmss).json" }
$ram={ [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1) }
$cv="r.Lumen.DiffuseIndirect.Allow=0,r.Lumen.Reflections.Allow=0,r.Shadow.Virtual.Enable=0,r.Nanite.Streaming.StreamingPoolSize=64,r.RHICmd.ParallelTranslate.Enable=0,r.RDG.ParallelExecute=0,fx.GPUSimulationTextureSizeX=64,fx.GPUSimulationTextureSizeY=64"
Copy-Item "$PSScriptRoot\jobs\$Job.py" "$dev\in\$Job.py"
Write-Run "start $Job, free memory $(& $ram) GB, engine $Engine"
$py=("$PSScriptRoot\ue_watch.py" -replace '\\','/'); $t=Get-Date
$p=Start-Process $exe -ArgumentList "`"$pj\BergamaRender.uproject`" -ExecCmds=`"py $py`" -dpcvars=`"$cv`" -unattended" -WindowStyle Minimized -PassThru; try{ $p.PriorityClass="BelowNormal" }catch{}
Add-Type 'using System;using System.Runtime.InteropServices;public class NilWin{[DllImport("user32.dll")]public static extern bool IsIconic(IntPtr h);[DllImport("user32.dll")]public static extern bool ShowWindowAsync(IntPtr h,int c);}'
[long]$pk=0; [long]$ws=0; [double]$lo=999; [int]$g=0; $low=0; $bad=$null; $min=120
try{ while(-not $p.HasExited){
  $p.Refresh(); $pk=[math]::Max($pk,$p.PrivateMemorySize64); $ws=[math]::Max($ws,$p.WorkingSet64); $h=$p.MainWindowHandle; if($h -ne 0 -and -not [NilWin]::IsIconic($h)){ $null=[NilWin]::ShowWindowAsync($h,7) }
  $m=& $ram; $lo=[math]::Min($lo,$m); $q=[int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) | Select-Object -First 1); $g=[math]::Max($g,$q)
  if($m -lt 1){ $low++ }else{ $low=0 }
  if($low -ge 10){ $bad="free memory under 1 GB for 50 s" } elseif(((Get-Date)-$t).TotalMinutes -gt $min){ $bad="over $min minutes" } elseif((Get-Content "$pj\Saved\Logs\BergamaRender.log" -Tail 4000 -ea 0 | Select-String 'GPU crash detected|=== Critical error|DXGI_ERROR_DEVICE')){ $bad="crash" }
  if($bad){ Write-Run "FLAG stopped: $bad"; Stop-Process -Id $p.Id -Force -ea 0; break }
  Start-Sleep 5
} }catch{ $bad="watching failed: $($_.Exception.Message)"; Write-Run "FLAG stopped: $bad"; Stop-Process -Id $p.Id -Force -ea 0 }
Remove-Item "$dev\in\$Job.py" -ea 0
Write-Run "end after $([math]::Round(((Get-Date)-$t).TotalMinutes,1)) min; Unreal memory peak $([math]::Round($pk/1GB,1)) GB, of it in real memory $([math]::Round($ws/1GB,1)) GB; graphics peak $g MiB (all programs); lowest free memory $lo GB"
Get-Content "$R\logs\bergama_ue5_log.txt" -Encoding utf8 -ea 0 | Select-String 'FLAG|Python script|render |done|queue|MODEL |^sky seen' | ForEach-Object { Write-Run $_.Line.Substring(0,[Math]::Min(200,$_.Line.Length)) }
if(Test-Path "$dev\out\$Job.txt"){ Get-Content "$dev\out\$Job.txt" -Tail 6 -Encoding utf8 | ForEach-Object { Write-Run $_ } }else{ Write-Run "FLAG the job wrote no report" }
Get-ChildItem $out -Recurse -Filter *.png | Where-Object LastWriteTime -gt $t | ForEach-Object { Write-Run "picture $($_.FullName) $((Get-FileHash $_.FullName).Hash.ToLower())" }
if(-not (Get-ChildItem $out -Recurse -Filter *.png | Where-Object LastWriteTime -gt $t)){ Write-Run "FLAG no picture: $((Get-Content "$pj\Saved\Logs\BergamaRender.log" -ea 0 | Select-String "Fatal error|command list slot|E_OUTOFMEMORY|Out of video" | Select-Object -Last 1).Line)"; exit 10 }
if($bad){ exit 9 }
