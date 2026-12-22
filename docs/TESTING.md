# Testing

Four kinds of tests, plus a check that the tests are any good.

| Kind | Where | Runs with | Proves |
|---|---|---|---|
| Unit | `tests/unit/*.cut` | `make unit` (cutlass) | each paragraph does what its spec case says |
| Property | `tests/property/` | `make property` | invariants hold over thousands of random inputs |
| Golden | `tests/golden/` | `make golden` | the program's exact output and exit status |
| Mutation | `src/lib/` | `make mutation` | the tests above fail when the code is wrong |

`make test` runs the first three; CI also runs mutation and coverage.

## Unit tests (cutlass)

[cutlass](https://github.com/cobolverse/cutlass) merges a `.cut` suite into
the program under test, so a test can `MOVE` into its data and `PERFORM` its
paragraphs directly:

```cobol
       TESTCASE "TC-LUHN-005 compute the check digit"
           MOVE "COMPUTE" TO LUHN-OP
           MOVE "7992739871" TO LUHN-NUMBER
           PERFORM DISPATCH-OP
           EXPECT LUHN-CHECK-DIGIT TO BE 3
```

Test titles start with the spec case ID. Tests build with `cobc -debug`, so an
out-of-range reference modification stops the test instead of reading a
neighbour's bytes. Results: `build/test-results/unit.xml` (JUnit).

## Property tests

`tests/property/LUHNPROP.cbl` generates random payloads with a seeded LCG and
checks four properties (spec cases `TC-LUHN-P1` to `P4`). 5,000 cases by
default; a failure prints `PROP_SEED`, and
`PROP_SEED=1234 PROP_CASES=1 make property` replays it.

## Golden tests

`NAME.in` goes to `build/cardchk` on stdin, in an empty directory; stdout must
equal `NAME.out` byte for byte and the exit status `NAME.rc`.
`tests/golden/cases.txt` lists which spec cases each proves.

## Mutation testing

`tools/mutate.py` makes one small change at a time to `src/lib/` (swap `<`
for `<=`, `ADD` for `SUBTRACT`, `AND` for `OR`, a literal off by one, delete
a statement), runs `make test-fast` on a scratch copy, and counts which
mutants the tests kill. The score must stay at or above
`quality.mutation.min_score` in `project.yaml`.

A survivor is a behaviour no test checks. Kill it with a test, or, if no
input could tell the mutant from the original, list it in
`tests/mutation/equivalent.txt` with the reason.

## Spec traceability

`make check-specs` fails if a case in an implemented spec has no test that
names it, or a test names a case no spec defines.

## Coverage

`make coverage` (cobcov) reports line, branch and paragraph coverage and fails
under `quality.coverage.min_lines`. Coverage is a floor, not the goal:
mutation testing is the stronger check.

## Rules

- Every bug fix comes with a test that failed before the fix.
- Never delete, skip or weaken a test to get green.
- Assert exact values.
