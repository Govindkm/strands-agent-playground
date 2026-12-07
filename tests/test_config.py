import builtins
from unittest.mock import patch

import pytest

from strands_playground.config import (
    ConfigurationError,
    Settings,
    create_model,
    load_settings,
)


def configure(monkeypatch, provider="ollama"):
    monkeypatch.setenv("MODEL_PROVIDER", provider)
    monkeypatch.setenv("MODEL_ID", "test-model")


@pytest.mark.parametrize(
    ("provider", "variable"),
    [
        ("ollama", "MODEL_ID"),
        ("bedrock", "AWS_REGION"),
        ("openai", "OPENAI_API_KEY"),
        ("anthropic", "ANTHROPIC_API_KEY"),
    ],
)
def test_missing_required_configuration(monkeypatch, provider, variable):
    configure(monkeypatch, provider)
    monkeypatch.delenv(variable, raising=False)
    with pytest.raises(ConfigurationError, match=variable):
        load_settings()


def test_provider_is_required_and_unknown_values_fail(monkeypatch):
    with pytest.raises(ConfigurationError, match="MODEL_PROVIDER"):
        load_settings()
    configure(monkeypatch, "unsupported")
    with pytest.raises(ConfigurationError, match="bedrock, openai, anthropic, ollama"):
        load_settings()
    with pytest.raises(ConfigurationError, match="Unsupported provider"):
        create_model(Settings("unsupported", "test-model"))


def test_dotenv_does_not_override_exported_values(monkeypatch, tmp_path):
    (tmp_path / ".env").write_text("MODEL_PROVIDER=ollama\nMODEL_ID=from-file\n", encoding="utf-8")
    monkeypatch.setenv("MODEL_ID", "exported-model")
    assert load_settings() == Settings("ollama", "exported-model", host="http://localhost:11434")


def test_does_not_load_parent_dotenv(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("MODEL_PROVIDER=ollama\nMODEL_ID=test\n", encoding="utf-8")
    child = tmp_path / "child"
    child.mkdir()
    monkeypatch.chdir(child)
    with pytest.raises(ConfigurationError, match="MODEL_PROVIDER"):
        load_settings()


@pytest.mark.parametrize("value", ["", "  "])
def test_blank_model_is_rejected(monkeypatch, value):
    configure(monkeypatch)
    monkeypatch.setenv("MODEL_ID", value)
    with pytest.raises(ConfigurationError, match="MODEL_ID"):
        load_settings()


@pytest.mark.parametrize(
    "host",
    [
        "",
        "localhost:11434",
        "file:///etc/passwd",
        "http://user:secret@localhost:11434",
        "http://[",
        "http://localhost:invalid",
        "http://localhost:11434?api_key=secret",
    ],
)
def test_invalid_ollama_host_is_rejected_without_echoing_it(monkeypatch, host):
    configure(monkeypatch)
    monkeypatch.setenv("OLLAMA_HOST", host)
    with pytest.raises(ConfigurationError, match="OLLAMA_HOST") as error:
        load_settings()
    assert "secret" not in str(error.value)


@pytest.mark.parametrize(
    ("provider", "adapter_path", "class_name", "extra_env", "expected_kwargs"),
    [
        (
            "bedrock",
            "strands.models.bedrock",
            "BedrockModel",
            {"AWS_REGION": "us-east-1"},
            {"model_id": "test-model", "region_name": "us-east-1"},
        ),
        (
            "openai",
            "strands.models.openai",
            "OpenAIModel",
            {"OPENAI_API_KEY": "synthetic-key"},
            {"model_id": "test-model", "client_args": {"api_key": "synthetic-key"}},
        ),
        (
            "anthropic",
            "strands.models.anthropic",
            "AnthropicModel",
            {"ANTHROPIC_API_KEY": "synthetic-key"},
            {
                "model_id": "test-model",
                "client_args": {"api_key": "synthetic-key"},
                "max_tokens": 1024,
            },
        ),
        (
            "ollama",
            "strands.models.ollama",
            "OllamaModel",
            {"OLLAMA_HOST": "http://localhost:11435"},
            {"model_id": "test-model", "host": "http://localhost:11435"},
        ),
    ],
)
def test_selects_only_configured_adapter(
    monkeypatch, provider, adapter_path, class_name, extra_env, expected_kwargs
):
    configure(monkeypatch, f" {provider.upper()} ")
    for key, value in extra_env.items():
        monkeypatch.setenv(key, value)
    with patch(f"{adapter_path}.{class_name}") as adapter:
        model = create_model(load_settings())
    adapter.assert_called_once_with(**expected_kwargs)
    assert model is adapter.return_value


@pytest.mark.parametrize("provider", ["openai", "anthropic", "ollama"])
def test_optional_import_failure_is_actionable_without_fallback(provider):
    original_import = builtins.__import__

    def missing_adapter(name, *args, **kwargs):
        if name == f"strands.models.{provider}":
            raise ModuleNotFoundError("synthetic missing optional dependency")
        return original_import(name, *args, **kwargs)

    with patch("builtins.__import__", side_effect=missing_adapter):
        with pytest.raises(ConfigurationError, match=rf"\.\[{provider}\]"):
            create_model(Settings(provider, "test-model"))


def test_api_key_not_in_settings_representation(monkeypatch):
    configure(monkeypatch, "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-private-value")
    assert "synthetic-private-value" not in repr(load_settings())
