# Product

## The problem

The cobolverse has a package manager, a test framework, a coverage tool, two
linters, a time-travel debugger, a language server and a program shrinker. Each
is good at its job and lives in its own repository, with its own language, build
and options. Using all of them meant nine checkouts, two Rust builds and
knowing which environment variable points cobcov at cobol2rust.

## What corn is for

One install and one command, so that a person with a COBOL program can go
from nothing to a checked, tested, measured and debuggable package in a few
minutes. In order of importance:

1. **It works the first time.** `corn setup --system` leaves nothing to do by
   hand, and `corn doctor` says what is missing and why it matters.
2. **It tells the truth.** A check that couldn't look at a program says so. A
   debugger never answers from an old recording.
3. **It stays out of the way.** The tools' own options and output come
   through. `corn tool NAME` runs any of them directly.

## Who uses it

- People writing COBOL with GnuCOBOL, on their own computer.
- CI, through `corn ci` and the GitHub Action.
- Coding agents, which get one command to learn and one list of findings
  (`corn lint --format json`).

## Out of scope

Compiling, testing, linting or debugging in corn itself: improvements go into
the tool that does the job. IBM and Micro Focus compilers. An editor.
