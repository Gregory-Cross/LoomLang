# Commands and scope

All source files were staged by the root's authorized public-branch intake. Input manifest matched 525 exact byte files. Original card and pointer hashes recorded. The assistant only wrote draft delivery files; no repository or binary changes. No outside input downloaded. All Python checks are short, serial and run with 256 MiB virtual-address cap and 10–15 second wall timeout. Hash/file comparison similarly short and independent from execution. No heavy build slot needed. No cap reached.

From this delivery directory, ordinary shell with Python 3:
- (ulimit -v 262144; timeout 15s python -B model.py)
- (ulimit -v 262144; timeout 10s python -B compare_reader.py)
- (ulimit -v 262144; timeout 15s python -B paper_check.py)

To replay original reader's standalone transcription in a new scratch folder, create sibling dirs reader-pack and independent-reader. Copy PAGE-1-R0.md to reader-pack/01-values.md, PAGE-2-R0.md to reader-pack/02-prices.md, CASES.tsv to reader-pack/CASES.tsv, READER-PACK-FREEZE.sha256 to reader-pack/FREEZE.sha256. Copy reader-forecast.py to independent-reader/forecast.py. Read it, then run it in the new scratch under the same limit; original reader used the frozen pack alone. Output FORECAST.tsv/FORECAST.json should reproduce reader frozen files READER-R0.tsv/json. Do not overwrite the delivered original reader files. The initially confused page 2 sentence was clarified only after these two independent forecasts. SOURCE: independent-reader/REPORT.md reported the independent computation, not all-hand arithmetic.

Input check: load the intake's public-inputs.json; for every file record read staged public relative path, check length and SHA-256, stop on mismatch. This is reproduced by INPUT_BINDINGS index and shards. The card and pointer themselves are public queue bytes; bind their SHA-256 and source base. Original input manifest includes expanded earlier public deliveries verified per file. No need to replay older jobs.

SOURCE: Python 3.12.16 (local Linux, exact integer model).
