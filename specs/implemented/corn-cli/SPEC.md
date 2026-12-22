---
id: corn-cli
title: The corn command, which drives the cobolverse tools
status: implemented
owner: "@iladin"
approved_by: "@iladin"
interfaces: [corn]
---

# The corn command

`approved_by` records the request ("do the one cob command but call it corn",
2026-12-22). The details below are for review in the pull request that adds
them.

## Problem

Building, testing, measuring, linting and debugging COBOL with the cobolverse
tools takes nine checkouts, two Rust builds and knowing how each tool finds the
others. One command with one install should do it.

## Behaviour

### Everywhere

- Exit status: 0 when all is well, 1 when problems were found (a failed test, a
  lint error, coverage under the minimum), 2 for wrong usage or something that
  can't run. `corn run FILE` and `corn tool` exit as the program does, and
  128 + n if signal n killed it.
- Mistakes are reported as `corn: ...` on stderr, with what to do next.
- The project is the nearest directory, going up, with a `cobpkg.toml`. Without
  one, commands work on the files they're given or find in the current
  directory (not in `target`, `build`, `deps`, `node_modules` or hidden ones).
- `corn`, `corn help` list every command. An unknown command suggests the
  nearest one.

### Packages: `new`, `init`, `build`, `run`, `test`, `add`, `remove`, `update`, `fetch`, `tree`, `clean`

These go to cobpkg with their arguments unchanged. cobpkg uses corn's cutlass,
unless the package pins one under `[test]` or `$CUTLASS` is set. `corn new`
also writes a program and a suite, so that every other command works at once;
with `--lib` it leaves the package as cobpkg makes it.

### One file: `corn build FILE.cbl`, `corn run FILE.cbl [ARGS]`

Compiles with cobc in the format the file is written in, with `copy/`,
`copybooks/`, `cpy/` and the file's own directory for copybooks. `build` writes
the program next to the source; `run` leaves nothing behind. cobc's warning
that `_FORTIFY_SOURCE` is defined twice is dropped, and nothing else.

### `corn lint [PATHS] [--strict] [--skip CHECK] [--format text|json|github]`

Runs `cobc -Wall`, cobredef and cobprune on each program, and prints one list
sorted by file and line: `file:line: severity: message [tool/check]`. Errors
fail; with `--strict` or `lint-strict`, so do warnings. Unused storage at level
01 or 77 is a warning; an unused field in a record or condition name is a note.
If cobc finds an error, the other two don't run on that file. A finding in a
copybook is listed once. When a linter can't read a program, or cobprune meets
`COPY` or `REPLACE`, the list says `not checked by TOOL: why`. In GitHub
Actions the default format is annotations.

### `corn cover [SUITES | PROGRAM] [--min PCT] [--stdin FILE] [--add] [-- ARGS]`

Runs the suites (default: all in `tests/`) or one program under cobcov, then
reports as text and to `target/coverage/` as HTML, lcov and Cobertura. A failed
suite, coverage under the minimum (`--min`, or `cover-min`), or nothing
recorded is a failure. Each run starts from zero, unless `--add`.

### `corn ci [--strict] [--min PCT]`

lint, test (with `target/junit.xml`) and cover. All run, whatever fails, then a
summary names each. Coverage is left out, and the summary says why, when
there are no suites or `cover = false`. Needs a package.

### `corn debug [PROGRAM]`, `corn who PROGRAM FIELD`, `corn bytes PROGRAM FIELD`

`debug` records a run with cobrewind and opens it; `--record-only` stops there.
`who` and `bytes` use the last recording if it is newer than the program and
its copybooks, and record again if not. If recording fails there is no answer,
never one from an older run. PROGRAM is a file or a name in `bin/`, and may be
left out of `debug` when the package has one program.

### `corn layout`, `corn prune`, `corn tool NAME`

`cobls layout`, cobprune, and any tool, with their own arguments and output,
and with the tools it calls set up.

### `corn setup [--system]`, `corn doctor`

Each tool is fetched the first time it's needed, at exactly the commit in
`TOOLS`, and built once. If a program it needs is missing, corn says so before
fetching. A build that fails or stops is started again next time. `CORN_NAME`
uses your own checkout. `setup` fetches everything and lists what isn't
ready; `--system` first installs GnuCOBOL, git and Rust with apt, dnf or brew.
`doctor` changes nothing and fails if something is missing.

### Settings

`[corn]` in `cobpkg.toml`: `cover` (true/false), `cover-min` (number),
`lint-skip` (list), `lint-strict` (true/false). Any other name, or a wrong type,
is an error.

### The installer

`site/install.sh` puts `corn.py` in `~/.local/bin/corn` (`CORN_BIN` changes
where), without sudo. It refuses Python older than 3.11, and a bad download
never replaces a working corn.

## Compatibility

New. `experimental` until 1.0.

## Non-goals

Compiling, testing, linting or debugging in corn itself. Windows outside WSL.
