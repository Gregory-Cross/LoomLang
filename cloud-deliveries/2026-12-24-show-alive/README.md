# How to run this again

Linux, Python 3.10 or later, OCaml 4.14, gcc. BASE is main at `8ba9ad83` with the eight patches of `last-lines-four/series`; EV is what `python3 reference/ocaml/linux-quickstart.py EV build` makes of it.

| File | What it is |
|---|---|
| [tool/alive.py](tool/alive.py), [tool/1-show-alive.patch](tool/1-show-alive.patch) | the tool, and the patch that brings it, its test and a section of RECORD.md to BASE |
| [hand/HAND.md](hand/HAND.md) | the three runs by hand, pushed first |
| `twins/run.sh TOOL EV/evaluator` | one record, two peaks |
| `checks/run_compare.sh`, `checks/plant.py`, `checks/shelf.py` | against the models; planted faults; all choices. Usage stands in each |
| `oracle/oracle.py` | the second count, by a subagent. Its paths are those of the machine it ran on |
| `checks/sets.py` | all frozen records. Expects BASE as `e4` and the tool in `tool` beside it |
| `compiled/measure.py`, `compiled/count.c`, `compiled/lengths.py` | what compiled programs store |
| `pictures/make.sh SHELFRECORDS` | the pictures |

To see it in one step: `python3 tool/alive.py START.json RECORD.jsonl --picture`.
