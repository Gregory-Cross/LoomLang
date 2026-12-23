"""compile_selection.py REF AUTHOR_FOLDER REPOSITORY : COMPILE-SELECTION.json and COMPILE-DOCS.jsonl. Nothing is compiled here.
A programme of S01 to S10 has one definition by rules, loop: order.1 gives the third parameter, everything else the body newN. `rooted` writes it as an analysis of the first parameter.
That adds one paid read (loop.look) and one analysis in each activation of loop. Every other site and visit stays."""
import copy, json, os, sys
from collections import Counter
from walk import replay, ref
import gaps
REF, F, REPO = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(REPO, "compiler/m2", x) for x in ("development", "machine", "integration")]
import a1_emit
RULES = [{"patterns": [["con", "order", 1, []], ["var", "n"], ["var", "a"]], "body": "done"}, {"patterns": [["var", "m"], ["var", "n"], ["var", "a"]], "body": "newN"}]
def rooted(d, name):
    d = copy.deepcopy(d); f = d["program"]["definitions"]["loop"]; assert f.pop("rules") == RULES and f["parameters"] == ["mode", "n", "acc"]
    back = {"loop.r0.a": "loop.acc", "loop.r1.a": "loop.acc", "loop.r1.n": "loop.n"}
    f["sites"] = {k: ["local", back.get(n[1], n[1])] if n[0] == "local" else n for k, n in f["sites"].items()}
    f["sites"].update(look=["local", "loop.mode"], pick=["case_of", "look", "order", [[1, "done"]], "newN"]); f["root"] = "pick"; d["start"] = name; return d
def ruled(d): return any("rules" in x for x in d["program"]["definitions"].values())
def takes(d):
    try: a1_emit.emit(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "production"); return ""
    except ValueError as e: return str(e)
def run(d): return replay(d, ref.records(ref.run(REF, d, "linked-exact")[1]))
docs = [json.loads(l) for f in sorted(os.listdir(F)) if f.startswith("DOCUMENTS") for l in open(os.path.join(F, f))]
answers = [json.loads(l) for f in sorted(os.listdir(F)) if f.startswith("ANSWERS") for l in open(os.path.join(F, f))]
plain = [d["start"] for d in docs if not ruled(d)]; assert not any(takes(d) for d in docs if not ruled(d)); cover = Counter()
print("author's documents without rules:", len(plain), "all taken by the emitter; one with rules:", takes(docs[0]))
out = []
for kind, d, e in gaps.cases():
    if ruled(d): continue
    assert takes(d) == ""; out.append(dict(name=d["start"], **{"from": "own, " + kind}, document=d)); cover[e["row"], e["phase"]] += 1
own = len(out); want = {}
mine = set(gaps.LATER)
for d, a in zip(docs, answers):
    if a["kind"] != "scheduled" or "loop" not in d["program"]["definitions"]: continue
    e = a["last_event"]; i = e["site"]; p = e["phase"]; late = i[2] > 1
    if e["planned_row"] not in mine and (e["planned_row"] != "top.entry" or p != "before-quote"):
        k = (e["planned_row"], p)
        if k not in want or late and want[k][1]["last_event"]["site"][2] == 1: want[k] = (d, a)
    for k in [("subject", p)] * bool(e["subjects"]) + [("jump", p)] * e["jump_candidate"] + [("after a jump", p)] * (i[:2] == ["loop", "oldN"] and late): want.setdefault(k, (d, a))
names = set()
for (k, p), (d, a) in sorted(want.items()):
    if d["start"] in names: continue
    names.add(d["start"]); r = rooted(d, d["start"] + "-ROOTED"); assert takes(r) == "", takes(r)
    g = run(r); h = run(d); turns = len({x["activation"] for x in g["events"] if x["site"][0] == "loop"}); s, t = g["stop"], h["stop"]
    if a["last_event"]["site"][0] == "loop" and g["events"][-1]["activation"] != h["events"][-1]["activation"]: raise SystemExit("activation")
    assert [s[x] for x in ("definition", "occurrence", "visit", "after", "outstanding_at_stop")] == [t[x] for x in ("definition", "occurrence", "visit", "after", "outstanding_at_stop")] and g["cuts"] == h["cuts"], d["start"]
    assert s["committed_prefix"] == t["committed_prefix"] + turns and s["committed_pair"] == [t["committed_pair"][0] + turns, t["committed_pair"][1]], (d["start"], turns)
    out.append(dict(name=r["start"], **{"from": d["start"]}, document=r)); cover[a["last_event"]["planned_row"], p] += 1
for a in answers:
    if a["name"] in plain: cover[a["last_event"]["planned_row"], a["last_event"]["phase"]] += 1
with open(os.path.join(HERE, "COMPILE-DOCS.jsonl"), "w") as f:
    for x in out: f.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
sel = dict(note="author: names in the author's DOCUMENTS files, as they are. derived: names in COMPILE-DOCS.jsonl. Expected records are the reference evaluator's.", author=plain, derived=[x["name"] for x in out])
json.dump(sel, open(os.path.join(HERE, "COMPILE-SELECTION.json"), "w"), indent=1)
print("derived: own", own, "rewritten", len(out) - own, "| all names", len(plain) + len(out)); rows = sorted({k[0] for k in cover})
for r in rows: print("  %-24s" % r, [cover[r, p] for p in gaps.POINTS])
# Planted faults: a wrong rewriting must be seen.
d = next(d for d in docs if d["start"] == "M002"); r = rooted(d, "x"); r["program"]["definitions"]["loop"]["sites"]["pick"][3][0][0] = 2
print("plant, the arm of order.2 in place of order.1:", "seen" if run(r)["stop"] != run(d)["stop"] and not run(r)["stop"] else "MISSED"); print("plant, a document with rules:", takes(docs[0]))
