---
name: debugging
description: Find the cause of a bug in corn, reproduce it as a failing test, fix it, and prove the fix. Use for wrong output, a failing test, a tool that breaks under corn, or a bug report.
---
<!-- Generated from .agents/skills/debugging/SKILL.md by tools/sync_agents.py. Edit the source, then run make sync-agents. -->

# Debugging

## Purpose

Turn a symptom into a failing test, then a fix that the test proves.

## Read first

- `specs/implemented/corn-cli/SPEC.md`: what *should* happen.
- `docs/ARCHITECTURE.md`: how corn finds and calls the tools.

## Procedure

1. **Reproduce** with the smallest program and `corn doctor`'s output.
2. **Whose bug is it?** Run the tool without corn, the same way:
   `corn tool cobcov ...`, or the entry point under `~/.corn/tools/`. If the
   tool is wrong on its own, open an issue in its repository with the program,
   what happened and what `cobc` does. corn may then only explain it better.
3. **Decide what's right** from the spec. If it's silent, ask the person.
4. **Write the failing test first** with the spec case ID (add a `TC-` row to
   `TEST-CASES.md` if it's an unlisted case), and watch it fail for the
   reason you expect.
5. **Fix the cause.** Usual suspects: an environment variable the tool didn't
   get (`tool_env`), copybook directories (`Project.includes`), the working
   directory, an exit status read as the wrong thing, output on the other
   stream.
6. `make validate`, `make e2e`.

## Output

A PR with the failing-then-passing test, the fix, the cause in one sentence
in the PR description, and a `CHANGELOG.md` "Fixed" line.

## Restrictions

- No fix without a test that failed before it.
- Don't change expected values in existing tests to fit the bug.
- If the "bug" is the spec being wrong, that's a spec change: ask first.
