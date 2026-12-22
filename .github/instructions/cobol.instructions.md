---
applyTo: "src/**/*.cbl,src/**/*.cob,src/**/*.cpy,tests/**/*.cbl"
---

# COBOL sources

- Fixed format: indicator in column 7, code in columns 8-72, nothing past 72.
  UPPERCASE COBOL words; lowercase only inside literals and comments.
- Start each program with the comment block: what it does, its component in
  `project.yaml`, its spec. Name the file after the `PROGRAM-ID`.
- `src/lib/` is pure: no DISPLAY, ACCEPT or file I/O, no CALL to `src/app/`
  (`make check-architecture` enforces both).
- No `GO TO`. Structured `PERFORM`, `EVALUATE`, scope terminators (`END-IF`).
- Keep to the portable subset: no `COMP`/`BINARY` and no class conditions in
  `src/lib/` (cobol2rust, which runs coverage, doesn't support them yet).
- Set every output field on every call.
- `make lint` compiles with `cobc -Wall -Werror`: warnings are errors.
