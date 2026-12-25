"""The frozen starts of editions 1 and 2 against the evaluator: exit, record and standard error. usage: e12.py CLONE EVALUATOR"""
import json, pathlib, subprocess, sys
from collections import Counter
C, E = pathlib.Path(sys.argv[1]), sys.argv[2]; total = Counter()
for table in sorted((C/"compiler/m2/frozen/A1/addenda").glob("*/CONTROLS.json")):
    T = json.loads(table.read_text(encoding="utf-8")); seen = {}; got = Counter(); prof = Counter(); why = Counter(); shown = 0
    for r in T["rows"] if isinstance(T, dict) else T:
        if "reference_exit" in r: r = dict(r, exit=r["reference_exit"], reference_stderr=r.get("reference_stderr") or r.get("stderr"))
        if not all(r.get(k) is not None for k in ("start", "observer", "reference_input", "fixture_key", "exit", "stream", "reference_stderr")): why["row of another form"] += 1; continue
        seen.setdefault((r["start"], r["observer"], r["reference_input"]["path"]), r)
    for (s, o, p), r in seen.items():
        f = table.parent/p
        if not f.is_file(): why["no input file"] += 1; continue
        out = (table.parent/r["stream"]["path"]).read_bytes(); err = (table.parent/r["reference_stderr"]["path"]).read_bytes()
        if b"m1 child:" in err or b'"cause":"stack guard"' in out: why["NOT RUN: the frozen answer is that of a compiled image at a limit"] += 1; continue
        raw = f.read_bytes(); q = subprocess.run([E, r["fixture_key"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
        ok = (q.stdout == out, q.returncode == r["exit"], q.stderr == err.replace(b"\r\n", b"\n") or q.stderr == err); got["match" if all(ok) else f"differs (stream, exit, stderr) = {ok}"] += 1; prof[r.get("profile")] += 1
        if not all(ok) and shown < 4: shown += 1; print("   ", s, o, r["exit"], q.returncode, "want", err[:120], "got", q.stderr[:160])
    print(table.parent.name, dict(got), dict(prof), dict(why)); total += got
print("in all:", sum(total.values()), "runs,", total["match"], "match"); sys.exit(sum(total.values()) != total["match"] or not total)
