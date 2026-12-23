"""faults.py STARTS.jsonl OUT.json [--only ID,...] [--first]
Builds each mutant of mutants.json in build/ID (4 at a time; the binary is kept with the digest of its source, so a second
run builds nothing), runs every start for both observers (3 mutants at a time, 5 s and 2 GB of address space for each run)
and writes OUT.json: {"baseline_starts":n,"mutants":{id:{"built":bool,"kills":[BATCH/START,...],"timeouts":n}}}.
A kill is a start whose exit or stdout differs from the baseline's for some observer; a run without an answer in time is
such a difference and is also counted in timeouts. After 40 timeouts a mutant's remaining starts are left out
("cut_after": number of runs made). With --first a mutant is left as soon as a block of runs holds a kill, so its list
of kills is not complete, but whether it is killed at all is known much sooner. A mutant that doesn't build has "built": false, "error", and no kills."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; S = H.parent
REF, TREE, BUILD = S / "ref", S / "tree/reference/ocaml", H / "build"
BATCH = next(p for p in (S / "batch", H / "batch") if p.is_file())
SECONDS, MEMORY_KB, CHUNK, CUT = 5, 2 * 1024 * 1024, 200, 40
AFTER = ["admission", "driver"]
ORDER = ["early", "nat", "json", "json_in", "probe_switch", "core", "resolved_graph", "arithmetic", "program", "admission", "driver"]
spec = importlib.util.spec_from_file_location("ocaml_run", TREE / "run.py")
sys.path.insert(0, str(TREE)); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
SOURCE = (TREE / "src/program.ml").read_bytes()

def staged(data):
    """the project's own staging of program.ml, regular profile, for whatever bytes it is given"""
    pin = dict(path="program.ml", bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    return R.guard_profile(R.program_profile(data, False, pin, "program.ml"), False)

def build(m):
    data = SOURCE
    for e in m["edits"]:
        old = e["old"].encode()
        if data.count(old) != 1: return "an edit's old text doesn't occur exactly once"
        data = data.replace(old, e["new"].encode())
    d, key = BUILD / m["id"], hashlib.sha256(data).hexdigest()
    if (d / "evaluator").exists() and (d / "source.sha256").exists() and (d / "source.sha256").read_text() == key: return None
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for p in REF.iterdir():
        if p.suffix in (".cmi", ".cmx", ".o") and p.stem != "program": (d / p.name).symlink_to(p)
    (d / "program.cmi").symlink_to(REF / "program.cmi")
    try: (d / "program.ml").write_bytes(staged(data))
    except ValueError as x: return "staging: " + str(x)
    for n in AFTER:
        for ext in (".cmx", ".o"): (d / (n + ext)).unlink()
        shutil.copy(REF / (n + ".ml"), d)
        if n != "driver": (d / (n + ".mli")).symlink_to(REF / (n + ".mli"))
    (d / "program.mli").symlink_to(REF / "program.mli")
    for n in ["program"] + AFTER:
        # -o keeps ocamlopt from writing through the links to ref: .cmi of a module with .mli is only read
        if n == "driver": (d / "driver.cmi").unlink()
        c = subprocess.run(["ocamlopt", "-w", "-a", "-c", "-open", "Early", n + ".ml"], cwd=d, capture_output=True, text=True)
        if c.returncode: return n + ".ml: " + c.stderr[:1500]
    c = subprocess.run(["ocamlopt", "-o", "evaluator"] + [n + ".cmx" for n in ORDER], cwd=d, capture_output=True, text=True)
    if c.returncode: return "link: " + c.stderr[:1500]
    for p in list(d.iterdir()):
        if p.name not in ("evaluator",): p.unlink()
    (d / "source.sha256").write_text(key)
    return None

def runs(evaluator, lines, cut=None, base=None):
    out, late = [], 0
    for k in range(0, len(lines), CHUNK):
        part = lines[k:k + CHUNK]
        c = subprocess.run(["bash", "-c", 'ulimit -v %d; ulimit -c 0; exec "$@"' % MEMORY_KB, "x", str(BATCH), str(evaluator), "0", "1", str(SECONDS)],
                           input=b"".join(part), capture_output=True, env=dict(os.environ, HASH="1"))
        got = [l.split(b"\t")[1:3] for l in c.stdout.splitlines()]
        if len(got) != len(part): raise RuntimeError("%s: %d answers for %d runs" % (evaluator, len(got), len(part)))
        out += [tuple(g) for g in got]; late += sum(g[0] == b"T" for g in got)
        if cut and late >= cut: break
        if base and out[k:] != base[k:k + CHUNK]: break
    return out, late

def main():
    args, only = sys.argv[1:], None
    first = "--first" in args; args = [a for a in args if a != "--first"]
    if "--only" in args: k = args.index("--only"); only = args[k + 1].split(","); del args[k:k + 2]
    starts, target = Path(args[0]), Path(args[1])
    bank = json.loads((H / "mutants.json").read_text(encoding="utf-8"))
    if only:
        missing = set(only) - {m["id"] for m in bank}
        if missing: sys.exit("no such mutant: " + ", ".join(sorted(missing)))
        bank = [m for m in bank if m["id"] in only]
    lines, keys = [], []
    for raw in starts.read_bytes().splitlines():
        if not raw.strip(): continue
        d = json.loads(raw); key = d["batch"] + "/" + d["start"]
        for o in ("ordinary", "linked-exact"): lines.append(o.encode() + b"\t" + key.encode() + b"\t" + raw + b"\n"); keys.append(key)
    if not lines or len(set(keys)) * 2 != len(keys): sys.exit("no start, or a start key twice")
    BUILD.mkdir(exist_ok=True); t = time.time()
    with ThreadPoolExecutor(4) as pool: faults = dict(zip([m["id"] for m in bank], pool.map(build, bank)))
    broken = [i for i, x in faults.items() if x]
    print("%d mutants built in %.0f s, %d don't build %s" % (len(bank) - len(broken), time.time() - t, len(broken), broken), file=sys.stderr, flush=True)
    base, late = runs(REF / "evaluator", lines)
    if late: sys.exit("the baseline has %d timeouts" % late)
    result, t = {}, time.time()
    def one(m):
        if faults[m["id"]]: return dict(built=False, kills=[], timeouts=0, error=faults[m["id"]])
        got, late = runs(BUILD / m["id"] / "evaluator", lines, CUT, base if first else None)
        kills = sorted({k for k, b, g in zip(keys, base, got) if b != g})
        r = dict(built=True, kills=kills, timeouts=late)
        r["crash_only"] = bool(kills) and not any(b != g and g[0] in (b"0", b"4") for b, g in zip(base, got))
        if len(got) < len(lines): r["cut_after"] = len(got)
        return r
    with ThreadPoolExecutor(3) as pool:
        for n, (m, r) in enumerate(zip(bank, pool.map(one, bank)), 1):
            result[m["id"]] = r
            if n % 50 == 0: print("%d of %d run, %.0f s" % (n, len(bank), time.time() - t), file=sys.stderr, flush=True)
    target.write_text(json.dumps(dict(baseline_starts=len(lines) // 2, mutants=result), indent=1) + "\n")
    alive = [i for i, r in result.items() if r["built"] and not r["kills"]]
    print("%d starts, %d mutants, %d killed, %d not, %d not built" % (len(lines) // 2, len(bank), sum(bool(r["kills"]) for r in result.values()), len(alive), len(broken)))
    for i in alive: print("  not killed:", i)
if __name__ == "__main__": main()
