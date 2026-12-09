from unittest.mock import MagicMock, Mock

import pytest
from httpx import ConnectError, Request
from strands import Agent
from strands.models import Model

from strands_playground import chatbot
from strands_playground.config import ConfigurationError, Settings


def fake_agent():
    agent = Mock(spec=Agent)
    agent.messages = [{"role": "user", "content": [{"text": "old context"}]}]
    reply = MagicMock()
    reply.__str__.return_value = "Suggested test"
    reply.stop_reason = "end_turn"
    agent.return_value = reply

    def respond(_):
        chatbot.stream_callback(data="Suggested test")
        return reply

    agent.side_effect = respond
    return agent


def set_inputs(monkeypatch, values):
    values = iter(values)
    monkeypatch.setattr("builtins.input", lambda _: next(values))


def prepare_main(monkeypatch):
    agent = fake_agent()
    monkeypatch.setattr(chatbot, "load_settings", lambda: Settings("ollama", "test-model"))
    monkeypatch.setattr(chatbot, "create_model", lambda _: Mock(spec=Model))
    monkeypatch.setattr(chatbot, "provider_error_types", lambda _: ())
    constructor = Mock(return_value=agent)
    monkeypatch.setattr(chatbot, "Agent", constructor)
    return agent, constructor


def test_commands_and_blank_input_do_not_call_model(monkeypatch, capsys):
    set_inputs(monkeypatch, ["", "   ", "/help", "/typo", "/clear", "/exit"])
    agent = fake_agent()
    chatbot.chat(agent)
    agent.assert_not_called()
    assert agent.messages == []
    output = capsys.readouterr().out
    assert "Unknown command" in output
    assert "does not delete provider-side records" in output


def test_turns_reuse_agent_and_print_each_response_once(monkeypatch, capsys):
    set_inputs(monkeypatch, [" first question ", "follow-up", "/exit"])
    agent, constructor = prepare_main(monkeypatch)
    assert chatbot.main() == 0
    constructor.assert_called_once()
    assert constructor.call_args.kwargs["tools"] == []
    assert constructor.call_args.kwargs["callback_handler"] is chatbot.stream_callback
    assert [call.args[0] for call in agent.call_args_list] == ["first question", "follow-up"]
    assert capsys.readouterr().out.count("Assistant> Suggested test") == 2


@pytest.mark.parametrize("interruption", [EOFError, KeyboardInterrupt])
def test_clean_console_interruption(monkeypatch, capsys, interruption):
    prepare_main(monkeypatch)
    monkeypatch.setattr("builtins.input", Mock(side_effect=interruption))
    assert chatbot.main() == 0
    assert "Goodbye" in capsys.readouterr().out


def test_configuration_failure_is_actionable(monkeypatch, capsys):
    monkeypatch.setattr(
        chatbot, "load_settings", Mock(side_effect=ConfigurationError("Set MODEL_ID."))
    )
    assert chatbot.main() == 2
    assert "Set MODEL_ID" in capsys.readouterr().err


def test_connection_error_does_not_print_provider_payload_or_retry(monkeypatch, capsys):
    agent, _ = prepare_main(monkeypatch)
    agent.side_effect = ConnectError(
        "synthetic-private-payload", request=Request("POST", "http://localhost")
    )
    set_inputs(monkeypatch, ["hello"])
    assert chatbot.main() == 1
    agent.assert_called_once_with("hello")
    error = capsys.readouterr().err
    assert "ConnectError" in error
    assert "synthetic-private-payload" not in error


@pytest.mark.parametrize("provider", ["openai", "anthropic", "ollama", "bedrock"])
def test_selected_provider_api_errors_are_sanitized(monkeypatch, capsys, provider):
    from importlib import import_module

    from botocore.exceptions import ClientError
    from ollama import ResponseError

    agent = fake_agent()
    monkeypatch.setattr(chatbot, "load_settings", lambda: Settings(provider, "test-model"))
    monkeypatch.setattr(chatbot, "create_model", lambda _: Mock(spec=Model))
    monkeypatch.setattr(chatbot, "Agent", Mock(return_value=agent))
    if provider == "bedrock":
        agent.side_effect = ClientError(
            {"Error": {"Code": "AccessDenied", "Message": "synthetic-private-payload"}}, "Converse"
        )
    elif provider == "ollama":
        agent.side_effect = ResponseError("synthetic-private-payload", status_code=404)
    else:
        agent.side_effect = import_module(provider).APIError(
            "synthetic-private-payload",
            request=Request("POST", "https://example.invalid"),
            body=None,
        )
    set_inputs(monkeypatch, ["hello"])
    assert chatbot.main() == 1
    error = capsys.readouterr().err
    assert type(agent.side_effect).__name__ in error
    assert "synthetic-private-payload" not in error


def test_incomplete_response_is_labeled(monkeypatch, capsys):
    agent = fake_agent()
    agent.return_value.stop_reason = "max_tokens"
    set_inputs(monkeypatch, ["hello", "/exit"])
    chatbot.chat(agent)
    assert "may be incomplete" in capsys.readouterr().out


def test_stream_callback_ignores_non_text_events(capsys):
    chatbot.stream_callback(complete=True)
    assert capsys.readouterr().out == ""


def test_stream_ends_line_if_request_fails(monkeypatch, capsys):
    agent = fake_agent()

    def fail_after_chunk(_):
        chatbot.stream_callback(data="Partial")
        raise ConnectionError("failed")

    agent.side_effect = fail_after_chunk
    set_inputs(monkeypatch, ["hello"])
    with pytest.raises(ConnectionError):
        chatbot.chat(agent)
    assert capsys.readouterr().out.endswith("Assistant> Partial\n")


def test_unexpected_programming_error_is_not_hidden(monkeypatch):
    agent, _ = prepare_main(monkeypatch)
    agent.side_effect = TypeError("synthetic bug")
    set_inputs(monkeypatch, ["hello"])
    with pytest.raises(TypeError, match="synthetic bug"):
        chatbot.main()


def test_real_strands_agent_with_offline_stream(monkeypatch, capsys):
    import builtins

    original_print = builtins.print
    printed = []

    def record_print(*args, **kwargs):
        printed.append((args, kwargs))
        original_print(*args, **kwargs)

    monkeypatch.setattr(builtins, "print", record_print)

    async def stream(*args, **kwargs):
        previous_chunks = printed.count((("Offline ",), {"end": "", "flush": True}))
        yield {"messageStart": {"role": "assistant"}}
        yield {"contentBlockDelta": {"delta": {"text": "Offline "}, "contentBlockIndex": 0}}
        assert printed.count((("Offline ",), {"end": "", "flush": True})) == previous_chunks + 1
        yield {"contentBlockDelta": {"delta": {"text": "answer"}, "contentBlockIndex": 0}}
        yield {"contentBlockStop": {"contentBlockIndex": 0}}
        yield {"messageStop": {"stopReason": "end_turn"}}
        yield {
            "metadata": {
                "usage": {"inputTokens": 1, "outputTokens": 2, "totalTokens": 3},
                "metrics": {"latencyMs": 1},
            }
        }

    model = Mock(spec=Model)
    model.get_config.return_value = {"model_id": "offline-model"}
    model.stream = stream
    agent = Agent(
        model=model,
        tools=[],
        callback_handler=chatbot.stream_callback,
        system_prompt=chatbot.SYSTEM_PROMPT,
    )
    set_inputs(monkeypatch, ["hello", "follow-up", "/clear", "/exit"])
    chatbot.chat(agent)
    assert agent.messages == []
    assert capsys.readouterr().out.count("Assistant> Offline answer") == 2
