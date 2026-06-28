from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any, Dict, Iterable, List


def percentile(values: Iterable[float], pct: float) -> float:
    ordered = sorted(float(v) for v in values)
    if not ordered:
        return 0.0
    if len(ordered) == 1:
        return round(ordered[0], 6)
    rank = (len(ordered) - 1) * pct
    low = int(rank)
    high = min(low + 1, len(ordered) - 1)
    weight = rank - low
    return round(ordered[low] * (1 - weight) + ordered[high] * weight, 6)


def summarize(values: Iterable[float]) -> Dict[str, float]:
    items = [float(v) for v in values]
    if not items:
        return {'count': 0, 'min': 0.0, 'avg': 0.0, 'p50': 0.0, 'p95': 0.0, 'p99': 0.0, 'max': 0.0}
    return {
        'count': len(items),
        'min': round(min(items), 6),
        'avg': round(mean(items), 6),
        'p50': percentile(items, 0.50),
        'p95': percentile(items, 0.95),
        'p99': percentile(items, 0.99),
        'max': round(max(items), 6),
    }


def scan_json_objects(text: str) -> List[Dict[str, Any]]:
    objects: List[Dict[str, Any]] = []
    start = None
    depth = 0
    in_string = False
    escaped = False
    for idx, char in enumerate(text):
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
            continue
        if char == '{':
            if depth == 0:
                start = idx
            depth += 1
        elif char == '}':
            if depth == 0:
                continue
            depth -= 1
            if depth == 0 and start is not None:
                raw = text[start:idx + 1]
                start = None
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if isinstance(parsed, dict):
                    objects.append(parsed)
    return objects


