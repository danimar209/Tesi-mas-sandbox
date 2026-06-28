param(
  [string]$Namespace = "agent-sandbox-demo",
  [string]$OutputPath = ".\runtime_logs\09_k8s_pod_metrics.txt",
  [int]$IntervalSeconds = 1,
  [string]$StopFile = ".\runtime_logs\STOP_K8S_METRICS"
)

$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $OutputPath) | Out-Null

function Convert-CpuToMillicores([string]$raw) {
  $value = $raw.Trim()
  if ($value.EndsWith('m')) {
    return [double]($value.TrimEnd('m'))
  }
  if ($value -match '^([0-9]+(?:\.[0-9]+)?)$') {
    return [double]$Matches[1] * 1000
  }
  return 0
}

function Convert-MemoryToMiB([string]$raw) {
  $value = $raw.Trim()
  if ($value -match '^([0-9]+(?:\.[0-9]+)?)([A-Za-z]+)$') {
    $number = [double]$Matches[1]
    $unit = $Matches[2].ToLowerInvariant()
    switch ($unit) {
      'ki' { return $number / 1024 }
      'mi' { return $number }
      'gi' { return $number * 1024 }
      'k'  { return $number / 1024 }
      'm'  { return $number }
      'g'  { return $number * 1024 }
      default { return $number }
    }
  }
  return 0
}

"timestamp_utc,namespace,pod,cpu_millicores,memory_mib" |
  Set-Content -LiteralPath $OutputPath -Encoding UTF8

if (Test-Path -LiteralPath $StopFile) {
  Remove-Item -LiteralPath $StopFile -Force
}

while (-not (Test-Path -LiteralPath $StopFile)) {
  $timestamp = (Get-Date).ToUniversalTime().ToString("o")
  $topOutput = kubectl top pod -n $Namespace --no-headers 2>$null
  foreach ($line in $topOutput) {
    $parts = $line -split '\s+'
    if ($parts.Count -lt 3) {
      continue
    }
    $cpu = Convert-CpuToMillicores $parts[1]
    $mem = Convert-MemoryToMiB $parts[2]
    "$timestamp,$Namespace,$($parts[0]),$([math]::Round($cpu,3)),$([math]::Round($mem,3))" |
      Add-Content -LiteralPath $OutputPath -Encoding UTF8
  }
  Start-Sleep -Seconds $IntervalSeconds
}
