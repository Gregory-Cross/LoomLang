"""Time of the base, of TRIAL.patch and of RUNS.patch on whole compiled programs. python3 -B timing.py REPO SCRATCH [PAIRS]
REPO: a clean checkout of the base (it isn't changed). SCRATCH: a new folder. PAIRS: rounds, 25 by default. Starts: starts/*.json, chain and live of 0309.
Wall and user time: the images take turns (old new runs, then runs new old, ...), standard output goes to a file in SCRATCH and each file is compared. Instructions: `valgrind --tool=callgrind`,
if it is there; they don't depend on the load of the machine. -O0, as the repository builds. Linux gcc, not the pinned Windows one."""
import json, os, re, resource, secrets, shutil, statistics as st, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); PAIRS = int(sys.argv[3]) if sys.argv[3:] else 25
sys.path[:0] = [str(HERE / "linux")]; import linux_images
A = linux_images.load(REPO); import a1_emit
OUT.mkdir(); (OUT / "b").mkdir(); build = A.workshop(OUT / "b")[0]; F = "compiler/m2/runtime/a1_records.c"; base = (REPO / F).read_bytes()
def cut(t): return t[t.index("static void put("):t.index("static void integer(")]
def edit(p):
    d = OUT / p.stem; (d / F).parent.mkdir(parents=True); (d / F).write_bytes(base); subprocess.run(["patch", "-p1", "-s", "-i", str(p)], cwd=d, check=True)
    return [("m1_records.c", cut(base.decode()), cut((d / F).read_text()))]
KINDS = {"old": [], "trial": edit(HERE / "TRIAL.patch"), "runs": edit(HERE / "RUNS.patch")}
def run(command, wire, sink):
    r1, w1 = os.pipe(); r2, w2 = os.pipe(); env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    before = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime; t = time.perf_counter()
    with open(wire, "rb") as i, open(sink, "wb") as o: p = subprocess.Popen(command, stdin=i, stdout=o, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2))
    os.close(w1); os.close(w2); err = p.stderr.read(); code = p.wait(); t = time.perf_counter() - t; os.close(r1); os.close(r2)
    if code: raise SystemExit("exit %d: %s" % (code, err[-500:]))
    return t * 1000, (resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - before) * 1000
def q(v): v = sorted(v); return "%7.2f (%6.2f to %6.2f)" % (st.median(v), v[len(v) // 4], v[-1 - len(v) // 4])
print("cores %d, load %s, %d rounds; median (middle half)" % (os.cpu_count(), " ".join("%.1f" % x for x in os.getloadavg()), PAIRS))
valgrind = shutil.which("valgrind")
for f in sorted((HERE / "starts").glob("*.json"), key=lambda f: (f.stem.split("-")[0], int(f.stem.split("-")[1]))):
    d = json.loads(f.read_bytes()); image = {k: build(f.stem + k, d, "production", e) for k, e in KINDS.items()}; wire = OUT / "wire"; wire.write_bytes(a1_emit.prepare(A.raw(d), "ordinary")[1])
    wall, user = {k: [] for k in KINDS}, {k: [] for k in KINDS}
    for i in range(PAIRS + 1):
        for k in list(KINDS)[::-1 if i % 2 else 1]:
            w, u = run([str(image[k])], wire, OUT / ("out-" + k))
            if i: wall[k].append(w); user[k].append(u)
        if any((OUT / ("out-" + k)).read_bytes() != (OUT / "out-old").read_bytes() for k in KINDS): raise SystemExit("other bytes")
    print("\n%s, %d bytes of records" % (f.stem, (OUT / "out-old").stat().st_size)); inst = {}
    for k in KINDS:
        note = "" if k == "old" else "   saving in each round: wall %s %%, user %s %%" % (q([100 * (1 - b / a) for a, b in zip(wall["old"], wall[k])]), q([100 * (1 - b / a) if a else 0 for a, b in zip(user["old"], user[k])]))
        if valgrind:
            c = OUT / ("cg." + f.stem + "." + k); run([valgrind, "--tool=callgrind", "--callgrind-out-file=" + str(c), str(image[k])], wire, OUT / "out-v")
            if (OUT / "out-v").read_bytes() != (OUT / "out-old").read_bytes(): raise SystemExit("other bytes under valgrind")
            inst[k] = int(re.search(r"^(?:summary|totals): (\d+)", c.read_text(), re.M)[1]); note = "   instructions %.2f million%s" % (inst[k] / 1e6, "" if k == "old" else " (%.1f %% fewer)" % (100 - 100 * inst[k] / inst["old"])) + note
        print("  %-6s wall ms %s   user ms %s%s" % (k, q(wall[k]), q(user[k]), note), flush=True)
