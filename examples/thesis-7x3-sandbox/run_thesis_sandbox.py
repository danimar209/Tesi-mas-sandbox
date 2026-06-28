from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List

EXAMPLE_DIR = Path(__file__).resolve().parent
REPO_ROOT = EXAMPLE_DIR.parents[1]
THESIS_RUNTIME = EXAMPLE_DIR / 'thesis_runtime'
TASK_EXECUTOR = EXAMPLE_DIR / 'thesis_task_executor.py'

sys.path.insert(0, str(THESIS_RUNTIME))
sys.path.insert(0, str(THESIS_RUNTIME / 'orchestrator'))

from app.workflow_catalog import build_static_allocation_plan_from_workflow, build_workflow  # type: ignore  # noqa: E402
from shared.problem_catalog import BASE_PROBLEM_IDS, build_problem_instances  # type: ignore  # noqa: E402
from thesis_task_executor import execute_task  # noqa: E402


def _utc_ms() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def _ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for name in (
        '01_sandbox_task_trace.txt',
        '02_sandbox_problem_results.txt',
        '03_sandbox_batch_metrics.txt',
    ):
        target = path / name
        if target.exists():
            target.unlink()


def _format_log_record(title: str, payload: Dict[str, Any]) -> str:
    keys = [
        'problem_instance_id',
        'problem_id',
        'variant_id',
        'scenario_name',
        'stage_id',
        'task_id',
        'task_title',
        'selected_agent',
        'status',
        'total_latency_s',
    ]
    lines = [
        '=' * 100,
        f'Timestamp : {_utc_ms()}',
        f'Evento    : {title}',
    ]
    for key in keys:
        if key in payload and payload[key] is not None:
            lines.append(f'{key:<20}: {payload[key]}')
    lines.extend(['', 'Dettagli JSON:', '-' * 100])
    lines.append(json.dumps(_normalize_for_log(payload), ensure_ascii=False, indent=2))
    lines.extend(['=' * 100, ''])
    return '\n'.join(lines)


