"""Time of whole runs, nine for each writer and family, the writers taking turns in an order that rotates; and instructions (valgrind), which don't depend on load.
python3 -B timing.py NEW_FOLDER [wall|instructions] [ROUNDS]     Own programs, in the shapes that 0325 names; each is admitted by the frame limit of 4,000 bytes (checked)."""
import os, re, resource, statistics as st, subprocess, sys, time
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "shared")]; import build as B, a1_bundle
OUT, WHAT, N = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if sys.argv[3:] else 9; ARMS = B.arms()
def doc(defs, pool, root, decl=(), **k):
    return dict(batch="REV", start="T", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=pool, admissions=dict(h=root), offered=["h"], grant=dict(W=10**7, C=10**6), declarations=list(decl), program=dict(entry="d", definitions=defs), selection=["d", "entry", 1], builtin_pool=[])
D = lambda root, **s: dict(parameters=["p"], root=root, sites=s)
def chain(n):  # a self call that walks a chain of cases
    pool = {"z": 0, "u": ["tuple", []], "c0": ["case", "chain", 2, 0, "u"], **{"c%d" % i: ["case", "chain", 2, 1, "c%d" % (i - 1)] for i in range(1, n + 1)}}
    return doc(dict(d=D("a", s=["local", "d.p"], a=["case_of", "s", "chain", [[0, "x"], [1, "y"]], None], x=["literal", "z"], y=["call", "d", ["w"]], w=["local", "d.a.b1"])), pool, "c%d" % n, [["chain", 2]])
def held(n, equal):  # n tuples that wait for one outer tuple
    s = {}; [s.update({"l%d" % i: ["literal", "v0" if equal else "v%d" % i], "t%d" % i: ["tuple", ["l%d" % i]]}) for i in range(n)]
    return doc(dict(d=D("r", **s, o=["tuple", ["t%d" % i for i in range(n)]], b=["literal", "v0"], r=["let", "o", "b"])), {"v%d" % i: i for i in range(1 if equal else n)}, "v0")
def deep(n):  # n calls inside one another, each followed by a sum
    f = lambda i: "d" if i == 0 else "d%d" % i
    return doc({f(i): D("q", q=["local", f(i) + ".p"]) if i == n - 1 else D("s", q=["local", f(i) + ".p"], c=["call", f(i + 1), ["q"]], z=["literal", "z"], s=["prim", "add", ["c", "z"]]) for i in range(n)}, {"v": 1, "z": 0}, "v")
def wide(n):  # one sum of n digits
    return doc(dict(d=D("s", a=["local", "d.p"], b=["literal", "w"], s=["prim", "add", ["a", "b"]])), {"v": 2**n - 1, "w": 2**(n - 1) + 1}, "v")
FAMILIES = {"chain-512": chain(512), "live-64": held(64, False), "equal-64": held(64, True), "deep-32": deep(32), "wide-2048": wide(2048)}
shop = B.Shop(OUT); sink = OUT / "sink"
def run(command, wire):
    r1, w1 = os.pipe(); r2, w2 = os.pipe(); env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32)
    u = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime; t = time.perf_counter()
    with open(wire, "rb") as i, open(sink, "wb") as o: p = subprocess.Popen(command, stdin=i, stdout=o, stderr=subprocess.DEVNULL, env=env, pass_fds=(w1, w2)); os.close(w1); os.close(w2); code = p.wait()
    t = time.perf_counter() - t; os.close(r1); os.close(r2); assert code == 0; return t * 1000, (resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - u) * 1000
print("cores %d, load %s, gcc %s" % (os.cpu_count(), " ".join("%.1f" % x for x in os.getloadavg()), subprocess.run(["gcc", "-dumpfullversion"], capture_output=True, text=True).stdout.strip()))
for name, d in FAMILIES.items():
    u0 = shop.units(d); o = shop.object(u0, "program.c", ("-fstack-usage",)); f = {m[1]: int(m[2]) for m in re.finditer(r":\d+:\d+:(root|definition_\d+)\t(\d+)", (o.parent / "unit.su").read_text())}
    a1_bundle.finish(B.raw(d), "production", None, f, 0)
    image = {a: shop.link(shop.units(d, t), name + a.replace(" ", "")) for a, t in ARMS.items()}; wire = OUT / "wire"; wire.write_bytes(B.wire(d, "ordinary")); names = list(ARMS); wall = {a: [] for a in names}; first = None
    print("\n%s" % name)
    if WHAT == "wall":
        for r in range(N + 1):
            for a in names[r % len(names):] + names[:r % len(names)]:
                t = run([str(image[a])], wire); b = sink.read_bytes(); first = first or b; assert b == first
                if r: wall[a].append(t[0])
        print("  %d bytes of records" % len(first)); base = wall["base"]
        for a in names: w = wall[a]; print("  %-12s median %6.2f ms, all from %6.2f to %6.2f; against base in the same round: median %+5.1f %%, from %+5.1f to %+5.1f" % (a, st.median(w), min(w), max(w), *(lambda q: (st.median(q), min(q), max(q)))([100 * (x / y - 1) for x, y in zip(w, base)])), flush=True)
    else:
        n = {}
        for a in names:
            c = OUT / "cg"; run(["valgrind", "--tool=callgrind", "--callgrind-out-file=" + str(c), str(image[a])], wire); b = sink.read_bytes(); first = first or b; assert b == first; n[a] = int(re.search(r"^(?:summary|totals): (\d+)", c.read_text(), re.M)[1])
            print("  %-12s %7.2f million instructions %+6.1f %%" % (a, n[a] / 1e6, 100 * (n[a] / n["base"] - 1)), flush=True)
