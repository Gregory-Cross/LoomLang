"""Draws starts, runs them on the image, replays every record; then plants faults. Author: the reviewer.
usage: run_replay.py SEEDS  (writes replay-results.txt)"""
import sys, os, json, random, copy, collections, threading
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, S + "/rev/checks"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import envelope, text
import subprocess
from gen import draw
from replay import replay, Wrong, rooms_of
IMG = S + "/build-new/evaluator"
DROP = {"start_context", "pending_arguments", "pending_construction", "pending_primitives", "source", "private_projection_accesses"}
def thin(o): return {k: v for k, v in o.items() if k not in DROP}     # what the replay does not need, for memory
def run(image, doc):
    data = text(doc)
    p = subprocess.run([image, "E3/" + doc["start"], "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    if len(p.stdout) > 6_000_000: raise Large()
    return p.returncode, [json.loads(l, object_hook=thin) for l in p.stdout.splitlines()], p.stderr.decode(errors="replace")
class Large(Exception): pass
def guarded(seed):
    try: yield from variants(seed)
    except Large: yield None, None, "large"
def ending(lines):
    p = lines[-1]["projection"]
    if "result" in p: return "returned"
    if "failure" in p: return "no rule matched"
    s = p["stop"]; return "refused by " + s["axis"] if "axis" in s else "stop"
def variants(seed):
    """the drawn start, and starts near its own limits, and one with a stop"""
    d = draw(seed); doc = envelope(d); r = run(IMG, doc)
    if r[0] != 0: yield doc, r, None; return
    yield doc, r, "ample"
    rnd = random.Random(seed ^ 77); ev = [l for l in r[1] if l["kind"] == "private-event"]
    w, c = ev[-1]["committed_pair"]; top = r[1][-1].get("largest_alive", 0)
    for name, g in (("L-1", {"L": top - 1}), ("L=N", {"L": top}), ("L", {"L": rnd.randint(0, top)}), ("C", {"C": rnd.randint(0, max(c - 1, 0))}), ("W", {"W": rnd.randint(0, w - 1)})):
        if min(g.values()) < 0: continue
        x = dict(doc, grant=dict(doc["grant"], **g)); yield x, run(IMG, x), name
    for after in ("before-quote", "hold", "commit"):
        e = rnd.choice(ev); x = copy.deepcopy(doc)
        x["context"]["schedule"] = {"selection": [e["definition"], e["occurrence"], e["visit"]], "after": after, "cause": "host"}
        if rnd.random() < .5: x["grant"]["L"] = rnd.randint(0, top)
        yield x, run(IMG, x), after
def features(doc, lines):
    out = set()
    for l in lines:
        if l["kind"] == "private-event": out.add("event " + l["event"])
        if l.get("transition") == "analysis-select": out.add("select " + l["selection"]["kind"])
        if l.get("transition") == "rule-selection": out.add("rules " + l["selection"])
        for f in l.get("fragments", []):
            if f["phase"] == "Stage" and "slots" in f:
                x = [json.dumps(s) for s in f["slots"] if isinstance(s, list) and s[0] == "formed"]
                if len(x) != len(set(x)): out.add("one formed value in two slots")
    return out
def main():
    seeds = int(sys.argv[1]); good = 0; bad = []; ends = collections.Counter(); checks = 0; feats = collections.Counter(); refused = collections.Counter(); kept = []
    larger = 0; programs = 0; large = 0
    for seed in range(seeds):
        for doc, r, name in guarded(seed):
            if name == "large": large += 1; continue
            if name is None:
                refused[r[0], r[2][:60]] += 1; continue
            try:
                c, _ = replay(doc, r[1])
            except (Wrong, KeyError, IndexError) as e: bad.append((seed, name, repr(e)[:400])); continue
            good += 1; checks += len(c); larger += sum(1 for v, _, _ in c if v); ends[ending(r[1])] += 1; programs += name == "ample"
            for f in features(doc, r[1]): feats[f] += 1
            if 3 <= len(c) and len(r[1]) < 300 and len(kept) < 400 and name in ("ample", "L-1"): kept.append((doc, r[1]))
    print("starts replayed and equal %d (from %d programs), unequal %d, checks compared %d, of them with V > 0: %d" % (good, programs, len(bad), checks, larger))
    print("seeds left at a record above 6 MB: %d" % large); print("refused before entry:", dict(refused)); print("endings:", dict(ends)); print("in how many starts:")
    for k, v in sorted(feats.items()): print("   %-34s %d" % (k, v))
    for b in bad[:5]: print("BAD", b)
    # planted faults: in the record (one place in a line), or in the replayer
    def ch(lines, phase): return [f for l in lines for f in l.get("fragments", []) if f["phase"] == phase]
    def f_values(d, L): x = ch(L, "LiveCheck")[-1]; x["values"] += 1
    def f_rooms(d, L): x = ch(L, "LiveCheck")[-1]; x["rooms"] += 1
    def f_growth(d, L): x = ch(L, "LiveCheck")[-1]; x["growth"] += 1; x["deficit"] = max(0, x["values"] + x["rooms"] + x["growth"] - x["limit"])
    def f_largest(d, L): L[-1]["largest_alive"] += 1
    def f_missing(d, L):
        l = [l for l in L if any(f["phase"] == "LiveCheck" for f in l.get("fragments", []))][-1]; l["fragments"] = [f for f in l["fragments"] if f["phase"] != "LiveCheck"]
    def f_name(d, L):
        x = [f for f in ch(L, "Stage") if isinstance(f.get("reference"), list) and "slots" in f]
        if x: x[-1]["reference"] = ["formed", x[-1]["reference"][1] + 1]
    def f_slot(d, L):
        for f in ch(L, "Stage"):
            for j, s in enumerate(f.get("slots", [])):
                if isinstance(s, list) and s[0] == "formed": f["slots"][j] = "e"
    def f_text(d, L):
        """the document: another room"""
        for n in d["program"]["definitions"].values(): n["parameters"] = n["parameters"] + ["extra"]
    faults = {"values+1": f_values, "rooms+1": f_rooms, "growth+1": f_growth, "largest+1": f_largest, "LiveCheck left out": f_missing, "k+1 as name": f_name, "a formed field is written as a document value": f_slot, "one parameter more in the text": f_text,
        "replayer: a let's binding is never released": "let", "replayer: a jump counts as a call": "jump", "replayer: binder of a branch holds nothing": "branch", "replayer: an operand goes before its event": "operands", "replayer: variables of a rule hold nothing (harmless, see text)": "rulevars"}
    print("planted faults over %d records: seen / changes something / harmless there" % len(kept))
    for n, f in faults.items():
        seen = same = 0
        for doc, lines in kept:
            d2, l2 = doc, lines
            if callable(f):
                d2, l2 = json.loads(json.dumps([doc, lines])); f(d2, l2)
                if d2 == doc and l2 == lines: same += 1; continue
            try: replay(d2, l2, None if callable(f) else f)
            except (Wrong, KeyError, IndexError): seen += 1
        print("   %-62s seen in %d of %d (%d records have no place for it)" % (n, seen, len(kept), same))
if __name__ == "__main__": threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
