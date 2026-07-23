from datetime import datetime, timezone
from enum import Enum


class EventType(str, Enum):
    OBSERVATION = "observation"
    EVIDENCE = "evidence"
    CONCLUSION = "conclusion"
    ACTION = "action"
    CORRECTION = "correction"
    QUESTION = "question"
    HYPOTHESIS = "hypothesis"
    RECOMMENDATION = "recommendation"


EVENT_TYPE_DESCRIPTIONS = {
    EventType.OBSERVATION: "Achado intermediario, ainda nao conclusivo",
    EventType.EVIDENCE: "Conteudo bruto coletado de uma fonte externa, embutido por completo (nao apenas resumo)",
    EventType.CONCLUSION: "Conclusao fechada de uma investigacao ou tarefa",
    EventType.ACTION: "Acao executada durante o trabalho",
    EventType.CORRECTION: "Correcao de um evento anterior (usa refs)",
    EventType.QUESTION: "Pergunta relevante levantada durante o processo",
    EventType.HYPOTHESIS: "Hipotese levantada, ainda nao confirmada",
    EventType.RECOMMENDATION: "Recomendacao proposta, ainda nao executada (diferente de action, que ja foi executada)",
}


def validate_event_type(value):
    try:
        return EventType(value).value
    except ValueError:
        allowed = ", ".join(t.value for t in EventType)
        raise ValueError(f"Invalid event_type {value!r}. Must be one of: {allowed}")


def parse_iso8601(value):
    try:
        normalized = value.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
    except (ValueError, AttributeError) as exc:
        raise ValueError(f"Invalid ISO 8601 datetime: {value!r}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def list_event_types():
    return [
        {"value": t.value, "description": EVENT_TYPE_DESCRIPTIONS[t]}
        for t in EventType
    ]
