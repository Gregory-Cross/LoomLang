"""Make the program of each start of a list. env S; CC, CCFLAGS; FAST, units that get -O2. argv: tree, "note" or "record", out folder, list, part, parts.
Objects are kept by the digest of all that goes into them, so equal texts are compiled once. Under every compiler the frames are those that gcc at -O0
reports, so every build of one tree has the same number of open calls."""
import hashlib, json, os, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); T, mode, out, lst, part, parts = S/sys.argv[1], sys.argv[2], S/"exe"/sys.argv[3], S/"lists"/sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
M2 = T/"compiler/m2"; sys.path.insert(0, str(M2/"machine")); import a1_bundle, a1_emit
CC = os.environ.get("CC", "gcc"); USUAL = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror".split(); FLAGS = os.environ["CCFLAGS"].split() if os.environ.get("CCFLAGS") else USUAL
INC = ["-isystem", str(M2/"editions/E3/tests/linux")]; CACHE = S/"objects"; CACHE.mkdir(exist_ok=True)
def obj(folder, units, name, cc, flags):
    if name in os.environ.get("FAST", "").split(): flags = [("-O2" if x == "-O0" else x) for x in flags]     # these units alone with -O2
    heads = b"".join(n.encode() + units[n] for n in sorted(units) if n.endswith(".h")); key = hashlib.sha256(repr((cc, flags)).encode() + heads + units[name]).hexdigest(); o = CACHE/(key + ".o"); su = CACHE/(key + ".su")
    if not o.exists():
        t = CACHE/("%s.%d.o" % (key, os.getpid())); subprocess.run([cc, *flags, *INC, *(["-fstack-usage"] if cc == "gcc" else []), "-c", name, "-o", str(t)], cwd=folder, check=True, capture_output=True)
        if cc == "gcc": os.replace(str(t)[:-2] + ".su", su)
        os.replace(t, o)
    return o, su
def build(raw, folder):
    a1_emit.prepare(raw, "ordinary"); more = {"note": True} if mode == "note" else {}
    def put(units):
        for n, b in units.items(): (folder/n).write_bytes(b)
    units, _ = a1_bundle.bundle(raw, "production", None, 0, **more); folder.mkdir(parents=True); put(units)
    frame = dict(re.findall(r"(?m)^\S+:(\w+)\t(\d+)\t", obj(folder, units, "program.c", "gcc", USUAL)[1].read_text()))
    units, meta = a1_bundle.finish(raw, "production", None, {f: int(frame[f]) for f in a1_bundle.generated(raw)}, 0, **more); put(units)
    subprocess.run([CC, *(["-pg"] if "-pg" in FLAGS else []), *(str(obj(folder, units, n, CC, FLAGS)[0]) for n in sorted(units) if n.endswith(".c")), "-o", "program"], cwd=folder, check=True)
    if os.environ.get("KEEP"): return
    for n in units: (folder/n).unlink()
for i, l in enumerate(open(lst)):
    name, path = l.rstrip("\n").split("\t"); f = out/name.replace("/", "+")
    if i % parts != part or (f/"program").exists() or (f/"not").exists(): continue
    try: build(pathlib.Path(path).read_bytes(), f)
    except Exception as e: f.mkdir(parents=True, exist_ok=True); (f/"not").write_text(type(e).__name__ + ": " + str(e)[:300] + (e.stderr.decode()[-900:] if getattr(e, "stderr", None) else ""))
