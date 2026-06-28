from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List

JSON_AGENT_COMPONENTS = {
    'AGENT_CASE_MANAGEMENT',
    'AGENT_CUSTOMER_SUPPORT',
    'AGENT_FINANCIAL_PLANNING',
    'AGENT_MEMBERSHIP_REGISTRATION',
    'AGENT_ORDER_FULFILLMENT',
    'AGENT_PAPER_INGEST_ANALYZE',
    'AGENT_ROADSIDE_ASSISTANCE',
    'AGENT_TRAVEL_BOOKING_PAYMENT',
}


def _load_json(raw: Any, expected_type: type, default: Any) -> Any:
    if isinstance(raw, expected_type):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            return default
        if isinstance(value, expected_type):
            return value
    return default


def _as_dict(raw: Any) -> Dict[str, Any]:
    return _load_json(raw, dict, {})


def _as_list(raw: Any) -> List[Any]:
    return _load_json(raw, list, [])


def _compact_json(payload: Dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(',', ':'))


def _stable_token(prefix: str, *parts: Any) -> str:
    seed = '|'.join(str(part) for part in parts if part is not None)
    digest = hashlib.sha1(seed.encode('utf-8')).hexdigest()[:8].upper()
    return f'{prefix}-{digest}'


def _problem_label(data: Dict[str, Any], context: Dict[str, Any]) -> str:
    return str(data.get('problem_label') or context.get('problem_label') or data.get('problem_id') or 'Unknown problem')


def _primary_topic(parameters: Dict[str, Any]) -> str:
    for key in (
        'destination',
        'product',
        'topic',
        'system',
        'product_category',
        'customer_name',
        'city',
        'investor_profile',
    ):
        value = parameters.get(key)
        if value:
            return str(value)
    return 'the requested scenario'


def _urgency_label(parameters: Dict[str, Any]) -> str:
    return str(parameters.get('urgency') or parameters.get('priority') or parameters.get('severity') or 'standard')


def _eta_from_parameters(parameters: Dict[str, Any]) -> str:
    urgency = str(parameters.get('urgency') or '').lower()
    if 'express' in urgency:
        return '24-48h'
    if 'pianificata' in urgency or 'planned' in urgency:
        return 'scheduled slot within 5 working days'
    if 'alta' in urgency or 'high' in urgency:
        return 'same day triage, completion within 24h'
    if 'media' in urgency or 'medium' in urgency:
        return '2-3 working days'
    return '3-5 working days'


