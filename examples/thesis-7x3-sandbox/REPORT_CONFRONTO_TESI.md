# Report confronto tesi - Kafka Reactive Queue vs Agent Sandbox

Data preparazione: 2026-06-25

## Obiettivo

La tesi confronta due architetture per eseguire lo stesso workload multi-agent:

1. **Kafka shared reactive queue**: agenti come servizi long-running, dispatch su Kafka, allocator reattivo condiviso tramite topic `allocation-events`.
2. **Agent Sandbox**: task eseguiti in ambienti isolati creati da `SandboxClaim`, con possibile prewarm tramite `SandboxWarmPool`.

Il carico sperimentale e identico:

- 7 famiglie di problemi;
- 3 varianti ciascuna;
- 21 richieste totali;
- 102 task totali;
- seed deterministico `20260330`.

## Metriche da usare

- latenza media, p50, p95, p99;
- makespan del batch;
- throughput richieste/s;
- task count e success rate;
- CPU media/picco;
- RAM media/picco;
- overhead di allocazione;
- warm reuse ratio / prewarm hit;
- riavvii container/pod;
- complessita operativa dell'infrastruttura.

## Raccolta dati

I pacchetti consegnati non includono risultati runtime gia raccolti. Tutte le metriche devono essere
prodotte sul computer di test quando i due progetti vengono eseguiti da Visual Studio/VS Code o da
PowerShell.

### Progetto Kafka

Esecuzione con metriche:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_thesis21_with_metrics_windows.ps1
```

Output principali:

- `runtime_logs/01_dispatcher_trace.txt`
- `runtime_logs/07_problem_results.txt`
- `runtime_logs/08_batch_metrics.txt`
- `runtime_logs/09_docker_resource_metrics.txt`
- `runtime_logs/10_experiment_summary.txt`

### Progetto Agent Sandbox

Smoke test consigliato:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1 -Limit 2
```

Batch completo:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_sandbox_with_metrics_windows.ps1
```

Output principali:

- `runtime_logs/01_sandbox_task_trace.txt`
- `runtime_logs/02_sandbox_problem_results.txt`
- `runtime_logs/03_sandbox_batch_metrics.txt`
- `runtime_logs/09_k8s_pod_metrics.txt`
- `runtime_logs/10_sandbox_experiment_summary.txt`

## Ipotesi attesa

- Kafka dovrebbe avere latenza inferiore nel run deterministico, perche gli agenti sono gia servizi attivi.
- Agent Sandbox dovrebbe avere overhead maggiore, ma offre isolamento piu forte e una metrica esplicita di allocation/prewarm.
- Il confronto piu interessante non e solo "chi e piu veloce", ma il trade-off tra performance, isolamento, ripetibilita, osservabilita e complessita operativa.

## Deliverable generati

- `tesi-progetto-kafka-reactive-queue-metriche.zip`
- `tesi-progetto-agent-sandbox-7x3-metriche.zip`

Entrambi includono documentazione, script di run, script di raccolta metriche e analizzatori.
