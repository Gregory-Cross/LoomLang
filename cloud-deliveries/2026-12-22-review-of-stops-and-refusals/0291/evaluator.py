"""The reference evaluator on small offers against a statement of the check in Python. python3 -B evaluator.py REF SHARED_FOLDER
An offer is (pool, admissions, offered, literals, reserved), pool a list of (label, content). The document is written as text, so that a member can
occur twice. For each offer: accepted by both or refused by both, the same first fault, and for the faults of the walk the same place."""
import json, random, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
MESSAGES = [("label", r"repeated member .*\(/pool"), ("handle", r"repeated member .*\(/admissions"), ("target", "admission to an unknown"), ("slot", "unknown pool reference"),
            ("cycle", "holds itself"), ("value", "two pool references hold"), ("reserved", "unknown reserved root"), ("literal", "literal outside the pool")]
def text(x): return json.dumps(x, ensure_ascii=False, separators=(",", ":"))
def members(pairs): return "{" + ",".join(text(k) + ":" + (v if type(v) is Raw else text(v)) for k, v in pairs) + "}"
class Raw(str): pass
def document(offer, program=None):
    pool, admissions, offered, literals, reserved = offer
    definitions = {"d": {"parameters": ["p"], "root": "n0", "sites": {"n0": ["local", "d.p"]}}}
    for i, l in enumerate(literals): definitions["l%d" % i] = {"parameters": ["p"], "root": "n0", "sites": {"n0": ["literal", l]}}
    return members([("pool", Raw(members(pool))), ("admissions", Raw(members(admissions))), ("batch", "R0291"), ("builtin_pool", list(reserved)),
        ("context", {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P",
                     "schedule": "no-external-interruption", "scope": "serial-root"}),
        ("declarations", [["a", 2], ["b", 3]]), ("grant", {"C": 9, "W": 999}), ("offered", [offered]),
        ("program", {"definitions": definitions, "entry": "d"}), ("selection", ["d", "n0", 1]), ("start", "S")]).encode()
def expected(offer):
    pool, admissions, offered, literals, reserved = offer
    labels = [k for k, _ in pool]
    if len(set(labels)) < len(labels): return "label", None
    if len({h for h, _ in admissions}) < len(admissions): return "handle", None
    entries, value, open_ = dict(pool), {}, []
    class Fault(Exception): pass
    def visit(k):
        e = entries[k]; open_.append(k)
        if type(e) is int: v = ("n", e)
        elif e[0] == "natural": v = ("n", int(e[2][::-1], 2))
        else:
            slots, inner = (e[1], []) if e[0] == "tuple" else ([e[4]], [])
            for i, s in enumerate(slots):
                at = "/pool/" + k + ("/1/%d" % i if e[0] == "tuple" else "/4")
                if s not in entries: raise Fault("slot", at)
                if s in open_: raise Fault("cycle", at)
                if s not in value: visit(s)
                inner.append(value[s])
            v = ("t", tuple(inner)) if e[0] == "tuple" else ("c", *e[1:4], inner[0])
        if v in value.values(): raise Fault("value", "/pool/" + k)
        value[k] = v; open_.pop()
    try:
        for k in labels:
            if k not in value: visit(k)
    except Fault as f: return f.args
    for _, r in admissions:
        if r not in entries: return "target", None
    for r in literals:
        if r not in entries: return "literal", None
    for r in reserved:
        if r not in entries: return "reserved", None
    return "valid", None
def found(ref, REF, doc):
    code, out, err = ref.run(REF, doc)
    if code == 0: return "valid", None, err
    for kind, pattern in MESSAGES:
        if re.search(pattern, err): 
            m = re.search(r"/pool[^\s:]*", err)
            return kind, m and m.group(0), err
    return "exit %d" % code, None, err
def contents(refs, own):
    yield from (0, ["natural", 1, "0"], 1, 4294967296, ["natural", 33, "0"*32 + "1"], ["tuple", []])
    for r in refs: yield ["tuple", [r]]
    for p in product(refs, repeat=2): yield ["tuple", list(p)]
    for c in (["case", "a", 2, 0], ["case", "b", 3, 0], ["case", "a", 2, 1]):
        for r in refs: yield c + [r]
def offers():
    for c in contents("az", "a"):
        for adm in ([("h", "a")], [("h", "z")], [("h", "a"), ("h", "a")], [("h", "a"), ("k", "z")]):
            for lit in ("", "a", "z"):
                for res in ("", "a", "z"): yield [("a", c)], adm, "h", lit, res
    for x, y in product(contents("abz", "a"), contents("abz", "b")):
        yield [("a", x), ("b", y)], [("h", "a")], "h", "", ""
    for x in contents("abz", "a"): yield [("a", x), ("a", x)], [("h", "a"), ("h", "z")], "h", "z", "z"
    rng = random.Random(291)
    for _ in range(3000):
        n = rng.randrange(2, 8); names = rng.sample("abcdefgh", n); pool = []
        for i, k in enumerate(names):
            lower = names[:i] if rng.random() < .93 else names + ["z"]
            kind = rng.randrange(5) if lower else 0
            if kind < 2: e = rng.choice([rng.randrange(9), rng.randrange(3) << 32 | rng.randrange(3)])
            elif kind < 4: e = ["tuple", [rng.choice(lower) for _ in range(rng.randrange(4))]]
            else: e = ["case", rng.choice(["a", "option"]), 2, rng.randrange(2), rng.choice(lower)]
            if type(e) is int and rng.random() < .3: b = bin(e)[2:][::-1]; e = ["natural", len(b), b]
            pool.append((k, e))
        rng.shuffle(pool)
        some = lambda: "z" if rng.random() < .04 else rng.choice(names)
        yield pool, [("h", some()), ("k", some())], "h", [some() for _ in range(rng.randrange(3))], [some() for _ in range(rng.randrange(3))]
def main():
    REF, shared = sys.argv[1:3]
    sys.path.insert(0, shared); import ref
    count, differ, other, shown = Counter(), [], Counter(), {}
    def one(offer): return offer, expected(offer), found(ref, REF, document(offer))
    with ThreadPoolExecutor(2) as pool:
        for offer, (want, at), (got, place, err) in pool.map(one, offers()):
            count[want] += 1
            if (want == "valid") != (got == "valid"): differ.append((offer, want, got, err[:300]))
            elif want != got: other[want, got] += 1; shown.setdefault((want, got), (offer, err[:200]))
            elif at and place != at: other[want, "at another place"] += 1; shown.setdefault((want, "place"), (offer, at, err[:200]))
    print("offers", sum(count.values()), dict(count)); print("accepted by one side only:", len(differ))
    for d in differ[:5]: print("  ", d)
    print("another first fault or place:", dict(other))
    for k, v in shown.items(): print("  ", k, v)
if __name__ == "__main__": main()
