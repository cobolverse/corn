# Implementation: corn-cli

- **Code:** `corn.py`, `site/install.sh`, `action.yml`
- **Tests:** `tests/unit/` and `tests/e2e/`; each names its case
- **End to end:** `make e2e`, 10 tests with GnuCOBOL 3.2 and Rust 1.93
- **Deviations from the spec:** none; the spec was written with the code
- **Follow-ups:**
  - cobredef can't read copybooks with `COPY x OF lib` when the program has the
    same name ([cobfront#10](https://github.com/cobolverse/cobfront/issues/10)),
    or some edited pictures
    ([cobfront#11](https://github.com/cobolverse/cobfront/issues/11)), so
    `corn lint` reports those programs as not checked by it.
  - cobol2rust rejects `PIC -(5)9.99`
    ([cobol2rust#34](https://github.com/cobolverse/cobol2rust/issues/34)).
  - The GitHub Action has no test on a program with a dependency.
