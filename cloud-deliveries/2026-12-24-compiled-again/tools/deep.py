"""How deep may calls nest? python3 -B deep.py TREE EVALUATOR NEW_FOLDER
docs/start/times.json waits with a sum for each round. Built twice: as 0606 builds (the number of open calls fixed at 64), and with the frames that
GCC reports (-fstack-usage) given to a1_bundle.finish, which then works out the number of the image itself, as for the pinned build."""
import json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
tree, evaluator, out = sys.argv[1:]; out = pathlib.Path(out); out.mkdir(); m2 = again.emitter(tree); import a1_bundle
def start(n):
    d = json.loads((pathlib.Path(tree) / "docs/start/times.json").read_text())
    d["pool"].pop("six"); d["pool"]["n"] = n; d["admissions"]["input"] = "n"; d["grant"] = dict(W=10**9, C=10**9)
    d["start"] = "times-%d" % n; p = out / ("%d.json" % n); p.write_text(json.dumps(d)); return p
def sized(p, folder):
    folder.mkdir(); raw = p.read_bytes(); shim = str(m2 / "editions/E3/tests/linux")
    units, _ = a1_bundle.bundle(raw, "production", None, 0)
    for n, b in units.items(): (folder / n).write_bytes(b)
    flags = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror".split()
    subprocess.run(["gcc", *flags, "-isystem", shim, "-fstack-usage", "-c", "program.c", "-o", "program.o"], cwd=folder, check=True)
    use = {m[1]: int(m[2]) for m in re.finditer(r"(?m)^\S+:(\w+)\t(\d+)\tstatic", (folder / "program.su").read_text())}
    want = a1_bundle.generated(raw); units, meta = a1_bundle.finish(raw, "production", None, {f: use[f] for f in want}, 0)
    for n, b in units.items(): (folder / n).write_bytes(b)
    subprocess.run(["gcc", *flags, "-isystem", shim, *sorted(n for n in units if n.endswith(".c")), "-o", "program"], cwd=folder, check=True)
    return meta
for n in (60, 61, 62, 63, 64, 300, 1000):
    p = start(n); again.build(tree, p, out / ("fixed-%d" % n))
    r = again.compare(out / ("fixed-%d" % n) / "program", tree, evaluator, p, "ordinary"); c = r["compiled"]
    print(n, "rounds, limit 64:", r["verdict"], "exit", c["exit"], "| lines", r["evaluator"]["lines"], c["lines"], "|", c["last"][:150], c["stderr"][:120])
p = start(1001); meta = sized(p, out / "sized"); print("sized: frames", meta["frames"], "limit", meta["stack"]["D"])
for n in (300, 1000):
    q = start(n); sized(q, out / ("sized-%d" % n)); r = again.compare(out / ("sized-%d" % n) / "program", tree, evaluator, q, "ordinary"); print(n, "rounds, sized:", r["verdict"], "exit", r["compiled"]["exit"], r["compiled"]["last"][:60])
