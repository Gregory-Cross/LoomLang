"""Recompute the author's ten toy records with a second machine and a second reader, repeat the eight controls,
and try changes that a reader of the format takes without complaint. Imports nothing of the author's.

usage: python3 -B toy_check.py TOY-RUNS.jsonl RUN-RESULTS.jsonl
Reader levels:  hashes (S2 B: links and digests only)   piece j (S4 on one piece from its checkpoint)   whole"""
import copy, hashlib, itertools, json, sys
def C(x):
    """S1, written from the text: own encoder, no json.dumps."""
    if x is None: return b"null"
    if x is True: return b"true"
    if x is False: return b"false"
    if isinstance(x, int):
        if x < 0: raise ValueError("negative")
        return str(x).encode()
    if isinstance(x, str):
        b = x.encode("utf-8")                    # a surrogate raises
        if any(c < 32 for c in b): raise ValueError("control")
        return b'"' + b.replace(b"\\", b"\\\\").replace(b'"', b'\\"') + b'"'
    if isinstance(x, list): return b"[" + b",".join(map(C, x)) + b"]"
    if isinstance(x, dict): return b"{" + b",".join(C(k) + b":" + C(x[k]) for k in sorted(x, key=lambda k: k.encode())) + b"}"
    raise ValueError(type(x))
L = lambda x: C(x) + b"\n"
H = lambda tag, b: hashlib.sha256(b"loom-short-v1/" + tag.encode() + b"\0" + b).hexdigest()
bits = lambda n: max(1, n.bit_length()); size = lambda v: bits(v) if isinstance(v, int) else 1
def machine(start):
    """The toy machine, written from FREEZE.md and the price table of EDITION.md E3-b. Yields (record, state after)."""
    G = start["grant"]; s = dict(start=H("start", L(start)), phase="begin", pc=0, line=0, regs=[start["input"]], spent=[0, 0], counts={}, paid=0, end=None, sample=None)
    yield None, copy.deepcopy(s)
    left = lambda: [G[0] - s["spent"][0], G[1] - s["spent"][1]]
    while s["phase"] != "done": yield step(start, s, left), copy.deepcopy(s)
def step(start, s, left=None):
    G = start["grant"]; left = left or (lambda: [G[0] - s["spent"][0], G[1] - s["spent"][1]])
    n = s["line"]; s["line"] += 1
    if s["phase"] == "begin": s["phase"] = "event"; return dict(kind="start", index=n, start=s["start"])
    if s["phase"] == "end":
        s["phase"] = "done"; r = dict(kind="projection", index=n, end=s["end"], spent=s["spent"], available=left(), paid=s["paid"], counts=s["counts"])
        if start["observer"] == "linked-exact": r["sample"] = s["sample"] or dict(debit=[0, 0], available=left())
        return copy.deepcopy(r)
    pc = s["pc"]; op, *a = start["ops"][pc]; r = s["regs"]; before = left()
    e = dict(kind="event", index=n, pc=pc, op=op, available_before=before, requested=None, debit=[0, 0], status="before-quote", available_after=before)
    stop = start["stop"][1] if start["stop"] and start["stop"][0] == pc else None
    def close(x): s["end"] = x; s["phase"] = "end"; return e
    if stop == "before-quote": return close(dict(kind="stop", phase=stop, pc=pc))
    w, c, v = 1, 0, None
    if op == "entry": v = start["input"]
    if op == "literal": v = a[0]
    if op == "local": v = r[a[0]]
    if op == "tuple": v = [r[i] for i in a]; w = sum(map(size, v)) + len(v) + 1; c = len(v) + 1
    if op == "length": v = len(r[a[0]]); w = 1 + bits(v); c = bits(v)
    if op == "get": v = r[a[0]][r[a[1]]]; w = 2 + bits(r[a[1]])
    if op in ("add", "sub"):
        x, y = r[a[0]], r[a[1]]; p, q = bits(x), bits(y); m = max(p, q); w = p + q + 4 * bits(2 * (p + q + 2)) + 2 * (m + 1) + (m + 1 if op == "add" else p)
        v = x + y if op == "add" else max(0, x - y); c = bits(v)
    if before[0] < w: e.update(requested=[w, None if op in ("add", "sub") else c], status="work"); return close(dict(kind="cut", axis="work", pc=pc))
    e["requested"] = [w, c]
    if before[1] < c: e["status"] = "construction"; return close(dict(kind="cut", axis="construction", pc=pc))
    if stop == "hold": e.update(status="hold", released=[w, c]); return close(dict(kind="stop", phase=stop, pc=pc))
    s["spent"] = [s["spent"][0] + w, s["spent"][1] + c]; s["paid"] += 1; s["counts"][op] = s["counts"].get(op, 0) + 1
    e.update(status="commit", debit=[w, c], out=v, available_after=left())
    if start["select"] == pc: s["sample"] = dict(debit=[w, c], available=left())
    if stop == "commit": return close(dict(kind="stop", phase=stop, pc=pc))
    if op == "unmatched": return close(dict(kind="failure", arguments=[r[i] for i in a], pc=pc))
    s["regs"].append(v); s["pc"] += 1
    if s["pc"] == len(start["ops"]): return close(dict(kind="return", value=v))
    return copy.deepcopy(e)
