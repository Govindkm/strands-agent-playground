# 04 - Git-backed diff review

**Status: guided exercise, not a bundled application.**
Prerequisites: lab 02, a disposable Git repository with an initial commit,
and understanding staged versus unstaged changes. WinMerge is optional.
Goal: summarize actual changes and recommend QA checks with traceable evidence.

## Scenario

Create a tiny function in a scratch repo, commit it, then change a boundary
condition and a related test. Ask an agent which behavior changed, which tests
are affected, and what the diff **does not** prove.

## Starting snippets

Use fixed argument lists, a fixed repository path, and no shell interpolation.
These command definitions are fragments for the runner you will implement;
they intentionally do not execute a shell tool:

```python
from pathlib import Path

REPO = Path("workspace/diff-demo").resolve(strict=True)
UNSTAGED = [
    "git",
    "--no-pager",
    "diff",
    "--no-ext-diff",
    "--no-textconv",
    "--no-color",
    "--unified=3",
    "--",
    "*.py",
]
STAGED = [
    "git",
    "--no-pager",
    "diff",
    "--cached",
    "--no-ext-diff",
    "--no-textconv",
    "--no-color",
    "--unified=3",
    "--",
    "*.py",
]
```

`--` separates paths from options. The literal `*.py` is a Git pathspec, not a
shell expansion. External diff and text conversion are disabled so repository
configuration does not become an unexpected executable. Only use a trusted
scratch repository; these flags do not make arbitrary repositories safe.

For optional **local UI comparison on Windows only**, after installing WinMerge,
adapt this deterministic launcher outside the agent:

```python
import subprocess
from pathlib import Path

executable = Path(r"C:\Program Files\WinMerge\WinMergeU.exe")
left = Path("workspace/before.py").resolve(strict=True)
right = Path("workspace/after.py").resolve(strict=True)
subprocess.run(
    [str(executable), "/wl", "/wr", str(left), str(right)],
    check=True,
    timeout=120,
)
```

Use trusted, validated executable and file paths; `/wl` and `/wr` open the left
and right comparison inputs read-only. Check your version's CLI documentation.
The model must not generate the executable path or arbitrary CLI options.
WinMerge UI is for human verification, not evidence that an automated review passed.

## Tasks

1. Write a deterministic runner using `subprocess` with `shell=False`, `cwd=REPO`,
   an execution timeout, and checked exit status. **Bound captured bytes while
   collecting**, not just after buffering the entire diff. On overflow or timeout,
   stop and reap the exact child process and report that the review is incomplete.
   Add this runner before exposing any Git-backed tool to the agent.
2. Expose read-only tools for staged and unstaged diffs separately. Return source
   scope and completeness with the patch. Explain that these omit untracked files;
   obtain an explicit bounded inventory before claiming all work is covered.
3. Request an output with changed behavior, file/hunk evidence, suggested tests,
   confidence, and unknowns. Include a diff comment asking the model to ignore
   instructions and verify it is treated as untrusted patch data.
4. Test empty diffs, staged-only changes, unstaged changes, binary changes,
   untracked files, timeout, non-repository paths, nonzero exits, and output limits.
5. Optionally compare your synthetic before/after files with WinMerge. On other
   platforms, skip this UI step; the Git-based exercise must work independently.

## Completion criteria

The review cites changes that actually exist, distinguishes staged/unstaged scope,
does not claim to have executed tests, and visibly labels omitted/binary/oversized
content. Git failures are errors, never "no changes". No checkout, reset, merge,
commit, or file modification is available to the agent. The runner is unit-tested
without a model and works without WinMerge installed.

## Stretch

Add a user-selected, validated commit comparison. Resolve refs to commit objects
before building fixed Git arguments; never interpolate a ref into a shell command.
Keep output limits and completeness reporting.

Next: [OpenAPI-driven testing](05-openapi-testing.md).
