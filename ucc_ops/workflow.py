from __future__ import annotations


STAGES = [
    "Presa in carico",
    "Verifica ordine",
    "Disponibilita apparati",
    "Pianificazione",
    "Sopralluogo",
    "Configurazione",
    "Collaudo",
    "Chiusura tecnica",
    "Chiusura amministrativa",
]


OWNER_BY_STAGE = {
    "Presa in carico": "Back office",
    "Verifica ordine": "Back office",
    "Disponibilita apparati": "Magazzino",
    "Pianificazione": "Service delivery",
    "Sopralluogo": "Field operations",
    "Configurazione": "VoIP specialist",
    "Collaudo": "NOC",
    "Chiusura tecnica": "PMO",
    "Chiusura amministrativa": "Amministrazione",
}


def stage_index(stage: str) -> int:
    try:
        return STAGES.index(stage)
    except ValueError as exc:
        raise ValueError(f"Unknown workflow stage: {stage}") from exc


def next_stage(stage: str) -> str:
    index = stage_index(stage)
    if index >= len(STAGES) - 1:
        return stage
    return STAGES[index + 1]


def completion_percent(stage: str) -> int:
    index = stage_index(stage)
    return round((index / (len(STAGES) - 1)) * 100)


def crm_payload(order: dict) -> dict:
    return {
        "external_id": order["id"],
        "crm": order["crm_system"],
        "customer": order["customer"],
        "stage": order["stage"],
        "owner_group": OWNER_BY_STAGE.get(order["stage"], "Service delivery"),
        "priority": order["priority"],
        "next_stage": next_stage(order["stage"]),
    }
