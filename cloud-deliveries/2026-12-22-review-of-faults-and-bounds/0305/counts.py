"""The report's counts, read again from the delivered logs, and how much variety stands behind them.
python3 -I -B counts.py ARCHIVE LOGS [DOCS.jsonl REF]      ARCHIVE: normal-log-archive of the delivery; LOGS: a new folder for the decoded logs"""
import base64, collections, gzip, hashlib, json, os, sys
C = collections.Counter
def decode(archive, logs):
    os.makedirs(logs, exist_ok=True); ok = 0; index = json.load(open(archive + "/INDEX.json"))
    for row in index:
        parts = [open(archive + "/" + p["file"], "rb").read() for p in row.get("parts", [])]
        assert all(hashlib.sha256(b).hexdigest() == p["sha256"] and len(b) == p["bytes"] for b, p in zip(parts, row["parts"]))
        data = gzip.decompress(base64.b64decode(b"".join(parts))); ok += hashlib.sha256(data).hexdigest() == row["sha256"] and len(data) == row["bytes"]
        open(logs + "/" + row["path"].replace("/", "--"), "wb").write(data)
    print("logs decoded, length and digest as in INDEX.json: %d of %d" % (ok, len(index)))
def main():
    decode(*sys.argv[1:3]); logs = sys.argv[2]
    read = lambda f: [json.loads(l) for d in ("normal-results", "normal-batch-results") for l in open("%s/%s--%s.jsonl" % (logs, d, f))]
    builds, runs = read("builds"), read("runs"); key = lambda r: (r["n"], r["v"], r["o"]); one = {key(r): r for r in runs}; b = {x["n"]: x for x in builds}
    print("build rows", len(builds), "programs", len(b), "run rows", len(runs), "observations", len(one), "classes", dict(C(r["classification"] for r in one.values())))
    agree = [r for r in one.values() if r["classification"].startswith("agree")]
    bad = [key(r) for r in agree if not (r["ref"]["code"] == r["native"]["code"] == 0 and r["ref_hash"] == r["native_hash"] and r["bytes"][0] == r["bytes"][1] > 0 and r["same_bytes"]
           and r["ending"][0] == r["ending"][1] in ("return", "stop") and not r["ref"]["stderr"] + r["native"]["stderr"])]
    print("agreements", len(agree), "that aren't one", len(bad), "programs", len({r["n"] for r in agree}), "distinct starts", len({r["start_sha256"] for r in agree}), "distinct streams", len({r["ref_hash"] for r in agree}))
    print("agreements by program number: below 6000", sum(r["n"] < 6000 for r in agree), "loops and depth", sum(r["n"] >= 6000 for r in agree))
    seen = sorted(n for n in b if n < 6000); print("numbers 0 to %d without a gap: %s; not run: %d" % (seen[-1], seen == list(range(seen[-1] + 1)), 6000 - len(seen)))
    last = [r for r in runs if r["n"] == seen[-1]]; print("the last number has", len(last), "of 4 rows; classes of the last 40 rows", dict(C(r["classification"] for r in runs[-40:])))
    print("built, form and parent-child counts alike:", len({json.dumps([x["forms"], x["pairs"]], sort_keys=True) for x in b.values()}), "sorts of", len(b))
    size = sorted(sum(x["forms"].values()) for x in b.values()); print("sites: median", size[len(size) // 2], "nine tenths at most", size[len(size) * 9 // 10], "largest", size[-1])
    if len(sys.argv) < 5: return
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from documents import evaluate
    shape, bare, events, stops, nn = C(), C(), C(), C(), C(); 
    for n, v, text in map(json.loads, open(sys.argv[3])):
        d = json.loads(text)
        if (n, v, "ordinary") not in one or not one[n, v, "ordinary"]["classification"].startswith("agree"): continue
        out = evaluate(sys.argv[4], text.encode(), "ordinary")[1]
        for r in map(json.loads, out.splitlines()):
            if r["kind"] == "private-event":
                events[r["event"]] += 1
                if "stop" in r["terminal"]: stops[r["event"]] += 1
        if v != "funded": continue
        s = {f: g["sites"] for f, g in d["program"]["definitions"].items()}
        def tree(f, x, lets, short):
            y = s[f][x]; k = y[0]; t = lambda z: tree(f, z, lets, short)
            if short and k == "let" and s[f][y[2]][0] == "local": return t(y[1])  # the chain of 0305: let x = e in x
            if k in ("literal", "local"): return k
            if k == "case_of": return (k, t(y[1]), y[2], tuple((j, t(c)) for j, c in y[3]), y[4] and t(y[4]))
            if k == "prim": return (y[1], t(y[2][0]), t(y[2][1]))
            if k == "call": return (k, tuple(map(t, y[2])), tree(y[1], d["program"]["definitions"][y[1]]["root"], lets, short))
            if k == "tuple": return (k, tuple(map(t, y[1])))
            return (k, *(t(z) if z in s[f] else z for z in y[1:]))
        shape[tree("main", d["program"]["definitions"]["main"]["root"], 0, False)] += 1; bare[tree("main", d["program"]["definitions"]["main"]["root"], 0, True)] += 1
    print("distinct trees when numbers and names are left out:", len(shape), "; also without lets that only pass a value on:", len(bare), "; the ten commonest cover", sum(c for _, c in bare.most_common(10)), "programs of", sum(bare.values()))
    t = sum(events.values()); print("events, all agreeing runs, ordinary:", t, {k: "%d (%.0f%%)" % (c, 100 * c / t) for k, c in events.most_common()})
    t = sum(stops.values()); print("the event that a run stopped at:", {k: "%d (%.0f%%)" % (c, 100 * c / t) for k, c in stops.most_common()})
main()
