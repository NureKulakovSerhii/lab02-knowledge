import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


@pytest.mark.parametrize("decision", [
    {"action": "search_knowledge", "arguments": {"query": "LIKE"}},
    {"action": "search_knowledge", "arguments": {"query": "LIKE", "tag": "індекси"}},
    {"action": "search_knowledge", "arguments": {"query": "LIKE", "tag": None}},
    {"action": "read_note", "arguments": {"path": "Індекси/Триграмний індекс.md"}},
    {"action": "finish", "arguments": {"answer": "ok"}},
])
def test_valid_decisions_pass(decision):
    validate_decision(decision)


@pytest.mark.parametrize("decision, message", [
    ({"action": "delete_note", "arguments": {}}, "unknown action"),
    ({"action": "read_note", "arguments": {}}, "missing arguments"),
    ({"action": "finish", "arguments": {"answer": "a", "x": "y"}}, "unexpected arguments"),
    ({"action": "finish", "arguments": "text"}, "must be a JSON object"),
    ({"action": "search_knowledge", "arguments": {"query": "  "}}, "non-empty string"),
    ({"action": "search_knowledge", "arguments": {"query": 5}}, "non-empty string"),
])
def test_invalid_decisions_are_rejected(decision, message):
    with pytest.raises(DecisionError, match=message):
        validate_decision(decision)
