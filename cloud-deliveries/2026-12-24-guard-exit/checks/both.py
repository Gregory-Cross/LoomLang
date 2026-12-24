"""both.py FIRST SECOND EVALUATOR WORK [--depths 1,2,3,64] [--part K/N] [--e3 | --cases] : images of the two trees side by side, on Linux.
Each document that can be compiled (edition 4's set, the starts of cases() below; with --e3 edition 3's set too) becomes an image of FIRST and one of SECOND for each limit on open
calls, and runs for both observers. The records must be the same bytes. Exit and standard error may differ only where edition 4's OWN limit stopped the run. Whether it did
is decided without the exit: FIRST's record leaves the evaluator's, and own_stop of the set's runner says `stack guard`. There FIRST must give 0 and nothing, SECOND 3 and
`m1 child: stack guard`. For edition 4 a run of SECOND with exit 0 must be the evaluator's record, all of it."""
import argparse, collections, hashlib, importlib.util, json, lzma, os, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P = argparse.ArgumentParser(); P.add_argument("trees", nargs=2); P.add_argument("evaluator"); P.add_argument("work"); P.add_argument("--depths", default="1,2,3,64"); P.add_argument("--part", default="1/1"); P.add_argument("--e3", action="store_true"); P.add_argument("--cases", action="store_true"); P.add_argument("--worker", default="")
A = P.parse_args(); K, N = map(int, A.part.split("/")); DEPTHS = [int(x) for x in A.depths.split(",")]; OBS = ("ordinary", "linked-exact"); sys.dont_write_bytecode = True
T = [Path(x).resolve() for x in A.trees]; W = Path(A.work).resolve(); SHIM = T[0] / "compiler/m2/editions/E3/tests/linux"

def raw(d): return (json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
def cases():
    """The nasty ones, for both editions, limit 5: f(x) = f(x) + 1 under main, whose 5th open frame asks at f.c visit 4."""
    for profile in ("a3b-pair", "a4-pair"):
        for name, plan, grant in [("own", None, {}), ("work-at-limit", None, None), *[(f"{after}-{visit}-{cause.split()[0]}", dict(selection=["f", "c", visit], after=after, cause=cause), {})
                for after in ("before-quote", "hold", "commit") for visit in (3, 4, 5) for cause in ("stack guard", "memory guard", "tea")]]:
            f = dict(parameters=["x"], root="r", sites=dict(a=["local", "f.x"], c=["call", "f", ["a"]], k=["literal", "one"], r=["prim", "add", ["c", "k"]]))
            m = dict(parameters=["x"], root="r", sites=dict(a=["local", "main.x"], r=["call", "f", ["a"]]))
            d = dict(batch="T", start="n-" + name, selection=["f", "c", 2], admissions=dict(h="input"), offered=["h"], builtin_pool=[], grant=dict(W=10 if grant is None else 1000, C=1000), pool=dict(input=5, one=1), declarations={},
                     context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=plan or "no-external-interruption", descriptors=dict(canonical="K0", hash="H0", profile=profile)), program=dict(entry="main", definitions=dict(main=m, f=f)))
            yield profile[:2] + "-" + name, raw(d), [5]

def documents():
    yield from cases()
    if A.cases: return
    for l in (T[0] / "compiler/m2/editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")[:-1]: yield "E4 " + json.loads(l)["start"], l + b"\n", DEPTHS
    if A.e3:
        s = importlib.util.spec_from_file_location("e3run", T[0] / "compiler/m2/editions/E3/tests/run.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        for n, b in m.load()["documents"].items(): yield "E3 " + n, b, DEPTHS

if A.worker:        # one tree: prints for each document and limit the digest of the C text and where the units lie
    t = Path(A.worker); sys.path.insert(0, str(t / "compiler/m2/machine")); import a1_bundle, a1_emit
    for line in sys.stdin.buffer:
        text, depths = json.loads(line); b = text.encode(); out = []
        for d in depths:
            try: units, _ = a1_bundle.bundle(b, "production", None, 0, depth=d); wires = [a1_emit.prepare(b, o)[1] for o in OBS]
            except (ValueError, KeyError) as e: out = ["refused: " + str(e)[:80]]; break
            key = hashlib.sha256(b"".join(n.encode() + units[n] for n in sorted(units))).hexdigest()[:24]; f = W / "units" / key
            if not f.exists():
                g = f.with_name(key + str(os.getpid())); g.mkdir(parents=True)
                for n, u in units.items(): (g / n).write_bytes(u)
                try: g.rename(f)
                except OSError: pass
            out.append([key, [w.hex() for w in wires]])
        print(json.dumps(out), flush=True)
    sys.exit()

def is_four(b):
    try: return json.loads(b)["context"]["descriptors"]["profile"] == "a4-pair"
    except (ValueError, KeyError, TypeError): return False
helpers = {}
def units(t, b, depths):
    p = helpers.setdefault(t, None) or subprocess.Popen([sys.executable, "-B", __file__, *A.trees, A.evaluator, A.work, "--worker", str(t)], stdin=subprocess.PIPE, stdout=subprocess.PIPE); helpers[t] = p
    p.stdin.write(json.dumps([b.decode(), depths]).encode() + b"\n"); p.stdin.flush(); return json.loads(p.stdout.readline())
objects = {}
def image(key):
    """The image, one object for equal units and headers. Runs in one thread for each part."""
    f, made = W / "units" / key, W / "images" / key
    if made.exists(): return made
    made.parent.mkdir(exist_ok=True); heads = b"".join(h.read_bytes() for h in sorted(f.glob("*.h"))); parts = []
    for c in sorted(f.glob("*.c")):
        k = hashlib.sha256(heads + c.name.encode() + c.read_bytes()).hexdigest()[:24]; o = W / "objects" / (k + ".o"); parts.append(o)
        if not o.exists():
            o.parent.mkdir(exist_ok=True); x = o.with_suffix("." + str(os.getpid())); subprocess.run(["gcc", "-std=c11", "-O0", "-w", "-I", str(SHIM), "-c", c.name, "-o", str(x)], cwd=f, check=True); x.rename(o)
    x = made.with_suffix("." + str(os.getpid())); subprocess.run(["gcc", *map(str, parts), "-o", str(x)], check=True); x.rename(made); return made
def run(program, wire):
    r, w = os.pipe(); a, b = os.pipe()
    p = subprocess.run([str(program)], input=wire, capture_output=True, pass_fds=(w, b), env=dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(b), LOOM_M2_CHALLENGE="0" * 32), timeout=120)
    for x in (r, w, b): os.close(x)
    live = os.read(a, 8192); os.close(a); return p.returncode, p.stdout, p.stderr.decode(), json.loads(live) if live else {}
