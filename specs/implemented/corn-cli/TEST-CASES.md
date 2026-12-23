# Test cases: corn-cli

The test that proves a case starts its docstring with the ID. `TC-REAL` cases
run with the real tools (`make e2e`); the others with stand-ins (`make test`).

## TC-CLI: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-CLI-001 | Help lists every command |
| TC-CLI-002 | No command: help, exit 2 |
| TC-CLI-003 | A typo gets a suggestion, exit 2 |
| TC-CLI-004 | `--version` |

## TC-PKG: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-PKG-001 | Package commands reach cobpkg with arguments and exit status unchanged |
| TC-PKG-002 | cobpkg gets corn's cutlass |
| TC-PKG-003 | A package that pins cutlass keeps its own |
| TC-PKG-004 | `new` adds a program and a suite |
| TC-PKG-005 | `new --lib` adds nothing |
| TC-PKG-006 | `new` stops when cobpkg refuses |

## TC-FILE: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-FILE-001 | `run` passes arguments and the exit status, and leaves nothing behind |
| TC-FILE-002 | `build` writes the program beside the source |
| TC-FILE-003 | Free and fixed format are told apart |
| TC-FILE-004 | Only the known cobc noise is dropped |
| TC-FILE-005 | A missing file is named |

## TC-LINT: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-LINT-001 | Every program of the package, and nothing else |
| TC-LINT-002 | The tools' findings share one format and order |
| TC-LINT-003 | Warnings fail only when strict |
| TC-LINT-004 | Unused fields in a record are notes |
| TC-LINT-005 | A program that doesn't compile stops there |
| TC-LINT-006 | A compiler failure without a line is still an error |
| TC-LINT-007 | A linter that couldn't look, or died, is reported |
| TC-LINT-008 | Skip a tool or one check |
| TC-LINT-009 | `--format json` |
| TC-LINT-010 | GitHub annotations, escaped |
| TC-LINT-011 | A copybook's finding is listed once |
| TC-LINT-012 | The package's copybooks and flags reach the tools |

## TC-COVER: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-COVER-001 | Every suite, then one report |
| TC-COVER-002 | The minimum from the command line or the manifest |
| TC-COVER-003 | A failing suite fails, and the report still appears |
| TC-COVER-004 | Nothing recorded is a failure with a reason |
| TC-COVER-005 | One program, with input and arguments |
| TC-COVER-006 | No suites: says what to do |

## TC-DEBUG: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-DEBUG-001 | Records, then opens the debugger |
| TC-DEBUG-002 | Copybook directories reach cobol2rust |
| TC-DEBUG-003 | `who` records once, and again after an edit to a copybook |
| TC-DEBUG-004 | A failed recording never answers from an old one |
| TC-DEBUG-005 | Which program: a name, the only one, or an error |

## TC-CI: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-CI-001 | lint, test and cover pass |
| TC-CI-002 | One failure doesn't hide the rest |
| TC-CI-003 | Coverage left out says why |
| TC-CI-004 | Needs a package |
| TC-CI-005 | Unknown or mistyped settings are errors |

## TC-TOOL: `tests/unit/test_corn.py`

| ID | Case |
|---|---|
| TC-TOOL-001 | Fetched once, at the pinned commit |
| TC-TOOL-002 | A commit that doesn't exist leaves nothing behind |
| TC-TOOL-003 | A failed build is tried again |
| TC-TOOL-004 | Missing programs are named before anything is fetched |
| TC-TOOL-005 | Your own checkout of a tool |
| TC-TOOL-006 | `corn tool` runs any of them |
| TC-TOOL-007 | `doctor` |
| TC-TOOL-008 | `setup` says what isn't ready |
| TC-TOOL-009 | `setup --system` picks the package manager |
| TC-TOOL-010 | Every pin is a full commit |
| TC-TOOL-011 | `layout` |

## TC-INST: `tests/unit/test_install.py`

| ID | Case |
|---|---|
| TC-INST-001 | Installs a working command, and mentions PATH only if needed |
| TC-INST-002 | A bad download keeps the old command |
| TC-INST-003 | An old Python is refused |

## TC-REAL: `tests/e2e/test_real_tools.py`

| ID | Case |
|---|---|
| TC-REAL-001 | A new package passes `corn ci --strict` as it is |
| TC-REAL-002 | popcorn passes `corn ci`, 11 of 21 lines covered, reports written |
| TC-REAL-003 | Breaking the discount fails its test |
| TC-REAL-004 | `burnt`: exactly one error and one warning |
| TC-REAL-005 | cobc's real warnings and errors are read |
| TC-REAL-006 | `who` finds the refund; `bytes` shows the record |
| TC-REAL-007 | The debugger goes forwards and backwards |
| TC-REAL-008 | run, build and cover on a loose file |
| TC-REAL-009 | `layout` offsets, `prune --apply` |
| TC-REAL-010 | A dependency: tree, run and lint with its copybooks |
