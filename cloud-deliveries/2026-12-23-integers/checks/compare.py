"""Two evaluators against each other, byte for byte, on drawn programs.
   compare.py EVALUATOR SECOND.py COUNT SEED [--jobs N] [--out FILE] [--grid]
With --grid COUNT is no number of programs but the greatest magnitude: every operation on all such operands, one work below its
price with C drawn, one construction below, and so on.
Every program runs with an ample grant; at exactly its price; one work below; one construction below; both; at a grant cut in the
middle; one below at one of its integer events; and with a stop from outside before the quote, at hold and at commit of a drawn
event. The observer alternates. Counts by row, phase and ending are printed, since two sides that agree may both do nothing."""
import argparse, collections, copy, importlib.util, json, multiprocessing as mp, random, subprocess, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import draw
sys.set_int_max_str_digits(0)

def evaluator(path, d, observer):
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    p = subprocess.run([path, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, p.stdout.decode(), p.stderr.decode()[:300]

def variants(d, r, first):
    """The same program under other grants and schedules, from the record of its first run."""
    rows = [json.loads(x) for x in first.splitlines()]; events = [e for e in rows if e["kind"] == "private-event"]
    if not events: return
    w, c = events[-1]["committed_pair"]
    def again(W=None, C=None, stop=None):
        x = copy.deepcopy(d)
        if W is not None: x["grant"]["W"] = max(0, W)
        if C is not None: x["grant"]["C"] = max(0, C)
        if stop: x["context"]["schedule"] = stop
        return x
    yield again(w, c); yield again(w - 1, c)
    if c: yield again(w, c - 1); yield again(w - 1, c - 1)
    yield again(r.randrange(w + 1), r.choice((c, r.randrange(c + 1))))
    whole = [e for e in events if e["event"][0] == "i" and e["phase"] == "Commit"]
    for e in r.sample(whole, min(2, len(whole))):
        b, q = e["committed_pair"], e["event_debit"]
        yield again(b[0] - 1, b[1] - r.choice((0, 1, q[1])))
        if q[1]: yield again(b[0], b[1] - 1); yield again(b[0], b[1] - r.randrange(1, q[1] + 1))
        for after in ("before-quote", "hold", "commit"):
            if r.random() < .34: yield again(w, c, {"selection": [e["definition"], e["occurrence"], e["visit"]], "after": after, "cause": "cut"})
    e = r.choice(events)
    yield again(w, c, {"selection": [e["definition"], e["occurrence"], e["visit"]], "after": r.choice(("before-quote", "hold", "commit")), "cause": "outside"})

def work(job):
    path, second, d, seed = job; r = random.Random(seed); seen = collections.Counter(); bad = []; mod = loaded(second)
    def one(x):
        observer = r.choice(("ordinary", "linked-exact")); code, out, err = evaluator(path, x, observer)
        try: mine = "".join(l + "\n" for l in mod.run(copy.deepcopy(x), observer)); fault = None
        except BaseException as e: mine, fault = "", type(e).__name__ + ": " + str(e)[:200]
        seen["runs"] += 1; seen[f"exit {code}"] += 1
        if fault: seen["second gives none"] += 1
        if code or fault or out != mine:
            a, b = out.splitlines(), mine.splitlines(); k = next((i for i in range(max(len(a), len(b))) if a[i:i+1] != b[i:i+1]), 0)
            bad.append({"start": x, "observer": observer, "exit": code, "stderr": err, "fault": fault, "line": k, "first": a[k:k+1], "second": b[k:k+1]})
        for line in out.splitlines():
            e = json.loads(line)
            if e["kind"] == "private-event" and e["fragments"]:
                p = e["fragments"][0].get("integer_price")
                if p: seen[p["route"] + " " + (e["terminal"].get("stop", {}).get("axis") or ("stop " + e["terminal"]["stop"]["after"] if "stop" in e["terminal"] else "paid"))] += 1
                elif any(h["kind"] == "negative" for h in e["fragments"][0].get("operand_headers", [])): seen["old operation on a negative"] += 1
            elif e["kind"] == "private-event": seen["stopped before a quote"] += 1
            elif e["kind"] == "public-projection": seen["ends: " + next(k for k in ("result", "stop", "failure") if k in e["projection"])] += 1
            else: seen[e.get("transition", e["kind"])] += 1
        return out
    first = one(d)
    if first:
        for x in variants(d, r, first): one(x)
    return seen, bad

_mod = {}
def loaded(p):
    if p not in _mod:
        spec = importlib.util.spec_from_file_location("second", p); _mod[p] = importlib.util.module_from_spec(spec); spec.loader.exec_module(_mod[p])
    return _mod[p]

def main():
    a = argparse.ArgumentParser(); a.add_argument("evaluator"); a.add_argument("second"); a.add_argument("count", type=int); a.add_argument("seed", type=int)
    a.add_argument("--jobs", type=int, default=4); a.add_argument("--out"); a.add_argument("--grid", action="store_true"); a = a.parse_args()
    jobs = [(a.evaluator, a.second, d, f"{a.seed}/{i}") for i, d in enumerate(draw.grid(a.count) if a.grid else draw.draw(a.count, a.seed))]
    seen, bad = collections.Counter(), []
    with mp.Pool(a.jobs) as pool:
        for s, b in pool.imap(work, jobs, 20): seen += s; bad += b
    print(f"{len(jobs)} programs{f', the grid up to {a.count}' if a.grid else ''}, seed {a.seed}: {seen['runs']} runs, {len(bad)} different")
    for k in sorted(seen): print(f"  {seen[k]:8}  {k}")
    if a.out: Path(a.out).write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in bad[:200]))
    return 1 if bad or not seen["runs"] else 0
if __name__ == "__main__": sys.exit(main())