def ask(b, o):
    d = json.loads(b); r = subprocess.run([A.evaluator, d.get("fixture_key") or d["batch"] + "/" + d["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=120, preexec_fn=lambda: __import__("resource").setrlimit(1, (1 << 24,) * 2)); return r.returncode, r.stdout

sys.path.insert(0, str(T[0] / "compiler/m2/editions/E4/tests"))
def main():
    s = importlib.util.spec_from_file_location("e4run", T[0] / "compiler/m2/editions/E4/tests/run.py"); R = importlib.util.module_from_spec(s); s.loader.exec_module(R)
    with lzma.open(T[0] / "compiler/m2/editions/E4/tests/records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f: stored = {(n, o): t.encode() for n, o, t in map(json.loads, f)}
    W.mkdir(parents=True, exist_ok=True); seen, bad = collections.Counter(), []
    for i, (name, b, depths) in enumerate(documents()):
        if i % N != K - 1: continue
        four = is_four(b)
        try: got = [units(t, b, depths) for t in T]
        except Exception as e: seen["E3 document that isn't UTF-8 or JSON"] += 1; continue
        if type(got[0][0]) is str: seen["not compiled"] += 1; bad += [] if got[0] == got[1] else [[name, got[0], got[1]]]; continue
        due = {}
        for depth, x, y in zip(depths, *got):
            p, q = image(x[0]), image(y[0])
            if not four: seen["edition 3: images with the same bytes" if p.read_bytes() == q.read_bytes() else "edition 3: OTHER IMAGE"] += 1; bad += [] if p.read_bytes() == q.read_bytes() else [[name, depth, "another image of edition 3"]]
            for o, u, v in zip(OBS, x[1], y[1]):
                if o not in due: due[o] = stored.get((name[3:], o)) if name.startswith("E4 ") and (name[3:], o) in stored else ask(b, o)[1]
                a, c = run(p, bytes.fromhex(u)), run(q, bytes.fromhex(v)); own = four and a[1] != due[o] and a[1] and R.own_stop(due[o], a[1]) or ""
                limit = own.startswith("stack guard"); want = (3, a[1], "m1 child: stack guard\n") if limit else a[:3]
                live = {k: z for k, z in a[3].items() if k != "status"} == {k: z for k, z in c[3].items() if k != "status"} and (limit or a[3] == c[3])
                right = u == v and c[:3] == want and live and (not limit or a[0::2] == (0, "")) and (not four or c[0] or c[1] == due[o])
                kind = "edition %d, %s" % (4 if four else 3, "own limit: exit 0 -> 3" if limit else "exit %d, the same" % a[0]); seen[kind] += 1
                if name[:3] in ("a3-", "a4-"): print(name, o, "limit", depth, "|", a[0], "->", c[0], repr(c[2]), "|", "own stop" if limit else "as the evaluator" if a[1] == due[o] else "leaves the evaluator")
                if not right: bad.append([name, o, depth, a[0], a[2][:80], c[0], c[2][:80], a[1] == c[1], own])
    print(json.dumps(dict(part=A.part, seen=dict(sorted(seen.items())), bad=len(bad), first=bad[:6]))); return bool(bad) or not seen
sys.exit(main())
