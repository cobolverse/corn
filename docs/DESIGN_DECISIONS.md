# Design decisions

Short architecture decision records. Newest last; never rewrite an accepted
one, supersede it.

## ADR-001: Make is the only interface

**Status:** accepted, 2026-12-20

Every action a person, an agent or CI takes is a `make` target, listed in
`project.yaml: commands`. CI runs the same targets. An agent never has to work
out how to build or test, and "passes locally" means "passes in CI".
Alternatives: `just` (one more tool to install), per-language commands (every
repository different).

## ADR-002: Facts in project.yaml, checked against the code

**Status:** accepted, 2026-12-20

Architecture, commands, thresholds and protected paths live in one YAML file
with a JSON Schema. The checks read it, so it can't drift from the code
without CI failing. Prose docs explain; they are not the source of truth.

## ADR-003: Mutation testing is a required check

**Status:** accepted, 2026-12-20

Coverage shows code ran; mutation testing shows the tests would notice it
being wrong, which is the question that matters for AI-written tests. No
mutation tool supports COBOL, so `tools/mutate.py` implements the common
operators (relational, arithmetic, logical, literal, statement deletion).
On the sample it found five real gaps the first tests missed.

## ADR-004: Vendor cutlass, fetch cobcov

**Status:** accepted, 2026-12-20

cutlass is one dependency-free Python file used by every test run, so it is
vendored with its commit recorded (offline, reproducible). cobcov needs Rust
and cobol2rust, so the coverage job installs it with its pinned GitHub Action
and local runs are optional.

## ADR-005: Stay in the portable COBOL subset in src/lib

**Status:** accepted, 2026-12-20

Coverage runs the code through cobol2rust, which doesn't support `COMP`
fields or class conditions yet. The library avoids both, so the same code runs
on GnuCOBOL and cobol2rust. Revisit when cobol2rust supports them.

## ADR-006: Agent instructions are not a security boundary

**Status:** accepted, 2026-12-20

`AGENTS.md` asks; CI, the ruleset, CODEOWNERS and hooks enforce. Every rule
that matters has an enforcing check named next to it, and the guard hook only
exists to make an agent stop and ask before CI would fail it anyway.

## ADR-007: One source for agent roles and skills

**Status:** accepted, 2026-12-20

Copilot reads `.github/agents/` and `.agents/skills/`; Claude Code reads
`.claude/`. `tools/sync_agents.py` generates the Claude copies, and
`make check-standard` fails if they're stale. No symlinks, which break on
Windows checkouts.

## ADR-008: GnuCOBOL 3.2 on Ubuntu 26.04

**Status:** accepted, 2026-12-20

The devcontainer and every CI job run Ubuntu 26.04, whose `gnucobol3`
package is GnuCOBOL 3.2. One plain `apt install gnucobol3` gives the same
compiler everywhere, with no PPA or source build, and 26.04 is the current
LTS (`ubuntu-latest` on GitHub). `make setup` refuses anything older than
3.2, and anything from the `gnucobol4` development snapshot.
