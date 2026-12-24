# Integers for a later edition: what is here

| File | Point of the task |
|---|---|
| [REPORT.md](REPORT.md) | verdicts, open points, questions to the owner. **Start here** |
| [1-SOURCES.md](1-SOURCES.md) | 1. everything the pages say, with lines, and where they differ |
| [2-FORMS.md](2-FORMS.md) | 2. two designs and the choice |
| [PAGE.md](PAGE.md) | 3. and 10. the rules: form, operations, prices, records, refusals, examples |
| [4-DIVISION-BY-ZERO.md](4-DIVISION-BY-ZERO.md) | 4. three answers and the question |
| [5-BITWISE.md](5-BITWISE.md) | 5. |
| [patches/11-integers.patch](patches/11-integers.patch) | 6. the reference evaluator with profile `trial-integers` |
| [second](second) | 6. and 10. the second evaluator, its tests and [its author's questions](second/QUESTIONS.md) |
| [7-COMPILER.md](7-COMPILER.md) | 7. places and estimates |
| [programs](programs/README.md) | 8. the programs, with and without |
| [lean](lean/README.md) | 9. |
| [checks](checks), [results](results) | the scripts and what they printed |

## Run it again on Linux

Needed: OCaml 4.14 or later, gcc, Python 3.10 or later. The patch goes on commit 4f07c55f with edition 4's patches 1 to 9 (branch `claude/cloud-2026-12-23-edition-four`) and patch 10 (branch `claude/cloud-2026-12-23-edition-four-review`), applied in this order with `git apply --index`. TREE is a clone with all eleven, D is this folder.

```sh
python3 TREE/reference/ocaml/linux-quickstart.py ../trial build        # the evaluator
python3 TREE/reference/ocaml/linux-quickstart.py ../trial suites       # 13 older suites, all PASS
python3 TREE/compiler/m2/editions/E4/tests/run.py --set large --cmd "../trial/evaluator {key} {observer} program-stdin {bytes}"
python3 D/checks/compare.py ../trial/evaluator D/second/evi.py 1000 1  # drawn programs, about 20 seconds
python3 D/checks/compare.py ../trial/evaluator D/second/evi.py 7 5 --grid
python3 D/checks/refused.py ../trial/evaluator D/second/evi.py
python3 D/checks/faults.py TREE ../faults D/second/evi.py 120 7        # 20 planted faults
```

`checks/repin.py OLD NEW` renews the digests and byte offsets that `run.py` binds after a change of the evaluator's source. `checks/probe_build.py TREE OUT` builds the probe image on Linux.
