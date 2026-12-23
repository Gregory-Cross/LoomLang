Read original bound peer patch before applying to an own scratch copy:
    patch -p1 < DRAW.PATCH
No Git or repository edit. All commands cwd isolated card scratch; use pinned bound inputs and shared native lock:
    (ulimit -v 1048576; timeout 90 python -B delivery/make_runs.py . ../workshop-base356/build/evaluator ../loom-workshop-r5/build.lock)
    (ulimit -v 1048576; timeout 120 python -B delivery/hostile_check.py .)
    python -B delivery/fresh_projection.py work/records/01-repeat-add.jsonl work/records/fresh-repeat-projection.jsonl
    python -B delivery/draw.py RECORD.jsonl --edition E3 --names current --provenance linux-capture > IMAGE.svg
    (ulimit -v 1048576; timeout 20 inkscape IMAGE.svg --export-type=png --export-filename=IMAGE.png --export-width=375)
    (ulimit -v 1048576; timeout 120 python -B delivery/check_visible.py .)
Native cap per evaluator 1GiB AS/5s/32MiB file, serial shared lock, original R0 errors preserved. Graphics cap 1GiB/20s per SVG. No new install. Inkscape emitted profile/cache warnings (read-only defaults) despite complete PNG; no configuration changed. 
