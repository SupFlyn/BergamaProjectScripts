param([Parameter(Mandatory=$true)][string]$Job,[string]$Light="",[double]$NeedGB=24,[int]$WaitMin=15)
# takes the render turn on Nil's laptop (GPU_BUSY_RENDER.txt), waits for free memory, starts run_v4.ps1 for one job, gives the turn back
$R=Split-Path $PSScriptRoot -Parent; $mark="$R\output\bergama_ue5\GPU_BUSY_RENDER.txt"; $me="board renders (n jobs)"
$free={ [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1) }
if((Test-Path $mark) -and -not ((Get-Content $mark -Raw) -like "$me*")){ "HOLD the turn belongs to: $(Get-Content $mark -Raw)"; exit 3 }
if(Get-Process UnrealEditor -ea 0){ "HOLD an Unreal is open"; exit 3 }
Set-Content $mark "$me $Job, waiting for memory since $(Get-Date -f 'MM/dd/yyyy HH:mm:ss')" -Encoding ascii
try{
  $t=Get-Date; while((& $free) -lt $NeedGB -and ((Get-Date)-$t).TotalMinutes -lt $WaitMin){ Start-Sleep 20 }
  $f=& $free; $run=$Job; if($f -lt $NeedGB -and $Light){ $run=$Light }
  "$(Get-Date -f HH:mm:ss) waited $([math]::Round(((Get-Date)-$t).TotalMinutes,1)) min, free $f GB -> $run"
  $log="$R\ue5\BergamaRender\Saved\Logs\BergamaRender.log"; if(Test-Path $log){ Move-Item $log ($log -replace '\.log$',"_before_$(Get-Date -f yyyyMMdd_HHmmss).txt") }      # run.ps1 looks for crash lines in this file
  Set-Content $mark "$me $run, started $(Get-Date -f 'MM/dd/yyyy HH:mm:ss')" -Encoding ascii
  & "$PSScriptRoot\run_v4.ps1" -Job $run -Engine "C:\Users\Nil\Epic Games\UE_5.9"
  "run.ps1 exit $LASTEXITCODE"
} finally { if((Test-Path $mark) -and ((Get-Content $mark -Raw) -like "$me*")){ Remove-Item $mark } }
