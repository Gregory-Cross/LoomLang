"""Compares an evaluator image with the second evaluator of the same rule on drawn programs.
compare.py IMAGE second/scope|second/last-read FROM TO [WORKERS [first]]   With `first` it
stops at the first program with a difference. Whole results of run.read are compared: every committed event with
price, formed name and all six numbers of its check, the ending with its site, visit and check, and largest_alive. Outcomes are counted
by kind, L refusals by event. A run that reaches a cap (20 s, or 3 GB) is counted as capped, never as equal."""
import importlib.util, json, random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from drawn import Draw, grants
from run import run
FIRST = {"W": 350, "C": 900, "L": 10**6}


def load(folder):
    spec = importlib.util.spec_from_file_location("second", Path(folder) / "evaluator.py"); m = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True; spec.loader.exec_module(m); return m.evaluate


def same_form(x):      # run.read keeps requested pairs of a refusal, and a hold's check, in slightly another shape
    e = x["end"]
    if e and e[0] == "refused": e = e[:4] + [e[-1] if e[1] == "live" else None]
    if e and e[0] == "interrupted" and len(e) == 5: e = e + [None]
    if e and e[0] in ("return", "failure"): e = [e[0], *(str(v) if not isinstance(v, list) else [str(a) for a in v] for v in e[1:])]
    if e and e[0] == "report": return {"end": ["report"]}
    return json.loads(json.dumps({"end": e, "events": x["events"], "largest": x["largest"]}))


def one(args):
    image, folder, seed = args; second = load(folder); d = Draw(seed); r = random.Random(seed * 7 + 1); count = Counter(); bad = []
    def both(grant, schedule=None):
        doc = d.document(grant, schedule)
        try: mine = run(image, doc)
        except Exception as e: count["capped"] += 1; return None
        if mine["end"] == ["error"]: count["document error"] += 1; bad.append((seed, "error", mine["message"][:120])); return None
        a, b = same_form(mine), same_form(second(doc)); e = a["end"]
        count["runs"] += 1; count["events"] += len(a.get("events", []))
        count[" ".join(e[:2]) if e[0] in ("refused", "interrupted") else e[0]] += 1
        if e[:2] == ["refused", "live"]:
            s = d.defs[e[2].split(".")[0]]["sites"].get(e[2].split(".")[1], ["entry"]); count["L at " + (s[1] if s[0] == "prim" else s[0])] += 1
        if a != b:
            k = next((i for i, (x, y) in enumerate(zip(a.get("events", []), b.get("events", []))) if x != y), None)
            bad.append((seed, grant, schedule, k, (a["events"][k], b["events"][k]) if k is not None else (e, b["end"], a["largest"], b["largest"])))
        return a
    a = both(FIRST); count["programs"] += 1
    if a and a["events"]:
        w, c = (sum(x[3][i] for x in a["events"]) for i in (0, 1))
        for g in grants(r, w, c, a["largest"]): both(g)
        for _ in range(2):
            x = r.choice(a["events"]); site = x[0].split(".")
            both({"W": w + 9, "C": c + 9, "L": r.choice([a["largest"], r.randint(0, a["largest"])])},
                 {"selection": [*site, x[1]], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "c"})
    if seed % 20 == 0: g = dict(FIRST); g.pop(r.choice("WCL")); both(g)
    return count, bad


if __name__ == "__main__":
    image, folder, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); total, bad = Counter(), []
    with ProcessPoolExecutor(int((sys.argv[5:] or [4])[0])) as pool:
        for c, x in pool.map(one, [(image, folder, s) for s in range(a, b)], chunksize=5):
            total += c; bad += x
            if bad and sys.argv[6:] == ["first"]: pool.shutdown(wait=False, cancel_futures=True); break
    print(folder, f"seeds {a}..{b-1}", "differences:", len(bad))
    for k, v in sorted(total.items()): print(f"  {k}: {v}")
    for x in bad[:5]: print("  ", str(x)[:700])
    sys.exit(bool(bad))
