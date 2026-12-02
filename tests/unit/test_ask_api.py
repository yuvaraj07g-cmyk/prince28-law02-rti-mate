"""The non-streaming RTI question endpoint."""

from rti_mate.llm.gateway import LLMError


def test_ask_returns_a_gateway_answer_and_caches_repeated_questions(client, llm):
    llm.script = ["The usual response time is 30 days."]

    first = client.post("/v1/ask", json={"question": "What is the response time?"})
    assert first.status_code == 200
    assert first.json()["answer"] == "The usual response time is 30 days."
    assert first.json()["cached"] is False
    assert first.json()["latency"] >= 0
    assert llm.calls == 1

    second = client.post("/v1/ask", json={"question": "What is the response time?"})
    assert second.status_code == 200
    assert second.json()["answer"] == first.json()["answer"]
    assert second.json()["cached"] is True
    assert second.json()["latency"] == 0
    assert llm.calls == 1


def test_ask_cache_is_separated_by_prompt_version(client, llm):
    llm.script = ["First answer.", "Second answer."]
    first = client.post("/v1/ask", json={"question": "What is RTI?"})
    client.app.state.prompt_version = "chat_system_v2"
    second = client.post("/v1/ask", json={"question": "What is RTI?"})

    assert first.json()["cached"] is False
    assert second.json()["answer"] == "Second answer."
    assert second.json()["cached"] is False
    assert llm.calls == 2


def test_ask_returns_503_when_no_model_can_answer(client, llm):
    llm.script = [LLMError("invalid API key", retryable=False)]

    response = client.post("/v1/ask", json={"question": "What is RTI?"})

    assert response.status_code == 503
    assert "No model could answer" in response.json()["detail"]
