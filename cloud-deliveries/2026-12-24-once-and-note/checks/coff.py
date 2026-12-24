"""The objects of a Windows compiler (mingw, not the pinned one), for one start in twelve: base against once, note, both. The seven units each, as the bundle gives them."""
import collections, json, os, pathlib, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); tree = sys.argv[1]; sys.path.insert(0, str(S/tree/"compiler/m2/machine")); sys.dont_write_bytecode = True; import a1_bundle, a1_emit, hashlib
F = "-std=c11 -O0 -fno-inline -fno-lto -fstack-usage -Wall -Wextra -Werror".split(); done = {}; out = {}
for kind in ("four", "e3", "old", "shelf"):
    for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
        if i % 60 != 5: continue
        raw = pathlib.Path(l.rstrip("\n").split("\t")[1]).read_bytes()
        try: a1_emit.prepare(raw, "ordinary"); u, meta = a1_bundle.bundle(raw, "production", None, 0)
        except Exception: continue
        e = a1_emit.edition_name(json.loads(raw)["context"]["descriptors"]["profile"]); h = b"".join(u[n] for n in sorted(u) if n.endswith(".h"))
        for n in sorted(u):
            if not n.endswith(".c"): continue
            key = hashlib.sha256(h + u[n]).hexdigest()
            if key not in done:
                with tempfile.TemporaryDirectory(dir=S/"t") as d:
                    for m, b in u.items(): pathlib.Path(d, m).write_bytes(b)
                    p = subprocess.run(["x86_64-w64-mingw32-gcc", *F, "-c", n, "-o", "x.o"], cwd=d, capture_output=True, text=True); assert not p.returncode, p.stderr[-800:]
                    done[key] = hashlib.sha256(pathlib.Path(d, "x.o").read_bytes()).hexdigest()
            out["%s %s %d %s" % (e, kind, i, n)] = done[key]
json.dump(out, open(S/("t/coff-%s.json" % tree), "w"))
