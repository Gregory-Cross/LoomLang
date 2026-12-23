"""Which document notices which fault. Appends to OUT one line for each fault: {"id", "noticed": {document: observers}, "stuck": n}.
python3 -B matrix.py evaluator SOUND PLANTED_FOLDER CANDIDATES.jsonl OUT [PART/OF]     each fault is PLANTED_FOLDER/ID/ref
python3 -B matrix.py compiled  SOUND PLANTED_FOLDER CANDIDATES.jsonl OUT [PART/OF]     each fault is a tree PLANTED_FOLDER/ID
CANDIDATES: [name, hex of the document] in each line. A document notices a fault under an observer when the answer isn't that of the sound evaluator:
for a run or a report the exact records, for a refusal that it is refused and the number of grounds if the evaluator counts them.
Messages are not compared: they pin a program, not the edition. A time over the limit counts as another answer."""
import concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import observe
def signature(code, out, err):
    if code == 0: return hashlib.sha256(out).hexdigest()
    m = re.search(r"has (\d+) pre-entry faults", err); return "exit %d, %d bytes, %s grounds" % (code, len(out), m[1] if m else "no")
def ask(program, raw, o):
    try: return signature(*observe.evaluator(program, raw, o, timeout=5))
    except subprocess.TimeoutExpired: return "no answer in time"
def load(path): return [(n, bytes.fromhex(h)) for n, h in map(json.loads, open(path))]
def every(tree, cands):
    p = subprocess.run([sys.executable, "-B", __file__, "one", tree, cands], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(tree + p.stderr[-600:])
    return json.loads(p.stdout.splitlines()[-1])
def main():
    kind, sound, planted, cands, out = sys.argv[1:6]; part, of = map(int, (sys.argv[6] if len(sys.argv) > 6 else "0/1").split("/")); docs = load(cands)
    ids = sorted(p.name for p in Path(planted).iterdir() if p.is_dir())[part::of]; done = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as pool:
        raws = dict(docs); jobs = [(n, o) for n, _ in docs for o in observe.OBSERVERS]
        cache = Path(cands + ".sound.json")
        if kind == "compiled": base = {tuple(k): v for k, v in every(sound, cands)}
        elif cache.exists(): base = {tuple(k): v for k, v in json.loads(cache.read_text())}
        else:
            base = dict(zip(jobs, pool.map(lambda j: ask(sound, raws[j[0]], j[1]), jobs))); cache.write_text(json.dumps([[k, v] for k, v in base.items()]))
        for i in ids:
            if i in done: continue
            noticed = {}
            if kind == "evaluator":
                for j, s in zip(jobs, pool.map(lambda j: ask(str(Path(planted) / i / "ref"), raws[j[0]], j[1]), jobs)):
                    if s != base[j]: noticed.setdefault(j[0], []).append(j[1][0])
            else:
                for (n, o), s in every(str(Path(planted) / i), cands):
                    if s != base[n, o]: noticed.setdefault(n, []).append(o[0])
            with open(out, "a") as f: f.write(json.dumps(dict(id=i, noticed=noticed)) + "\n")
def one():
    import compiled
    tree, docs = sys.argv[2], load(sys.argv[3])
    with tempfile.TemporaryDirectory() as t:
        c = compiled.Compiled(tree, t)
        def go(d):
            a = c.answers(d[0], d[1], observe.OBSERVERS)
            return [((d[0], o), "waits" if isinstance(a, str) else signature(*a[o])) for o in observe.OBSERVERS]
        with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool: print(json.dumps([x for r in pool.map(go, docs) for x in r]))
if __name__ == "__main__": one() if sys.argv[1] == "one" else main()
