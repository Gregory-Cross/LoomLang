"""The two banks: 40 of the contributor's 505 documents, and 60 drawn programs of a3b-pair in which a call commits."""
import json, sys, collections
from pathlib import Path
S = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(S / "rig"))
import rig
from random_starts import make


def contributor(all_=False):
    rows = [l.encode() + b"\n" for l in (S / "c/0438/DOCS.jsonl").read_text().splitlines()]
    if all_:
        return rows
    return rows[:5] + [rows[5 + i * 500 // 35] for i in range(35)]


def events(data, o="ordinary"):
    code, out, err = rig.reference(data, o)
    return code, [json.loads(x) for x in out.splitlines()] if code == 0 else []


def drawn(n=60):
    cache = Path(__file__).resolve().parent / "drawn.json"
    if cache.exists():
        return [rig.raw(d) for d in json.loads(cache.read_text())]
    found, seed = [], 0
    while len(found) < n:
        seed += 1
        d = make(seed, ["add", "sub", "compare"], "a3b-pair", big=seed % 2)
        data = rig.raw(d)
        code, ev = events(data)
        if code or not any(e["kind"] == "private-event" and e["event"] == "call" and e["phase"] == "Commit" for e in ev):
            continue
        try:
            rig.a1_bundle.bundle(data, "production", None, 0)
        except ValueError:
            continue
        found.append(d)
    cache.write_text(json.dumps(found))
    return [rig.raw(d) for d in found]


def shape(bank):
    c = collections.Counter()
    for data in bank:
        d = json.loads(data)
        code, ev = events(data, "linked-exact")
        last = ev[-1] if ev else {}
        p = last.get("projection", {})
        c["end: " + ("exit %s" % code if code else "result" if "result" in p else "stop " + str(sorted(p.get("stop", {"report": 0}).items())))] += 1
        pe = [e for e in ev if e["kind"] == "private-event"]
        for k in {e["event"] for e in pe}: c["event " + k] += 1
        for k in {e["phase"] for e in pe}: c["phase " + k] += 1
        for k in {e["kind"] + " " + e.get("transition", "") for e in ev}: c["kind " + k] += 1
        if any(e["visit"] > 1 for e in pe): c["a second visit"] += 1
        if any(e["activation"] and e["activation"] > 1 for e in pe): c["a second activation"] += 1
        if pe and [pe[-1]["definition"], pe[-1]["occurrence"], pe[-1]["visit"]] == d["selection"]: c["selection is the last event"] += 1
        if any(type(v) is int and v >= 2**32 or type(v) is list and v[0] == "natural" and v[1] > 32 for v in d["pool"].values()): c["pool number of 33 digits or more"] += 1
        for e in pe:
            for f in e["fragments"]:
                if f.get("phase") == "PositionCheck":
                    c["get, in range %s" % f["in_range"]] += 1
                    for a in f["accesses"]: c["get index %s" % a["value"]] += 1
    return c


if __name__ == "__main__":
    for name, bank in (("contributor, all 505", contributor(True)), ("contributor, 40", contributor()), ("drawn, 60", drawn())):
        print("==", name, len(bank))
        for k, v in sorted(shape(bank).items()): print("  ", v, k)
