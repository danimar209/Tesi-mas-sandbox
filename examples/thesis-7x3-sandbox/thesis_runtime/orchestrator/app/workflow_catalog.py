from __future__ import annotations

from typing import Any, Dict, List

from shared.problem_catalog import DEFAULT_INPUTS, get_problem_definition

SHARED_AGENT_POOLS: Dict[str, List[str]] = {
    'search': ['AGENT_SEARCH_INFO'],
    'case': ['AGENT_CASE_MANAGEMENT'],
    'summarize': ['AGENT_SUMMARIZE_SYNTHESIZE'],
}

HYBRID_AGENT_POOLS: Dict[str, List[str]] = {
    'academic_lookup': ['AGENT_PAPER_INGEST_ANALYZE', 'AGENT_SEARCH_INFO'],
    'order_lookup': ['AGENT_ORDER_FULFILLMENT', 'AGENT_SEARCH_INFO'],
    'financial_context': ['AGENT_FINANCIAL_PLANNING', 'AGENT_SEARCH_INFO'],
    'customer_triage': ['AGENT_CUSTOMER_SUPPORT', 'AGENT_CASE_MANAGEMENT'],
}


def _context(problem_key: str, phase: str, user_input: str, parameters: Dict[str, Any], problem_label: str) -> Dict[str, Any]:
    return {
        'problem': problem_key,
        'phase': phase,
        'problem_label': problem_label,
        'user_input': user_input,
        'parameters': parameters,
    }


def _task(
    task_id: str,
    title: str,
    task: str,
    candidate_agents: List[str],
    capability: str,
    extra: Dict[str, Any] | None = None,
    inject_previous_results: bool = False,
    preferred_agent_kind: str | None = None,
) -> Dict[str, Any]:
    return {
        'task_id': task_id,
        'title': title,
        'task': task,
        'candidate_agents': candidate_agents,
        'capability': capability,
        'extra': extra or {},
        'inject_previous_results': inject_previous_results,
        'preferred_agent_kind': preferred_agent_kind,
    }


