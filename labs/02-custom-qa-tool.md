# 02 - A deterministic QA tool

**Status: guided exercise, not a bundled application.**
Prerequisites: lab 01, basic Python functions, and a model that supports Strands
tool calling. Goal: let an agent obtain facts from code rather than invent counts.

## Scenario

A QA engineer pastes synthetic test statuses and asks for a summary. Let Python
count the outcomes; let the model explain them. Do not parse arbitrary Python,
evaluate user expressions, or execute a test runner.

## Starting snippet

This is the tool fragment, not a full agent application:

```python
from collections import Counter
from strands import tool


@tool
def summarize_statuses(statuses: list[str]) -> dict[str, int]:
    """Count test outcomes.

    Args:
        statuses: Up to 1000 outcomes: passed, failed, or skipped.
    """
    if not statuses or len(statuses) > 1000:
        raise ValueError("Provide between 1 and 1000 outcomes.")
    if any(status not in {"passed", "failed", "skipped"} for status in statuses):
        raise ValueError("Outcomes must be passed, failed, or skipped.")
    return dict(Counter(statuses))
```

Types and the docstring describe the tool schema. Validation inside Python is
still necessary: model-provided arguments are untrusted.

Registration pattern to adapt in your own exercise module:

```python
from strands import Agent
from strands_playground.config import create_model, load_settings

agent = Agent(
    model=create_model(load_settings()),
    tools=[summarize_statuses],
    system_prompt=(
        "Use summarize_statuses for outcome counts. "
        "Report only the supplied results; do not claim to have run tests."
    ),
)
```

## Tasks

1. Create your own exercise module and combine the fragments above.
2. Ask: `Summarize these supplied outcomes using the tool:
   ["passed", "failed", "passed", "skipped"].`
3. Inspect the tool call and compare its output with the model's prose. Explain
   the sequence: prompt -> model requests tool -> Python runs -> result -> answer.
4. Test the Python tool directly without a model: ordinary data, unknown status,
   empty list, and input above the limit. Errors must be explicit, not zero totals.
5. Add a deterministic failure-rate calculation. Define whether skipped tests
   belong in the denominator before implementing it; label the result accordingly.

## Completion criteria

The supplied example produces counts `passed=2`, `failed=1`, `skipped=1`.
Invalid inputs fail before producing totals. The assistant does not claim that
the statuses came from a real test execution. Deterministic tests remain offline;
tool selection by a real LLM is a separate, optional smoke check.

If the model does not call tools, verify model capability and SDK/provider
compatibility. Do not substitute invented output to make the demo appear to pass.

## Stretch

Add a bounded parser for a small synthetic JUnit report. Avoid external entity
resolution and unrestricted file access; return counts plus the source name.
Compare tool accuracy with asking a model to count a large report unaided.

Next: [a workspace-scoped file manager](03-file-manager.md).
