# How the pages were checked

Paths in the scripts are those of the machine that ran them. `fresh.sh` makes an empty Ubuntu 24.04 in which the address on GitHub gives main plus the patch.

| File | What it does |
|---|---|
| `replay.py` | runs the commands of RUN.md and the first of RECORD.md as they stand, and compares the output with the pages ([output](replay.log)) |
| `browser.cjs` | does the browser steps in Chromium and opens the pages' files, with and without the changes that the pages describe |
| `msgs.py` | makes one slip for each quoted message and reads the quotes from MESSAGES.md itself |
| `prices.py` | 3,000 random expressions against the price list of SHEET.md |
| `own.py` | systems of equations built by the recipe in RUN.md |
| `allstarts.py` | the script read_record.py on the records of all starts of edition 3 |
| `names.sh` | the same runs on an evaluator with the decided names, from the patch in the earlier review |
| `links.py` | every link and heading on the changed pages |
| `relabel.py` | made no-solution.json from the start in dot/0338: new names for pool entries, same content |

[results.log](results.log) has the outputs of the last run. With a price changed on purpose (one more work where the first number has five digits), `prices.py` reported the difference.
