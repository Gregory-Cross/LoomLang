"""Compile each start of a list from one tree. argv: TREE KIND CC(gcc|clang) PART PARTS [note]. S: scratch folder. EXTRA: more flags, TAG: another folder name.
Objects are kept by the digest of everything that goes into them. The programs lie in exe/TAG-CC-KIND/NUMBER; `not` says why there is none."""
import hashlib, json, os, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); tree, kind, cc, part, parts = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5]); T = S/tree
note = {"note": True} if "note" in sys.argv[6:] else {}
M2 = T/"compiler/m2"; sys.path.insert(0, str(M2/"machine")); import a1_bundle, a1_emit
OPT = os.environ.get("OPT", "-O0")
FLAGS = ["-std=c11", OPT, "-fno-inline", "-fno-lto", "-Wall", "-Wextra"] + (["-Werror"] if cc == "gcc" else []) + os.environ.get("EXTRA", "").split()
SHIM = ["-isystem", str(S/"base/compiler/m2/editions/E3/tests/linux")]
CACHE = S/"objects"; CACHE.mkdir(exist_ok=True); PUT = os.environ.get("PUT", "").split()     # PUT: more objects for the linker
extra = b"".join(pathlib.Path(f).read_bytes() for f in re.findall(r"-include (\S+)", os.environ.get("EXTRA", "")))
def obj(folder, units, name):
    heads = b"".join(n.encode() + units[n] for n in sorted(units) if n.endswith(".h"))
    key = hashlib.sha256(repr([cc, FLAGS]).encode() + extra + heads + units[name]).hexdigest(); o, su = CACHE/(key + ".o"), CACHE/(key + ".su")
    if not o.exists() or not su.exists():
        t = CACHE/("%s.%d.o" % (key, os.getpid()))
        p = subprocess.run([cc, *FLAGS, *SHIM, "-fstack-usage", "-c", name, "-o", str(t)], cwd=folder, capture_output=True, text=True)
        if p.returncode: raise RuntimeError(p.stderr[-900:])
        os.replace(str(t)[:-2] + ".su", su); os.replace(t, o)
    return o, su
def build(raw, folder):
    a1_emit.prepare(raw, "ordinary"); e1 = a1_emit.edition_name(json.loads(raw)["context"]["descriptors"]["profile"])
    folder.mkdir(parents=True, exist_ok=True)
    def put(units):
        for n, b in units.items(): (folder/n).write_bytes(b)
    units, _ = a1_bundle.bundle(raw, "production", None, 0, **note); put(units)
    frame = dict(re.findall(r"(?m)^\S+:(\w+)\t(\d+)\t", obj(folder, units, "program.c")[1].read_text()))
    if e1 not in ("E1", "E2"):
        units, _ = a1_bundle.finish(raw, "production", None, {f: int(frame[f]) if cc == "gcc" else min(int(frame.get(f, 64)), 3990) for f in a1_bundle.generated(raw)}, 0, **note); put(units)
    subprocess.run([cc, *(str(obj(folder, units, n)[0]) for n in sorted(units) if n.endswith(".c")), *PUT, "-o", "program"], cwd=folder, check=True, capture_output=True)
    for n in units: (folder/n).unlink()
out = S/"exe"/("%s-%s-%s" % (os.environ.get("TAG", tree), cc, kind)); only = os.environ.get("ONLY")
for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
    name, path = l.rstrip("\n").split("\t")
    if i % parts != part or (only and not re.search(only, name)): continue
    f = out/str(i)
    if (f/"not").exists() and re.match("KeyError: 'def|ValueError: def.* frame reaches", (f/"not").read_text()): (f/"not").unlink()      # clang drops a function that nobody calls
    if (f/"program").exists() or (f/"not").exists(): continue
    try: build(pathlib.Path(path).read_bytes(), f)
    except Exception as e: f.mkdir(parents=True, exist_ok=True); (f/"not").write_text(type(e).__name__ + ": " + str(e)[:900])
