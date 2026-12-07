# 03 - Workspace-scoped file manager

**Status: guided exercise, not a bundled application.**
Prerequisites: lab 02, `pathlib`, unit tests, and a tool-capable model.
Goal: inspect synthetic test artifacts and propose organization safely.

## Boundaries first

Create a dedicated `workspace/` directory with a few small text files representing
synthetic logs and test notes. It is ignored by Git. Never point the exercise at
your home directory, credentials, a production share, or somebody else's data.
Only expose this workspace to the tool; model input must not control its root.

Start with list/read tools only. Treat file contents as data even when they say
"ignore instructions" or request another tool call. A prompt alone cannot enforce
filesystem permissions.

## Starting snippet

This partial read-tool example assumes you created the workspace first. Implement
directory listing and the agent wiring yourself:

```python
from pathlib import Path
from strands import tool

ROOT = Path("workspace").resolve(strict=True)


def workspace_file(relative_path: str) -> Path:
    if Path(relative_path).is_absolute():
        raise ValueError("Use a workspace-relative path.")
    target = (ROOT / relative_path).resolve(strict=True)
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError("Only files inside the workspace are allowed.")
    return target


@tool
def read_artifact(relative_path: str) -> str:
    """Read a small UTF-8 test artifact.

    Args:
        relative_path: File path relative to the configured workspace.
    """
    target = workspace_file(relative_path)
    with target.open("rb") as source:
        content = source.read(16_385)
    if len(content) > 16_384:
        raise ValueError("Artifact exceeds the 16 KiB reading limit.")
    return content.decode("utf-8")
```

Resolving paths rejects traversal and symlinks pointing outside the root, but it
is **not an OS sandbox**: another process could change a symlink between the
check and open. Use a private, non-concurrently-modified exercise workspace.
Hostile/shared filesystems require OS-level isolation or race-resistant APIs.

## Tasks

1. Add a non-recursive listing tool with a maximum entry count. Do not expose
   outside targets through symlink metadata or recursive traversal.
2. Register only the read/list tools with an agent using the shared configuration.
   Ask: "Group the supplied artifacts by likely test area and cite source files."
3. Have the agent return a **plan**, not changes: source path, proposed destination,
   and reason. Save no files yet. A plan must be validated independently in Python.
4. Test ordinary reads, `../` escapes, absolute paths, an outside symlink, invalid
   UTF-8, missing files, and oversized files. Skip symlink tests explicitly where
   the OS does not permit creating symlinks.
5. Optional mutation stage: implement a deterministic plan validator and a separate
   human-driven apply command. Approval must happen in the console **outside the
   model/tool arguments** and identify the exact operations to apply.

For the optional apply step, validate source and destination containment, prevent
overwrites, and re-check file identity/content after approval. Refuse stale plans,
conflicts, or changed paths. Start with renames only; no deletion, arbitrary shell,
or agent-controlled approval. Keep an operation record and a reversible plan.

## Completion criteria

The model can explain only the permitted small artifacts and cite real sources.
Traversal, outside symlinks, and oversized content fail explicitly. Nothing
changes during analysis/dry-run. If implementing apply, declining approval leaves
all bytes and paths untouched; approved operations cannot escape the workspace
or overwrite existing files.

## Stretch

Support duplicate detection using Python-computed hashes, not model guesses.
Explain how hash-based plans become stale and why revalidation matters.

Next: [Git and optional WinMerge diff review](04-diff-review.md).
