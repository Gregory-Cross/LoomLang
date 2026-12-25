#!/usr/bin/env python3
"""hold.py TREE EVALUATOR lean E4RUN       the second set of edition 4 in TREE: the evaluator beside the Lean text, cut down as reference/lean/E4/checks/compare.py does it
hold.py TREE EVALUATOR compiled FOLDER  ... beside programs compiled on this Linux machine by compiler/linux-compile.py (a trial build, not the pinned one). FOLDER is made
Exit 0 if nothing differs but what the set itself says of compiled programs."""
import collections, hashlib, importlib.util, json, os, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
tree, evaluator, way, thing = pathlib.Path(sys.argv[1]).resolve(), os.path.abspath(sys.argv[2]), sys.argv[3], os.path.abspath(sys.argv[4])
rows = json.loads((tree / "compiler/m2/development/e4_gaps.json").read_text(encoding="utf-8"))["rows"]
OBS, count, bad = ("ordinary", "linked-exact"), collections.Counter(), []
if way == "lean":
    sys.path.insert(0, str(tree / "reference/lean/E4/checks")); import compare as C
    lines = [r["document"] for r in rows]
    with tempfile.TemporaryDirectory() as t:
        file = pathlib.Path(t) / "starts"; file.write_bytes(("\n".join(lines) + "\n").encode("utf-8")); lean = C.lean(thing, file, lines, False)
    with ThreadPoolExecutor(4) as pool: asked = list(pool.map(lambda l: C.ask(evaluator, l), lines))
    for r, a, b in zip(rows, asked, lean):
        for o in OBS:
            kind = "refused" if "refused" in a[o] else "grounds" if "grounds" in a[o] else "report" if "report" in a[o] else "run"
            count[kind + (" same" if a[o] == b[o] else " DIFFERENT")] += 1
            if a[o] != b[o]: bad.append("%s, %s: %s" % (r["name"], o, C.difference(a[o], b[o])))
else:
    sys.path[:0] = [str(tree / "compiler/m2/machine"), str(tree / "compiler/m2")]
    spec = importlib.util.spec_from_file_location("compile_", tree / "compiler/linux-compile.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
    import a1_emit
    os.mkdir(thing)
    def one(job):
        n, r = job; raw = r["document"].encode("utf-8") + b"\n"; out = []
        try: offers = {o: a1_emit.prepare(raw, o)[1] for o in OBS}; L.build(raw, pathlib.Path(thing) / str(n))
        except (ValueError, KeyError, TypeError, subprocess.CalledProcessError) as why: return [(o, "no image, and refused by the page" if r[o][0] == 2 else "NO IMAGE: " + str(why)[:120]) for o in OBS]
        for o in OBS:
            ready, w = os.pipe(); p = subprocess.run([str(pathlib.Path(thing) / str(n) / "program")], input=offers[o], capture_output=True, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(w); os.close(ready)
            good = [p.returncode, hashlib.sha256(p.stdout).hexdigest()] == r[o] and (p.stderr.startswith(b"refused: ") if p.returncode == 2 else not p.stderr)
            out.append((o, ("refused by the image" if p.returncode == 2 else "same") if good else "NOT THE RECORD: exit %d, %s" % (p.returncode, p.stderr.decode("utf-8", "replace").strip()[:120])))
        return out
    with ThreadPoolExecutor(4) as pool: got = list(pool.map(one, enumerate(rows)))
    for r, out in zip(rows, got):
        for o, word in out:
            known = word.startswith(("NO IMAGE", "NOT THE")) and "compiled" in r; count["as the set says of compiled programs" if known else word.split(":")[0]] += 1
            if word.startswith(("NO IMAGE", "NOT THE")): (print if known else bad.append)("%s, %s: %s" % (r["name"], o, word))
print(len(rows), "starts:", dict(count)); print(*bad, sep="\n"); sys.exit(bool(bad))
