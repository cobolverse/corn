---
applyTo: "tests/**"
---

# Tests

- Unit tests are cutlass suites (`tests/unit/*.cut`): `TESTCASE "TC-XXX-nnn ..."`,
  `EXPECT`, `BEFORE-EACH`. Tests can `PERFORM` the program's paragraphs.
- Name the spec case in the test title (`TC-LUHN-007 ...`). `make check-specs`
  fails if a case in an implemented spec has no test, or a test names a case
  no spec defines.
- A test is good when it kills mutants: run `make mutation` and read the
  survivors. Assert the exact value, not just "something changed".
- Property tests print their seed on failure; replay with `PROP_SEED=n make property`.
- Golden tests: `NAME.in`, `NAME.out` (exact bytes), `NAME.rc`; list the cases
  they prove in `tests/golden/cases.txt`.
- Never delete, skip or loosen a test to get green. If a test is wrong, fix it
  and explain why in the PR.
