# How to run

TOOL is the folder of `loomtext.py` inside a checked-out delivery (the author's `checks` must lie beside it), EVALUATOR the reference evaluator, both as environment variables.

| Command | What |
|---|---|
| `python3 compare.py shelf ../reader/cli.js 0 0`; `drawn … 10000 12000`; `texts … 0 3000`; `wrong … 0 200` | the tool against the second reader. `V=-v` shows differences. The numbers in 04-TOOL hold for the mended tool |
| `python3 look_alikes.py` | misleading texts, one by one |
| `python3 names2.py TEXT…` | what an edit does to names |
| `python3 prices.py` | the tables of `price` against the evaluator |
| `python3 taken.py 0 700` | does the evaluator take what the tool makes |
| `python3 judge2.py FOLDER` | the trial's programs; FOLDER has `trial/m` and `trial/p` |
| `node ../reader/selftest.js` | the reader, by hand |
| `node visit.cjs PLAYGROUND PICTURES` | the page in Chromium |
