# Exact input scope limits

SOURCE: quoted file paths named by the bound original Lean documents, not individually or manifest-bound in this card:

- compiler/m2/editions/E2/EDITION.md
- docs/spec/evaluator/ADD.md
- docs/spec/evaluator/ANALYSIS.md
- docs/spec/evaluator/CALL.md
- docs/spec/evaluator/CASE.md
- docs/spec/evaluator/COMPARE.md
- docs/spec/evaluator/COMPARISON.md
- docs/spec/evaluator/ENTRY.md
- docs/spec/evaluator/FUELED-RUN.md
- docs/spec/evaluator/GET.md
- docs/spec/evaluator/LINKED-EXACT.md
- docs/spec/evaluator/LITERAL.md
- docs/spec/evaluator/LOCAL.md
- docs/spec/evaluator/MATCH.md
- docs/spec/evaluator/OWNERSHIP.md
- docs/spec/evaluator/UNMATCHED.md
- examples/09-shortest-walk/program.json
- reference/ocaml/PROGRAM-INPUT.md

Also missing: compiler/m2/editions/E3/descriptor.json (pins.py and faults.py); reference/ocaml/run.py and the reference source/lock set it imports (build_reference.py); the actual 0504 Pell.lean candidate/digest. checks/build.py --fresh copies examples/09-shortest-walk/program.json and faults.py copies that plus all quotation pages; these cannot be honestly run to completion under the exact-file input constraint. Do not treat a partial audit as a full PASS.
