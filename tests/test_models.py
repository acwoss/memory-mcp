import pytest
from datetime import timezone

from memory_mcp.models import (
    EventType,
    validate_event_type,
    parse_iso8601,
    EVENT_TYPE_DESCRIPTIONS,
    list_event_types,
)

ALL_TYPE_VALUES = {
    "observation", "evidence", "conclusion", "action", "correction",
    "question", "hypothesis", "recommendation",
}


def test_event_type_enum_values():
    assert {t.value for t in EventType} == ALL_TYPE_VALUES


def test_valid_event_types_pass_through():
    for value in ALL_TYPE_VALUES:
        assert validate_event_type(value) == value


def test_invalid_event_type_raises_value_error_with_allowed_list():
    with pytest.raises(
        ValueError,
        match="observation, evidence, conclusion, action, correction, question, hypothesis, recommendation",
    ):
        validate_event_type("not_a_type")


def test_parse_iso8601_with_z_suffix():
    dt = parse_iso8601("2026-07-22T10:00:00Z")
    assert dt.tzinfo == timezone.utc
    assert (dt.year, dt.month, dt.day) == (2026, 7, 22)


def test_parse_iso8601_invalid_raises_value_error():
    with pytest.raises(ValueError, match="Invalid ISO 8601"):
        parse_iso8601("not-a-date")


def test_event_type_descriptions_cover_all_types():
    for member in EventType:
        assert member in EVENT_TYPE_DESCRIPTIONS
        assert isinstance(EVENT_TYPE_DESCRIPTIONS[member], str)
        assert EVENT_TYPE_DESCRIPTIONS[member].strip() != ""


def test_list_event_types_returns_all_types_in_order():
    result = list_event_types()
    assert [item["value"] for item in result] == [t.value for t in EventType]
    for item in result:
        assert set(item.keys()) == {"value", "description"}
        assert item["description"].strip() != ""
