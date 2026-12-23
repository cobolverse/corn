# Development

## Get a working environment

**Devcontainer (recommended).** Open the repository in VS Code with the Dev
Containers extension, or in a GitHub Codespace. It has GnuCOBOL, Rust, Python
with the checks' modules, shellcheck, pre-commit and gitleaks.

**Your own machine (Ubuntu/Debian/WSL).**

```sh
make setup                  # what the offline checks need
./corn.py setup --system    # GnuCOBOL, Rust and the nine tools, for make e2e
make validate               # should pass on a fresh clone
```

macOS: `brew install python make shellcheck`, `pip install pyyaml jsonschema`,
then `./corn.py setup --system`.

## The loop

```sh
make test                     # stand-in tools, seconds
make e2e                      # the real tools, after changing corn.py
make validate                 # before every push
pre-commit install            # optional: style on every commit
```

`./corn.py` runs from the checkout. `CORN_HOME=/tmp/corn ./corn.py setup` tries
a clean install without touching yours.

## Changing a tool and corn together

```sh
export CORN_COBCOV=~/src/cobcov/cobcov.py
corn doctor                   # shows "yours" next to it
```

When the tool's change is merged, `make pins` moves the pins to each
repository's newest commit. Run `make e2e` and commit `corn.py`.

## The site

`make site` runs every command on `examples/` and writes `build/site`. Then
`python3 -m http.server -d build/site`.

## Branches, commits, PRs

- Work on a branch; `main` only changes through PRs (the ruleset enforces it).
- Conventional Commits for commit messages and PR titles (CI checks titles).
- Fill in the PR template. Agents attach their run report (`make report`).

## Releasing

`.agents/skills/release-management/SKILL.md`. A person pushes the tag.
