"""Compares a patched evaluator image with mine.py on drawn programs.  against.py IMAGE FROM COUNT [--quiet] [--w N]
Counts outcomes by kind; prints every difference. Exit 1 if there is one."""
import collections, json, random, re, sys, threading
from runner import run
from mine import Run
from drawn import Draw, Loop, document
sys.setrecursionlimit(10**7); threading.stack_size(1 << 30)

FORM = {"tuple", "case", "compare", "length"}
def phases(ev):
    """The phases of L-d for an event that is checked against L; None if this table doesn't speak of it."""
    if ev["live"] is None: return None
    k = ev["kind"]; ok = ev["out"]
    p = ["Quote", "WorkCheck", "WorkHold", "SizePass"] if k in ("add", "sub") else ["Quote", "WorkCheck" if k in ("entry", "call") else "PairCheck"]
    p.append("LiveCheck")
    if ok == "refused:live": return p + (["Release"] if k in ("add", "sub") else [])
    p.append("FullHold")
    if ok == "stop:hold": return p + ["HostStop", "Release"]
    return p + ["Stage", "Commit"]

def compare(m, code, lines, err, raw):
    """All differences between my run m and the lines of the evaluator."""
    out = []
    def eq(what, a, b):
        if a != b: out.append("%s: text %r, evaluator %r" % (what, a, b))
    zero = [k for k, v in m.doc["pool"].items() if v == 0]      # E3-e gives the document's zero this name in a record
    nm = lambda x: ["canonical", "natural-zero"] if x in zero else list(x) if isinstance(x, tuple) else x
    if code: return ["exit %d %s" % (code, err.strip()[:200])]
    if b'"interned"' in raw: out.append("interned appears")
    if m.end == "missing-grant":
        eq("report", (1, "pre-entry", "missing-required-grant"), (len(lines), lines[0]["kind"], lines[0].get("report", {}).get("cause"))); return out
    evs = [l for l in lines if l["kind"] == "private-event"]; proj = lines[-1]
    eq("kind of the last line", "public-projection", proj["kind"])
    if out: return out
    eq("number of events", len(m.events), len(evs))
    for n, (a, b) in enumerate(zip(m.events, evs)):
        at = "event %d %s " % (n + 1, a["site"])
        eq(at + "site", a["site"], (b["definition"], b["occurrence"], b["visit"]))
        eq(at + "name", a["kind"], b["event"]); eq(at + "activation", a["activation"], b["activation"])
        eq(at + "balances", list(a["before"]), b["balances_before"])
        t = b["terminal"]; s = t.get("stop", {})
        o = "refused:" + s["axis"] if "axis" in s else "stop:" + s["after"] if "after" in s else "commit" if "commit" in t else "?"
        eq(at + "outcome", a["out"], o)
        ps = [f["phase"] for f in b["fragments"]]
        lc = [{k: v for k, v in f.items() if k != "phase"} for f in b["fragments"] if f["phase"] == "LiveCheck"]
        eq(at + "LiveCheck", [a["live"]] if a["live"] else [], lc)
        if phases(a): eq(at + "phases", phases(a), ps)
        if a["out"] in ("commit", "stop:commit", "stop:hold", "refused:live"): eq(at + "price", list(a["req"]), b["requested"])
        if a["out"] == "refused:live":
            w = [[a["req"][0], 0]] if a["kind"] in ("add", "sub") else []
            eq(at + "refusal", ("LiveCheck", [0, 0], w, w, [0, 0], "LiveCheck", list(a["before"])),
               (b["phase"], b["deficits"], b["holds_reached"], b["holds_released"], b["event_debit"], s["phase"], b["settled"]))
        ops = b["source"].get("operands") if isinstance(b["source"], dict) else None
        if ops is not None: eq(at + "operands", [nm(x) for x in a["operands"]], [x["reference"] for x in ops])
        if a.get("result"):
            pub = [f["publication"] for f in b["fragments"] if f["phase"] == "Commit"][0]
            eq(at + "result", list(a["result"]), pub["reference"])
    mine = [x for x in m.lines]; theirs = []
    for l in lines:
        if l["kind"] != "private-structure": continue
        if l["transition"] == "let-extension":
            x = l["reference"]; theirs.append(("let", l["binder"], x))
        elif l["transition"] == "analysis-select":
            s = l["selection"]; theirs.append(("select", l["site"], s["kind"], s.get("position")))
        elif l["transition"] == "rule-selection":
            theirs.append(("rule", l["target"], l["selection"], {"WorkCheck": "work", "LiveCheck": "live"}.get(l["phase"]) if l["selection"] == "unreached" else l["selected"]["rule"] if l["selection"] == "matched" else None))
    eq("lines between events", [x[:2] + (nm(x[2]),) if x[0] == "let" else x for x in mine], theirs)
    eq("largest_alive", m.largest, proj.get("largest_alive"))
    p = proj["projection"]
    if m.end == "return": eq("result", m.show(m.result), str(p.get("result")))
    elif m.end == "no-rule": eq("failure", True, "failure" in p)
    elif m.end in ("work", "construction", "live"): eq("axis", m.end, p.get("stop", {}).get("axis"))
    else: eq("stop", {"cause": "test"}, p.get("stop"))
    return out