def _extract_previous_results(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    raw_results = data.get('results')
    parsed = _as_list(raw_results)
    return [item for item in parsed if isinstance(item, dict)]


def _short_output(output: Any) -> str:
    if isinstance(output, dict):
        return ', '.join(f'{key}={value}' for key, value in list(output.items())[:3])
    if isinstance(output, list):
        return ', '.join(str(item) for item in output[:3])
    if isinstance(output, str):
        stripped = output.strip().replace('\n', ' ')
        if not stripped:
            return 'no details'
        parsed_json = _load_json(stripped, dict, None)
        if isinstance(parsed_json, dict):
            return ', '.join(f'{key}={value}' for key, value in list(parsed_json.items())[:3])
        if len(stripped) > 140:
            return stripped[:137] + '...'
        return stripped
    return str(output)


def _previous_result_lines(previous_results: List[Dict[str, Any]]) -> List[str]:
    if not previous_results:
        return ['- No previous stage results were required for this task.']
    rendered: List[str] = []
    for item in previous_results[-4:]:
        task_title = item.get('task_title') or item.get('task_id') or 'previous task'
        selected_agent = item.get('selected_agent') or item.get('sender_topic') or 'unknown-agent'
        rendered.append(f"- {task_title} ({selected_agent}): {_short_output(item.get('output'))}")
    return rendered


def _estimate_travel_total(parameters: Dict[str, Any]) -> str:
    days = int(parameters.get('days', 3) or 3)
    budget_level = str(parameters.get('budget_level') or 'medio').lower()
    base_per_day = {
        'contenuto': 140,
        'medio': 220,
        'alto': 380,
    }.get(budget_level, 220)
    travelers = str(parameters.get('travelers') or '1 adulto')
    multiplier = 1.0
    if '2 adulti + 2 bambini' in travelers:
        multiplier = 2.3
    elif '2 adulti' in travelers:
        multiplier = 1.8
    total = int(base_per_day * days * multiplier)
    return f'EUR {total}'


def _build_search_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any]) -> str:
    topic = _primary_topic(parameters)
    phase = str(context.get('phase') or 'analysis').replace('_', ' ')
    problem_label = _problem_label(data, context)
    lines = [
        f"Task overview: {data.get('task')}",
        '',
        'Simulated search results:',
        f"- Operational brief for {topic}: constraints, dependencies and likely options relevant to {problem_label}.",
        f"- Recent practices for {phase}: plausible benchmark items, trade-offs and reusable patterns.",
        f"- Exception handling notes for {topic}: edge cases, fallback paths and validation checkpoints.",
        '',
        'Useful evidence:',
        f"- Primary focus: {topic}.",
        f"- Priority level: {_urgency_label(parameters)}.",
        f"- Workflow phase: {phase}.",
        '',
        'Key points:',
        '- Prefer the allocator-prioritized specialist when the task requires domain execution.',
        '- Keep one fallback option ready for delays, stock issues or policy constraints.',
        '- Consolidate the result into a short action list for the next stage.',
    ]
    return '\n'.join(lines)


def _build_case_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    action = str(data.get('case_action') or 'CREATE').upper()
    case_fields = _as_dict(data.get('case_fields'))
    case_type = str(case_fields.get('type') or 'case')
    case_id = str(data.get('case_id') or _stable_token('CASE', data.get('problem_instance_id'), data.get('task_id'), case_type))
    status = {
        'CREATE': 'open',
        'UPDATE': 'in_progress',
        'CLOSE': 'resolved',
    }.get(action, 'open')
    summary = f"{case_type} {case_id} is {status} for {_problem_label(data, context)}"
    next_steps = {
        'CREATE': ['notify owner', 'collect supporting evidence', 'move to operational handling'],
        'UPDATE': ['synchronize latest findings', 'confirm assignee', 'track next milestone'],
        'CLOSE': ['record resolution', 'notify requester', 'archive supporting notes'],
    }.get(action, ['review case details'])
    if previous_results:
        next_steps.append('attach summarized outputs from previous tasks')
    return _compact_json(
        {
            'case_id': case_id,
            'action': action,
            'status': status,
            'summary': summary,
            'next_steps': next_steps,
        }
    )


def _build_customer_support_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    customer_name = str(parameters.get('customer_name') or 'the customer')
    desired_resolution = str(parameters.get('desired_resolution') or 'practical resolution')
    urgency = str(parameters.get('urgency') or 'media').lower()
    sla = '4 business hours' if urgency in {'alta', 'high'} else '1 business day'
    return _compact_json(
        {
            'ticket_hint': _stable_token('SUP', data.get('problem_instance_id'), data.get('task_id')),
            'resolution_plan': [
                f'acknowledge the issue reported by {customer_name}',
                'validate evidence, order history and applicable policy',
                f'execute the preferred path: {desired_resolution}',
            ],
            'customer_reply': f"Hello {customer_name}, we have taken ownership of your request and prepared a concrete next-step plan to reach {desired_resolution}.",
            'sla': sla,
        }
    )


