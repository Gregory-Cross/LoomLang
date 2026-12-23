"""The four modes on the evaluator's own records (all E3 runs of the corpus): own writer and own reader.

usage: python3 -B short_modes.py CORPUS.pickle EVALUATOR
Start here = the start document's bytes, the observer and the digest of the evaluator (the document names neither).
A restores by a second run of the evaluator from the start; the digest then checks it. B adds piece digests; it can
say WHICH piece differs. C on E3: the initial checkpoint is the start; see resume_test.py for later ones."""
import hashlib, json, pathlib, pickle, sys
from collections import Counter, defaultdict
from toy_check import H, L
sys.path.insert(0, str(pathlib.Path(sys.argv[2]).resolve().parents[1] / "tools")); from run_start import run
exe = sys.argv[2]; image = hashlib.sha256(open(exe, "rb").read()).hexdigest()
runs = [r for r in pickle.load(open(sys.argv[1], "rb")) if r[0].startswith("E3") and r[5]]
def ending(raw):
    d = json.loads(raw.splitlines()[-1]); return d.get("projection") or d.get("report")
def head(doc, o): return dict(kind="begin", start=H("start", doc), observer=o, evaluator=image, version="own")
def A(doc, o, raw): return [head(doc, o), dict(kind="end", lines=raw.count(b"\n"), total=len(raw), full=H("full", raw), ending=ending(raw))]
def B(doc, o, raw, k=16):
    ls = raw.splitlines(True); h = head(doc, o); out = [h]; prev = H("chain-start", L(h)); j = 0           # without states: pre and post are left out
    for lo in range(0, len(ls), k):
        hi = min(len(ls), lo + k); m = dict(start=h["start"], j=j, lo=lo, hi=hi, prev=prev); g = dict(kind="segment", meta=m, hash=H("piece", L(m) + b"".join(ls[lo:hi]))); out.append(g); prev = H("chain-link", L(g)); j += 1
    return out + [{**A(doc, o, raw)[1], "pieces": j, "last_chain": prev}]
def D(raw):
    c = Counter(); e = json.loads(raw.splitlines()[-1])
    for l in raw.splitlines(): r = json.loads(l); c[r["kind"], r.get("event") or r.get("transition"), r.get("phase")] += 1; t = r.get("committed_pair") or [0, 0]
    return dict(ending=ending(raw), counts=sorted(map(str, c.items())), paid=max([json.loads(l).get("committed_prefix_after", 0) for l in raw.splitlines()]), observer=e["observer"])
def check(short, doc, o, raw):
    want = A(doc, o, raw)
    if L(short[0]) != L(want[0]): return "start"
    if short[-1]["full"] != want[1]["full"]:
        w = B(doc, o, raw); return "full" + "".join(f", piece {a['meta']['j']}" for a, b in zip(short, w) if a["kind"] == "segment" and (b["kind"] != "segment" or a["hash"] != H("piece", L(a["meta"]) + b"".join(raw.splitlines(True)[a["meta"]["lo"]:a["meta"]["hi"]]))))
    return "ending" if L(short[-1]["ending"]) != L(want[1]["ending"]) or short[-1]["lines"] != want[1]["lines"] else "same"
size = Counter(); res = Counter(); by = defaultdict(set); cnt = defaultdict(set); cls = Counter()
for g, n, o, doc, code, raw, err in runs:
    a, b = A(doc, o, raw), B(doc, o, raw); raw2 = run(exe, doc, o)[3]                 # the reader: a second run
    res[check(a, doc, o, raw2), check(b, doc, o, raw2)] += 1
    e = ending(raw); cls["pre-entry" if "category" in e else "stop " + str(e["stop"]) if "stop" in e else "failure" if "failure" in e else "return"] += 1
    for k, x in dict(whole=raw, document=doc, A=b"".join(map(L, a)), A_without_ending=b"".join(map(L, [a[0], {k: v for k, v in a[1].items() if k != "ending"}])), B16=b"".join(map(L, b)), B3=b"".join(map(L, B(doc, o, raw, 3))), D=L(D(raw))).items(): size[k] += len(x)
    by[H("full", raw)].add((doc, n)); cnt[L(D(raw))].add(b"".join(L({k: v for k, v in json.loads(l).items() if k not in ("start", "start_context")}) for l in raw.splitlines()))
print("runs", len(runs), dict(cls)); print("restored from start + second run, digest of A and of B agrees:", {str(k): v for k, v in res.items()}); print("bytes:", dict(size))
s = [v for v in by.values() if len(v) > 1]; print("equal whole streams from different start documents (A without the start cannot tell them apart):", len(s), "groups;", sorted(sorted(x[1] for x in v) for v in s)[:4])
s = [v for v in cnt.values() if len(v) > 1]; print("equal D (ending, histogram, paid), streams different even without the members start and start_context:", len(s), "groups with", sum(map(len, s)), "streams")
# Faults: the reader must see them, and B must name the piece.
g, n, o, doc, code, raw, err = max(runs, key=lambda r: r[5].count(b"\n") * (r[5].count(b"\n") < 400)); ls = raw.splitlines(True); b = B(doc, o, raw); a = A(doc, o, raw); q = len(ls) // 2
print("faults on", n, o, len(ls), "lines, change in line", q, "(piece", q // 16, ")")
bad = ls[:]; bad[q] = bad[q].replace(b'"kind"', b'"kinD"'); print("  one byte:", check(a, doc, o, b"".join(bad)), "|", check(b, doc, o, b"".join(bad)))
bad = ls[:]; bad[1], bad[2] = bad[2], bad[1]; print("  two lines exchanged:", check(b, doc, o, b"".join(bad))); print("  last line missing:", check(b, doc, o, b"".join(ls[:-1])))
print("  other document:", check(b, doc.replace(b'"W":', b'"W":1', 1), o, raw), " other observer:", check(b, doc, "ordinary" if o != "ordinary" else "linked-exact", raw)); c = json.loads(json.dumps(a)); c[-1]["ending"]["public_actions"] = [1]; print("  ending changed, digest kept:", check(c, doc, o, raw))
# The visible gap: a change in the program that the stream does not show.
d = json.loads(next(r[3] for r in runs if r[1] == "BareArg")); d["pool"]["unread"] = 77; x = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); f = next(r for r in runs if r[1] == "BareArg" and r[2] == "ordinary")
print("  one more unread number in the pool of BareArg: stream", "the same" if run(exe, x, "ordinary")[3] == f[5] else "other", "; start digest", "the same" if H("start", x) == H("start", f[3]) else "other")
