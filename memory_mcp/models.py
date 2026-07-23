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
    EventType.OBSERVATION: "Intermediate finding, not yet conclusive",
    EventType.EVIDENCE: "Raw content collected from an external source, embedded in full (not just a summary)",
    EventType.CONCLUSION: "Closed conclusion of an investigation or task",
    EventType.ACTION: "Action performed during the work",
    EventType.CORRECTION: "Correction of a previous event (uses refs)",
    EventType.QUESTION: "Relevant question raised during the process",
    EventType.HYPOTHESIS: "Hypothesis raised, not yet confirmed",
    EventType.RECOMMENDATION: "Proposed recommendation, not yet carried out (different from action, which has already been executed)",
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
