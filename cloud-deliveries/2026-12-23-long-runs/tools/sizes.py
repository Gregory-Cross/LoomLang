"""sizes.py OUT.jsonl KIND SIZE...: both sides, ordinary observer, one after the other. One row for each run."""
import json, sys, time
import long_programs as programs, rig
out, kind, sizes = sys.argv[1], sys.argv[2], list(map(int, sys.argv[3:]))
for n in sizes:
    t = time.monotonic()
    d = programs.raw(programs.make(kind, n))
    e = rig.evaluator(d)
    try:
        t = time.monotonic(); im = rig.image(d); made = round(time.monotonic() - t, 2)
        c = rig.compiled(im, d)
    except Exception as x:
        c, made = dict(exit="none", err=repr(x)[-300:], sha256=None, tail=b""), None
    row = dict(kind=kind, n=n, start=len(d), events=e["lines"] - 1, equal=e["sha256"] == c["sha256"], image_seconds=made)
    for name, r in (("evaluator", e), ("compiled", c)):
        row[name] = {k: r.get(k) for k in ("exit", "seconds", "cpu", "rss", "bytes", "lines", "err")}
    row["answer"] = rig.answer(e), rig.answer(c)
    with open(out, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(kind, n, "events", row["events"], "equal", row["equal"], *(str((r.get("exit"), r.get("cpu"), r.get("rss"), r.get("bytes"), r["err"][:150])) for r in (e, c)), flush=True)
