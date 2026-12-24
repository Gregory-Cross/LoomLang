The reader-run plan and exact generator/runner source SHA were frozen
before any supplemental child launch. The initial separate corpus
calculation failed before generation because math-check.py has a
hyphen in its filename, not an importable math_check module. The
shell nevertheless began the predeclared launches. Recomputed
corpus from unchanged frozen source using importlib file loader,
checked mathematical outputs independently, before reading any
supplemental result. Corpus hash is therefore a retrospective
reconstruction of the exact predeclared generator, not falsely
labelled a hash committed before first child. No program, case,
budget or prediction changed.
