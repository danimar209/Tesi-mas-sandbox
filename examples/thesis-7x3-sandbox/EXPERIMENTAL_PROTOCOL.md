# Experimental Protocol - Agent Sandbox Variant

## Objective

This project is the **Agent Sandbox** counterpart of the Kafka shared queue thesis project.
It executes the same workload:

- 7 problem families;
- 3 variants per family;
- 21 total problem instances;
- deterministic seed `20260330`;
- same workflow/task decomposition;
- same deterministic agent output functions.

The goal is to measure the cost and benefit of replacing a Kafka-based multi-agent runtime
with isolated task execution through `SandboxClaim` and `SandboxWarmPool`.

## Backends

### `local`

The local backend runs the same catalog/workflow/output logic inside the Python process.
It is used to verify:

- all 21 problem instances exist;
- all 102 tasks execute successfully;
- output generation is deterministic;
- runtime metric `.txt` files are well formed.

It does **not** measure real sandbox allocation overhead.

### `sandbox`

The sandbox backend creates one `SandboxClaim` per task, uploads the task executor and payload,
executes the task inside the Python runtime sandbox, downloads the result, and optionally deletes
the sandbox.

This backend measures:

- sandbox allocation latency;
- file upload latency;
- command execution latency;
- end-to-end problem latency;
- Kubernetes CPU/RAM samples when `kubectl top pod` is available.

## Commands

Local validation:

```powershell
python .\run_thesis_sandbox.py --backend local
```

Sandbox smoke test:

```powershell
python .\run_thesis_sandbox.py --backend sandbox --limit 2
```

Full sandbox run:

```powershell
python .\run_thesis_sandbox.py --backend sandbox
```

Sandbox run with Kubernetes resource metrics:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1 -Limit 2
```

After a run, regenerate the summary:

```powershell
python .\scripts\analyze_sandbox_metrics.py `
  --runtime-log-dir .\runtime_logs `
  --resource-file .\runtime_logs\09_k8s_pod_metrics.txt `
  --output .\runtime_logs\10_sandbox_experiment_summary.txt
```

## Output Files

- `runtime_logs/01_sandbox_task_trace.txt`
- `runtime_logs/02_sandbox_problem_results.txt`
- `runtime_logs/03_sandbox_batch_metrics.txt`
- `runtime_logs/09_k8s_pod_metrics.txt`
- `runtime_logs/10_sandbox_experiment_summary.txt`

The delivery zip does not contain pre-collected runtime data. These files are created only after
the project is executed.

## Comparison Metrics

Use the following metrics against the Kafka baseline:

- total problem count;
- total task count;
- makespan / total batch time;
- average latency;
- p50 / p95 / p99 latency;
- throughput;
- CPU and RAM peaks;
- allocation/prewarm latency;
- success rate;
- operational complexity and required infrastructure.

## Interpretation Notes

The Kafka baseline is expected to be faster in deterministic mode because the agents are already
long-running services and task routing is lightweight.

The sandbox variant is expected to have higher allocation overhead, but it provides stronger
isolation, explicit per-task runtime boundaries, and a clear place to study pre-warmed execution
environments through `SandboxWarmPool`.
