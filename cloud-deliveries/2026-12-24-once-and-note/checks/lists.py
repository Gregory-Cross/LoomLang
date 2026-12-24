"""The starts, as files, one list for each kind. argv: S"""
import json, pathlib, subprocess, sys, hashlib
S = pathlib.Path(sys.argv[1]); T = S/"full"; M = T/"compiler/m2"; sys.path.insert(0, str(M/"machine")); import a1_emit
def put(kind, rows):
    seen = set()
    with open(S/"starts"/(kind + ".tsv"), "w") as out:
        n = 0
        for name, raw in rows:
            h = hashlib.sha256(raw).digest()
            if h in seen: continue
            seen.add(h); p = S/"starts"/kind/("%d.json" % n); p.write_bytes(raw); out.write("%s\t%s\n" % (name.replace("\t", " "), p)); n += 1
    print(kind, n)
put("four", [("e4-%d" % i, l) for i, l in enumerate((M/"editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")) if l])
put("e3", [(p.stem, p.read_bytes()) for p in sorted((M/"editions/E3/tests/documents").glob("*.json"))])
old = []
def walk(x, name):
    if isinstance(x, dict):
        c = x.get("context")
        if isinstance(c, dict) and isinstance(c.get("descriptors"), dict) and "program" in x and "pool" in x:
            p = c["descriptors"].get("profile")
            if isinstance(p, str) and p not in a1_emit.E3_PROFILES: old.append(("%s %s" % (name, p), json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode()))
            return
        for k, v in x.items(): walk(v, name + "/" + str(k)[:20])
    elif isinstance(x, list):
        for i, v in enumerate(x): walk(v, name + "/%d" % i)
for p in sorted(M.rglob("*.json")):
    try: walk(json.loads(p.read_bytes()), p.stem)
    except ValueError: pass
put("old", old)
shelf = []
import tempfile
for d in sorted((T/"examples").iterdir()):
    if not (d/"program.json").exists() and not list(d.glob("*/program.json")): continue
    with tempfile.TemporaryDirectory() as t:
        p = subprocess.run([sys.executable, "-B", str(T/"examples/run.py"), d.name, "--prepare", "--records", t + "/r"], capture_output=True, text=True)
        got = sorted(pathlib.Path(t, "r").rglob("*")) if pathlib.Path(t, "r").exists() else []
        if not got: print(d.name, p.stdout[-200:], p.stderr[-300:])
        for g in got:
            if g.is_file() and g.suffix == ".json": shelf.append((g.stem, g.read_bytes()))
for p in sorted((T/"compiler/m2/development/real").glob("*.json")): shelf.append((p.stem, p.read_bytes()))
put("shelf", shelf)
