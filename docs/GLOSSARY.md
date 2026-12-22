# Glossary

**88-level.** A named condition on a field: `88 PAID VALUE "Y"` allows `IF PAID`.

**Annotation.** A message GitHub shows on a line of a pull request.

**CARS.** The cobolverse AI Repository Standard (`STANDARD.md`).

**cobc.** The GnuCOBOL compiler. It translates COBOL to C and calls a C compiler.

**cobcov.** Coverage for COBOL. Compiles with cobol2rust and counts what ran.

**cobls.** A COBOL language server; `corn layout` uses its record layouts.

**cobol2rust.** A COBOL to Rust compiler. Coverage and debugging stand on it.

**cobpkg.** The package manager: `cobpkg.toml`, dependencies, build, run, test.

**cobprune.** Finds and removes data nothing uses, keeping every byte in place.

**cobredef.** Finds numbers read through a REDEFINES that didn't put a number there.

**cobreduce.** Shrinks a program that shows a bug to the smallest that still does.

**cobrewind.** The time-travel debugger: records a run, then goes both ways.

**COMP-3.** Packed decimal: two digits a byte, the sign in the last half byte.

**Copybook.** A file of COBOL source pulled in with `COPY NAME.`

**cutlass.** The unit test framework; its suites are `.cut` files.

**End-to-end test.** corn with the real tools (`make e2e`).

**Fixed format.** Code in columns 8 to 72, as on a punched card.

**Lcov, Cobertura.** Coverage file formats that other services read.

**Package.** A directory with a `cobpkg.toml`.

**Pin.** The exact commit of a tool that this version of corn uses.

**REDEFINES.** Two descriptions of the same bytes.

**Spec / test case ID.** A spec lists cases like `TC-LINT-007`; the test that
proves one names it.

**Stand-in.** A small script that plays a tool in the unit tests.

**Suite.** A `.cut` file: tests that are merged into the program they test.
