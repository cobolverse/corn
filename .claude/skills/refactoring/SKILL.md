---
name: refactoring
description: Change the structure of COBOL code in this repo without changing behaviour, proven by unchanged tests and mutation score. Use for renames, splitting paragraphs, moving code between components.
---
<!-- Generated from .agents/skills/refactoring/SKILL.md by tools/sync_agents.py. Edit the source, then run make sync-agents. -->

# Refactoring

## Purpose

Better structure, identical behaviour, and proof of both.

## When to use

Renaming, extracting paragraphs, simplifying conditions, moving code into
`src/lib/` from `src/app/`.

## Procedure

1. `make validate` and `make mutation` on the starting point; save the
   mutation score (`build/mutation.json`).
2. Make one structural change at a time. **Don't touch tests** in the same
   commit: the tests are the proof, and changing them breaks the proof.
3. After each step: `make test`.
4. Moving code between components: check `project.yaml` allows the resulting
   dependencies (`make check-architecture`). If not, it's an architecture
   change: spec first.
5. At the end: `make validate`, `make mutation` (score must not drop; mutant
   keys in `tests/mutation/equivalent.txt` include paragraph names, so update
   them if you renamed a paragraph), `make docs`.

## Output

A PR titled `refactor(...)`, with no test changes, the mutation score before
and after, and a one-line reason for the change.

## Restrictions

No behaviour change, however small; that's a separate PR with a spec or a bug.
No change to a `stable` interface's record layout.