def _build_financial_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    risk_level = str(parameters.get('risk_level') or 'medio').lower()
    if risk_level in {'basso', 'low'}:
        allocation = [
            {'asset': 'Investment grade bonds', 'weight': '50%'},
            {'asset': 'Global equity ETF', 'weight': '20%'},
            {'asset': 'Money market / cash reserve', 'weight': '20%'},
            {'asset': 'Gold / inflation hedge', 'weight': '10%'},
        ]
        warnings = ['lower expected upside', 'monitor inflation and duration risk']
    elif risk_level in {'alto', 'high'}:
        allocation = [
            {'asset': 'Global equity ETF', 'weight': '55%'},
            {'asset': 'Thematic growth sleeve', 'weight': '20%'},
            {'asset': 'Government and corporate bonds', 'weight': '15%'},
            {'asset': 'Cash buffer', 'weight': '10%'},
        ]
        warnings = ['higher drawdown tolerance required', 'review concentration risk quarterly']
    else:
        allocation = [
            {'asset': 'Global equity ETF', 'weight': '40%'},
            {'asset': 'Balanced bond sleeve', 'weight': '30%'},
            {'asset': 'Dividend / quality equity', 'weight': '20%'},
            {'asset': 'Cash reserve', 'weight': '10%'},
        ]
        warnings = ['rebalance at least twice per year', 'check liquidity needs before increasing equity exposure']
    return _compact_json(
        {
            'risk_profile': f"{parameters.get('investor_profile', 'investor')} - risk level {risk_level}",
            'allocation': allocation,
            'recommendations': [
                'align the allocation with the declared time horizon',
                'keep a documented rebalancing rule',
                'review costs, taxes and liquidity before execution',
            ],
            'warnings': warnings,
            'rationale': f"Proposal built for {_problem_label(data, context)} with horizon {parameters.get('horizon_years', 'N/A')} years and capital {parameters.get('capital_eur', 'N/A')} EUR.",
        }
    )


def _build_membership_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any]) -> str:
    action = str(parameters.get('membership_action') or 'profile review').lower()
    if 'family' in action:
        plan = 'Family Plus'
    elif 'premium' in action:
        plan = 'Premium Care'
    else:
        plan = 'Standard Plus'
    return _compact_json(
        {
            'member_id': _stable_token('MEM', data.get('problem_instance_id'), data.get('task_id')),
            'plan': plan,
            'eligibility': 'eligible',
            'next_steps': [
                'confirm customer identity and contact details',
                f'apply membership action: {parameters.get("membership_action", "profile review")}',
                'share coverage summary and support channels',
            ],
        }
    )


def _build_order_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    task_id = str(data.get('task_id') or '')
    status = 'validated'
    if task_id == 'P5_T1':
        status = 'stock_checked'
    elif task_id == 'P5_T4':
        status = 'shipment_scheduled'
    payment_method = str(parameters.get('payment_method') or 'payment pending').lower()
    payment_status = 'authorized'
    if 'bonifico' in payment_method or 'bank transfer' in payment_method:
        payment_status = 'pending_confirmation'
    notes = [
        f"delivery city: {parameters.get('city', 'not specified')}",
        f"sales channel: {parameters.get('channel', 'not specified')}",
        f"urgency: {parameters.get('urgency', 'standard')}",
    ]
    if previous_results:
        notes.append('previous stage evidence merged into the fulfillment view')
    return _compact_json(
        {
            'order_id': _stable_token('ORD', data.get('problem_instance_id'), parameters.get('product'), parameters.get('city')),
            'status': status,
            'payment_status': payment_status,
            'eta': _eta_from_parameters(parameters),
            'fulfillment_steps': [
                'verify stock and reserve quantity',
                'confirm payment and packing flow',
                'assign shipment or pickup channel',
            ],
            'notes': notes,
        }
    )


