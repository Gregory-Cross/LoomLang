# How to run the checks

Python 3 and nothing else, but for the lines marked E, which need the reference evaluator, built from commit `8ba9ad83` with the eight patches of `claude/cloud-2026-12-24-last-lines-four` (`python3 reference/ocaml/linux-quickstart.py EV build`). CLONE is that patched clone.

| Command, from the folder above | What it checks |
|---|---|
| `python3 checks/by_hand.py` | 16 texts against documents written by hand |
| `python3 checks/wrong.py` | 33 wrong texts: line and words. `python3 checks/wrong.py tool -v` shows them |
| `python3 checks/there_and_back.py CLONE/examples` | the shelf, there and back |
| `python3 checks/there_and_back.py draw 0 1000` | 1,000 drawn documents, there and back |
| `python3 checks/faults.py CLONE/examples` | 12 planted faults |
| `python3 checks/names.py shelf/*-p.loom programs/*.loom` | which names an edit changes (the table used shelf 01–08, 14, 15 without 09–13) |
| `sh checks/run.sh EV/evaluator programs/check.loom` | E: one text, run |
| `python3 checks/runs.py EV/evaluator 0 250` | E: drawn documents against their texts without old names |
| `python3 checks/shelf_runs.py CLONE EV/evaluator shelf 0` (and `1`) | E: the shelf from its new texts |
| `python3 checks/judge.py EV/evaluator 1 DOCUMENT` | E: a trial program on 40 inputs |
| `python3 checks/damaged.py EV/evaluator 0 1000` | E: texts with random damage |

`probe_0622.py` and `length.py` need a folder with the 0622 delivery as `dl`, the evaluator as `ev` and the clone as `ed4`.
