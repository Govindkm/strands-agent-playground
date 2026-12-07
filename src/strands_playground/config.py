"""Provider-specific setup kept separate from the learning examples."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from strands.models import Model

PROVIDERS = ("bedrock", "openai", "anthropic", "ollama")


class ConfigurationError(ValueError):
    """A missing or invalid local setting."""


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigurationError(f"Set {name} in your environment or .env file.")
    return value


@dataclass(frozen=True)
class Settings:
    provider: str
    model_id: str
    region: str | None = None
    host: str | None = None
    api_key: str | None = field(default=None, repr=False)


def load_settings() -> Settings:
    load_dotenv(Path.cwd() / ".env", override=False)
    provider = required_env("MODEL_PROVIDER").lower()
    if provider not in PROVIDERS:
        raise ConfigurationError(f"MODEL_PROVIDER must be one of: {', '.join(PROVIDERS)}.")
    model_id = required_env("MODEL_ID")
    if provider == "bedrock":
        return Settings(provider, model_id, region=required_env("AWS_REGION"))
    if provider in ("openai", "anthropic"):
        return Settings(provider, model_id, api_key=required_env(f"{provider.upper()}_API_KEY"))
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").strip()
    try:
        parsed = urlparse(host)
        valid = (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and not parsed.query
            and not parsed.fragment
        )
        parsed.port
    except ValueError:
        valid = False
    if not valid:
        raise ConfigurationError("OLLAMA_HOST must be an http(s) URL without embedded credentials.")
    return Settings(provider, model_id, host=host)


def create_model(settings: Settings) -> Model:
    try:
        if settings.provider == "bedrock":
            from strands.models.bedrock import BedrockModel

            return BedrockModel(model_id=settings.model_id, region_name=settings.region)
        if settings.provider == "openai":
            from strands.models.openai import OpenAIModel

            return OpenAIModel(
                model_id=settings.model_id, client_args={"api_key": settings.api_key}
            )
        if settings.provider == "anthropic":
            from strands.models.anthropic import AnthropicModel

            return AnthropicModel(
                model_id=settings.model_id,
                client_args={"api_key": settings.api_key},
                max_tokens=1024,
            )
        if settings.provider == "ollama":
            from strands.models.ollama import OllamaModel

            return OllamaModel(model_id=settings.model_id, host=settings.host)
    except ImportError as error:
        extra = "" if settings.provider == "bedrock" else f"[{settings.provider}]"
        raise ConfigurationError(
            f"Missing dependencies for {settings.provider}. "
            f'Run: python -m pip install -e ".{extra}"'
        ) from error
    raise ConfigurationError(f"Unsupported provider. Choose from: {', '.join(PROVIDERS)}.")


def provider_error_types(provider: str) -> tuple[type[Exception], ...]:
    """Load optional SDK error types only after the selected adapter is available."""
    if provider == "openai":
        from openai import APIError

        return (APIError,)
    if provider == "anthropic":
        from anthropic import APIError

        return (APIError,)
    if provider == "ollama":
        from ollama import ResponseError

        return (ResponseError,)
    return ()
