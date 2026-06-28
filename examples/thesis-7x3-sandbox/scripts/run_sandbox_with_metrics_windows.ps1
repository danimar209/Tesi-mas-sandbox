param(
  [string]$Namespace = "agent-sandbox-demo",
  [int]$Limit = 0
)

$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')

$metricsPath = ".\runtime_logs\09_k8s_pod_metrics.txt"
$stopFile = ".\runtime_logs\STOP_K8S_METRICS"
$summaryPath = ".\runtime_logs\10_sandbox_experiment_summary.txt"

New-Item -ItemType Directory -Force -Path ".\runtime_logs" | Out-Null
if (Test-Path -LiteralPath $stopFile) {
  Remove-Item -LiteralPath $stopFile -Force
}

Write-Host "Avvio raccolta kubectl top pod..." -ForegroundColor Cyan
$metricsJob = Start-Job -ScriptBlock {
  param($scriptPath, $namespace, $metricsPath, $stopFile)
  powershell -ExecutionPolicy Bypass -File $scriptPath -Namespace $namespace -OutputPath $metricsPath -StopFile $stopFile
} -ArgumentList (Join-Path $PWD "scripts\collect_k8s_metrics_windows.ps1"), $Namespace, $metricsPath, $stopFile

try {
  $python = (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $python) {
    $python = (Get-Command py -ErrorAction SilentlyContinue)
  }
  if (-not $python) {
    throw "Python non trovato nel PATH."
  }

  $args = @("run_thesis_sandbox.py", "--backend", "sandbox", "--namespace", $Namespace)
  if ($Limit -gt 0) {
    $args += @("--limit", "$Limit")
  }
  & $python.Source @args
}
finally {
  New-Item -ItemType File -Force -Path $stopFile | Out-Null
  Wait-Job $metricsJob -Timeout 10 | Out-Null
  Receive-Job $metricsJob | Out-Host
  Remove-Job $metricsJob -Force
  Remove-Item -LiteralPath $stopFile -Force -ErrorAction SilentlyContinue
}

& $python.Source ".\scripts\analyze_sandbox_metrics.py" `
  --runtime-log-dir ".\runtime_logs" `
  --resource-file $metricsPath `
  --output $summaryPath

Write-Host "Summary metriche: $summaryPath" -ForegroundColor Green
