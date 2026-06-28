# Comparison with Kafka Reactive Queue

## Role of this project

This example is the Agent Sandbox version of the thesis workload. It keeps the same 7x3 problem catalog and deterministic task outputs, but replaces long-running agent services with sandbox-backed execution.

## Expected trade-off

Kafka should be faster in deterministic mode because the agent processes are already running and task routing is lightweight.

Agent Sandbox should show higher allocation cost, but it provides:

- stronger task/runtime isolation;
- explicit sandbox allocation latency;
- prewarm experiments through `SandboxWarmPool`;
- clearer boundary for untrusted code execution.

## Comparable metrics

| Metric | Kafka project | Agent Sandbox project |
|---|---|---|
| Problem count | 21 | 21 |
| Task count | 102 | 102 |
| Latency | `runtime_logs/10_experiment_summary.txt` | `runtime_logs/10_sandbox_experiment_summary.txt` |
| CPU/RAM | `runtime_logs/09_docker_resource_metrics.txt` | `runtime_logs/09_k8s_pod_metrics.txt` |
| Prewarm | allocator warm state | SandboxWarmPool |
| Execution unit | agent task | sandbox command |

## Commands

Kafka:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_thesis21_with_metrics_windows.ps1
```

Agent Sandbox:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1 -Limit 2
```

After the smoke test, rerun Agent Sandbox without `-Limit`.

The delivery zips intentionally do not include runtime data. The `.txt` metrics are produced only
when the commands above are executed.
