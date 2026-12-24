"""build.py OLD_SET DOT_STARTS PAGE OUT : the test set of edition 4 from its parts. Needs scipy for the smallest cover."""
import sys, json, csv, hashlib, lzma, os, re, copy
from pathlib import Path
from multiprocessing import Pool
from collections import Counter
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.set_int_max_str_digits(0)
from writer import write, CHOICES
from show import show
import facts
OBS = ("ordinary", "linked-exact"); bits = lambda n: max(1, n.bit_length())
CTX = {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def start(name, op="and", x=13, y=6, W=200, C=20, **more):
    d = {"batch": "E4", "start": name, "context": copy.deepcopy(CTX), "pool": {"x": x, "y": y}, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W, "C": C}, "declarations": [],
         "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["prim", op, ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]}}}}, "selection": ["d", "r", 1]}
    d.update(more); return d
def depth(t):
    n = m = 0; q = False
    for c in t:
        if c == '"': q = not q
        if not q: n += (c in "[{") - (c in "]}"); m = max(m, n)
    return m
def nested(name, n, leaf):
    p = leaf
    for _ in range(n): p = ["con", "option", 1, [p]]
    d = start(name); q = d["program"]["definitions"]
    q["f"] = {"parameters": ["q"], "rules": [{"patterns": [p], "body": "n"}, {"patterns": [["var", "z"]], "body": "z"}], "sites": {"n": ["literal", "x"], "z": ["local", "f.r1.z"]}}
    q["d"]["sites"]["c"] = ["call", "f", ["r"]]; q["d"]["root"] = "c"; return d
def spaced(t):
    """white space between all tokens, before and after: space, tab, CR in turn (an LF would end the line of starts.jsonl)"""
    out = []; q = False; k = 0
    for c in t:
        if c == '"': q = not q
        if not q and c in "[]{},:": out.append(" \t\r"[k % 3] + c + " \t"[k % 2]); k += 1
        else: out.append(c)
    return " \t " + "".join(out) + " \t "
def extras():
    """(document text, key): what E4-a says of the reader, and two sharp cases of the decisions of 2026-12-23"""
    y = lambda k, d: (dump(d), k)
    d = start("reads-entry-as-definition", "shl", 0, 5); d["program"] = json.loads(dump(d["program"]).replace('"d.p"', '"entry.p"').replace('"d"', '"entry"')); d["selection"][0] = "entry"; yield y("T.entry.definition", d)
    d = start("reads-entry-as-variable"); q = d["program"]["definitions"]; q["f"] = {"parameters": ["q"], "rules": [{"patterns": [["var", "entry"]], "body": "n"}], "sites": {"n": ["local", "f.r0.entry"]}}
    q["d"]["sites"]["c"] = ["call", "f", ["r"]]; q["d"]["root"] = "c"; yield y("T.entry.variable", d)
    d = start("refuses-entry-as-site"); q = d["program"]["definitions"]["d"]; q["sites"]["entry"] = q["sites"].pop("r"); q["root"] = "entry"; yield y("T.entry.site", d)
    d = start("refuses-entry-as-parameter"); q = d["program"]["definitions"]["d"]; q["parameters"] = ["entry"]; q["sites"]["a"] = ["local", "d.entry"]; yield y("T.entry.parameter", d)
    yield spaced(dump(start("reads-white-space"))), "T.white-space"
    a, b = next((n, l) for n in range(40) for l in (["var", "v"], ["con", "option", 0, []]) if depth(dump(nested("x", n, l))) == 64); yield y("T.open.64", nested("reads-64-open", a, b))
    a, b = next((n, l) for n in range(40) for l in (["var", "v"], ["con", "option", 0, []]) if depth(dump(nested("x", n, l))) == 65); yield y("T.open.65", nested("refuses-65-open", a, b))
    yield y("T.true", start("refuses-true", builtin_pool=[True])); yield y("T.zero.decimal", start("reads-decimal-zero", x=0)); yield y("T.zero.digits", start("reads-zero-in-digits", x=["natural", 1, "0"]))
    yield y("T.zero.long", start("refuses-zero-in-two-digits", x=["natural", 2, "00"])); yield y("T.equal", start("refuses-equal-contents", pool={"x": 6, "y": 5, "z": ["natural", 3, "011"]}))
    yield y("T.label-twice", start("reads-a-label-twice", builtin_pool=["y", "y"]))
    d = start("refuses-two-parents"); d["program"]["definitions"]["d"]["sites"].update(t=["tuple", ["r", "a"]]); d["program"]["definitions"]["d"]["root"] = "t"; yield y("T.two-parents", d)
    d = start("refuses-an-entry-with-rules"); d["program"]["definitions"]["d"] = {"parameters": ["p"], "rules": [{"patterns": [["var", "v"]], "body": "r"}], "sites": {"r": ["local", "d.r0.v"]}}; d["selection"] = ["d", "entry", 1]; yield y("T.entry.rules", d)
    # 64 digits by 2: S begins at 66, not at 5. C = 60 falls short of all of S, C = 66 of a part, C = 68 of nothing.
    for C, w in ((60, "short"), (66, "undetermined"), (68, "sufficient")): yield y("D.funded." + w, start("divmod-64-by-2-C%d" % C, "divmod", 2 ** 63 + 5, 3, 13, C))
    for x, k in ((5, 1), (11, 2), (21, 3)): yield y("S.sharp.funded.by-%d-wider" % k, start("divmod-refused-%d-wider" % k, "divmod", x, 3, 13, 0))     # 5, 6 and 7 are the least constructions
    # After 2^34 and more work was paid, 3 (then 4) units are left: 1 shifted by 4 is certified at bits(W) = 1 and has a price at 2.
    for left, w in ((1, "certified"), (2, "priced")):
        d = start("shl-after-much-work-" + w, "shl", 0, 2 ** 32, 0, 100); d["pool"].update(o=1, f=4); q = d["program"]["definitions"]["d"]; q["sites"].update(s=["let", "r", "n"], n=["prim", "shl", ["u", "v"]], u=["literal", "o"], v=["literal", "f"]); q["root"] = "s"
        d["grant"]["W"] = 3 + (1 + 33 + 2 * (2 ** 33) + 4 * bits(2 * (2 ** 33 + 2)) + 34) + 2 + left; yield y("G.spent." + w, d)
    d = start("refuses-an-analysis-in-an-else-of-a-rule"); q = d["program"]["definitions"]; q["d"]["sites"]["c"] = ["call", "f", ["r"]]; q["d"]["root"] = "c"
    q["f"] = {"parameters": ["q"], "rules": [{"patterns": [["var", "v"]], "body": "k"}], "sites": {"k": ["case_of", "k0", "option", [[0, "k1"]], "m"], "k0": ["local", "f.r0.v"], "k1": ["local", "f.r0.v"],
        "m": ["prim", "mul", ["z", "l"]], "l": ["literal", "y"], "z": ["case_of", "z0", "truth", [], "z1"], "z0": ["local", "f.r0.v"], "z1": ["local", "f.r0.v"]}}; yield y("B.screen.rule-else", d)
F = {"mul-6-1-w-C1": "F.mul-by-one-refused", "shl-5-1-w-C5": "F.shift-by-one-digit-more"}
REGRANT = {"gap03": {"W": 3, "C": 0}, "shows-screen-initializer": {"W": 200, "C": 20}, "shows-screen-dead": {"W": 200, "C": 20}}
def fit(t):
    """A start that is paid to the last unit, or misses it by one, stays so: each short division that the run reaches costs a+4 less."""
    code, _, fs = write(t, "ordinary", dict(CHOICES, short_steps=2)); r = [f for f in fs if f["row"] == "divmod.short" and f["w"] is not None and f["hook"] != "before-quote"]
    if code or not r or fs[-1]["W"] - (fs[-1]["w"] or 0) >= 500: return t
    d = json.loads(t); d["grant"]["W"] -= sum(bits(f["x"][0]) + 4 for f in r); return dump(d)
def one(a):
    t, forced = a; n = json.loads(t)["start"]; k = {} if forced and forced[0] == "T" else dict(show(t, CHOICES))
    refused = forced in ("T.entry.site", "T.entry.parameter", "T.open.65", "T.true", "T.zero.long", "T.equal", "T.two-parents", "T.entry.rules")
    r = {o: (2, "") if refused else write(t, o, CHOICES)[:2] for o in OBS}
    if forced: k[forced] = next((i for i, l in enumerate(map(json.loads, r["ordinary"][1].splitlines())) if l["kind"] == "private-event" and l["occurrence"] == ("n" if forced[0] == "G" else "r" if forced[0] in "TDS" else "t")), None)
    return n, t, k, r
def heads(page):
    h = set()
    for f in ("EDITION.md", "MEMBERS.md"):
        at = "MEMBERS"
        for l in (page / f).read_text(encoding="utf-8").splitlines():
            m = re.match(r"## (E4-.) · (.*)", l)
            if m and f == "EDITION.md": at = m[1]; h.add("%s, %s" % m.groups())
            elif l.startswith("#") and f == "MEMBERS.md": h.add("MEMBERS, " + l.lstrip("# "))
            m = re.match(r"\*\*(.+?)[.,]?\*\*", l)
            if m and f == "EDITION.md": h.add("%s, %s" % (at, m[1]))
    return h
def cover(rows, seconds=50):
    """the fewest documents that show all keys; among those the ones with the shortest records"""
    import numpy as np
    from scipy.optimize import milp, LinearConstraint, Bounds
    from scipy.sparse import csr_matrix
    names = list(rows); keys = sorted({k for n in names for k in rows[n][0]}); at = {k: i for i, k in enumerate(keys)}
    A = csr_matrix(([1] * sum(len(rows[n][0]) for n in names), tuple(zip(*[(at[k], j) for j, n in enumerate(names) for k in rows[n][0]]))), shape=(len(keys), len(names)))
    c = np.array([1 + rows[n][1] / 1e10 for n in names]); s = milp(c, constraints=LinearConstraint(A, 1), integrality=np.ones(len(names)), bounds=Bounds(0, 1), options={"time_limit": seconds})
    return {n for j, n in enumerate(names) if s.x[j] > .5}, s.mip_dual_bound, s.status, keys
if __name__ == "__main__":
    old, dot, page, out = map(Path, sys.argv[1:]); rows = {r["name"]: r for r in csv.DictReader((old / "SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}
    docs = []; moved = []
    for l in (old / "starts.jsonl").read_text(encoding="utf-8").splitlines() + dot.read_text(encoding="utf-8").splitlines():
        n = json.loads(l)["start"]; t = fit(l)
        if n in REGRANT: d = json.loads(l); d["grant"] = REGRANT[n]; t = dump(d)
        if t != l: moved.append(n)
        docs.append((t, F.get(n)))
    docs += list(extras())
    with Pool(4) as P: got = P.map(one, docs, 8)
    assert len({n for n, *_ in got}) == len(got)
    small, bound, status, keys = cover({n: (k, len(r["ordinary"][1])) for n, _, k, r in got}); count = Counter(k for _, _, ks, _ in got for k in ks); H = heads(page); out.mkdir(exist_ok=True)
    table = ["name\tset\tfrom\tkey\tsection\tfact\tkeys\tsha256"]; exp = ["name\tobserver\texit\tbytes\tsha256"]; rec = []; full = ["name\tkeys"]; rekey = []
    for (n, t, ks, r), (_, forced) in zip(got, docs):
        o = rows.get(n); key = forced or (o["key"] if o and o["key"] in ks else None)
        if key is None:
            goal = [k for k in ks if k[0] in "HIZDSPKORN" and ks[k] is not None] or list(ks); key = min(goal, key=lambda k: (count[k], k)); rekey.append((n, o["key"] if o else "-", key)) 
        code, text = r["ordinary"]; code2, text2 = r["linked-exact"]; L = [json.loads(l) for l in text.splitlines()]
        if L and L[0]["kind"] != "pre-entry" and key.startswith(("B.report", "E.observer")): L = [json.loads(l) for l in text2.splitlines()]; ks[key] = None
        sec = facts.place(key); assert sec in H, sec
        src = (o["from"] if o else "dot/0485-the-set-for-seven-mended" if n.startswith("gap") else "the assembly of edition 4").replace("this delivery", "claude/cloud-2026-12-23-set-for-seven")
        ob = "linked-exact: " if L and L[0].get("observer", L[0].get("projection", {}).get("observer")) == "linked-exact" else ""
        f = facts.fact(key, ks[key], L, code); f = ob + f; assert "\t" not in f and "\n" not in f
        table.append("\t".join((n, "small" if n in small else "large", src, key, sec, f, str(len(ks)), hashlib.sha256((t + "\n").encode()).hexdigest()))); full.append(n + "\t" + " ".join(sorted(ks)))
        for ob in OBS:
            b = r[ob][1].encode(); exp.append("%s\t%s\t%d\t%d\t%s" % (n, ob, r[ob][0], len(b), hashlib.sha256(b).hexdigest())); rec.append(json.dumps([n, ob, r[ob][1]], ensure_ascii=False))
    w = lambda name, ls: (out / name).write_bytes(("\n".join(ls) + "\n").encode())
    w("SET.tsv", table); w("KEYS.tsv", full); w("expected.tsv", exp); w("starts.jsonl", [t for _, t, *_ in got])
    (out / "records.jsonl.xz").write_bytes(lzma.compress(("\n".join(rec) + "\n").encode(), preset=9 | lzma.PRESET_EXTREME))
    print(len(got), "documents;", len(keys), "keys;", len(small), "in the small set, lower bound", bound, "status", status); print("another grant:", len(moved), *moved); print("another key:", *rekey, sep="\n  ")
    was = json.load(open(HERE.parent / "keys1.json")) if (HERE.parent / "keys1.json").exists() else {}
    print("keys of the old set that no document shows now:", sorted({k for v in was.values() for k in v} - set(keys)), "; new keys:", sorted(set(keys) - {k for v in was.values() for k in v}))