def _normalize_for_log(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _normalize_for_log(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalize_for_log(item) for item in value]
    if isinstance(value, tuple):
        return [_normalize_for_log(item) for item in value]
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith('{') or stripped.startswith('['):
            try:
                return _normalize_for_log(json.loads(stripped))
            except json.JSONDecodeError:
                return value
    return value


def _append_jsonl(path: Path, payload: Dict[str, Any], title: str = 'RECORD_JSON') -> None:
    with path.open('a', encoding='utf-8') as handle:
        handle.write(_format_log_record(title, payload))


def _select_instances(problem_ids: List[str] | None, seed: int, limit: int | None) -> List[Dict[str, Any]]:
    selected_problem_ids = problem_ids or BASE_PROBLEM_IDS
    instances = build_problem_instances(selected_problem_ids)
    rng = random.Random(seed)
    rng.shuffle(instances)
    if limit is not None:
        return instances[:limit]
    return instances


def _labels_for(payload: Dict[str, Any]) -> Dict[str, str]:
    return {
        'thesis-run': 'sandbox-7x3',
        'thesis-problem': str(payload['problem_id']).lower().replace('_', '-'),
        'thesis-variant': str(payload['variant_id']).lower(),
        'thesis-task': str(payload['task_id']).lower().replace('_', '-'),
        'thesis-agent': str(payload['selected_agent']).lower().replace('_', '-'),
    }


def _build_payload(
    instance: Dict[str, Any],
    stage: Dict[str, Any],
    task: Dict[str, Any],
    previous_results: List[Dict[str, Any]],
) -> Dict[str, Any]:
    candidate_agents = [str(agent) for agent in task.get('candidate_agents', []) if str(agent).strip()]
    selected_agent = candidate_agents[0] if candidate_agents else 'AGENT_SEARCH_INFO'
    injected_results = previous_results if task.get('inject_previous_results') else []
    payload: Dict[str, Any] = {
        'problem_id': instance['problem_id'],
        'problem_instance_id': instance['problem_instance_id'],
        'problem_label': instance['problem_label'],
        'variant_id': instance['variant_id'],
        'source_adk_sample': instance['source_adk_sample'],
        'scenario_name': instance['scenario_name'],
        'parameters': instance['parameters'],
        'user_input': instance['user_input'],
        'stage_id': stage['stage_id'],
        'stage_title': stage['title'],
        'task_id': task['task_id'],
        'task_title': task['title'],
        'task': task['task'],
        'capability': task.get('capability'),
        'candidate_agents': candidate_agents,
        'selected_agent': selected_agent,
        'preferred_agent_kind': task.get('preferred_agent_kind'),
        'results': json.dumps(injected_results, ensure_ascii=False),
    }
    payload.update(task.get('extra', {}))
    payload['selected_agent'] = selected_agent
    payload['candidate_agents'] = candidate_agents
    return payload


def _build_sandbox_client(args: argparse.Namespace):
    sdk_path = REPO_ROOT / 'clients' / 'python' / 'agentic-sandbox-client'
    sys.path.insert(0, str(sdk_path))

    from k8s_agent_sandbox import SandboxClient  # type: ignore
    from k8s_agent_sandbox.models import (  # type: ignore
        SandboxDirectConnectionConfig,
        SandboxGatewayConnectionConfig,
        SandboxInClusterConnectionConfig,
        SandboxLocalTunnelConnectionConfig,
    )

    if args.connection == 'local-tunnel':
        config = SandboxLocalTunnelConnectionConfig(server_port=args.server_port)
    elif args.connection == 'direct':
        if not args.direct_api_url:
            raise ValueError('--direct-api-url is required with --connection direct')
        config = SandboxDirectConnectionConfig(api_url=args.direct_api_url, server_port=args.server_port)
    elif args.connection == 'gateway':
        config = SandboxGatewayConnectionConfig(gateway_name=args.gateway_name, server_port=args.server_port)
    elif args.connection == 'in-cluster':
        config = SandboxInClusterConnectionConfig(use_pod_ip=args.use_pod_ip, server_port=args.server_port)
    else:
        raise ValueError(f'Unsupported connection mode: {args.connection}')

    return SandboxClient(connection_config=config, cleanup=not args.keep_sandboxes)


def _run_task_local(payload: Dict[str, Any]) -> Dict[str, Any]:
    start = time.perf_counter()
    result = execute_task(payload)
    return {
        **result,
        'backend': 'local',
        'sandbox_claim': None,
        'sandbox_id': None,
        'allocation_latency_s': 0.0,
        'upload_latency_s': 0.0,
        'command_latency_s': round(time.perf_counter() - start, 6),
        'exit_code': 0,
        'stdout': '',
        'stderr': '',
    }


def _run_task_sandbox(payload: Dict[str, Any], client: Any, args: argparse.Namespace) -> Dict[str, Any]:
    allocation_start = time.perf_counter()
    sandbox = client.create_sandbox(
        template=args.template,
        namespace=args.namespace,
        sandbox_ready_timeout=args.sandbox_ready_timeout,
        labels=_labels_for(payload),
        warmpool=args.warmpool,
        shutdown_after_seconds=args.shutdown_after_seconds,
    )
    allocation_latency_s = time.perf_counter() - allocation_start

    upload_start = time.perf_counter()
    sandbox.files.write('thesis_task_executor.py', TASK_EXECUTOR.read_text(encoding='utf-8'), timeout=args.file_timeout)
    sandbox.files.write('task_payload.json', json.dumps(payload, ensure_ascii=False, indent=2), timeout=args.file_timeout)
    upload_latency_s = time.perf_counter() - upload_start

    command_start = time.perf_counter()
    command = 'python3 thesis_task_executor.py task_payload.json task_result.json'
    command_result = sandbox.commands.run(command, timeout=args.command_timeout)
    command_latency_s = time.perf_counter() - command_start

    if command_result.exit_code != 0:
        raise RuntimeError(
            f"Sandbox task failed: {payload['problem_instance_id']}:{payload['task_id']} "
            f"exit={command_result.exit_code} stderr={command_result.stderr}"
        )

    result_raw = sandbox.files.read('task_result.json', timeout=args.file_timeout).decode('utf-8')
    result = json.loads(result_raw)

    if not args.keep_sandboxes:
        sandbox.terminate()

    return {
        **result,
        'backend': 'sandbox',
        'sandbox_claim': sandbox.claim_name,
        'sandbox_id': sandbox.sandbox_id,
        'allocation_latency_s': round(allocation_latency_s, 6),
        'upload_latency_s': round(upload_latency_s, 6),
        'command_latency_s': round(command_latency_s, 6),
        'exit_code': command_result.exit_code,
        'stdout': command_result.stdout,
        'stderr': command_result.stderr,
    }


def _run_task(payload: Dict[str, Any], client: Any, args: argparse.Namespace) -> Dict[str, Any]:
    if args.backend == 'local':
        return _run_task_local(payload)
    return _run_task_sandbox(payload, client, args)


def _summarize(values: Iterable[float]) -> Dict[str, float]:
    items = sorted(float(value) for value in values)
    if not items:
        return {'count': 0, 'min': 0.0, 'avg': 0.0, 'p50': 0.0, 'p95': 0.0, 'p99': 0.0, 'max': 0.0}

    def pct(position: float) -> float:
        if len(items) == 1:
            return items[0]
        rank = (len(items) - 1) * position
        low = int(rank)
        high = min(low + 1, len(items) - 1)
        weight = rank - low
        return items[low] * (1 - weight) + items[high] * weight

    return {
        'count': len(items),
        'min': round(items[0], 6),
        'avg': round(sum(items) / len(items), 6),
        'p50': round(pct(0.50), 6),
        'p95': round(pct(0.95), 6),
        'p99': round(pct(0.99), 6),
        'max': round(items[-1], 6),
    }


def run(args: argparse.Namespace) -> Dict[str, Any]:
    output_dir = Path(args.output_dir)
    _ensure_output_dir(output_dir)

    instances = _select_instances(args.problem_id, args.seed, args.limit)
    client = None if args.backend == 'local' else _build_sandbox_client(args)

    task_trace_path = output_dir / '01_sandbox_task_trace.txt'
    problem_results_path = output_dir / '02_sandbox_problem_results.txt'
    all_task_results: List[Dict[str, Any]] = []
    batch_start = time.perf_counter()

    for dispatch_index, instance in enumerate(instances):
        problem_start = time.perf_counter()
        workflow = build_workflow(instance['problem_id'], instance['user_input'], parameters=instance['parameters'])
        allocation_plan = build_static_allocation_plan_from_workflow(workflow)
        previous_results: List[Dict[str, Any]] = []
        problem_task_results: List[Dict[str, Any]] = []

        for stage_index, stage in enumerate(workflow):
            for task_index, task in enumerate(stage.get('tasks', [])):
                payload = _build_payload(instance, stage, task, previous_results)
                task_started_at = _utc_ms()
                task_result = _run_task(payload, client, args)
                task_result.update(
                    {
                        'dispatch_index': dispatch_index,
                        'stage_index': stage_index,
                        'task_index': task_index,
                        'started_at': task_started_at,
                        'completed_at': _utc_ms(),
                    }
                )
                previous_results.append(task_result)
                problem_task_results.append(task_result)
                all_task_results.append(task_result)
                _append_jsonl(task_trace_path, task_result, title='TASK_COMPLETED')

        problem_record = {
            'status': 'SUCCESS',
            'backend': args.backend,
            'dispatch_index': dispatch_index,
            'problem_id': instance['problem_id'],
            'problem_instance_id': instance['problem_instance_id'],
            'problem_label': instance['problem_label'],
            'variant_id': instance['variant_id'],
            'scenario_name': instance['scenario_name'],
            'source_adk_sample': instance['source_adk_sample'],
            'parameters': instance['parameters'],
            'user_input': instance['user_input'],
            'task_count': len(problem_task_results),
            'stage_count': len(workflow),
            'total_latency_s': round(time.perf_counter() - problem_start, 6),
            'allocation_plan': allocation_plan,
            'results': problem_task_results,
        }
        _append_jsonl(problem_results_path, problem_record, title='PROBLEM_COMPLETED')
        print(
            f"[{dispatch_index + 1:02d}/{len(instances):02d}] "
            f"{instance['problem_instance_id']} completed with {len(problem_task_results)} tasks"
        )

    batch_metrics = {
        'status': 'SUCCESS',
        'backend': args.backend,
        'problem_count': len(instances),
        'task_count': len(all_task_results),
        'seed': args.seed,
        'problem_ids': args.problem_id or BASE_PROBLEM_IDS,
        'total_latency_s': round(time.perf_counter() - batch_start, 6),
        'allocation_latency_s': _summarize(item.get('allocation_latency_s', 0.0) for item in all_task_results),
        'upload_latency_s': _summarize(item.get('upload_latency_s', 0.0) for item in all_task_results),
        'command_latency_s': _summarize(item.get('command_latency_s', 0.0) for item in all_task_results),
        'output_files': {
            'task_trace': str(task_trace_path),
            'problem_results': str(problem_results_path),
            'batch_metrics': str(output_dir / '03_sandbox_batch_metrics.txt'),
        },
    }
    (output_dir / '03_sandbox_batch_metrics.txt').write_text(
        _format_log_record('BATCH_SUMMARY', batch_metrics),
        encoding='utf-8',
    )
    return batch_metrics


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Run the thesis 7x3 workload on local or Agent Sandbox backends.')
    parser.add_argument('--backend', choices=('local', 'sandbox'), default='local')
    parser.add_argument('--output-dir', default=str(EXAMPLE_DIR / 'runtime_logs'))
    parser.add_argument('--seed', type=int, default=20260330)
    parser.add_argument('--limit', type=int, default=None)
    parser.add_argument('--problem-id', action='append', choices=BASE_PROBLEM_IDS)

    parser.add_argument('--namespace', default='agent-sandbox-demo')
    parser.add_argument('--template', default='python-runtime-template')
    parser.add_argument('--warmpool', default='default')
    parser.add_argument('--connection', choices=('local-tunnel', 'direct', 'gateway', 'in-cluster'), default='local-tunnel')
    parser.add_argument('--direct-api-url', default=None)
    parser.add_argument('--gateway-name', default='external-http-gateway')
    parser.add_argument('--server-port', type=int, default=8888)
    parser.add_argument('--use-pod-ip', action='store_true')
    parser.add_argument('--sandbox-ready-timeout', type=int, default=180)
    parser.add_argument('--command-timeout', type=int, default=120)
    parser.add_argument('--file-timeout', type=int, default=60)
    parser.add_argument('--shutdown-after-seconds', type=int, default=900)
    parser.add_argument('--keep-sandboxes', action='store_true')
    return parser.parse_args()


def main() -> None:
    metrics = run(parse_args())
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
