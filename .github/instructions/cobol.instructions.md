---
applyTo: "examples/**"
---

# COBOL examples

- Fixed format: indicator in column 7, code in columns 8-72, nothing past 72.
  UPPERCASE COBOL words; lowercase only inside literals and comments.
- Start each program with a comment that says what it does.
- Stay inside what cobol2rust compiles: coverage and debugging run through it.
- `examples/popcorn` must pass `corn ci`. `examples/burnt` is wrong on
  purpose; don't fix it.
- The end-to-end tests and the website use exact line numbers and output from
  these programs. Run `make e2e` after any change.
