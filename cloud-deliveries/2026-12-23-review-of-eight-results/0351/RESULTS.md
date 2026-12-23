# Results
Clock: 2026-12-23T09:12:21Z
Evaluator sha256 0324e185f2ea7ce05f054ad5cf10a7c6f2bfb5d370c133f239f58e356b590e3f
`python3 run.py EVALUATOR frozen-starts.json` (starts written by the frozen programs.py; its own runs failed for the wrong key, 18 of 18 exit 2): 18 runs, exit 0, totals P1 96/8, P2 39/11, P3 61/3; paid when stopped: P1-w and P1-c 50/5, P2-w and P2-c 32/8, P3-w 60/3, P3-c 35/1.
`python3 prices.py EVALUATOR`: 1962 ok, 0 mismatch. With `plant`: 1955 ok, 7 mismatch.
`python3 lines.py EVALUATOR`: RESULTS-LINES.txt.
`python3 sheet_examples.py PATCHED-SHEET OUT.json`, then run.py on OUT.json: SheetLocal 0; SheetSecond 5, debit 46/3, left 0/0; both stop at one less.
`python3 folders.py EVALUATOR E3-FOLDER`: prices 118 ok, derived 20 ok; planted +1 work: 0 ok.
