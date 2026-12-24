"""python3 whole.py TREE EVALUATOR OUT STEP COMPILER...: every STEP-th start of edition 4's set through the script's build and comparison; beside it my own
comparison: both programs run once more into files, and the files, exits and endings are compared here without the script's reader."""
import collections, concurrent.futures as cf, importlib.util, json, os, pathlib, subprocess, sys, tempfile
sys.dont_write_bytecode = True; T, EV, OUT = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:4])
spec = importlib.util.spec_from_file_location("lc", T / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
def mine(command, given, env, t, name, fds=()):
    with open(t + "/in", "wb") as f: f.write(given)
    with open(t + "/in", "rb") as i, open(t + "/" + name, "wb") as o, open(t + "/err", "wb") as e: code = subprocess.run(command, stdin=i, stdout=o, stderr=e, env=env, pass_fds=fds, timeout=100).returncode
    return code, open(t + "/err", "rb").read(300)
def one(job):
    cc, name, raw = job
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t, "p")
        try: lc.build(raw, d, cc)
        except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e: return cc, name, "NOT COMPILED", str(e)[:60]
        import a1_emit
        said = []
        for o in ("ordinary", "linked-exact"):
            a, b = lc.evaluator(EV, raw, o), lc.compiled(d, raw, o); word = lc.compare(a, b, 90)[0].split(":")[0].split(",")[0]; b.ready.close()
            key = json.loads(raw); key = key.get("fixture_key") or key["batch"] + "/" + key["start"]
            x = mine([str(EV), key, o, "program-stdin", str(len(raw))], raw, {}, t, "a"); r, w = os.pipe()
            y = mine([str(d / "program")], a1_emit.prepare(raw, o)[1], {"LOOM_M1_READY": str(w)}, t, "b", (w,)); os.close(w); os.close(r)
            p, q = open(t + "/a", "rb").read(), open(t + "/b", "rb").read()
            own = "SAME" if p == q and p.endswith(b"\n") and x == y == (0, b"") else "BOTH REFUSED" if not p and not q and x[0] == y[0] == 2 else "BROKEN OFF" if p.startswith(q) and y[0] or b"guard" in q[-3000:] else "DIFFERENT"
            said.append(word if word == own else "SCRIPT %s, I %s" % (word, own))
        return cc, name, " / ".join(sorted(set(said))), ""
t = T / "compiler/m2/editions/E4/tests"; names = [l.split("\t", 1)[0] for l in (t / "SET.tsv").read_text().splitlines()[1:]]
rows = list(zip(names, (b + b"\n" for b in (t / "starts.jsonl").read_bytes().split(b"\n"))))[::int(sys.argv[4])]
with cf.ProcessPoolExecutor(3) as pool, open(OUT, "w") as f:
    for cc in sys.argv[5:]:
        done = list(pool.map(one, [(cc, *r) for r in rows], chunksize=2)); f.writelines("\t".join(x) + "\n" for x in done if x[2] not in ("SAME", "BOTH REFUSED"))
        print(cc, lc.known(cc), len(rows), "starts:", dict(collections.Counter(x[2] for x in done)), flush=True)