def grants(body, m, r, W0):
    """Grants and schedules that make a difference near what the ample run needed."""
    w, c, n = m.w, m.c, m.largest; big = 10**6; free = W0  # a loop without end is cut by the first grant of work
    out = [(dict(W=w, C=c, L=n), None), (dict(W=w, C=c, L=n - 1), None)] if n else []
    lives = [e for e in m.events if e["live"]]
    if lives:
        e = r.choice(lives); a = e["live"]["rooms"] + e["live"]["values"] + e["live"]["growth"]
        out.append((dict(W=free, C=big, L=a - 1), None))
        i = m.events.index(e); W = sum(x["req"][0] for x in m.events[:i]); C = sum(x["req"][1] for x in m.events[:i]); q = e["req"]
        out.append((dict(W=W + q[0] - 1, C=C + q[1], L=a - 1), None))              # short in W and L at one event
        if q[1]: out.append((dict(W=W + q[0], C=C + q[1] - 1, L=a - 1), None))     # short in C and L at one event
        for after in ("before-quote", "hold", "commit"):
            out.append((dict(W=free, C=big, L=a - r.choice([0, 1])), {"selection": list(e["site"]), "after": after, "cause": "test"}))
    out.append((dict(W=r.randint(0, w), C=big, L=big), None)); out.append((dict(W=free, C=r.randint(0, c), L=big), None))
    if r.random() < .3:
        g = dict(W=w, C=c, L=n)
        for k in r.sample("WCL", r.randint(1, 3)): del g[k]
        out.append((g, None))
    e = r.choice(m.events)
    out.append((dict(W=free, C=big, L=big), {"selection": list(e["site"]), "after": r.choice(["before-quote", "hold", "commit"]), "cause": "test"}))
    out.append((dict(W=free, C=big, L=0), None))
    return out

def main():
    image, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); quiet = "--quiet" in sys.argv
    global BASE
    BASE = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else None; refused = collections.Counter(); used = 0
    kinds = collections.Counter(); at = collections.Counter(); bad = 0; events = 0; short = collections.Counter(); jumps = 0; places = 10**9; long = 0
    for seed in range(first, first + count):
        d = (Loop if "--loops" in sys.argv else Draw)(seed); r = random.Random(~seed)
        doc = document(d.document, dict(W=r.choice([120, 120, 250, 250, 500]), C=2000, L=10**6)); m = Run(doc)
        first_run = run(image, doc)
        if first_run[0] == 2 and BASE:   # refused as a document: only right if edition 3 refuses it with the same words
            e3 = json.loads(json.dumps(doc)); e3["context"]["descriptors"]["profile"] = "a3b-pair"; del e3["grant"]["L"]
            b = run(BASE, e3)
            if b[0] == 2 and b[2] == first_run[2]: refused[re.sub(r"site \S+|at .*", "", b[2]).strip()] += 1; continue
        used += 1
        todo = [(doc, m)]
        for g, s in grants(d.document, m, r, doc['grant']['W']):
            x = document(d.document, g, s, selection=r.choice(m.events)["site"]); todo.append((x, None))
        for doc, m in todo:
            m = m or Run(doc); got = run(image, doc, r.choice(["ordinary", "linked-exact"]))
            diff = compare(m, *got)
            events += len(m.events); kinds[m.end] += 1; long += len(m.events) > 100
            if m.end not in ("missing-grant",):
                places = min(places, m.worst_places)
                if m.end == "live": at[m.events[-1]["kind"]] += 1
            if diff:
                bad += 1
                if not quiet: print("DIFFERENCE seed", seed, m.end, diff[:3]); print(json.dumps(doc) if "--docs" in sys.argv else "")
                if quiet or bad > 5: print("differences", bad, "first at seed", seed, diff[0][:160]); return 1
    print(json.dumps(dict(drawn=count, first=first, compared_programs=used, refused_before_entry_as_in_edition_3=dict(refused), runs=sum(kinds.values()), events=events, runs_over_100_events=long, outcomes=dict(kinds), refused_by_L_at=dict(at),
        least_free_places=places, differences=bad)))
    return 1 if bad else 0
if __name__ == "__main__":
    code = []; t = threading.Thread(target=lambda: code.append(main())); t.start(); t.join(); sys.exit(code[0] if code else 3)
