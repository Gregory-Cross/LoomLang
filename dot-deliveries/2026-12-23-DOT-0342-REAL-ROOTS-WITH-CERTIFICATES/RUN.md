# Replay
SOURCE: 247 exact public files fetched from card base and pinned own earlier branches, independently rehashed. See INPUT_BINDINGS and input-check.log. Run on Linux by Dot: unchanged regular E3 binary SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, 0302 workshop OCaml 4.14.1, GMP 6.3.0, Zarith 1.13, m4 1.4.19; Linux shell/linker and compat.ml for List.find_index/filter_mapi. Not installed/accepted. No new compilation or actual future multiplication run.
In fresh scratch copy of delivery files, use Python stdlib; keep separate from read-only repo. Set the evaluator and workshop shared build lock paths. Existing ledgers MODEL.jsonl and ACTUAL.jsonl append; move them to a new results folder or start with a fresh scratch copy without prior ledgers before replay.
```sh
ulimit -v 1048576
(cd .. && sha256sum -c delivery/FREEZE.sha256)
sha256sum -c CODE-R1-FREEZE.sha256
python -B panel.py
sha256sum -c ACTUAL-FREEZE.sha256
python -B actual.py /path/to/build/evaluator /path/to/build.lock
```
The first frozen run hit a Python generator-reversal harness error before any model call (model-r0.log, panel-r0.py). Corrected only list conversion, recorded R1 hash before rerun. No count/cert/program changed. Native exact starts derive from DATA and panel.load; start raw SHA in ACTUAL. JSONL capture summary retains complete stdout SHA, bytes, every paid debit summed and checked, terminal projection and event count. One exact raw sample retained as UTF8 base64 of gzip: decode via Python base64.b64decode then gzip.decompress. Match exact capture hash before use. The other streams are not retained, commands reproduce them. Per-child 1GiB virtual memory, 64MiB stream, 4s timeout under exclusive shared lock; no cap reached. Model 1GiB outer, 180k events, 10m work/10m construction. No host limits indicate successful execution only when projection and price also match. 