def writer(start, stride=3):
    """Mode C. The members of header, checkpoint line and footer are NOT in S2; they are copied from the author's data."""
    rows = list(machine(start)); full = [L(r) for r, _ in rows[1:]]; st = [s for _, s in rows]; sh = st[0]["start"]
    point = lambda i: dict(kind="checkpoint", i=i, state=st[i], hash=H("state", L(st[i])))
    out = [dict(kind="begin", version="loom-short-v1", start=sh, stride=stride, view="checkpoint"), point(0)]; prev = H("chain-start", L(out[0]) + L(out[1])); j = 0
    for lo in range(0, len(full), stride):
        hi = min(len(full), lo + stride); post = point(hi)
        meta = dict(start=sh, j=j, lo=lo, hi=hi, pre=out[-1]["hash"], post=post["hash"], prev=prev); j += 1
        seg = dict(kind="segment", meta=meta, hash=H("piece", L(meta) + b"".join(full[lo:hi]))); out += [seg, post]; prev = H("chain-link", L(seg) + L(post))
    last = json.loads(full[-1]); del last["kind"], last["index"]
    return full, [L(x) for x in out] + [L(dict(kind="end", lines=len(full), pieces=j, last_chain=prev, full_sha=H("full", b"".join(full)), projection=last))]
class No(Exception): pass
def need(x, why):
    if not x: raise No(why)
def reader(start, short, piece=None, raw=None, whole=None, replay=True, same=lambda a, b: L(a) == L(b)):
    x = [json.loads(l) for l in short]; need(all(L(a) == b for a, b in zip(x, short)), "S1")
    b, e = x[0], x[-1]; sh = H("start", L(start)); need(b["start"] == sh and x[-1]["kind"] == "end" and len(x) % 2 == 1, "frame or start")
    prev = H("chain-start", short[0] + short[1]); at = 0; cp = x[1]; segs = []
    if replay: need(same(cp["state"], next(machine(start))[1]), "initial state")
    for j, k in enumerate(range(2, len(x) - 1, 2)):
        g, post = x[k], x[k + 1]; m = g["meta"]
        need(cp["hash"] == H("state", L(cp["state"])) and post["hash"] == H("state", L(post["state"])), "state hash")
        need(same(m, dict(start=sh, j=j, lo=at, hi=post["i"], pre=cp["hash"], post=post["hash"], prev=prev)) and m["hi"] > at, "piece coordinates")
        prev = H("chain-link", short[k] + short[k + 1]); segs.append((g, cp, post)); at = m["hi"]; cp = post
    need(e["last_chain"] == prev and e["lines"] == at and e["pieces"] == len(segs), "footer chain or count")
    if replay:
        t = cp["state"]; need(t["phase"] == "done", "last state"); want = step(start, {**copy.deepcopy(t), "phase": "end"}); del want["kind"], want["index"]; need(same(e["projection"], want), "footer ending")
    todo = [(piece, raw)] if piece is not None else [(j, whole[g["meta"]["lo"]:g["meta"]["hi"]]) for j, (g, _, _) in enumerate(segs)] if whole is not None else []
    for j, rows in todo:
        g, pre, post = segs[j]; need(len(rows) == g["meta"]["hi"] - g["meta"]["lo"], "piece length"); need(H("piece", L(g["meta"]) + b"".join(rows)) == g["hash"], "piece hash")
        if replay:
            s = copy.deepcopy(pre["state"])
            for r in rows: need(L(step(start, s)) == r, "replayed line")
            need(same(s, post["state"]), "state after piece")
    if whole is not None: need(len(whole) == e["lines"] and H("full", b"".join(whole)) == e["full_sha"], "full digest")
    return len(segs)
