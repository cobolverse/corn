# Design: corn-cli

## Components

`command` (`corn.py`), `site` (`site/install.sh` and the page) and `tests`. The
command depends on neither.

## Interfaces

What corn relies on in each tool. `tests/e2e/` checks it with the real ones.

| Tool | corn uses |
|---|---|
| cobpkg | every subcommand; `metadata` JSON: `include_dirs`; `test --junit`; `$CUTLASS` |
| cobcov | `reset`, `cutlass`, `run`, `report`; `$COBCOV_DIR`, `$COBCOV_COBOL2RUST`, `$COBCOV_CUTLASS`; `*.cov.json` |
| cobrewind | `record -o`, `repl`, `who`, `bytes`; `NAME.trace`; `$COBREWIND_COBOL2RUST` |
| cobredef | `file:line:col: severity: message [code]`; exit 0 or 1 |
| cobprune | `--json`: `findings`, `notes` |
| cobls | `layout` |
| cobc | `-fsyntax-only -Wall`; `file:line: severity: message [-Wcode]` |

## Alternatives considered

`docs/DESIGN_DECISIONS.md`, ADR-001 to ADR-005.

## Risks

- **A tool changes under corn.** It can't: pins are commits. Moving one needs
  `make e2e`.
- **A tool fails and corn looks green.** TC-LINT-006, TC-LINT-007,
  TC-COVER-004 and TC-DEBUG-004 stage that.
- **cobol2rust rejects a program.** Coverage and debugging fail with an
  explanation, and nothing else is affected.