def parse_json_records(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    return scan_json_objects(path.read_text(encoding='utf-8'))


def parse_resource_file(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {'available': False, 'reason': 'resource TXT file not found'}
    rows: List[Dict[str, Any]] = []
    with path.open('r', encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            try:
                rows.append(
                    {
                        'pod': row.get('pod') or 'unknown',
                        'cpu_millicores': float(row.get('cpu_millicores') or 0),
                        'memory_mib': float(row.get('memory_mib') or 0),
                    }
                )
            except ValueError:
                continue
    by_pod: Dict[str, Dict[str, Any]] = {}
    for pod in sorted({row['pod'] for row in rows}):
        subset = [row for row in rows if row['pod'] == pod]
        by_pod[pod] = {
            'samples': len(subset),
            'cpu_millicores': summarize(row['cpu_millicores'] for row in subset),
            'memory_mib': summarize(row['memory_mib'] for row in subset),
        }
    return {
        'available': True,
        'sample_count': len(rows),
        'pods': by_pod,
        'total_cpu_millicores': summarize(row['cpu_millicores'] for row in rows),
        'total_memory_mib': summarize(row['memory_mib'] for row in rows),
    }


def render_stat(name: str, values: Dict[str, Any]) -> List[str]:
    if not values:
        return [f'- {name}: non disponibile']
    return [
        (
            f"- {name}: count={values.get('count', 0)}, min={values.get('min', 0)}, "
            f"avg={values.get('avg', 0)}, p50={values.get('p50', 0)}, "
            f"p95={values.get('p95', 0)}, p99={values.get('p99', 0)}, max={values.get('max', 0)}"
        )
    ]


def render_metric_dict(title: str, values: Dict[str, Any]) -> List[str]:
    lines = [title, '-' * 52]
    if not values:
        lines.append('- non disponibile')
        return lines
    for key, value in values.items():
        lines.append(f'- {key}: {value}')
    return lines


def render_summary(summary: Dict[str, Any]) -> str:
    lines: List[str] = [
        'RIEPILOGO METRICHE - PROGETTO AGENT SANDBOX',
        '=' * 52,
        f"generated_at_utc: {summary['generated_at_utc']}",
        f"project: {summary['project']}",
        f"status: {summary['status']}",
        f"backend: {summary['backend']}",
        f"problem_count: {summary['problem_count']}",
        f"task_count: {summary['task_count']}",
        f"total_latency_s: {summary['total_latency_s']}",
        '',
        'LATENZA PROBLEMI (secondi)',
        '-' * 52,
    ]
    lines.extend(render_stat('problem_latency_s', summary['problem_latency_s']))
    lines.extend([''])
    lines.extend(render_metric_dict('ALLOCATION LATENCY (secondi)', summary.get('allocation_latency_s', {})))
    lines.extend([''])
    lines.extend(render_metric_dict('UPLOAD LATENCY (secondi)', summary.get('upload_latency_s', {})))
    lines.extend([''])
    lines.extend(render_metric_dict('COMMAND LATENCY (secondi)', summary.get('command_latency_s', {})))

    resources = summary.get('resource_metrics') or {}
    lines.extend(['', 'CPU E RAM KUBERNETES', '-' * 52])
    if not resources.get('available'):
        lines.append(f"- stato: non disponibile ({resources.get('reason', 'file non trovato')})")
    else:
        lines.append(f"- sample_count: {resources.get('sample_count', 0)}")
        lines.extend(render_stat('total_cpu_millicores', resources.get('total_cpu_millicores', {})))
        lines.extend(render_stat('total_memory_mib', resources.get('total_memory_mib', {})))
        pods = resources.get('pods') or {}
        if pods:
            lines.extend(['', 'DETTAGLIO POD'])
            for pod_name, metrics in pods.items():
                lines.append(f"- pod: {pod_name} (samples={metrics.get('samples', 0)})")
                lines.extend(render_stat('  cpu_millicores', metrics.get('cpu_millicores', {})))
                lines.extend(render_stat('  memory_mib', metrics.get('memory_mib', {})))

    lines.extend(['', 'NOTE', '-' * 52])
    lines.extend(f"- {note}" for note in summary.get('notes', []))
    return '\n'.join(lines) + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description='Analyze thesis Agent Sandbox runtime and resource metrics.')
    parser.add_argument('--runtime-log-dir', default='runtime_logs')
    parser.add_argument('--resource-file', '--resource-csv', dest='resource_file', default='runtime_logs/09_k8s_pod_metrics.txt')
    parser.add_argument('--output', default='runtime_logs/10_sandbox_experiment_summary.txt')
    args = parser.parse_args()

    runtime_dir = Path(args.runtime_log_dir)
    batch_metrics_path = runtime_dir / '03_sandbox_batch_metrics.txt'
    task_trace = parse_json_records(runtime_dir / '01_sandbox_task_trace.txt')
    problem_results = parse_json_records(runtime_dir / '02_sandbox_problem_results.txt')
    batch_candidates = parse_json_records(batch_metrics_path)
    batch_metrics = batch_candidates[-1] if batch_candidates else {}

    summary = {
        'project': 'agent-sandbox-thesis-7x3',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': batch_metrics.get('status') or ('SUCCESS' if problem_results else 'NO_RUNTIME_RESULTS'),
        'backend': batch_metrics.get('backend', 'unknown'),
        'problem_count': batch_metrics.get('problem_count', len(problem_results)),
        'task_count': batch_metrics.get('task_count', len(task_trace)),
        'total_latency_s': batch_metrics.get('total_latency_s', 0),
        'allocation_latency_s': batch_metrics.get('allocation_latency_s', {}),
        'upload_latency_s': batch_metrics.get('upload_latency_s', {}),
        'command_latency_s': batch_metrics.get('command_latency_s', {}),
        'problem_latency_s': summarize(row.get('total_latency_s', 0.0) for row in problem_results),
        'resource_metrics': parse_resource_file(Path(args.resource_file)),
        'notes': [
            'CPU/RAM metrics require scripts/run_sandbox_with_metrics_windows.ps1 and a Kubernetes metrics-server.',
            'Local backend validates workflow/output parity but does not measure real sandbox allocation cost.',
        ],
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    report = render_summary(summary)
    output.write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()
