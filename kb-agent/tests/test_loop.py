from google.genai import errors as genai_errors

from agent.loop import run_agent

LIKE = "Індекси/Індекс і пошук LIKE.md"


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        return next(queue)

    return decide


def test_search_read_finish(tools):
    decide = scripted([
        {"action": "search_knowledge", "arguments": {"query": "пошук LIKE індекс"}},
        {"action": "read_note", "arguments": {"path": LIKE}},
        {"action": "finish", "arguments": {"answer": "Відповідь [[Індекс і пошук LIKE]]"}},
    ])
    state = run_agent("Чому індекс не допомагає з LIKE?", tools, decide=decide)
    assert state.stop_reason == "finish" and state.llm_calls == 3
    assert state.observations[0].startswith("<fragment")
    assert state.observations[1].startswith("<note")


def test_rejected_action_becomes_observation(tools):
    decide = scripted([
        {"action": "delete_note", "arguments": {"path": LIKE}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", tools, decide=decide)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert (tools.vault / LIKE).exists()


def test_max_steps(tools):
    def endless(*args):
        return {"action": "search_knowledge", "arguments": {"query": "LIKE"}}

    state = run_agent("Цикл", tools, decide=endless, max_steps=3)
    assert state.stop_reason == "max_steps" and state.step == 3


def test_api_error_stops_agent_and_keeps_trace(tools):
    def failing(*args):
        raise genai_errors.ServerError(503, {"error": {"message": "high demand"}})

    state = run_agent("Тест", tools, decide=failing)
    assert state.stop_reason == "api_error"
    assert state.trace[0]["action"] == "api_error"
    assert state.observations == []
