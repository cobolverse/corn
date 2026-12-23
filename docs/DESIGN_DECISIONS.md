# Design decisions

Short architecture decision records. Newest last; never rewrite an accepted
one, supersede it. The repository's own rules (make as the only interface,
facts in `project.yaml`, one source for agent roles) are
[cob_template's](https://github.com/cobolverse/cob_template/blob/main/docs/DESIGN_DECISIONS.md)
and apply here too.

## ADR-001: Drive the tools, don't reimplement them

**Status:** accepted, 2026-12-22

corn could have had its own test runner or its own warnings. It would then
have been the tenth tool, and the worst at each job. It only decides which tool
runs, on what, with which settings, and what the exit status means.

## ADR-002: One Python file, no dependencies

**Status:** accepted, 2026-12-22

Seven of the nine tools are Python, so Python is needed anyway. One file with
only the standard library can be installed with `curl`, read in one sitting,
and never conflicts with another package. Python 3.11 is the minimum because
that is where `tomllib` arrived. Alternatives: a Rust binary (needs a build or
a release per platform to run Python scripts), a pip package (virtual
environments, for a COBOL programmer).

## ADR-003: Pin every tool to a commit, and fetch on first use

**Status:** accepted, 2026-12-22

The tools release separately and some have no releases. A corn version names
one commit of each, and `make e2e` proves that set works. Fetching on first
use keeps `corn new` and `corn test` free of Rust. Alternatives: vendoring
(nine repositories in one), submodules (corn stops being one file), newest
`main` (a different corn every day).

## ADR-004: Coverage and debugging come from cobol2rust, and corn says so

**Status:** accepted, 2026-12-22

cobcov and cobrewind both work by compiling with cobol2rust, which accepts
less COBOL than cobc. corn doesn't hide that: the failure names the setting
that turns coverage off in `corn ci`, and lint, build and test never depend on
it.

## ADR-005: End-to-end tests with the real tools instead of mutation testing

**Status:** accepted, 2026-12-22

cob_template asks for mutation testing as a SHOULD (CARS-Q4), with a tool that
mutates COBOL. corn is Python glue, and its risk is a wrong assumption about a
tool, which a mutant can't show and a stand-in can't either. So the required
second gate is `make e2e`, with exact expectations on planted bugs. Adding
mutmut is still open.
