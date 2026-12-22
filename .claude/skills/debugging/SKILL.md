---
name: debugging
description: Find the cause of a bug in this COBOL repo, reproduce it as a failing test, fix it, and prove the fix. Use for wrong output, a failing test, an abend, or a bug report.
---
<!-- Generated from .agents/skills/debugging/SKILL.md by tools/sync_agents.py. Edit the source, then run make sync-agents. -->

# Debugging

## Purpose

Turn a symptom into a failing test, then a fix that the test proves.

## When to use

A bug report, a failing CI job, a property test failure with a seed, an
abend (`libcob: error: ...`).

## Read first

- The spec for the behaviour (`specs/implemented/`): what *should* happen.
- `docs/GLOSSARY.md` for COBOL terms in error messages.

## Procedure

1. **Reproduce.** Get the smallest input that shows it:
   `echo "4539148803436467" | build/cardchk`, or the seed from a property
   failure: `PROP_SEED=1234 make property`.
2. **Decide what's right** from the spec, not from the code. If the spec is
   silent, stop and ask the person.
3. **Write the failing test first**: a cutlass `TESTCASE` with the spec case
   ID (add a new `TC-` row to `TEST-CASES.md` if it's an unlisted case).
   Run it, watch it fail for the reason you expect.
4. **Find the cause.** Useful here:
   - `cobc -x -debug` (the tests already use it): subscript and reference
     modification checks abend at the faulty statement instead of reading a
     neighbour's bytes.
   - `cobc -x -ftrace -ftraceall` and `COB_SET_TRACE=Y`: print each paragraph
     and statement as it runs.
   - `python3 third_party/cutlass/cutlass.py tests/unit --emit`: the merged
     test program, to see exactly what ran.
   - Look for: PIC sizes that truncate (`PIC 9` holds 0-9), unsigned fields
     going negative, outputs not reset between calls, off-by-one in
     reference modification (1-based).
5. **Fix the cause**, not the symptom. Smallest change that does it.
6. `make validate`, `make mutation`.

## Output

A PR with the failing-then-passing test, the fix, the cause in one sentence
in the PR description, and a `CHANGELOG.md` "Fixed" line.

## Restrictions

- No fix without a test that failed before it.
- Don't change expected values in existing tests to fit the bug.
- If the "bug" is the spec being wrong, that's a spec change: ask first.
