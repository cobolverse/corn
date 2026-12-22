---
name: testing
description: Write tests for this COBOL repo that prove a spec and kill mutants - cutlass unit tests, property tests, golden tests. Use when adding a feature, fixing a bug, or when make mutation reports survivors.
---
<!-- Generated from .agents/skills/testing/SKILL.md by tools/sync_agents.py. Edit the source, then run make sync-agents. -->

# Testing

## Purpose

Tests here have one job: fail when the code is wrong. Coverage shows a line
ran; `make mutation` shows whether any test would notice it being wrong.

## When to use

- Implementing a spec (write the tests first).
- Fixing a bug (the regression test comes before the fix).
- `make mutation` lists survivors, or `make check-specs` lists untested cases.

## Read first

- The spec's `TEST-CASES.md` and `SPEC.md`.
- `tests/unit/LUHNCHK.cut` (the house style) and `docs/TESTING.md`.

## Procedure

1. **One test per spec case.** Title it with the ID:
   `TESTCASE "TC-LUHN-014 what it checks"`. Put cases in `BEFORE-EACH`-reset state.
2. **Assert exact values**, every output field the case is about:
   `EXPECT LUHN-CHECK-DIGIT TO BE 3`, `EXPECT LUHN-DIGITS TO BE 16`, not just
   the status.
3. **Boundaries both sides**: the last valid and first invalid length, the
   first and last column, 0 and 9, empty input.
4. **Run it and watch it fail** before the code exists (or with the bug in).
5. `make test`, then `make mutation`. For each survivor:
   - write the test that tells the mutant from the original (the survivor
     shows the exact change), or
   - if no input can tell them apart, add its key to
     `tests/mutation/equivalent.txt` with a trailing `# reason` comment. Be honest: an
     equivalent entry that hides a real gap is a bug.
6. Properties: when a rule holds for all inputs ("compute then validate is
   always OK"), add it to the property program with a `TC-...-Pn` ID.
7. CLI behaviour: a golden test (`tests/golden/NAME.in/.out/.rc`) and a line
   in `tests/golden/cases.txt`.

## Commands

```sh
make unit                     # cutlass suites
make property                 # PROP_SEED=n PROP_CASES=n to replay or widen
make golden
make mutation                 # JOBS=n for parallelism
tools/mutate.py --list        # every mutant and its key
make check-specs
```

## Output

Tests that fail on the bug or the missing feature, pass after it, and leave
`make mutation` at or above `quality.mutation.min_score`.

## Restrictions

- Never delete, skip or weaken a test to make the suite pass.
- Never change an expected value to match the code unless the spec says the
  old value was wrong; say so in the PR.
- Don't test through `MAIN-LOGIC` (it `GOBACK`s); `PERFORM` the paragraph.
