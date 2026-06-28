# Thesis 7x3 Sandbox Workload

This example adapts the MAS Kafka thesis workload to Agent Sandbox.

It keeps the same thesis problem set:

- 7 problem families
- 3 variants per family
- 21 total problem instances
- the same workflow/task decomposition
- the same deterministic agent output functions used by the selected thesis project

The runner supports two backends:

- `local`: validates the 7x3 workload without Kubernetes.
- `sandbox`: creates `SandboxClaim` resources and executes each task inside an Agent Sandbox Python runtime.

## Files

- `run_thesis_sandbox.py`: batch runner and metrics collector.
- `thesis_task_executor.py`: single-task executor uploaded into each sandbox.
- `thesis_runtime/`: vendored thesis catalog, workflow builder, and output generator.
- `manifests/python-runtime-template.yaml`: Python sandbox template.
- `manifests/python-warmpool.yaml`: pre-warmed pool for faster sandbox allocation.
- `scripts/collect_k8s_metrics_windows.ps1`: samples CPU/RAM through `kubectl top pod`.
- `scripts/run_sandbox_with_metrics_windows.ps1`: runs the sandbox batch while collecting resource metrics.
- `scripts/analyze_sandbox_metrics.py`: generates `runtime_logs/10_sandbox_experiment_summary.txt`.
- `EXPERIMENTAL_PROTOCOL.md`: detailed methodology for the thesis comparison.
- `CATALOGO_21_ISTANZE_E_SOLUZIONI.md`: readable description and expected resolution of all 21 instances.

Runtime logs are formatted as readable text blocks with timestamp, event name, main fields and
indented JSON details.

## Local Validation

From this directory, in the Visual Studio/VS Code PowerShell terminal:

```powershell
python .\run_thesis_sandbox.py --backend local
```

Quick smoke test:

```powershell
python .\run_thesis_sandbox.py --backend local --limit 2
```

Outputs are written to `runtime_logs/`:

- `01_sandbox_task_trace.txt`
- `02_sandbox_problem_results.txt`
- `03_sandbox_batch_metrics.txt`

## Sandbox Execution

Prerequisites:

- Agent Sandbox core controller installed.
- Agent Sandbox extensions installed.
- Sandbox router deployed.
- Python SDK available, or run from this repository with the local client path.
- Namespace `agent-sandbox-demo` created.

Apply template and warm pool:

```powershell
kubectl create namespace agent-sandbox-demo
kubectl apply -f .\manifests\python-runtime-template.yaml
kubectl apply -f .\manifests\python-warmpool.yaml
kubectl wait --for=condition=Ready pod -l agents.x-k8s.io/pool -n agent-sandbox-demo --timeout=120s
```

Run one or two problems first:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1 -Limit 2
```

Run the full thesis batch:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1
```

Read the final summary:

```powershell
Get-Content .\runtime_logs\10_sandbox_experiment_summary.txt
```

The default connection mode is local tunnel through the sandbox router. For in-cluster execution:

```powershell
python .\run_thesis_sandbox.py --backend sandbox --connection in-cluster
```

For a direct router URL:

```powershell
python .\run_thesis_sandbox.py --backend sandbox --connection direct --direct-api-url http://sandbox-router-svc.agent-sandbox-demo.svc.cluster.local:8080
```

## Experimental Mapping

The original thesis project models a shared Kafka queue and a reactive allocator. This adapter maps that onto Agent Sandbox as follows:

- problem instance: thesis request from the 7x3 catalog
- workflow stage: ordered group of thesis tasks
- task: isolated execution unit
- selected agent: first allocator candidate from the thesis workflow
- SandboxClaim: concrete sandbox allocation for one task
- SandboxWarmPool: prewarm mechanism comparable to the thesis prewarm/ready-agent concept

This first version keeps task execution sequential to make validation deterministic. The next step is adding per-stage parallel execution to mirror `MAX_STAGE_PARALLELISM` from the Kafka version.

## Metrics Summary

The zip does not include pre-collected runtime data. Metrics are generated only when you run the
project from VS Code/PowerShell. The full run produces:

- 21 problem results;
- 102 task results;
- task and problem traces in `.txt` files;
- `03_sandbox_batch_metrics.txt`;
- `10_sandbox_experiment_summary.txt`.

For CPU/RAM, use the sandbox backend with `scripts/run_sandbox_with_metrics_windows.ps1`.

Recommended Windows command:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1
```

The local backend remains useful for correctness validation, but it does not create real
`SandboxClaim` resources and should not be used as the final performance comparison.
