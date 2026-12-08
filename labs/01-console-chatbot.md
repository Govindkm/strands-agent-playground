# 01 - Console chatbot

**Status: runnable application.** Complete the root README setup first.
Goal: understand the difference between a model, an agent, conversation context,
and a tool before introducing automation.

## Read and run

Read `src/strands_playground/config.py`, then `chatbot.py`. Provider-specific model
construction lives in configuration; the conversation loop works with a Strands
`Agent`, independent of the provider.

The central pattern, excerpted from the runnable app:

```python
from strands import Agent
from strands_playground.config import create_model, load_settings

agent = Agent(
    model=create_model(load_settings()),
    system_prompt="Help QA engineers draft test ideas. Do not claim to execute tests.",
    tools=[],
    callback_handler=None,
)
result = agent("Suggest boundary tests for a quantity between 1 and 99.")
print(result)
```

`callback_handler=None` disables automatic streaming output, so the app prints
the final result exactly once. Reusing the agent retains message context in RAM.
An agent loop becomes more useful when tools are added, but this example has none.

## Tasks

1. Run `python -m strands_playground.chatbot`. Ask for boundary tests, then say
   "Turn those into a table with expected outcomes." Observe the shared context.
2. Try a vague prompt such as "test login", then add acceptance criteria and an
   output format. Compare usefulness; never treat generated expectations as truth.
3. Use `/help`, an unknown command, a blank line, `/clear`, and `/exit`.
   After clearing, ask about your previous input; the prior local messages should
   no longer be present, though model knowledge can still produce plausible guesses.
4. Switch `MODEL_PROVIDER` and `MODEL_ID` in `.env`, install that provider's extra,
   configure its credentials/service, and rerun **without editing Python code**.
   If you have only one provider, inspect the mapping instead of paying for another.
5. Remove `MODEL_ID` and observe the actionable configuration error before inference.

## Completion criteria

You can explain why a follow-up uses previous context, why `/clear` does not
erase cloud records, and why the chatbot cannot verify a claim about a real
filesystem or API. Commands and blank input must not invoke a model.

## Stretch

Draft a stronger QA system prompt and compare results on the same synthetic
requirements. Record unsupported assumptions and hallucinated details, not just
which answer sounds better. Do not add tools yet.

Next: [your first tools: Git-backed diff review](02-diff-review.md).
