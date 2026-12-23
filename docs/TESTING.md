# Testing

| Suite | Where | Run | Proves |
|---|---|---|---|
| Unit | `tests/unit/` | `make test` | corn calls the right tool the right way and reads its answer correctly |
| End to end | `tests/e2e/` | `make e2e` | the real tools, at the pinned commits, do what corn expects |
| Checks | `tools/tests/` | `make check-tools` | the repository's own checks catch planted violations |

CI requires all three. It also runs the GitHub Action on `examples/popcorn`.

## Unit tests

Each test gets an empty `CORN_HOME`, a scratch directory, and stand-in tools:
small scripts that record their arguments and environment and print what the
test says. That makes failures cheap to stage: a linter that crashes, a
commit that doesn't exist, a build that dies halfway. Fetching is tested with
real git against repositories made on the spot.

## End-to-end tests

A stand-in only knows what its author believed. `tests/e2e/` runs a copy of
`examples/` through the real tools and expects exact results: 11 of 21 lines
covered, one error on line 18, `63.00` becoming `59.00`. When a pin moves and
one of these changes, find out why before changing the expected value.

`examples/burnt` is wrong on purpose. It compiles without a warning, and
`corn lint` must find both problems in it.

## Traceability

A test's docstring starts with the spec case it proves (`TC-LINT-007`).
`make check-specs` fails if a case has no test, or a test names a case that no
spec has.

## A good test here

- fails when the code is wrong: break the line it covers and watch;
- checks exact values, the exit status, and which stream the text went to;
- needs no network and no order.