def _build_paper_output(data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
    paper_name = str(parameters.get('seminal_paper') or data.get('paper_text') or 'Reference paper')
    topic = str(parameters.get('topic') or 'research topic')
    objective = str(parameters.get('objective') or 'structured review')
    keyword_seed = [word.strip(',.') for word in topic.split() if word.strip(',.')]
    keywords = (keyword_seed[:3] + ['benchmarking', 'future-work'])[:5]
    return _compact_json(
        {
            'paper': paper_name,
            'keywords': keywords,
            'main_contributions': [
                f'frames the current state of {topic}',
                'highlights benchmark patterns and representative evaluation setups',
                f'links the literature review to the stated objective: {objective}',
            ],
            'limitations': [
                'limited detail on deployment constraints and reproducibility',
                'open questions remain on generalization, data quality and long-term evaluation',
            ],
        }
    )


def _build_roadside_output(data: Dict[str, Any], parameters: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    city = str(parameters.get('city') or 'service area')
    eta = '35-45 minutes' if 'napoli' not in city.lower() else '25-35 minutes'
    notes = f"Roadside ticket prepared for {city} with request: {parameters.get('roadside_request', 'standard support')}"
    if previous_results:
        notes += '; previous claim context attached'
    return _compact_json(
        {
            'ticket_id': _stable_token('RSA', data.get('problem_instance_id'), data.get('task_id')),
            'eta': eta,
            'actions': [
                'confirm exact vehicle position',
                'dispatch the closest available roadside unit',
                'keep the customer updated until closure',
            ],
            'notes': notes,
        }
    )


def _build_travel_booking_output(data: Dict[str, Any], parameters: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    destination = str(parameters.get('destination') or 'destination')
    travelers = str(parameters.get('travelers') or 'traveler')
    selected_option = f"{parameters.get('days', 3)}-day plan to {destination} for {travelers}"
    notes = [
        f"departure city: {parameters.get('departure_city', 'not specified')}",
        f"travel period: {parameters.get('travel_period', 'not specified')}",
    ]
    if previous_results:
        notes.append('pricing reflects the options shortlisted in the planning stage')
    return _compact_json(
        {
            'booking_id': _stable_token('BKG', data.get('problem_instance_id'), data.get('task_id')),
            'selected_option': selected_option,
            'estimated_total': _estimate_travel_total(parameters),
            'payment_status': 'authorized',
            'notes': notes,
        }
    )


def _build_travel_in_trip_output(data: Dict[str, Any], parameters: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    destination = str(parameters.get('destination') or 'destination')
    return '\n'.join(
        [
            'Operational support:',
            f"- Destination focus: {destination}.",
            '- Immediate actions: confirm local transport, reservation windows and weather-sensitive activities.',
            '- Contingency options: keep one indoor fallback and one transport fallback ready.',
            '- Traveler guidance: keep digital copies of documents, emergency contacts and payment backup available.',
            '- Monitoring: review timing and ticket usage each morning and before the evening transfer.',
        ]
    )


def _build_travel_pre_trip_output(data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
    destination = str(parameters.get('destination') or 'destination')
    return '\n'.join(
        [
            f'Pre-trip checklist for {destination}:',
            '- Documents: IDs, tickets, accommodation confirmations, insurance reference.',
            '- Health: routine medicines, travel-size kit, local pharmacy check.',
            '- Weather: verify forecast and pack layers appropriate to the travel period.',
            '- Safety: store emergency contacts, transport alternatives and neighborhood notes.',
            '- Practical prep: payment backup, charging adapters and shared itinerary summary.',
        ]
    )


def _build_summarize_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    objective = data.get('task') or 'Provide a final summary'
    topic = _primary_topic(parameters)
    lines = [
        '1. Obiettivo del problema',
        f"- {objective}",
        '',
        '2. Evidenze e decisioni principali',
    ]
    lines.extend(_previous_result_lines(previous_results))
    lines.extend(
        [
            '',
            '3. Criticita / assunzioni',
            f"- Scenario interpreted around {topic}.",
            '- Outputs are deterministic simulations designed for repeatable thesis runs.',
            '- Any external dependency or live lookup has been replaced with a stable internal response.',
            '',
            "4. Output finale per l'utente",
            f"- {_problem_label(data, context)} completed with a coherent chain of intermediate tasks and a final synthesized outcome.",
        ]
    )
    return '\n'.join(lines)


def _build_generic_output(data: Dict[str, Any], parameters: Dict[str, Any], context: Dict[str, Any], previous_results: List[Dict[str, Any]]) -> str:
    payload = {
        'summary': f"Deterministic output generated for {_problem_label(data, context)}",
        'task': data.get('task'),
        'focus': _primary_topic(parameters),
        'next_steps': ['continue with the next workflow stage', 'keep the current output as stable evidence'],
    }
    if previous_results:
        payload['previous_results'] = _previous_result_lines(previous_results)
    return _compact_json(payload)


def generate_agent_output(component_name: str, data: Dict[str, Any]) -> str:
    parameters = _as_dict(data.get('parameters'))
    context = _as_dict(data.get('context'))
    previous_results = _extract_previous_results(data)

    try:
        if component_name == 'AGENT_SEARCH_INFO':
            return _build_search_output(data, parameters, context)
        if component_name == 'AGENT_CASE_MANAGEMENT':
            return _build_case_output(data, parameters, context, previous_results)
        if component_name == 'AGENT_SUMMARIZE_SYNTHESIZE':
            return _build_summarize_output(data, parameters, context, previous_results)
        if component_name == 'AGENT_TRAVEL_BOOKING_PAYMENT':
            return _build_travel_booking_output(data, parameters, previous_results)
        if component_name == 'AGENT_TRAVEL_PRE_TRIP':
            return _build_travel_pre_trip_output(data, parameters)
        if component_name == 'AGENT_TRAVEL_IN_TRIP':
            return _build_travel_in_trip_output(data, parameters, previous_results)
        if component_name == 'AGENT_MEMBERSHIP_REGISTRATION':
            return _build_membership_output(data, parameters, context)
        if component_name == 'AGENT_ROADSIDE_ASSISTANCE':
            return _build_roadside_output(data, parameters, previous_results)
        if component_name == 'AGENT_PAPER_INGEST_ANALYZE':
            return _build_paper_output(data, parameters)
        if component_name == 'AGENT_ORDER_FULFILLMENT':
            return _build_order_output(data, parameters, context, previous_results)
        if component_name == 'AGENT_FINANCIAL_PLANNING':
            return _build_financial_output(data, parameters, context, previous_results)
        if component_name == 'AGENT_CUSTOMER_SUPPORT':
            return _build_customer_support_output(data, parameters, context, previous_results)
        return _build_generic_output(data, parameters, context, previous_results)
    except Exception as exc:
        fallback = {
            'summary': f'deterministic fallback generated after {type(exc).__name__}',
            'task': data.get('task'),
            'problem_instance_id': data.get('problem_instance_id'),
            'component_name': component_name,
        }
        if component_name in JSON_AGENT_COMPONENTS:
            return _compact_json(fallback)
        return json.dumps(fallback, ensure_ascii=False, indent=2)


def execute_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    selected_agent = str(payload.get('selected_agent') or payload.get('component_name') or '').strip()
    if not selected_agent:
        raise ValueError('Missing selected_agent/component_name in task payload')

    output = generate_agent_output(selected_agent, payload)
    return {
        'problem_id': payload.get('problem_id'),
        'problem_instance_id': payload.get('problem_instance_id'),
        'variant_id': payload.get('variant_id'),
        'stage_id': payload.get('stage_id'),
        'stage_title': payload.get('stage_title'),
        'task_id': payload.get('task_id'),
        'task_title': payload.get('task_title'),
        'selected_agent': selected_agent,
        'capability': payload.get('capability'),
        'output': output,
    }


def main() -> None:
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description='Execute one thesis 7x3 task payload.')
    parser.add_argument('payload_path', nargs='?', default='task_payload.json')
    parser.add_argument('result_path', nargs='?', default='task_result.json')
    args = parser.parse_args()

    payload = json.loads(Path(args.payload_path).read_text(encoding='utf-8'))
    result = execute_task(payload)
    Path(args.result_path).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'status': 'ok', 'task_id': result.get('task_id'), 'selected_agent': result.get('selected_agent')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
