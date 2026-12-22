# Product

## What cob_template is for

Every new cobolverse repository starts from this template, so that any coding
agent (or person) who opens one finds the same things in the same places:
`AGENTS.md`, `project.yaml`, `make validate`, specs, skills, and CI that is the
final word on whether a change is correct.

Three goals, from the request that started it:

1. **Easy for an agent to understand.** Facts live in `project.yaml` and are
   checked against the code, so they can't drift. `AGENTS.md` is the
   onboarding; skills are the procedures.
2. **Hard for an agent to break.** Architecture rules, protected paths,
   warnings-as-errors, pinned actions and the ruleset on `main` are enforced
   by tools, not by asking nicely.
3. **Straightforward to prove a change correct.** One command (`make validate`)
   runs what CI runs. Tests trace to spec cases, mutation testing shows the
   tests would catch wrong code, and every agent writes a run report.

## The sample program

`cardchk` and `LUHNCHK` check Luhn (mod 10) check digits: card numbers, IMEIs,
account numbers. It is small enough to read in five minutes and real enough
that every check (architecture, mutation, property tests, coverage, evals) has
something true to say about it. Replace it when you make a repository.

## Who uses it

- People starting a new cobolverse repository.
- Coding agents working in any repository made from it.
- People comparing coding agents on the same tasks (`evals/`).

## Out of scope

Application frameworks, deployment, hosting. The template is about how a
repository is worked on, not what it runs.
