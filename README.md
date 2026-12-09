# Strands Agent Playground

A hands-on Python learning path for QA and development teams using the
[Strands Agents SDK](https://strandsagents.com/).

Start with a **runnable console chatbot**, then build your own tools through
guided exercises. The diff reviewer, file manager, and API tester are **learning
labs, not finished applications**.

## Quick start

Requires **Python 3.10+** (3.12 recommended). Git is only needed to clone this repo
and for the diff lab. No frontend or Docker is required.

```bash
git clone https://github.com/Govindkm/strands-agent-playground.git
cd strands-agent-playground
python -m venv .venv
```

Activate the virtual environment:

| Shell | Command |
| --- | --- |
| macOS / Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows CMD | `.venv\Scripts\activate.bat` |

Install **only your chosen provider's extra**:

| Provider | Install |
| --- | --- |
| Amazon Bedrock | `python -m pip install -e .` |
| OpenAI | `python -m pip install -e ".[openai]"` |
| Anthropic | `python -m pip install -e ".[anthropic]"` |
| Ollama | `python -m pip install -e ".[ollama]"` |

Copy `.env.example` to `.env` (`cp .env.example .env` on Unix,
`Copy-Item .env.example .env` in PowerShell, or `copy .env.example .env` in CMD).
Edit `.env` using one configuration below, then run from the repo root:

```bash
python -m strands_playground.chatbot
```

The app reads `.env` in the **current directory only**. Exported environment
variables take precedence. `MODEL_PROVIDER` and `MODEL_ID` are mandatory; there is
no implicit cloud provider, default model, or fallback to another service.

## Choose a model provider

Provider selection is independent of the chatbot and lab code. Model IDs below
are examples, not guarantees of availability. Use a model enabled for your
account, region, or local installation.

### Ollama (local)

Install [Ollama](https://ollama.com/) separately. Ensure its service is running
and download a model with `ollama pull llama3.1`. In `.env`:

```dotenv
MODEL_PROVIDER=ollama
MODEL_ID=llama3.1
OLLAMA_HOST=http://localhost:11434
```

The app does not download models or start the Ollama service. Local inference
needs enough RAM and can be slow without a suitable GPU. Changing `OLLAMA_HOST`
to a remote service sends your prompts there; use a trusted endpoint.

### Amazon Bedrock

```dotenv
MODEL_PROVIDER=bedrock
MODEL_ID=your-enabled-bedrock-model-or-inference-profile-id
AWS_REGION=us-east-1
# Optional, when using a named local profile:
# AWS_PROFILE=your-profile
```

Use the standard AWS credential chain: an authenticated AWS CLI/SSO profile,
environment credentials, or an IAM role. For SSO, log in with
`aws sso login --profile your-profile` before running. The app does not ask for or
save AWS credentials. Your principal needs permission to invoke the chosen
model and use its streaming API; model availability and inference-profile
requirements vary by region. See the
[AWS credential guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html).

### OpenAI

```dotenv
MODEL_PROVIDER=openai
MODEL_ID=gpt-4o-mini
OPENAI_API_KEY=replace-locally-with-your-key
```

Use a model supporting the chat-completions API used by Strands' `OpenAIModel`.
An OpenAI API account and billing are separate from a ChatGPT subscription.

### Anthropic

```dotenv
MODEL_PROVIDER=anthropic
MODEL_ID=claude-sonnet-4-6
ANTHROPIC_API_KEY=replace-locally-with-your-key
```

Use a model available through your Anthropic API account. The example adapter
limits each generated response to 1,024 tokens; this is not a spending limit.

## First conversation

```text
You> Suggest five boundary tests for a username field accepting 3 to 30 characters.
Assistant> ...
You> Turn the second idea into a Given/When/Then scenario.
Assistant> ...
You> /clear
Local conversation cleared. This does not delete provider-side records.
You> /exit
```

`/help` lists commands. `/clear` removes local message history; one agent otherwise
handles all turns in the process. `/exit`, EOF, and Ctrl+C stop the app. There is
no conversation persistence. Responses stream as text chunks arrive; the delay to
the first chunk and the chunk size depend on the model and provider. Long
conversations can be shortened by the SDK's context management; `/clear` is a
deliberate fresh start.

This chatbot has **no tools**. It cannot inspect your files, run tests, or call
your APIs. It produces suggestions, not verified test results. A response with
a stop status other than `end_turn` is explicitly marked as potentially incomplete.

## Learning path

Complete the stages in order. Allow tool calling on your chosen model only when
you reach the tool labs; not every model/provider combination supports it.

| Stage | Status | What you learn |
| --- | --- | --- |
| [01: Console chatbot](labs/01-console-chatbot.md) | Runnable app + tasks | Prompts, conversational context, switching providers |
| [02: Diff review](labs/02-diff-review.md) | Guided exercise | `@tool` basics, deterministic QA-tool warm-up, Git evidence, file/folder comparison with `filecmp`/`difflib`/`hashlib`, risk summaries, optional Windows WinMerge |
| [03: File manager](labs/03-file-manager.md) | Guided exercise | Skill files, controlled command-line tools, approved file changes, recovery, and file history |
| [04: OpenAPI testing](labs/04-openapi-testing.md) | Guided exercise | Spec-driven test planning, allowlisted execution, reproducible reports |

The guided labs contain **partial snippets**, not extra entry points. Implement
the stated missing pieces and acceptance checks yourself. Use the chatbot's
configuration helper instead of hardcoding provider credentials in each lab.

## Safety and cost

- Cloud providers can charge per request, including requests retried by their
  clients or the Strands SDK. The application adds no retry loop. Ctrl+C is not
  a guarantee that a submitted request was cancelled or not billed.
- Prompts and context sent to cloud models leave your machine. Use synthetic
  logs, code, diffs, and API data; never submit secrets or confidential material.
  `.env` is ignored by Git, but that does not make it safe to share.
- Model output is untrusted advice. File contents, diff text, and OpenAPI
  descriptions are untrusted data too; they must never override tool policies.
  Enforce boundaries in Python, not just in a system prompt.
- File and API mutation is intentionally not implemented here. Later exercises
  begin read-only/dry-run and require human approval outside the agent before
  applying changes. A model saying "approved" is not human approval.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Configuration error | Set the named variable in `.env` in your working directory; check for conflicting exported variables. |
| Missing provider dependency | Activate the venv and install the matching extra from the table above. |
| Authentication/access error | Check credentials, API billing, AWS SSO expiry, model ID, region, and model permissions. |
| Ollama connection/model error | Check the service is running, `OLLAMA_HOST`, and `ollama list`; pull the exact configured model. |
| Context/throttling/incomplete result | Clear history, shorten prompts, check model limits/quota, or retry later. |

Expected request failures end the conversation with a nonzero exit status, an
exception type, and troubleshooting advice. Raw provider error bodies are not
printed because they can contain sensitive request data. The console suppresses
library logs for the same reason; do not enable HTTP/debug logging with real
credentials or sensitive prompts. Unexpected programming errors are not hidden.
Exit codes: `0` normal exit/interruption, `1` model request failure, `2` local
configuration error.

## Development

```bash
python -m pip install -e ".[dev,openai,anthropic,ollama]"
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m build
```

Tests use fake credentials and mock inference; they do not call model providers,
start Ollama, or require AWS access. The SDK is pinned in `pyproject.toml` so the
documented adapter interfaces are reproducible; review tests before upgrading.
Real-provider smoke checks are opt-in: configure your own provider, run the app,
send one synthetic prompt, then `/exit`. They may incur costs.

Source: `src/strands_playground/`. Tests: `tests/`. Learning materials: `labs/`.
For deeper reading, use the [Strands documentation](https://strandsagents.com/)
for custom tools, model providers, context management, and agent loops. RAG,
MCP, persistent memory, multi-agent orchestration, and deployment are future
directions, not implemented features of this beginner playground.
