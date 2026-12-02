<#
.SYNOPSIS
  Run an Alteryx workflow, macro test harness or analytic app with AlteryxEngineCmd.exe and report the result.

.DESCRIPTION
  Thin wrapper for the validation loop in references/validation.md.
  - Finds the Engine (explicit path, per-user install, Program Files).
  - Runs from the workflow's own folder so relative paths resolve.
  - Captures the full log beside the workflow (<name>.engine.log).
  - Maps the Engine exit code: 0 = success, 1 = success with warnings, anything else = failure.
  - Flags a run whose log has no tool messages as indeterminate (a sandbox can return 0 without running anything).

  Requires an Engine API licence. Without one the Engine reports that the feature is not licensed;
  use Designer or Server instead. If Alteryx's own plugin scripts are installed, its
  Invoke-AlteryxWorkflow.ps1 does the same job with fuller install discovery.

  NOT TESTED: this script was written on a machine without Alteryx or PowerShell. Read it before first use.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File run_engine.ps1 -Workflow C:\work\repo\workflows\alm_demo_build_v1.yxmd

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File run_engine.ps1 -Workflow C:\work\app.yxwz -AppValues C:\work\AppValues.xml -Json
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Workflow,
    [string]$AppValues,
    [string]$EnginePath,
    [int]$TimeoutSeconds = 3600,
    [switch]$Json
)

$ErrorActionPreference = 'Stop'

function Find-Engine {
    param([string]$Explicit)
    $candidates = @()
    if ($Explicit) { $candidates += $Explicit }
    if ($env:ALTERYX_ENGINE_CMD) { $candidates += $env:ALTERYX_ENGINE_CMD }
    $candidates += (Join-Path $env:LOCALAPPDATA 'Alteryx\bin\AlteryxEngineCmd.exe')
    $candidates += 'C:\Program Files\Alteryx\bin\AlteryxEngineCmd.exe'
    $candidates += 'C:\Program Files (x86)\Alteryx\bin\AlteryxEngineCmd.exe'
    foreach ($c in $candidates) {
        if ($c -and (Test-Path -LiteralPath $c -PathType Leaf)) { return (Resolve-Path -LiteralPath $c).Path }
    }
    return $null
}

$workflowPath = (Resolve-Path -LiteralPath $Workflow).Path
if ($workflowPath -notmatch '\.(yxmd|yxmc|yxwz)$') { throw "Not an Alteryx workflow file: $workflowPath" }
if ($AppValues) { $AppValues = (Resolve-Path -LiteralPath $AppValues).Path }

$engine = Find-Engine -Explicit $EnginePath
if (-not $engine) {
    throw 'AlteryxEngineCmd.exe not found. Pass -EnginePath or set ALTERYX_ENGINE_CMD. Without an Engine API licence, test-open in Designer instead.'
}

$workDir = Split-Path -Parent $workflowPath
$logPath = [System.IO.Path]::ChangeExtension($workflowPath, '.engine.log')
$errPath = [System.IO.Path]::ChangeExtension($workflowPath, '.engine.err.log')
$argList = @("`"$workflowPath`"")
if ($AppValues) { $argList += "`"$AppValues`"" }

$started = Get-Date
$proc = Start-Process -FilePath $engine -ArgumentList $argList -WorkingDirectory $workDir -NoNewWindow -PassThru `
    -RedirectStandardOutput $logPath -RedirectStandardError $errPath
$finished = $proc.WaitForExit($TimeoutSeconds * 1000)
if (-not $finished) {
    try { $proc.Kill() } catch { }
    $exitCode = -1
    $status = 'timeout'
} else {
    $proc.WaitForExit()
    $exitCode = $proc.ExitCode
    $status = switch ($exitCode) { 0 { 'success' } 1 { 'success_with_warnings' } default { 'failed' } }
}
$elapsed = [math]::Round(((Get-Date) - $started).TotalSeconds, 1)

$log = @()
if (Test-Path -LiteralPath $logPath) { $log = @(Get-Content -LiteralPath $logPath) }
$errLines = @()
if (Test-Path -LiteralPath $errPath) { $errLines = @(Get-Content -LiteralPath $errPath | Where-Object { $_.Trim() }) }

$notLicensed = @($log + $errLines | Where-Object { $_ -match 'not licensed' }).Count -gt 0
$toolLines   = @($log | Where-Object { $_ -match '\(\d+\)' })           # tool messages carry the ToolID in parentheses
$errorLines  = @($log | Where-Object { $_ -match '(?i)\berror\b' })
$warnLines   = @($log | Where-Object { $_ -match '(?i)\bwarning\b|ConvError' })

if ($notLicensed) { $status = 'not_licensed' }
elseif ($status -like 'success*' -and $toolLines.Count -eq 0) { $status = 'indeterminate_no_tool_messages' }

$result = [ordered]@{
    workflow        = $workflowPath
    engine          = $engine
    exit_code       = $exitCode
    status          = $status
    passed          = ($status -eq 'success' -or $status -eq 'success_with_warnings')
    elapsed_seconds = $elapsed
    log_file        = $logPath
    tool_messages   = $toolLines.Count
    errors          = @($errorLines | Select-Object -First 50)
    warnings        = @($warnLines | Select-Object -First 50)
    stderr          = @($errLines | Select-Object -First 20)
}

if ($Json) {
    $result | ConvertTo-Json -Depth 4
} else {
    Write-Host "Workflow : $workflowPath"
    Write-Host "Engine   : $engine"
    Write-Host "Exit code: $exitCode  ->  $status  ($elapsed s)"
    Write-Host "Log      : $logPath"
    if ($errorLines.Count) { Write-Host "`nErrors:";   $errorLines | Select-Object -First 50 | ForEach-Object { Write-Host "  $_" } }
    if ($warnLines.Count)  { Write-Host "`nWarnings:"; $warnLines  | Select-Object -First 50 | ForEach-Object { Write-Host "  $_" } }
    if ($status -eq 'indeterminate_no_tool_messages') {
        Write-Host "`nThe Engine returned success but logged no tool messages. Treat this as a failed run and rerun in a normal host session."
    }
    if ($status -eq 'not_licensed') {
        Write-Host "`nThe Engine command line is not licensed here. Test-open in Designer instead (references/validation.md, step 5)."
    }
    if ($result.passed) { Write-Host "`nNext: confirm the outputs and the control-log row, then test-open in Designer, re-save and commit." }
}

# Script exit code: 0 for success or success with warnings, 1 for everything else.
if ($result.passed) { exit 0 } else { exit 1 }
