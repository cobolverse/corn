# Architecture

`project.yaml` is the source of truth, `docs/architecture.mmd` is generated
from it, and `make check-architecture` compares both with the imports.

## Components

| Component | Path | Rule |
|---|---|---|
| command | `corn.py` | imports nothing outside the standard library, and nothing else here |
| site | `site/` | may import `corn` for its command and tool lists |
| tests | `tests/` | may import `corn` |

`corn.py` is one file because installing it means downloading it.

## How a command runs

```text
corn cover
  find_project()     walks up to cobpkg.toml, reads [corn] settings
  ensure("cobcov")   its needs (rustc) and uses (cobol2rust, cutlass) first
  tool_env()         COBCOV_COBOL2RUST, COBCOV_CUTLASS: the pinned copies
  call("cobcov")     once per suite, then the report
  exit status        0 fine, 1 problems, 2 can't run
```

## The tools

`TOOLS` in `corn.py` lists each tool's commit, entry point, build command, the
programs it needs (`cobc`, `rustc`, `cargo`) and the other tools it uses.
`ensure(name)`:

1. says which programs are missing before fetching anything;
2. does the same for the tools it uses;
3. returns your own checkout if `CORN_<NAME>` names one;
4. otherwise, under a lock, fetches exactly the pinned commit into
   `~/.corn/tools/<name>-<commit>` and builds it. `.corn-ready` is written last,
   so a build that stopped halfway is done again.

Git names a commit by the hash of its content, so a fetched tool is the one
that was tested, or the fetch fails. Two repositories (cutlass and cobprune)
use SHA-256; the length of the pin says which format to ask for.

## How the tools find each other and the copybooks

- cobpkg finds cutlass through `$CUTLASS`, unless the package pins its own.
- cobcov and cobrewind get cobol2rust and cutlass in their own variables.
- In a package, `cobpkg metadata` gives the copybook directories, including
  the dependencies'. For loose files they are `copy/`, `copybooks/` and
  `cpy/`. corn passes them to every tool.

## Lint

Each linter becomes a list of `Finding` (file, line, severity, message, tool,
code) and `Skip` (file, tool, why). cobc runs first, and if it finds an error
the others don't run on that file. A finding in a copybook that many programs
use is reported once. The list prints as text, JSON, or GitHub annotations.

## Debugging

cobrewind records a run in `target/debug/`. `corn who` and `corn bytes` reuse
the recording while it is newer than the program and its copybooks, and
delete it before making a new one, so a failed recording can't answer with old
values.