def build_workflow(problem_id: str, user_input: str, parameters: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    problem_id = problem_id.strip().upper()
    parameters = parameters or {}
    definition = get_problem_definition(problem_id)
    problem_label = definition['label']

    if problem_id == 'P1_TRAVEL':
        destination = parameters.get('destination', 'destinazione non specificata')
        return [
            {
                'stage_id': 'P1_S1',
                'title': 'Analisi iniziale e preparazione',
                'tasks': [
                    _task(
                        'P1_T1',
                        'Inspiration / Planning',
                        f"[TRAVEL] Trova idee e opzioni iniziali per il viaggio descritto: {user_input}",
                        SHARED_AGENT_POOLS['search'],
                        'search',
                        extra={'context': _context('travel-concierge', 'inspiration_planning', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                    _task(
                        'P1_T2',
                        'Pre-trip requirements',
                        f"[TRAVEL] Produci checklist e requisiti pre-viaggio per {destination} con focus su documenti, salute, meteo e sicurezza.",
                        ['AGENT_TRAVEL_PRE_TRIP'],
                        'travel_pre_trip',
                        extra={'context': _context('travel-concierge', 'pre_trip', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                ],
            },
            {
                'stage_id': 'P1_S2',
                'title': 'Servizi operativi di viaggio',
                'tasks': [
                    _task(
                        'P1_T3',
                        'Booking + Payment',
                        "[TRAVEL] Simula booking e pagamento per l'opzione migliore coerente con vincoli e preferenze.",
                        ['AGENT_TRAVEL_BOOKING_PAYMENT'],
                        'travel_booking_payment',
                        extra={'context': _context('travel-concierge', 'booking_payment', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                    _task(
                        'P1_T4',
                        'In-trip support',
                        '[TRAVEL] Fornisci supporto operativo in-viaggio/day-of e mitigazione imprevisti.',
                        ['AGENT_TRAVEL_IN_TRIP'],
                        'travel_in_trip',
                        extra={'context': _context('travel-concierge', 'in_trip', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
            {
                'stage_id': 'P1_S3',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P1_T5',
                        'Post-trip recap',
                        '[TRAVEL] Produci un recap finale del piano e delle decisioni prese.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('travel-concierge', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    if problem_id == 'P2_AUTO_INSURANCE':
        city = parameters.get('city', 'città non specificata')
        severity = parameters.get('severity', 'non specificata')
        return [
            {
                'stage_id': 'P2_S1',
                'title': 'Onboarding cliente',
                'tasks': [
                    _task(
                        'P2_T1',
                        'Membership registration',
                        f"[AUTO] Gestisci membership ({parameters.get('membership_action', 'verifica profilo')}) e proponi piano coerente con il caso descritto: {user_input}",
                        ['AGENT_MEMBERSHIP_REGISTRATION'],
                        'membership_registration',
                        extra={'context': _context('auto-insurance-agent', 'membership', user_input, parameters, problem_label), 'parameters': parameters},
                    )
                ],
            },
            {
                'stage_id': 'P2_S2',
                'title': 'Servizi auto in parallelo',
                'tasks': [
                    _task(
                        'P2_T2',
                        'Claims / Case management',
                        f"[AUTO] Apri o aggiorna un claim astratto per evento '{parameters.get('incident_type')}' con severità {severity}.",
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('auto-insurance-agent', 'claim', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'CREATE',
                            'case_fields': {'type': 'claim', 'severity': severity, 'city': city, 'note': parameters.get('incident_type')},
                        },
                        inject_previous_results=True,
                    ),
                    _task(
                        'P2_T3',
                        'Roadside assistance',
                        '[AUTO] Simula richiesta di soccorso stradale con ticket ed ETA coerenti con il contesto.',
                        ['AGENT_ROADSIDE_ASSISTANCE'],
                        'roadside_assistance',
                        extra={'context': _context('auto-insurance-agent', 'roadside', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                    _task(
                        'P2_T4',
                        'Rewards lookup',
                        '[AUTO] Cerca offerte reward o partner vicini e restituisci opzioni plausibili.',
                        SHARED_AGENT_POOLS['search'],
                        'search',
                        extra={'context': _context('auto-insurance-agent', 'rewards', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
            {
                'stage_id': 'P2_S3',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P2_T5',
                        'Final summary',
                        '[AUTO] Aggrega risultati membership, claim, roadside e rewards in un output finale.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('auto-insurance-agent', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    if problem_id == 'P3_INCIDENT':
        system = parameters.get('system', 'sistema non specificato')
        priority = parameters.get('priority', 'P3')
        owner = parameters.get('owner', 'owner non specificato')
        return [
            {
                'stage_id': 'P3_S1',
                'title': 'Apertura e diagnostica incident',
                'tasks': [
                    _task(
                        'P3_T1',
                        'Create incident',
                        f"[INCIDENT] Crea un incident per {system} assegnato a {owner} con priorità {priority}.",
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('incident-management', 'create', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'CREATE',
                            'case_fields': {'type': 'incident', 'title': system, 'priority': priority, 'owner': owner},
                        },
                    ),
                    _task(
                        'P3_T2',
                        'Diagnostic hypotheses',
                        f"[INCIDENT] Produci ipotesi diagnostiche e controlli iniziali per {system}.",
                        SHARED_AGENT_POOLS['search'],
                        'search',
                        extra={'context': _context('incident-management', 'diagnostics', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                ],
            },
            {
                'stage_id': 'P3_S2',
                'title': 'Aggiornamento incident',
                'tasks': [
                    _task(
                        'P3_T3',
                        'Update incident',
                        "[INCIDENT] Aggiorna l'incident allo stato 'in progress' includendo i primi elementi diagnostici.",
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('incident-management', 'update', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'UPDATE',
                            'case_id': 'INC-1',
                            'case_fields': {'status': 'in_progress', 'owner': owner},
                        },
                        inject_previous_results=True,
                    )
                ],
            },
            {
                'stage_id': 'P3_S3',
                'title': 'Chiusura incident',
                'tasks': [
                    _task(
                        'P3_T4',
                        'Close incident',
                        f"[INCIDENT] Chiudi l'incident come risolto con nota finale: {parameters.get('root_cause_hint')}.",
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('incident-management', 'close', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'CLOSE',
                            'case_id': 'INC-1',
                            'case_fields': {'resolution': parameters.get('root_cause_hint')},
                        },
                        inject_previous_results=True,
                    )
                ],
            },
            {
                'stage_id': 'P3_S4',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P3_T5',
                        'Incident summary',
                        '[INCIDENT] Aggrega stato finale, diagnosi e passi effettuati.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('incident-management', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    if problem_id == 'P4_ACADEMIC':
        paper_text = (
            f"Titolo: {parameters.get('seminal_paper')}. "
            f"Tema: {parameters.get('topic')}. "
            f"Obiettivo: {parameters.get('objective')}. "
            "Abstract simulato: contributi principali, benchmark, limiti metodologici e prospettive future."
        )
        return [
            {
                'stage_id': 'P4_S1',
                'title': 'Analisi e retrieval accademico',
                'tasks': [
                    _task(
                        'P4_T1',
                        'Ingest + analyze seminal paper',
                        f"[ACADEMIC] Analizza contributi, keywords e limiti del paper seminale rispetto al task: {user_input}",
                        ['AGENT_PAPER_INGEST_ANALYZE'],
                        'paper_ingest_analyze',
                        extra={'context': _context('academic-research', 'paper_analysis', user_input, parameters, problem_label), 'parameters': parameters, 'paper_text': paper_text},
                    ),
                    _task(
                        'P4_T2',
                        'Find related works',
                        '[ACADEMIC] Trova lavori recenti correlati o citazioni rilevanti (simulazione).',
                        HYBRID_AGENT_POOLS['academic_lookup'],
                        'academic_lookup',
                        extra={'context': _context('academic-research', 'related_works', user_input, parameters, problem_label), 'parameters': parameters, 'paper_text': paper_text},
                        preferred_agent_kind='specific',
                    ),
                ],
            },
            {
                'stage_id': 'P4_S2',
                'title': 'Gap analysis e sintesi',
                'tasks': [
                    _task(
                        'P4_T3',
                        'Gap analysis',
                        '[ACADEMIC] Evidenzia gap metodologici, trend emergenti e future directions.',
                        HYBRID_AGENT_POOLS['academic_lookup'],
                        'academic_lookup',
                        extra={'context': _context('academic-research', 'gap_analysis', user_input, parameters, problem_label), 'parameters': parameters, 'paper_text': paper_text},
                        inject_previous_results=True,
                        preferred_agent_kind='specific',
                    ),
                    _task(
                        'P4_T4',
                        'Final synthesis',
                        '[ACADEMIC] Produci una sintesi finale utilizzabile in un report di ricerca.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('academic-research', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
        ]

    if problem_id == 'P5_ORDER_PROCESSING':
        city = parameters.get('city', 'località non specificata')
        product = parameters.get('product', 'prodotto non specificato')
        quantity = parameters.get('quantity', 'quantità non specificata')
        return [
            {
                'stage_id': 'P5_S1',
                'title': 'Verifica ordine e stock',
                'tasks': [
                    _task(
                        'P5_T1',
                        'Stock and alternative lookup',
                        f"[ORDER] Verifica disponibilità, stock e alternative per {quantity} x {product} con consegna a {city}.",
                        HYBRID_AGENT_POOLS['order_lookup'],
                        'order_lookup',
                        extra={'context': _context('order-processing', 'stock_lookup', user_input, parameters, problem_label), 'parameters': parameters},
                        preferred_agent_kind='specific',
                    ),
                    _task(
                        'P5_T2',
                        'Validate order and payment',
                        '[ORDER] Valida ordine, pagamento e canale logistico più coerente con il caso.',
                        ['AGENT_ORDER_FULFILLMENT'],
                        'order_fulfillment',
                        extra={'context': _context('order-processing', 'order_validation', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                ],
            },
            {
                'stage_id': 'P5_S2',
                'title': 'Fulfillment operativo',
                'tasks': [
                    _task(
                        'P5_T3',
                        'Order exception case',
                        '[ORDER] Apri o aggiorna un case astratto per eccezioni, note operative e tracciamento ordine.',
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('order-processing', 'order_case', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'CREATE',
                            'case_fields': {'type': 'order', 'city': city, 'product': product},
                        },
                        inject_previous_results=True,
                    ),
                    _task(
                        'P5_T4',
                        'Arrange fulfillment and ETA',
                        '[ORDER] Definisci fulfillment, preparazione spedizione, ETA e stato finale atteso.',
                        ['AGENT_ORDER_FULFILLMENT'],
                        'order_fulfillment',
                        extra={'context': _context('order-processing', 'fulfillment_eta', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
            {
                'stage_id': 'P5_S3',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P5_T5',
                        'Order final summary',
                        '[ORDER] Aggrega esito ordine, stock, fulfillment e note operative in un output finale.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('order-processing', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    if problem_id == 'P6_FINANCIAL_ADVISOR':
        return [
            {
                'stage_id': 'P6_S1',
                'title': 'Context gathering e profilo investitore',
                'tasks': [
                    _task(
                        'P6_T1',
                        'Market context and comparable strategies',
                        '[FINANCE] Raccogli contesto di mercato, strategie comparabili e vincoli generali per il profilo descritto.',
                        HYBRID_AGENT_POOLS['financial_context'],
                        'financial_context',
                        extra={'context': _context('financial-advisor', 'market_context', user_input, parameters, problem_label), 'parameters': parameters},
                        preferred_agent_kind='specific',
                    ),
                    _task(
                        'P6_T2',
                        'Investor profile and proposal',
                        '[FINANCE] Costruisci il profilo di rischio e una prima proposta di allocazione.',
                        ['AGENT_FINANCIAL_PLANNING'],
                        'financial_planning',
                        extra={'context': _context('financial-advisor', 'proposal', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                ],
            },
            {
                'stage_id': 'P6_S2',
                'title': 'Stress test e note operative',
                'tasks': [
                    _task(
                        'P6_T3',
                        'Scenario analysis',
                        '[FINANCE] Esegui stress test qualitativo e scenario analysis sul portafoglio proposto.',
                        ['AGENT_FINANCIAL_PLANNING'],
                        'financial_planning',
                        extra={'context': _context('financial-advisor', 'stress_test', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                    _task(
                        'P6_T4',
                        'Instrument notes and constraints',
                        '[FINANCE] Fornisci note su costi, liquidità, diversificazione e possibili vincoli.',
                        SHARED_AGENT_POOLS['search'],
                        'search',
                        extra={'context': _context('financial-advisor', 'constraints', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
            {
                'stage_id': 'P6_S3',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P6_T5',
                        'Investment memo',
                        '[FINANCE] Produci un memo finale chiaro con proposta, razionale e warning.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('financial-advisor', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    if problem_id == 'P7_CUSTOMER_SERVICE':
        customer_name = parameters.get('customer_name', 'cliente non specificato')
        return [
            {
                'stage_id': 'P7_S1',
                'title': 'Triage del problema cliente',
                'tasks': [
                    _task(
                        'P7_T1',
                        'Issue triage',
                        f"[CUSTOMER] Analizza il problema del cliente {customer_name} e proponi la prima strategia di presa in carico.",
                        HYBRID_AGENT_POOLS['customer_triage'],
                        'customer_triage',
                        extra={'context': _context('customer-service', 'triage', user_input, parameters, problem_label), 'parameters': parameters},
                        preferred_agent_kind='specific',
                    ),
                    _task(
                        'P7_T2',
                        'Knowledge lookup',
                        '[CUSTOMER] Cerca politiche, FAQ o informazioni prodotto utili per risolvere il caso.',
                        SHARED_AGENT_POOLS['search'],
                        'search',
                        extra={'context': _context('customer-service', 'knowledge_lookup', user_input, parameters, problem_label), 'parameters': parameters},
                    ),
                ],
            },
            {
                'stage_id': 'P7_S2',
                'title': 'Gestione ticket e risposta operativa',
                'tasks': [
                    _task(
                        'P7_T3',
                        'Create support case',
                        '[CUSTOMER] Apri o aggiorna un ticket di supporto o reso coerente con il caso.',
                        SHARED_AGENT_POOLS['case'],
                        'case',
                        extra={
                            'context': _context('customer-service', 'ticketing', user_input, parameters, problem_label),
                            'parameters': parameters,
                            'case_action': 'CREATE',
                            'case_fields': {'type': 'support', 'customer': customer_name, 'issue': parameters.get('issue_type')},
                        },
                        inject_previous_results=True,
                    ),
                    _task(
                        'P7_T4',
                        'Compose operational resolution',
                        '[CUSTOMER] Prepara un piano di risoluzione operativo e un messaggio da inviare al cliente.',
                        ['AGENT_CUSTOMER_SUPPORT'],
                        'customer_support',
                        extra={'context': _context('customer-service', 'resolution', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    ),
                ],
            },
            {
                'stage_id': 'P7_S3',
                'title': 'Sintesi finale',
                'tasks': [
                    _task(
                        'P7_T5',
                        'Customer final answer',
                        '[CUSTOMER] Aggrega ticket, knowledge e risposta finale in un output conclusivo.',
                        SHARED_AGENT_POOLS['summarize'],
                        'summarize',
                        extra={'context': _context('customer-service', 'final_summary', user_input, parameters, problem_label), 'parameters': parameters},
                        inject_previous_results=True,
                    )
                ],
            },
        ]

    raise ValueError(f'PROBLEM_ID sconosciuto: {problem_id}')


def build_static_allocation_plan_from_workflow(workflow: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    plan: List[Dict[str, Any]] = []
    for stage in workflow:
        primary_agents: List[str] = []
        all_candidate_agents: List[str] = []
        seen_primary: set[str] = set()
        seen_candidates: set[str] = set()
        task_allocations: List[Dict[str, Any]] = []

        for task in stage.get('tasks', []):
            candidate_agents = [str(agent).strip() for agent in task.get('candidate_agents', []) if str(agent).strip()]
            primary_agent = candidate_agents[0] if candidate_agents else None
            if primary_agent and primary_agent not in seen_primary:
                primary_agents.append(primary_agent)
                seen_primary.add(primary_agent)
            for agent in candidate_agents:
                if agent in seen_candidates:
                    continue
                all_candidate_agents.append(agent)
                seen_candidates.add(agent)
            task_allocations.append(
                {
                    'task_id': task.get('task_id'),
                    'capability': task.get('capability'),
                    'preferred_agent_kind': task.get('preferred_agent_kind'),
                    'candidate_agents': candidate_agents,
                    'primary_agent': primary_agent,
                }
            )

        plan.append(
            {
                'stage_id': stage.get('stage_id'),
                'title': stage.get('title'),
                'primary_agents': primary_agents,
                'all_candidate_agents': all_candidate_agents,
                'task_allocations': task_allocations,
            }
        )
    return plan


def build_static_allocation_plan(
    problem_id: str,
    user_input: str,
    parameters: Dict[str, Any] | None = None,
) -> List[Dict[str, Any]]:
    workflow = build_workflow(problem_id, user_input, parameters=parameters)
    return build_static_allocation_plan_from_workflow(workflow)
