# What is in this folder

| | |
|---|---|
| [REPORT.md](REPORT.md) | verdicts, what is open, the list of musts |
| [JUDGING.md](JUDGING.md) | the author's sentences on how a run is judged, each with a lean |
| [INSTALL-CHANGES.md](INSTALL-CHANGES.md) | what to change in INSTALL.md and FREEZE.md, with a table that survives small commits on main |
| `patches/` | `10-broken-off` is the must. The two `should-` patches go on top of it, in this order |
| `blind/` | the three blind readers: records by hand, an evaluator from the page alone, the list of questions |
| `checks/`, `results/` | the checks of this review and what they printed |
| `faults/` | twenty faults (pushed before the author's list was read), the earlier banks, the counts |

To run again on Linux: a tree with patches 1 to 9, `linux-quickstart.py ../e build`, then `python3 checks/drawn.py ../e/evaluator 6000 11`, `python3 checks/claims.py ../e/evaluator TESTS`, `python3 checks/descriptor_paid.py DESCRIPTOR ../e/evaluator STARTS --twin`, `python3 faults/plant20.py ../e TESTS OUT.tsv`. `faults/port.py` and `faults/bank.py` need the folder `faults` of the branch `claude/cloud-2026-12-23-set-for-seven`.

`blind/test_ev4.py` looks for the pages beside it (`blind/compiler/m2/editions/...`): copy them there first.
