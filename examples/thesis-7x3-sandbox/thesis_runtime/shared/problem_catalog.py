from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List

PROBLEM_DEFINITIONS: Dict[str, Dict[str, Any]] = {
    'P1_TRAVEL': {
        'label': 'Travel Concierge',
        'source_adk_sample': 'travel-concierge',
        'parameter_fields': ['destination', 'days', 'travelers', 'budget_level', 'preferences', 'departure_city', 'travel_period'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Barcellona - coppia - budget medio',
                'parameters': {
                    'destination': 'Barcellona',
                    'days': 3,
                    'travelers': '2 adulti',
                    'budget_level': 'medio',
                    'preferences': ['cibo locale', 'musei'],
                    'departure_city': 'Milano',
                    'travel_period': 'maggio',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Tokyo - solo traveler - budget alto',
                'parameters': {
                    'destination': 'Tokyo',
                    'days': 5,
                    'travelers': '1 adulto',
                    'budget_level': 'alto',
                    'preferences': ['tecnologia', 'templi', 'trasporti efficienti'],
                    'departure_city': 'Roma',
                    'travel_period': 'ottobre',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Lisbona - famiglia - budget contenuto',
                'parameters': {
                    'destination': 'Lisbona',
                    'days': 4,
                    'travelers': '2 adulti + 2 bambini',
                    'budget_level': 'contenuto',
                    'preferences': ['spiaggia', 'quartieri storici', 'attività family-friendly'],
                    'departure_city': 'Napoli',
                    'travel_period': 'giugno',
                },
            },
        ],
    },
    'P2_AUTO_INSURANCE': {
        'label': 'Auto Insurance Agent',
        'source_adk_sample': 'auto-insurance-agent',
        'parameter_fields': ['membership_action', 'city', 'incident_type', 'severity', 'roadside_request', 'reward_interest'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Nuovo cliente - tamponamento lieve - Torino',
                'parameters': {
                    'membership_action': 'nuova registrazione',
                    'city': 'Torino',
                    'incident_type': 'piccolo tamponamento nel traffico urbano',
                    'severity': 'bassa',
                    'roadside_request': 'sì, con carro attrezzi leggero',
                    'reward_interest': 'partner convenzionati vicino a Torino centro',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Cliente premium - parabrezza danneggiato - Bologna',
                'parameters': {
                    'membership_action': 'verifica e aggiornamento profilo premium',
                    'city': 'Bologna',
                    'incident_type': 'parabrezza lesionato da grandine',
                    'severity': 'media',
                    'roadside_request': 'no, solo gestione claim',
                    'reward_interest': 'sconti carrozzerie e vetri auto convenzionati',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Family plan - batteria scarica - Napoli',
                'parameters': {
                    'membership_action': 'upgrade a family plan',
                    'city': 'Napoli',
                    'incident_type': 'batteria scarica in parcheggio',
                    'severity': 'bassa',
                    'roadside_request': 'sì, avvio rapido sul posto',
                    'reward_interest': 'offerte partner vicine alla tangenziale',
                },
            },
        ],
    },
    'P3_INCIDENT': {
        'label': 'Incident Management',
        'source_adk_sample': 'incident-management',
        'parameter_fields': ['system', 'priority', 'owner', 'root_cause_hint'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'VPN down - priorità P2',
                'parameters': {
                    'system': 'VPN aziendale',
                    'priority': 'P2',
                    'owner': 'Mario Rossi',
                    'root_cause_hint': 'riavvio del concentratore VPN',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Database latency - priorità P1',
                'parameters': {
                    'system': 'cluster database ordini',
                    'priority': 'P1',
                    'owner': 'Laura Bianchi',
                    'root_cause_hint': 'failover del nodo primario e reindex',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Email outage - priorità P3',
                'parameters': {
                    'system': 'servizio email interno',
                    'priority': 'P3',
                    'owner': 'Helpdesk Nord',
                    'root_cause_hint': 'restart della coda SMTP',
                },
            },
        ],
    },
    'P4_ACADEMIC': {
        'label': 'Academic Research',
        'source_adk_sample': 'academic-research',
        'parameter_fields': ['topic', 'seminal_paper', 'objective', 'time_horizon_years'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Graph Neural Networks',
                'parameters': {
                    'topic': 'Graph Neural Networks',
                    'seminal_paper': 'Graph Neural Networks - A Review',
                    'objective': 'mappare benchmark, gap metodologici e future directions',
                    'time_horizon_years': 4,
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Federated Learning for Healthcare',
                'parameters': {
                    'topic': 'Federated Learning for Healthcare',
                    'seminal_paper': 'A Survey of Federated Learning in Healthcare',
                    'objective': 'identificare limiti privacy e robustezza clinica',
                    'time_horizon_years': 3,
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Vision Transformers for Medical Imaging',
                'parameters': {
                    'topic': 'Vision Transformers for Medical Imaging',
                    'seminal_paper': 'Vision Transformers in Medical Imaging: A Survey',
                    'objective': 'valutare deployment clinico e interpretabilità',
                    'time_horizon_years': 5,
                },
            },
        ],
    },
    'P5_ORDER_PROCESSING': {
        'label': 'Order Processing',
        'source_adk_sample': 'order-processing',
        'parameter_fields': ['product', 'quantity', 'city', 'urgency', 'payment_method', 'channel'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Laptop industriali - Milano - express',
                'parameters': {
                    'product': 'laptop industriali',
                    'quantity': 2,
                    'city': 'Milano',
                    'urgency': 'express',
                    'payment_method': 'carta aziendale',
                    'channel': 'e-commerce B2B',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Kit irrigazione - Palermo - standard',
                'parameters': {
                    'product': 'kit irrigazione smart',
                    'quantity': 1,
                    'city': 'Palermo',
                    'urgency': 'standard',
                    'payment_method': 'PayPal',
                    'channel': 'retail online',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Sedie ergonomiche - Roma - pianificato',
                'parameters': {
                    'product': 'sedie ergonomiche da ufficio',
                    'quantity': 4,
                    'city': 'Roma',
                    'urgency': 'consegna pianificata',
                    'payment_method': 'bonifico',
                    'channel': 'ordine telefonico assistito',
                },
            },
        ],
    },
    'P6_FINANCIAL_ADVISOR': {
        'label': 'Financial Advisor',
        'source_adk_sample': 'financial-advisor',
        'parameter_fields': ['investor_profile', 'horizon_years', 'capital_eur', 'risk_level', 'goals'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Profilo prudente - 20k - 5 anni',
                'parameters': {
                    'investor_profile': 'professionista prudente',
                    'horizon_years': 5,
                    'capital_eur': 20000,
                    'risk_level': 'basso',
                    'goals': 'preservazione del capitale e flusso cedolare moderato',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Profilo bilanciato - 50k - 10 anni',
                'parameters': {
                    'investor_profile': 'famiglia con obiettivi di medio periodo',
                    'horizon_years': 10,
                    'capital_eur': 50000,
                    'risk_level': 'medio',
                    'goals': 'istruzione figli e crescita stabile del patrimonio',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Profilo dinamico - 80k - 15 anni',
                'parameters': {
                    'investor_profile': 'imprenditore giovane orientato alla crescita',
                    'horizon_years': 15,
                    'capital_eur': 80000,
                    'risk_level': 'alto',
                    'goals': 'crescita aggressiva e diversificazione internazionale',
                },
            },
        ],
    },
    'P7_CUSTOMER_SERVICE': {
        'label': 'Customer Service',
        'source_adk_sample': 'customer-service',
        'parameter_fields': ['customer_name', 'product_category', 'issue_type', 'urgency', 'channel', 'desired_resolution'],
        'variants': [
            {
                'variant_id': 'V1',
                'scenario_name': 'Tagliaerba difettoso - email',
                'parameters': {
                    'customer_name': 'Marco Rossi',
                    'product_category': 'tagliaerba elettrico',
                    'issue_type': 'prodotto difettoso dopo la prima accensione',
                    'urgency': 'alta',
                    'channel': 'email',
                    'desired_resolution': 'sostituzione rapida',
                },
            },
            {
                'variant_id': 'V2',
                'scenario_name': 'Accessori trapano errati - chat',
                'parameters': {
                    'customer_name': 'Giulia Neri',
                    'product_category': 'kit accessori per trapano',
                    'issue_type': 'spedizione di accessori non compatibili',
                    'urgency': 'media',
                    'channel': 'chat',
                    'desired_resolution': 'invio dei ricambi corretti',
                },
            },
            {
                'variant_id': 'V3',
                'scenario_name': 'Serra danneggiata - telefono',
                'parameters': {
                    'customer_name': 'Paolo Verdi',
                    'product_category': 'serra da giardino',
                    'issue_type': 'collo danneggiato alla consegna',
                    'urgency': 'alta',
                    'channel': 'telefono',
                    'desired_resolution': 'resi e rimborso parziale o completo',
                },
            },
        ],
    },
}

BASE_PROBLEM_IDS: List[str] = list(PROBLEM_DEFINITIONS.keys())


def normalize_problem_id(problem_id: str) -> str:
    return problem_id.strip().upper()


def get_problem_definition(problem_id: str) -> Dict[str, Any]:
    normalized = normalize_problem_id(problem_id)
    if normalized not in PROBLEM_DEFINITIONS:
        raise ValueError(f'Problem ID sconosciuto: {problem_id}')
    return deepcopy(PROBLEM_DEFINITIONS[normalized])


def render_user_input(problem_id: str, parameters: Dict[str, Any]) -> str:
    problem_id = normalize_problem_id(problem_id)

    if problem_id == 'P1_TRAVEL':
        return (
            f"Organizza un viaggio di {parameters['days']} giorni a {parameters['destination']} per "
            f"{parameters['travelers']} con budget {parameters['budget_level']}. "
            f"Partenza da {parameters['departure_city']} nel periodo di {parameters['travel_period']}. "
            f"Preferenze: {', '.join(parameters['preferences'])}."
        )

    if problem_id == 'P2_AUTO_INSURANCE':
        return (
            f"Esegui {parameters['membership_action']} per un cliente auto assicurazione a {parameters['city']}. "
            f"Gestisci un caso relativo a {parameters['incident_type']} con severità {parameters['severity']}. "
            f"Soccorso stradale richiesto: {parameters['roadside_request']}. "
            f"Cerca anche {parameters['reward_interest']}."
        )

    if problem_id == 'P3_INCIDENT':
        return (
            f"Crea un incident per {parameters['system']} assegnato a {parameters['owner']} con priorità {parameters['priority']}, "
            f"aggiornalo a in progress e poi chiudilo come risolto con nota finale: {parameters['root_cause_hint']}."
        )

    if problem_id == 'P4_ACADEMIC':
        return (
            f"Analizza il paper seminale '{parameters['seminal_paper']}' sul tema {parameters['topic']}, "
            f"trova lavori correlati degli ultimi {parameters['time_horizon_years']} anni e focalizzati su: {parameters['objective']}."
        )

    if problem_id == 'P5_ORDER_PROCESSING':
        return (
            f"Gestisci un ordine per {parameters['quantity']} x {parameters['product']} con consegna a {parameters['city']}, "
            f"urgenza {parameters['urgency']}, pagamento {parameters['payment_method']} e canale {parameters['channel']}. "
            f"Verifica stock, fulfillment, eccezioni e stato finale dell'ordine."
        )

    if problem_id == 'P6_FINANCIAL_ADVISOR':
        return (
            f"Prepara una proposta di investimento per un {parameters['investor_profile']} con orizzonte {parameters['horizon_years']} anni, "
            f"capitale disponibile {parameters['capital_eur']} EUR, tolleranza al rischio {parameters['risk_level']} e obiettivi: {parameters['goals']}."
        )

    if problem_id == 'P7_CUSTOMER_SERVICE':
        return (
            f"Assisti {parameters['customer_name']} su {parameters['product_category']}. "
            f"Problema: {parameters['issue_type']}. Urgenza: {parameters['urgency']}. "
            f"Canale: {parameters['channel']}. Risoluzione desiderata: {parameters['desired_resolution']}."
        )

    raise ValueError(f'Problem ID sconosciuto: {problem_id}')


def build_problem_instances(problem_ids: List[str] | None = None) -> List[Dict[str, Any]]:
    selected_ids = [normalize_problem_id(item) for item in (problem_ids or BASE_PROBLEM_IDS)]
    instances: List[Dict[str, Any]] = []

    for problem_id in selected_ids:
        definition = get_problem_definition(problem_id)
        for variant in definition['variants']:
            parameters = deepcopy(variant['parameters'])
            instance = {
                'problem_id': problem_id,
                'problem_label': definition['label'],
                'source_adk_sample': definition['source_adk_sample'],
                'variant_id': variant['variant_id'],
                'scenario_name': variant['scenario_name'],
                'problem_instance_id': f"{problem_id}__{variant['variant_id']}",
                'parameters': parameters,
                'user_input': render_user_input(problem_id, parameters),
            }
            instances.append(instance)
    return instances


def build_default_inputs() -> Dict[str, str]:
    defaults: Dict[str, str] = {}
    for problem_id in BASE_PROBLEM_IDS:
        first_variant = PROBLEM_DEFINITIONS[problem_id]['variants'][0]
        defaults[problem_id] = render_user_input(problem_id, first_variant['parameters'])
    return defaults


DEFAULT_INPUTS: Dict[str, str] = build_default_inputs()
