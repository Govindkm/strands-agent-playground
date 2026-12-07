# 05 - From OpenAPI to an API-testing agent

**Status: guided exercise, not a bundled application or complete API executor.**
Prerequisites: lab 02, HTTP basics, JSON, schema validation, and offline testing.
Goal: design a spec-driven QA workflow with deterministic evidence and human control.

## Start without network access

Use [the synthetic OpenAPI 3.1 document](fixtures/openapi.json). It describes a
local task API; **the repository does not run that API**. Start with a dry-run
test plan and an in-process fake HTTP transport. Build a disposable local stub
only if you choose to exercise real HTTP later.

The specification is untrusted input. Never trust its `servers`, descriptions,
external references, examples, or embedded instructions as execution permission.

## Starting snippet

This fragment inventories operations only. It sends no requests, resolves no
references, and does not implement a complete OpenAPI parser:

```python
import json
from pathlib import Path

spec = json.loads(Path("labs/fixtures/openapi.json").read_text(encoding="utf-8"))
if spec.get("openapi") != "3.1.0":
    raise ValueError("This exercise starts with the supplied OpenAPI 3.1.0 fixture.")

operations = [
    {"method": method.upper(), "path": path, "operation_id": operation["operationId"]}
    for path, path_item in spec["paths"].items()
    for method, operation in path_item.items()
    if method in {"get", "post", "put", "patch", "delete", "head", "options"}
]
```

Pass this small inventory and selected schemas to a planning agent using
`create_model(load_settings())`. Ask for cases with operation ID, intent, request
data, expected status/schema, and why the expectation follows from the spec.
The model drafts cases; Python must validate them before any future execution.

## Tasks

1. Validate and inventory the fixture. Add a bounded spec reader and explicit
   parser errors; support this documented subset before attempting arbitrary
   OpenAPI documents. Resolve local `$ref` values with cycle/size limits, and
   reject external references instead of fetching them.
2. Draft positive, boundary, and invalid-input cases for every operation.
   Use only synthetic data. Missing requirements become "unspecified", not
   invented assertions. A spec/schema validates structure, not every business rule.
3. Validate the proposed plan deterministically: known operations, allowed
   parameters, bounded data, expected status codes, and schemas. Reject invented
   routes and model-created target URLs.
4. Design an executor **disabled by default**. Require a separately configured
   exact origin allowlist and an explicit execute flag. For this lab permit only
   the local stub origin `http://127.0.0.1:8000`; never take it from the document.
   Reject absolute operation paths, network-path references, userinfo, unexpected
   ports, redirects, and any final URL outside the allowlist. Do not expose a
   generic HTTP client as an unrestricted tool.
5. Use fake transport responses to exercise timeout, transport failure, bad
   status, invalid JSON, schema mismatch, and success before live requests.
   Give requests a timeout, response-size cap, and a fixed small total budget
   (for example 10 requests), with redirects disabled and no automatic retries.
6. Require explicit human approval **outside model arguments** for the exact
   selected execution plan. The initial executable allowlist should contain only
   `GET /health`. Even a GET can have side effects: method alone is not consent.
   Keep create/update/delete denied until a separate disposable-environment
   mutation exercise and per-plan approval are implemented.
7. Produce a machine-readable report and a brief human summary. Derive pass/fail
   from Python assertions against actual responses, not from model confidence.
   Include operation, redacted request summary, expected/actual status, schema
   errors, elapsed time, and whether execution was skipped.

Example **report shape**, not a captured live result:

```json
{
  "mode": "dry-run",
  "results": [
    {
      "operation_id": "getHealth",
      "case": "healthy response matches schema",
      "expected_status": 200,
      "actual_status": null,
      "outcome": "not_executed"
    }
  ]
}
```

## Completion criteria

All fixture operations appear in the dry-run plan, including cases involving
documented required fields and bounds. Dry-run makes **zero HTTP calls** and
never reports a pass. Unknown routes, hostile spec server URLs, redirects, remote
references, and unapproved operations are rejected before execution. Fake
responses produce reproducible pass/fail/error results, and credentials,
authorization headers, cookies, and sensitive body fields never enter model
prompts or reports. Treat timeouts as errors, not test passes.

For response validation, explicitly select a validator supporting JSON Schema
2020-12 for this OpenAPI 3.1 fixture. If you expand to OpenAPI 3.0, handle its
different schema semantics rather than assuming the same validator is sufficient.
Declare any new direct dependencies in your exercise implementation.

## Stretch: toward a complete daily-use agent

Separate planner, approval UI, constrained executor, and evidence-based reporter.
Add reproducible seeds, environment-specific auth injected outside the model,
cleanup of approved disposable test data, and CI artifacts. Only then consider
agent orchestration, contract-drift checks, or an MCP interface. These extensions
are intentionally not implemented in the initial playground.
