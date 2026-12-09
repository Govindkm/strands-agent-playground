# 01 - Console chatbot

**Status: runnable application.** Complete the root README setup first.
Goal: understand the difference between a model, an agent, conversation context,
and a tool before introducing automation.

- **Official docs:** [Strands Agents Python Quickstart](https://strandsagents.com/docs/user-guide/sdk/quickstart/python/) · [Agent Loop](https://strandsagents.com/docs/user-guide/sdk/agents/agent-loop/) · [Strands Agents and the Model-Driven Approach](https://strandsagents.com/blog/strands-agents-model-driven-approach/)
- **Video primer:** [AI Agents vs. LLMs: Choosing the Right Tool for AI Tasks (IBM Technology)](https://www.youtube.com/watch?v=I9z-nrk9cw0)

## Read and run

Read `src/strands_playground/config.py`, then `chatbot.py`. Provider-specific model
construction lives in configuration (see [Model Providers](https://strandsagents.com/docs/user-guide/sdk/model-providers/));
the conversation loop works with a Strands `Agent`, independent of the provider.

The central pattern, excerpted from the runnable app:

```python
from strands import Agent
from strands_playground.chatbot import stream_callback
from strands_playground.config import create_model, load_settings

agent = Agent(
    model=create_model(load_settings()),
    system_prompt="Help QA engineers draft test ideas. Do not claim to execute tests.",
    tools=[],
    callback_handler=stream_callback,
)
print("Assistant> ", end="", flush=True)
result = agent("Suggest boundary tests for a quantity between 1 and 99.")
print()
```

The callback prints and flushes each text chunk as it arrives (see [Callback Handlers](https://strandsagents.com/docs/user-guide/sdk/streaming/callback-handlers/)
and the [`strands.handlers.callback_handler` API reference](https://strandsagents.com/docs/api/python/strands.handlers.callback_handler/)),
so the app does not print the final result again. The `result` still provides
the stop status. Reusing the agent retains
message context in RAM (see [State Management](https://strandsagents.com/docs/user-guide/sdk/agents/state/)
and [Conversation Management](https://strandsagents.com/docs/user-guide/sdk/agents/conversation-management/)).
An agent loop becomes more useful when tools are added, but this example has none.

- **Video walkthrough:** [Building Intelligent Agents with Strands: A Hands-On Guide (AWS Developers)](https://www.youtube.com/watch?v=TD2ihEBkdkY)

## Tasks

1. Run `python -m strands_playground.chatbot`. Ask for boundary tests, then say
   "Turn those into a table with expected outcomes." Observe the shared context
   ([Conversation Management](https://strandsagents.com/docs/user-guide/sdk/agents/conversation-management/)).
2. Try a vague prompt such as "test login", then add acceptance criteria and an
   output format. Compare usefulness; never treat generated expectations as truth
   ([Prompts in Strands](https://strandsagents.com/docs/user-guide/sdk/agents/prompts/) ·
   [Increase Output Consistency](https://docs.anthropic.com/en/docs/test-and-evaluate/strengthen-guardrails/increase-consistency)).
3. Use `/help`, an unknown command, a blank line, `/clear`, and `/exit`.
   After clearing, ask about your previous input; the prior local messages should
   no longer be present, though model knowledge can still produce plausible guesses
   ([State Management](https://strandsagents.com/docs/user-guide/sdk/agents/state/)).
4. Switch `MODEL_PROVIDER` and `MODEL_ID` in `.env`, install that provider's extra,
   configure its credentials/service, and rerun **without editing Python code**.
   If you have only one provider, inspect the mapping instead of paying for another
   ([Model Providers](https://strandsagents.com/docs/user-guide/sdk/model-providers/)).
5. Remove `MODEL_ID` and observe the actionable configuration error before inference.

## Completion criteria

You can explain why a follow-up uses previous context, why `/clear` does not
erase cloud records, and why the chatbot cannot verify a claim about a real
filesystem or API (preview what changes once tools are added in
[Create Custom Tools](https://strandsagents.com/docs/user-guide/sdk/tools/custom-tools/)).
Commands and blank input must not invoke a model.

## Stretch

Draft a stronger QA system prompt and compare results on the same synthetic
requirements. Record unsupported assumptions and hallucinated details, not just
which answer sounds better. Do not add tools yet.

- **Official docs:** [Prompt Engineering in Strands](https://strandsagents.com/docs/user-guide/sdk/safety-security/prompt-engineering/) · [Prompt Engineering Overview (Anthropic)](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview) · [Reduce Hallucinations (Anthropic)](https://docs.anthropic.com/en/docs/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- **Video:** [Context Engineering vs. Prompt Engineering (IBM Technology)](https://www.youtube.com/watch?v=vD0E3EUb8-8)

## Video tutorials

- [AI Agents vs. LLMs: Choosing the Right Tool for AI Tasks (IBM Technology)](https://www.youtube.com/watch?v=I9z-nrk9cw0) — Conceptual difference between a raw model and an agent with tools.
- [Building Intelligent Agents with Strands: A Hands-On Guide (AWS Developers)](https://www.youtube.com/watch?v=TD2ihEBkdkY) — Concise official walkthrough of Strands SDK setup, agents, and multiple LLM providers.
- [Getting Started with Strands Agents: From First Agent to Production-Ready, Part 1 (Analytics Vidhya)](https://www.youtube.com/watch?v=28uCH7BcSA4) — Deep-dive labs covering first agent creation, system prompts, and model provider abstraction.
- [Strands Tools: Building Custom AI Agents with Python (AWS Developers)](https://www.youtube.com/watch?v=EGhIZCfOvG4) — Optional preview before Lesson 02 on adding built-in and custom Python tools.

Next: [your first tools: Git-backed diff review](02-diff-review.md).