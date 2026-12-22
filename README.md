# cob_template

**The cobolverse repository template: easy for an AI to understand, hard for
an AI to break, and straightforward for an AI to prove its changes correct.**

[![CI](https://github.com/cobolverse/cob_template/actions/workflows/ci.yml/badge.svg)](https://github.com/cobolverse/cob_template/actions/workflows/ci.yml)
[![Security](https://github.com/cobolverse/cob_template/actions/workflows/security.yml/badge.svg)](https://github.com/cobolverse/cob_template/actions/workflows/security.yml)

An agent that clones a repository made from this template can, without anyone
explaining anything:

1. understand what it does and how it fits together (`AGENTS.md`, `project.yaml`);
2. set up its environment (`.devcontainer/`, `make setup`);
3. find a task and the rules for it (`specs/`, `.agents/skills/`);
4. implement and test it, and prove the tests mean something (`make validate`, `make mutation`);
5. open a reviewable PR with a record of what it did (`make report`).

And it can't quietly break the rules on the way, because the rules that
matter are enforced by CI, the ruleset on `main`, CODEOWNERS and hooks, not
only written down.

## Make a new repository from this template

```sh
gh repo create cobolverse/<name> --template cobolverse/cob_template --public --clone
cd <name>
scripts/init-project.sh <name> "One line about it"
make setup && make validate
scripts/apply-ruleset.sh cobolverse/<name>
```

Then replace the Luhn sample with your project, following
[`.agents/skills/new-repo-from-template`](.agents/skills/new-repo-from-template/SKILL.md).
Ask your agent to do it: that skill is written for it.

## What's in it

| Principle | What implements it |
|---|---|
| **Machine-readable project knowledge** | [`project.yaml`](project.yaml) (components, allowed dependencies, constraints, commands, thresholds, protected and generated paths) with a [JSON Schema](schemas/project.schema.json); `make check-architecture` checks every COPY and CALL against it; [`docs/architecture.mmd`](docs/architecture.mmd) is generated from it |
| **Standard agent instructions and capabilities** | [`AGENTS.md`](AGENTS.md); [`CLAUDE.md`](CLAUDE.md) and [Copilot instructions](.github/copilot-instructions.md) that point at it; [path-specific instructions](.github/instructions/); nine [skills](.agents/skills/); four [roles](.github/agents/) (architect, developer, tester, reviewer) generated for Claude Code too |
| **Reproducible environments** | [devcontainer](.devcontainer/) with the whole toolchain pinned; `make setup`; [`.mise.toml`](.mise.toml); [cutlass](third_party/cutlass/VENDORED.md) vendored so tests run offline |
| **Automated quality enforcement** | `make validate`: format, COBOL lint with `cobc -Werror`, architecture, spec traceability, the standard, the checks' own tests, build, unit + property + golden tests; [mutation testing](tools/mutate.py); [coverage](scripts/coverage.sh); pre-commit |
| **Explicit security boundaries** | [ruleset](.github/rulesets/main.json); [CODEOWNERS](.github/CODEOWNERS); protected paths needing a maintainer's label; [Claude Code settings and guard hook](.claude/); gitleaks, semgrep, trivy, zizmor, dependency review; actions pinned to SHAs; SBOM and SLSA provenance on [releases](.github/workflows/release.yml) |
| **Continuous verification of agent changes** | CI as the authority; [agent run reports](docs/OBSERVABILITY.md) validated on every PR; an [agent eval suite](docs/AGENT-EVALS.md) with hidden tests, self-checked in CI |

All of it is summed up as a language-independent standard,
[**STANDARD.md**](STANDARD.md) (the cobolverse AI Repository Standard), that
`make check-standard` enforces from [`standard.yaml`](standard.yaml).

## Commands

```text
make setup          check the toolchain, install what's missing
make build          compile build/cardchk (cobc -Wall -Werror)
make test           unit (cutlass), property (5,000 random cases), golden
make lint           COBOL lint, compiler warnings, project.yaml, workflows, shellcheck
make validate       everything CI requires, in CI's order
make mutation       do the tests catch wrong code?
make coverage       line/branch/paragraph coverage (cobcov)
make report         write an agent run report
make help           all of them
```

## The sample: Luhn check digits

So that every check has something real to check, the template ships a small
program: `LUHNCHK` validates and computes Luhn (mod 10) check digits, and
`cardchk` checks numbers from stdin.

```console
$ printf '4539148803436467\n4539148803436468\n+ 7992739871\n12a4\n' | build/cardchk
VALID    4539148803436467
INVALID  4539148803436468
CHECK    79927398713
ERROR    not a number: 12a4
TOTAL 000004 VALID 000002 INVALID 000001 ERROR 000001
```

Its numbers, from `make test`, `make mutation` and `make coverage`: 13 unit
tests, 4 properties over 5,000 random cases, 2 golden tests; mutation score
100% (92 mutants killed, 2 equivalent); line coverage 95.9%. Mutation testing
found five gaps in the first version of the tests, which are now cases
`TC-LUHN-008` and `TC-LUHN-013`.

## Layout

```text
AGENTS.md  CLAUDE.md  project.yaml  standard.yaml  STANDARD.md
src/{copy,lib,app}/          the sample program
tests/{unit,property,golden,mutation}/
specs/{_template,proposed,implemented}/
docs/                        product, architecture, decisions, development, testing, glossary, evals, observability
tools/                       the checks (Python) and their tests
scripts/                     shell behind the make targets
evals/tasks/                 agent evaluation tasks
agent-runs/                  agent run reports
.agents/skills/  .github/agents/  .github/instructions/  .claude/
.github/{workflows,rulesets,ISSUE_TEMPLATE}/  .devcontainer/
third_party/cutlass/
```

## Part of cobolverse

Uses [cutlass](https://github.com/cobolverse/cutlass) for unit tests and
[cobcov](https://github.com/cobolverse/cobcov) (with
[cobol2rust](https://github.com/cobolverse/cobol2rust) and
[cobfront](https://github.com/cobolverse/cobfront)) for coverage. More at
[cobolverse.github.io](https://cobolverse.github.io).

## License

[MIT](LICENSE).
