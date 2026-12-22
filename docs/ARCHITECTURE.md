# Architecture

The authoritative description is `project.yaml` (`architecture`), and
`make check-architecture` proves the code matches it on every PR. This page
explains it.

## Components

```mermaid
graph TD
    app["app<br/>src/app: CARDCHK"] --> lib["lib<br/>src/lib: LUHNCHK"]
    app --> copybooks["copybooks<br/>src/copy: LUHNREC"]
    lib --> copybooks
    tests["tests"] --> lib
    tests --> app
    tests --> copybooks
```

`docs/architecture.mmd` is the same graph generated from `project.yaml`
(`make docs`); the one above is written by hand for reading.

| Component | Path | Kind | Rule |
|---|---|---|---|
| copybooks | `src/copy` | record layouts | depend on nothing |
| lib | `src/lib` | subprograms | no I/O: no DISPLAY, ACCEPT, OPEN, READ, WRITE, STOP RUN |
| app | `src/app` | main programs | all I/O lives here |
| tests | `tests` | tests | may use anything |

## How dependencies are found

`tools/check_architecture.py` reads every COBOL source, strips comments and
literals, and records each `COPY name` (an edge to the component owning
`name.cpy`) and each `CALL "NAME"` (an edge to the component with that
`PROGRAM-ID`). An edge `project.yaml` doesn't declare, a constraint broken
(`lib` may not depend on `app`; copybooks depend on nothing; no cycles; no
`GO TO`), or a forbidden statement fails the check with the file and line.

## Data flow

```text
stdin --> CARDCHK (app) --LUHN-REC--> LUHNCHK (lib) --LUHN-REC--> CARDCHK --> stdout
```

`LUHN-REC` (`src/copy/LUHNREC.cpy`) is the only interface between them: an op
code and a number in, a status, a digit count and a check digit out.

## Why this shape

See `docs/DESIGN_DECISIONS.md`. In short: pure subprograms behind copybook
records can be unit tested (cutlass), property tested, mutation tested and
called from any program; I/O at the edge keeps it that way.

## Changing the architecture

A new component or dependency is a design decision: write a spec
(`.agents/skills/spec-writing`), get it approved, then change `project.yaml`
and the code in the same PR. `project.yaml` is a protected path.
