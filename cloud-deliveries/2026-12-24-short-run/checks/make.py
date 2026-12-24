"""Make the program of each start. argv: TREE, "note" or "record", out folder, part, parts. The objects of the C compiler are kept by the digest of
everything that goes into them, so equal texts are compiled once."""
import hashlib, importlib.util, json, os, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); T, mode, out, part, parts = S/sys.argv[1], sys.argv[2], S/sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
M2 = T/"compiler/m2"; sys.path.insert(0, str(M2/"machine")); import a1_bundle, a1_emit
FLAGS = (os.environ.get("CCFLAGS") or "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror").split() + ["-isystem", str(S/"full/compiler/linux"), "-isystem", str(M2/"editions/E3/tests/linux")]
CACHE = S/"objects"; CACHE.mkdir(exist_ok=True)
def obj(folder, units, name):
    heads = b"".join(n.encode() + units[n] for n in sorted(units) if n.endswith(".h")); key = hashlib.sha256(repr(FLAGS[:-4]).encode() + heads + units[name]).hexdigest(); o, su = CACHE/(key + ".o"), CACHE/(key + ".su")
    if not o.exists():
        t = CACHE/("%s.%d.o" % (key, os.getpid())); subprocess.run(["gcc", *FLAGS, "-fstack-usage", "-c", name, "-o", str(t)], cwd=folder, check=True, capture_output=True)
        os.replace(str(t)[:-2] + ".su", su); os.replace(t, o)
    return o, su
def build(raw, folder):
    a1_emit.prepare(raw, "ordinary"); more = {"note": True} if mode == "note" else {}
    def put(units):
        for n, b in units.items(): (folder/n).write_bytes(b)
    units, _ = a1_bundle.bundle(raw, "production", None, 0, **more); folder.mkdir(parents=True); put(units)
    frame = dict(re.findall(r"(?m)^\S+:(\w+)\t(\d+)\t", obj(folder, units, "program.c")[1].read_text()))
    units, meta = a1_bundle.finish(raw, "production", None, {f: int(frame[f]) for f in a1_bundle.generated(raw)}, 0, **more); put(units)
    subprocess.run(["gcc", *(str(obj(folder, units, n)[0]) for n in sorted(units) if n.endswith(".c")), "-o", "program"], cwd=folder, check=True)
    (folder/"manifest.json").write_bytes(a1_emit.encode(meta))
    for n in units: (folder/n).unlink()
only = os.environ.get("ONLY")
for i, l in enumerate(open(os.environ.get("LIST") or S/"starts/list.tsv")):
    name, path = l.rstrip("\n").split("\t")
    if i % parts != part or (only and not re.search(only, name)): continue
    f = out/str(i)
    if (f/"program").exists() or (f/"not").exists(): continue
    try: build(pathlib.Path(path).read_bytes(), f)
    except Exception as e: f.mkdir(parents=True, exist_ok=True); (f/"not").write_text(type(e).__name__ + ": " + str(e)[:300] + (e.stderr.decode()[-600:] if getattr(e, "stderr", None) else ""))
