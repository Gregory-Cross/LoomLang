"""keep.py REF AUTHOR_FOLDER REPOSITORY : which stops are the same kind of place. Writes KEEP.jsonl and prints the counts.
Two stopped documents are duplicates if they agree in: point; paid class; first or later visit; the kind of the innermost open form (let part, operand, argument, field, payload, subject, arm, callee, none);
whether a caller waits; the number of open subjects; ready self replacement; first paid event after one. Runs with little credit or without a schedule are told apart by their ending too."""
import copy, hashlib, json, os, sys
from collections import Counter
from walk import replay, ref
import gaps
REF, F, REPO = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__))
def key(d, g, row):
    e = g["events"]; x = e[-1]; s = g["stop"]; c = x["context"]
    end = "failure" if g["unmatched"] else "return" if not s else s["after"] if s["phase"] == "HostStop" else "cut " + d["context"]["schedule"]["after"]
    short = d["grant"]["W"] < 100 and not end.startswith("cut")
    return (end, row, "later" if x["site"][2] > 1 else "first", c[-1][2].split("-")[0] if c else "none", any(f[2] == "callee" for f in c), len(x["subjects"]), x["jump_candidate"], len(e) > 1 and e[-2]["jump_candidate"], short, "rules" in d["program"]["definitions"].get(d["program"]["definitions"][x["site"][0]]["sites"].get(x["site"][1], [0, 0])[1], {}) if row == "call.ordinary" else False)
def run(d): return replay(d, ref.records(ref.run(REF, d, "linked-exact")[1]))
rows = []; seen = {}
def add(d, g, row, why, where):
    k = key(d, g, row); new = k not in seen; seen.setdefault(k, d["start"])
    if new:
        p = g["projection"]; s = g["stop"]
        ending = "failure" if g["unmatched"] else "return" if not s else "host stop, " + s["after"] if s["phase"] == "HostStop" else "cut, work"
        rows.append(dict(name=d["start"], why=why, exit=0, ending=ending, result=p.get("result", p.get("failure")), W=g["paid"][0], C=g["paid"][1], paid=g["prefix"], stop=g["events"][-1]["site"] if s else None, cuts=g["cuts"], selected_debit=p["selected_debit"], available=p["available"], grade="E3, both observers", **where))
    return new
def seed(x):
    """The edition's own stopped trials, Stop01 to Stop12 of byte-cases.json: what they show is not kept a second time."""
    if isinstance(x, dict) and {"program", "context", "pool"} <= set(x):
        s = x["context"]["schedule"]
        if isinstance(s, dict):
            y = copy.deepcopy(x); y["context"]["schedule"] = "no-external-interruption"; h = run(y)["events"]; g = run(x); k = list(key(x, g, h[len(g["events"]) - 1]["planned_row"]))
            for short in (False, True) if s["after"] == "commit" else (False,): k[8] = short; seen.setdefault(tuple(k), x["start"])
    else:
        for y in x.values() if isinstance(x, dict) else x if isinstance(x, list) else (): seed(y)
seed(json.load(open(os.path.join(REPO, "compiler/m2/editions/E3/byte-cases.json")))); print("places the edition's own trials have", len(seen))
n = 0
for kind, d, e in gaps.cases():
    n += 1; row = e.get("row", "call.ordinary"); raw = ref.raw(d) + b"\n"
    why = {"L": "a stop at the second visit of " + kind, "O": "a stop in a callee while a subject of a caller is open: " + kind, "N": "a ready call without a matching rule: " + d["start"]}[d["start"][0]]
    new = add(d, run(d), row, why, dict(file="GAP-DOCS.jsonl", line=n, sha256=hashlib.sha256(raw).hexdigest()))
    if not new: print("  left out", d["start"], "as", seen[key(d, run(d), row)])
own = len(rows); print("own documents", n, "different places", own)
index = json.load(open(os.path.join(F, "INDEX.json"))); answers = [json.loads(l) for f in sorted(os.listdir(F)) if f.startswith("ANSWERS") for l in open(os.path.join(F, f))]
alone = Counter()
for i, a in zip(index["documents"], answers):
    raw = open(os.path.join(F, i["file"]), "rb").read().splitlines(keepends=True)[i["line"] - 1]; assert hashlib.sha256(raw).hexdigest() == i["sha256"]
    d = json.loads(raw)
    if a["kind"] != "scheduled": continue
    g = run(d); k = key(d, g, a["last_event"]["planned_row"]); alone[k] += 1
    if k in seen and seen[k].startswith("Stop"): print("  left out", d["start"], "as", seen[k])
    e = a["last_event"]; how = ["later visit" if e["site"][2] > 1 else "first visit"] + ["ready self replacement"] * e["jump_candidate"] + ["first event after one"] * k[7] + ["subject open"] * bool(e["subjects"])
    add(d, g, e["planned_row"], "author's %s: %s, %s, in %s" % (a["donor"], e["planned_row"], ", ".join(how), k[3]), dict(file=i["file"], line=i["line"], sha256=i["sha256"]))
print("author's 200: different places", len(alone), "most repeated", [(v, k[:4]) for k, v in alone.most_common(6)]); print("kept from the author", len(rows) - own)
seen_controls = set()
for i, a in zip(index["documents"], answers):  # one of each kind of control
    if a["kind"] == "scheduled" or a["description"] in seen_controls: continue
    seen_controls.add(a["description"]); r = a["ending"] == "return"
    rows.append(dict(name=a["name"], why="marker control: " + a["description"], exit=a["exit"], ending=a["ending"], result=a["linked_projection"]["result"] if r else None, W=a.get("committed_pair", [None])[0] if r else None, C=a["committed_pair"][1] if r else None, paid=a["committed_prefix"] if r else None, stop=None, cuts=[], file=i["file"], line=i["line"], sha256=i["sha256"]))
with open(os.path.join(HERE, "KEEP.jsonl"), "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
print("KEEP", len(rows), dict(Counter(r["ending"] for r in rows)))
