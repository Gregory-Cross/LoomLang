# Reproduction commands
Run from a scratch copy q0519 of this delivery, with all SHA-bound sources staged under inputs/ as INPUT_BINDINGS.json names. Commands here don't access any unlisted source. Python 3, OCaml 4.14.1 (own cloud workshop); run on Linux by Dot, not installed or accepted.
- python -B delivery/stage.py . verifies all SHA-bound input files and stages 18 regular sources.
- Actual fresh build request: timeout 120 bash inputs/dot-deliveries/*0302*/evaluator/build.sh prepared ../loom-workshop-r5/prefix build ../loom-workshop-r5/build.lock . Exit 124 while waiting shared lock; no actual compilation. See BUILD.log. We reused an own 0514 Linux build only after exact matching staged sources and compat + executable digest (python -B delivery/reuse.py, REUSE.json).
- Original panel: timeout 600 python -B delivery/replay.py 1000 30 > delivery/ORIGINAL.jsonl 2>delivery/ORIGINAL.log
- Smaller panel: timeout 600 python -B delivery/replay.py 100 12 > delivery/SMALL.jsonl 2>delivery/SMALL.log
- Both use the bound generator, stub the unused rig import (its lab.py dependency not bound; not executing native code), and run actual evaluator under 4GiB AS and 45s per run. Each lock held per run, not whole panel. 600s outer panel budget includes lock wait.
- Generated exact starts and digests: python -B -c 'import sys,json,hashlib;sys.path.insert(0,"delivery");from replay import pairs,G;[(print(json.dumps(dict(n=n,graph=g,rule=name,arm=arm,bytes=len(G.raw(d)),sha256=hashlib.sha256(G.raw(d)).hexdigest())))) for n,g in [(1000,30),(100,12)] for name,ds in pairs(n,g).items() for arm,d in enumerate(ds)]' (GENERATED.jsonl).
- Whole programs: timeout 600 python -B delivery/programs.py > delivery/WHOLE.jsonl 2>delivery/WHOLE.log
- Results table: python -B delivery/compare.py > delivery/REPLAY.md
- Reader starts in readers directories: same executable and streaming runner with shared lock, 4GiB AS and 45s. See reader reports. Raw records not delivered; only public outcomes, aggregate counts, digests, and attempted input documents.
- Page numbers individually replay via docs/start/LONG-LOOPS-RUN.md.
- Patch verification: python -B delivery/patch.py in fresh scratch. Reassemble published exact plaintext patch via cat delivery/LONG-LOOPS-01.patch delivery/LONG-LOOPS-02.patch > LONG-LOOPS.patch ; check PATCH-PARTS.json and run patch -p1 --dry-run -i /path/to/LONG-LOOPS.patch then apply in scratch. No Git writes or actual repo edits.
