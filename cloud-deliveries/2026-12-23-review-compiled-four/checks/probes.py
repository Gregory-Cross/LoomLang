"""Three questions that the grid and the drawn programs don't ask. Exit 1 if one fails.
1 a run that has spent more than 2^32 work before a certified stop, and before a refusal: whole records.
2 the bound B and the depth D of the manifest, worked out anew from the frames that the compiler reports and the calls in the printed text.
3 the first limit is told, once, with its site, and nothing is on standard output after it."""
import json, re, sys, rc, last
from price import bits, price
from last import program, less
bad = 0
def say(name, good, *more):
    global bad; bad += not good; print("ok " if good else "BAD", name, *more, flush=True)
big = 2**66000 - 1   # the evaluator needs minutes for this product, so the line of the shift is held against the reviewer's own prices; one whole record: probes.py whole
def spent(W, y): return program(dict(d=(["p"], ["let", ["and", ["mul", "p", "p"], 1], lambda t: ["shl", t, y]])), n=big, W=W, C=10**6)
if sys.argv[1:] == ["whole"]:
    raw = open(rc.HERE.parent / "starts/spent.json", "rb").read().rstrip(b"\n"); image, _ = rc.build(raw, "production"); code, out, err, live, _ = rc.run(image, rc.offer(raw, "ordinary")); say("whole record", (0, out) == rc.evaluator(raw, "ordinary", 3000)[:2]); sys.exit(bad)
before = 1 + 2 + price("mul", big, big)[1] + 1 + price("and", big * big, 1)[1] + 1 + 1; cbefore = bits(big * big) + 1
for W in (before + 1, before + 2**20, before + 2**31, 2**33, 2**34 + 77):
    for y in (2**19, 2**20, 2**21, 2**30, 2**31, 2**32, 2**33, 2**40, 2**80):
        raw = spent(W, y); image, _ = rc.build(raw, "production"); code, out, err, live, _ = rc.run(image, rc.offer(raw, "ordinary")); e = json.loads(out.splitlines()[-2]); left = W - before; w = price("shl", 1, y)[1]
        certified = bits(y) >= bits(left) + 2; proof = e["fragments"][-1].get("work_certificate", {}).get("available") if e["phase"] == "WorkCheck" else None
        good = code == 0 and e["event"] == "shl" and e["balances_before"] == [left, 10**6 - cbefore] and (e["phase"] == "WorkCheck") == (w > left) and proof == (left if certified else None) and (certified or w <= left or e["requested"][0] == w and e["deficits"][0] == w - left)
        say(f"spent {before}, left {left}, shl by {y}", good and not rc.clean(live), e["phase"], "certified" if certified else "priced")
def chain(frames, calls, D):
    """The largest sum of frames over at most D definitions, a driver standing before one of its own."""
    memo = {}
    def best(f, d):
        if (f, d) not in memo:
            if f.startswith("group_"): memo[f, d] = frames[f] + max(best(g, d) for g in calls[f])
            else: memo[f, d] = frames[f] + (max((best(g, d - 1) for g in calls[f]), default=0) if d > 1 else 0)
        return memo[f, d]
    for d in range(1, D + 1):
        for f in frames: best(f, d) if not f.startswith("group_") else None
        for f in frames: best(f, d)
    return memo["root", D]
sys.setrecursionlimit(10000)
for name in ("grows", "grows_and_ends_handed", "entry_inside", "open_around", "widths"):
    raw = last.P[name](5); image, meta = rc.build(raw, "production"); folder = image.parent; text = (folder / "program.c").read_text(); D = meta["stack"]["D"]
    su = {l.split("\t")[0].rsplit(":", 1)[1]: int(l.split("\t")[1]) for l in (folder / "program.su").read_text().splitlines()}
    frames = {f: n for f, n in su.items() if re.fullmatch(r"root|definition_\d+|group_\d+", f)}; calls = {}
    for part in re.split(r"\n(?=static [^\n]*\{\n)", text):
        head = re.match(r"static [^\n]*?(?:bool|m1_status) (root|definition_\d+|group_\d+)\(", part)
        if head: calls[head[1]] = re.findall(r"!((?:definition|group)_\d+)\(", part)
    B, more = chain(frames, calls, D), chain(frames, calls, D + 1); room = 2**20 - 4000
    say(f"bound of {name}", B == meta["B"] and (D == 64 or B <= room < more) and set(calls) == set(frames), "D", D, "B", B, "in the manifest", meta["B"], "one frame more", more)
raw = program(dict(d=(["p"], ["let", ["add", "p", 1], lambda t: ["shl", "p", 2**63]])), n=5, W=2**70); image, _ = rc.build(raw, "production"); code, out, err, live, _ = rc.run(image, rc.offer(raw, "ordinary"))
say("a price beyond the machine", code == 3 and err == "loom limit: quote capacity at d.s4 visit 1\nm1 child: quote capacity\n" and rc.evaluator(raw, "ordinary")[1].startswith(out) and out.count(b"\n") == 7 and not rc.clean(live), code, repr(err), out.count(b"\n"))
sys.exit(bool(bad))