def verdict(*a, **k):
    try: return f"accepts ({reader(*a, **k)} pieces)"
    except (No, KeyError, IndexError, TypeError) as x: return f"refuses: {x}"
def relink(x, full=None):
    """Make a changed record consistent again: state hashes, coordinates, chain; with the full lines also the piece digests."""
    x = copy.deepcopy(x)
    for k in range(1, len(x) - 1, 2): x[k]["hash"] = H("state", L(x[k]["state"]))
    prev = H("chain-start", L(x[0]) + L(x[1]))
    for k in range(2, len(x) - 1, 2):
        x[k]["meta"].update(pre=x[k - 1]["hash"], post=x[k + 1]["hash"], prev=prev)
        if full: m = x[k]["meta"]; x[k]["hash"] = H("piece", L(m) + b"".join(full[m["lo"]:m["hi"]]))
        prev = H("chain-link", L(x[k]) + L(x[k + 1]))
    x[-1]["last_chain"] = prev; return [L(y) for y in x]
if __name__ == "__main__":
    rows = open(sys.argv[1], "rb").read().splitlines(True); runs = [json.loads(r) for r in rows]
    print("file lines in the form S1:", sum(L(a) == b for a, b in zip(runs, rows)), "of", len(rows))
    tot = [0, 0, 0, 0]; ends = []
    for r, line in zip(runs, open(sys.argv[2])):
        t = json.loads(line); full, short = [L(x) for x in r["full"]], [L(x) for x in r["short"]]; mine = writer(r["start"])
        need(mine[0] == full, "full bytes"); need(mine[1] == short, "short bytes"); n = reader(r["start"], short, whole=full)
        for j in range(n): m = r["short"][2 + 2 * j]["meta"]; reader(r["start"], short, j, full[m["lo"]:m["hi"]])
        now = [len(full), n, len(b"".join(full)), len(b"".join(short))]; need(now == [t[k] for k in ("lines", "segments", "full_bytes", "short_bytes")] and t["name"] == r["start"]["name"], "table")
        tot = [a + b for a, b in zip(tot, now)]; ends.append(r["short"][-1]["projection"]["end"]); print(t["name"], *now, json.dumps(ends[-1]))
    print("rows, pieces, full bytes, short bytes:", tot); need(tot == [45, 19, 6927, 22816], "totals")
    print("\nHow S2's words are read: digest of the chain start and link over which bytes?")
    r = runs[1]; x = r["short"]
    for a, b in itertools.product(("line", "state"), ("line", "meta")):
        cp = lambda y: y if a == "line" else y["state"]; sg = lambda y: y if b == "line" else y["meta"]
        ok1 = H("chain-start", L(x[0]) + L(cp(x[1]))) == x[2]["meta"]["prev"]; ok2 = H("chain-link", L(sg(x[2])) + L(cp(x[3]))) == x[4]["meta"]["prev"]
        print(f"  checkpoint = its {a:5}  segment = its {b:4}  start {'same' if ok1 else 'OTHER'}  link {'same' if ok2 else 'OTHER'}")
    print("\nThe eight controls (run 04):")
    r = runs[3]; s, full, short = r["start"], [L(x) for x in r["full"]], [L(x) for x in r["short"]]
    def ch(l, f): y = json.loads(l); f(y); return L(y)
    at = lambda k, f: short[:k] + [ch(short[k], f)] + short[k + 1:]
    s2 = copy.deepcopy(s); s2["grant"][0] += 1; bad = ch(full[1], lambda y: y.update(index=99))
    print(" 1 start   ", verdict(s2, short, 0, full[:3])); print(" 2 field   ", verdict(s, short, 0, [full[0], bad, full[2]])); print(" 3 order   ", verdict(s, short, 0, [full[1], full[0], full[2]])); print(" 4 missing ", verdict(s, short, 0, full[:2]))
    print(" 5 state   ", verdict(s, at(3, lambda y: y["state"].update(pc=9)), 0, full[:3])); print(" 6 interval", verdict(s, at(2, lambda y: y["meta"].update(hi=4)), 0, full[:3])); print(" 7 tally   ", verdict(s, at(-1 % len(short), lambda y: y["projection"].update(paid=6)), 0, full[:3]))
    other = [full[0], bad] + full[2:]; print(" 8 other piece: piece 2", verdict(s, short, 2, other[6:]), "| whole", verdict(s, short, whole=other))
    print("\nChanged records (run 04), each made consistent where a hash must fit:")
    x = r["short"]
    def show(name, y, start=s, pcs=(0, 1, 2)):
        rg = [(0, 3), (3, 6), (6, 7)]
        print(f" {name}\n   hashes only: {verdict(start, y, replay=False)}\n   one piece by replay: " + "; ".join(f"{j} {verdict(start, y, j, full[slice(*rg[j])])}" for j in pcs) + f"\n   whole: {verdict(start, y, whole=full)}")
    y = copy.deepcopy(x); y[-1]["full_sha"] = "0" * 64; show("a full digest of zeroes in the footer", [L(z) for z in y])
    y = copy.deepcopy(x); y[-1]["projection"]["end"] = dict(kind="return", value=7); show("b another ending in the footer, no hash touched", [L(z) for z in y])
    y = copy.deepcopy(x); y[5]["state"]["regs"][0] = 100; show("c checkpoint 6 with another register", relink(y, full))
    y = copy.deepcopy(x); y[4]["hash"] = "f" * 64; show("d digest of piece 1 replaced", relink(y))
    y = copy.deepcopy(x); y[0].update(stride=2, view="no such view", remark="x"); show("e header with another stride, view and one more member", relink(y, full))
    r1 = runs[0]; y = copy.deepcopy(r1["short"]); y[-1]["projection"]["paid"] = True; z = [L(q) for q in y]; f1 = [L(q) for q in r1["full"]]
    print(' f run 01, footer "paid":1 -> "paid":true\n   compared as bytes:', verdict(r1["start"], z, whole=f1), "\n   compared as Python objects (checker.py:79,87,93,103 compare this way):", verdict(r1["start"], z, whole=f1, same=lambda a, b: a == b))
    y = [json.loads(q) for q in short]; print(" g pieces 0 and 1 exchanged:", verdict(s, [L(q) for q in y[:2] + y[4:6] + y[2:4] + y[6:]], whole=full))
    y = [json.loads(q) for q in short]; print(" h footer missing:", verdict(s, [L(q) for q in y[:-1]], whole=full))
    print("\nMode D loses the order: local,literal against literal,local (3 then 7, 7 then 3, tuple of both):")
    base = dict(copy.deepcopy(runs[2]["start"]), name="order", select=0)
    A, B = (dict(base, ops=[["entry"], *o, ["tuple", 2, 3]]) for o in ([["local", 1], ["literal", 7]], [["literal", 7], ["local", 1]]))
    fa, fb = writer(A)[0], writer(B)[0]; d = lambda f: {k: v for k, v in json.loads(f[-1]).items() if k in ("counts", "spent", "paid", "available", "sample")}
    print("  counts and totals equal:", d(fa) == d(fb), " bytes equal:", fa == fb, " values", json.loads(fa[-1])["end"], json.loads(fb[-1])["end"])
