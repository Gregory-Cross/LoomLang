"""compare.py REFERENCE SECOND.py FIRST COUNT: drawn programs, each with a large grant, then at the price, one work
below and one construction below. Compares every event, and each member of the lines of put. Exit 1 on a difference."""
import collections, json, resource, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import draw, kit
KEYS = "activation event site visit balances_before requested deficits event_debit settled phase".split()
PUT = "source fragments holds_reached holds_released holds_consumed committed_pair committed_prefix_after terminal pending_primitives".split()
def small(): resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))   # a planted fault can make a value that holds itself
def reference(exe, doc):
    d = kit.raw(doc)
    p = subprocess.run([exe, f"{doc['batch']}/{doc['start']}", "ordinary", "program-stdin", str(len(d))], input=d, capture_output=True, preexec_fn=small)
    if p.returncode == 2 and not p.stdout: return {"refused": True}
    if p.returncode: return {"broken": p.returncode, "words": p.stderr.decode()[:300]}
    rows = [json.loads(x) for x in p.stdout.splitlines()]
    if rows[-1]["kind"] == "pre-entry": return {"report": rows[-1]["report"]["cause"]}
    ev = []
    for r in rows:
        if r["kind"] != "private-event": continue
        e = {k: r[k] for k in KEYS}
        last = r["fragments"][-1] if r["fragments"] else {}
        e["reference"] = last["publication"].get("reference") if last.get("phase") == "Commit" else None
        if r["event"] == "put": e.update({k: r[k] for k in PUT if k in r})
        ev.append(e)
    return {"events": ev, "projection": rows[-1]["projection"]}
def second(prog, docs):
    p = subprocess.run([sys.executable, "-I", prog], input=b"\n".join(map(kit.raw, docs)) + b"\n", capture_output=True)
    out = p.stdout.splitlines()
    if len(out) != len(docs): raise SystemExit(f"second evaluator broke off after {len(out)} of {len(docs)}: {p.stderr.decode()[-1500:]}")
    return [json.loads(x) for x in out]
def first_difference(a, b, path=""):
    if type(a) != type(b): return path, a, b
    if type(a) is dict:
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: return f"{path}/{k}", a.get(k, "absent"), b.get(k, "absent")
            d = first_difference(a[k], b[k], f"{path}/{k}")
            if d: return d
    elif type(a) is list:
        for k, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, f"{path}/{k}")
            if d: return d
        if len(a) != len(b): return path, f"{len(a)} entries", f"{len(b)} entries"
    elif a != b: return path, a, b
def ending(t):
    if "events" not in t: return next(iter(t))
    p = t["projection"]
    return "result" if "result" in p else "failure" if "failure" in p else "cut " + p["stop"]["axis"] if "axis" in p["stop"] else "host stop"
def block(exe, prog, seeds):
    docs = [draw.document(s) for s in seeds]; full = [reference(exe, d) for d in docs]
    for s, d, t in zip(list(seeds), list(docs), list(full)):
        if ending(t) not in ("result", "failure"): continue
        W = sum(e["event_debit"][0] for e in t["events"]); C = sum(e["event_debit"][1] for e in t["events"])
        for w, c in [(W, C), (W - 1, C), (W, C - 1)]:
            if w < 0 or c < 0: continue
            e = json.loads(json.dumps(d)); e["grant"] = {"W": w, "C": c}; docs.append(e); full.append(reference(exe, e))
    count, diffs = collections.Counter(), []
    for d, a, b in zip(docs, full, second(prog, docs)):
        count["end: " + ending(a)] += 1
        for e in a.get("events", ()):
            if e["event"] == "put":
                st = next((f for f in e["fragments"] if f["phase"] == "Stage"), None)
                count["put: " + (st["route"] if st else e["phase"])] += 1
        x = first_difference(a, b)
        if x: diffs.append((d["start"], d["grant"], x))
    return count, diffs
def main(exe, prog, first, n, quiet=False, workers=4):
    size = 125; count, diffs = collections.Counter(), []
    with ThreadPoolExecutor(workers) as ex:
        for c, d in ex.map(lambda a: block(exe, prog, range(a, min(a + size, first + n))), range(first, first + n, size)): count += c; diffs += d
    if not quiet:
        print(json.dumps(dict(sorted(count.items())), indent=1)); print(sum(v for k, v in count.items() if k.startswith("end")), "runs of", n, "programs,", len(diffs), "differ")
        for d in diffs[:8]: print(*d[:2], d[2][0], "\n   reference", json.dumps(d[2][1])[:300], "\n   second   ", json.dumps(d[2][2])[:300])
    return count, diffs
if __name__ == "__main__": sys.exit(1 if main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))[1] else 0)
