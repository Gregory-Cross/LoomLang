# The checks

They need gcc, Python 3 and, for the evaluator, OCaml. No check writes into the repository. Set once:

```
R=COPY                      # the repository at f2d9b048 with the three patches of ../patches
O=OLD                       # the same commit without them
E=EVAL                      # the same commit with the four patches of claude/cloud-2026-12-23-seven-in-todays-evaluator
LOOM_REPO=$E python3 -B build_evaluator.py W/ev
export LOOM_REPO=$R LOOM_M2=$R/compiler/m2 LOOM_WORK=W LOOM_EVALUATOR=W/ev/evaluator
export LOOM_STARTS=STARTS   # text/cases/starts of claude/cloud-2026-12-22-bitwise-in-the-evaluator
```

| Command | What it asks | Seconds | Result |
|---|---|---:|---|
| `stored.py` | the text's own starts: image = evaluator? | 12 | printed |
| `given.py STARTS7` | the digests that the evaluator's session stored (its folder `starts`) | 6 | given.txt |
| `campaign.py FROM COUNT OPS` | drawn programs, cut and stopped at chosen events | 45 for 900 | campaign.txt |
| `edges.py` | certificates, long grants, limits, corrected quotient digits | 30 | edges.txt |
| `plants.py` | 27 faults in the image: each seen? | 15 | plants.txt |
| `refusals.py $O` | who takes a4-pair, and who takes its offer | 6 | refusals.txt |
| `older_text.py $O $R [PLANT]` | do the older editions stay the same? | 55 | older.txt |
| `account.py` | is every block given back? | 25 | account.txt |
| `anchors.py $O $R` | do the repository's tests still find their lines? | 2 | anchors.txt |

`../functions/compare.py` and `../functions/plants.py` test the number functions alone (10 and 30 seconds). `LOOM_O=-O3` changes the optimization. `random_starts.py`, `rig.py`, `build_evaluator.py` and `shim/` come from earlier deliveries; each names its origin or stands unchanged.
