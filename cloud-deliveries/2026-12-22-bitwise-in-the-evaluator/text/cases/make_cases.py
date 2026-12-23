"""Write starts/, records/ and checks.json. Run: python3 -B make_cases.py [--check]

The operands and the kinds of grant are chosen here by hand. A funded grant is first found by running with plenty; every answer is what
evaluate.py says. Every record is held against ../members/table.py. --check compares with what is on disk and writes nothing.
"""
import collections
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "members"))
import check_records
import evaluate
import rows

EMPTY, NONE, CASE = ("tuple",), ("case", "option", 0, ("tuple",)), ("case", "a", 1, 7)
P = lambda k: 2 ** k
PLENTY = 10 ** 30
PAIRS = {
    "mul": [((0, 0), "F"), ((0, 5), "F W Z"), ((5, 0), "F"), ((1, 5), "F W C"), ((1, 1), "F W"), ((2, 3), "F W C WC"), ((3, 3), "F"), ((6, 13), "F C"), ((5, 5), "F W"),
            ((P(32) - 1, P(32) - 1), "F W C"), ((P(31), P(33)), "F"), ((P(64), P(64) - 1), "F WC"), ((P(95) + 1, 3), "F"), ((P(100) - 1, P(70) - 1), "F C")],
    "divmod": [((7, 0), "F W C WC"), ((0, 0), "F"), ((P(70), 0), "F"), ((7, 8), "F W C WC"), ((0, 1), "F"), ((0, 9), "F"), ((7, 1), "F W C"), ((7, 3), "F W C Z"), ((7, 7), "F"),
               ((2, 2), "F"), ((4, 3), "F W"), ((6, 7), "F"), ((8, 7), "F W"), ((P(32), P(32) - 1), "F"), ((P(64) - 1, P(32)), "F W"), ((P(96) - 1, P(64) - 1), "F C"), ((P(127), P(95) + 1), "F"),
               ((P(80) + 3, 8), "F")],
    "shl": [((0, 0), "F W"), ((1, 0), "F"), ((0, 1), "F"), ((1, 1), "F C"), ((5, 0), "F W C"), ((5, 1), "F"), ((5, 3), "F W C WC"), ((1, 2), "F W"), ((0, 9), "F W Z"), ((1, 31), "F"),
            ((1, 32), "F C"), ((1, 63), "F W"), ((P(32) - 1, 33), "F"), ((P(40) + 5, 64), "F"), ((0, P(64)), "K"), ((1, P(64)), "K"), ((6, P(200)), "K")],
    "shr": [((0, 0), "F W"), ((0, 1), "F"), ((1, 1), "F"), ((1, 2), "F W Z"), ((5, 0), "F C"), ((5, 1), "F W C WC"), ((5, 3), "F Z"), ((5, 4), "F W C"), ((40, 3), "F W"), ((P(32), 32), "F"),
            ((P(64) - 1, 31), "F C"), ((P(64) - 1, 32), "F"), ((P(90) + P(33), 33), "F W"), ((P(90), 90), "F"), ((P(90), 91), "F"), ((9, P(64)), "F W")],
    "and": [((0, 0), "F"), ((6, 3), "F W C WC"), ((3, 6), "F"), ((7, 7), "F W"), ((4, 3), "F W Z"), ((8, P(70)), "F"), ((P(32) - 1, P(32)), "F"), ((P(64) - 1, P(63)), "F C"),
            ((P(65) + 1, P(64) + 1), "F W"), ((int("5" * 24, 16), int("a" * 24, 16)), "F W"), ((P(96) - 1, 1), "F C")],
    "or": [((0, 0), "F"), ((6, 3), "F W C WC Z"), ((3, 6), "F"), ((0, 7), "F"), ((7, 0), "F"), ((7, 7), "F W"), ((8, P(70)), "F W"), ((P(32) - 1, P(32)), "F C"),
           ((int("5" * 24, 16), int("a" * 24, 16)), "F W C"), ((P(96) - 1, 1), "F"), ((P(31), P(31) - 1), "F")],
    "xor": [((0, 0), "F W"), ((1, 1), "F"), ((6, 3), "F W C WC"), ((3, 6), "F"), ((7, 7), "F W C"), ((8, 9), "F W"), ((P(32), P(32) + 1), "F"), ((P(70), P(70)), "F"), ((8, P(70)), "F W"),
            ((P(64) - 1, P(63)), "F C"), ((P(96) - 1, 1), "F")]}
WRONG = [("tuple-5", EMPTY, 5, "F W"), ("5-none", 5, NONE, "F W"), ("case-tuple", CASE, EMPTY, "F")]
STOPS = {"mul": (2, 3), "divmod": (7, 3), "shl": (5, 3), "shr": (5, 1), "and": (6, 3), "or": (6, 3), "xor": (6, 3)}
# starts whose whole records are written: three or more for each operation, a refusal in each phase, a zero divisor, certified stops
WHOLE = """mul-2-3-F mul-2-3-W mul-2-3-C mul-0-5-F mul-tuple-5-F divmod-7-3-F divmod-7-3-W divmod-7-3-C divmod-7-8-F divmod-7-8-W divmod-7-8-C divmod-7-0-F divmod-7-0-C divmod-0-0-F
divmod-stop-before-quote divmod-stop-hold divmod-stop-commit shl-5-3-F shl-5-3-W shl-5-3-C shl-0-9-F shl-1-2-W shl-1-2p64-K shl-6-2p200-K certified-small-1 certified-small-2 shr-5-1-F shr-5-1-W
shr-5-1-C shr-5-3-F shr-5-4-F shr-5-4-W shr-5-4-C and-6-3-F and-6-3-W and-6-3-C and-4-3-F and-5-none-W or-6-3-F or-6-3-W or-6-3-C or-7-7-F xor-6-3-F xor-6-3-W xor-6-3-C xor-7-7-F
computed-zero-divisor computed-zero-divisor-seeded equal-values quotient-is-remainder member-yes missing-grant
matched-rule bare-none branch-payload ruled-call-refused""".split()


def text(v):
    if not isinstance(v, int):
        return v[0]
    k = v.bit_length() - 1
    return str(v) if v < 1000 else "2p%d" % k if v == P(k) else "%dbit" % (k + 1)


def pool_of(values, constants=True):
    pool, names = ({"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}, {EMPTY: "e", NONE: "none"}) if constants else ({}, {})

    def add(v):
        if v not in names:
            if isinstance(v, int):
                names[v] = "v%d" % v if v < 1000 else "w%d" % sum(k.startswith("w") for k in pool)
                pool[names[v]] = v if v < P(53) else ["natural", v.bit_length(), bin(v)[:1:-1]]
            else:
                below = add(v[3])
                names[v] = "x"
                pool["x"] = ["case", v[1], 2, v[2], below]
        return names[v]
    for v in values:
        add(v)
    return pool, names


def start(name, root, sites, pool, offered, grant, more={}, schedule="no-external-interruption", selection=None, constants=True):
    context = dict(admission="A0", admission_map="M" + name, build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P" + name, schedule=schedule, scope="serial-root")
    return dict(batch="E4", start=name, context=context, pool=pool, builtin_pool=["e", "none"] if constants else [], admissions=dict(h0=offered), offered=["h0"], grant=dict(grant),
                declarations=[["a", 2]], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites), **more)), selection=selection or ["d", root, 1])


def simple(op, name, x, y, grant, **more):
    """op(literal x, literal y) with 5 offered. Equal values are one written site twice."""
    pool, names = pool_of([5, x, y])
    sites = dict(n0=["prim", op, ["n1", "n1" if x == y else "n2"]], n1=["literal", names[x]])
    if x != y:
        sites["n2"] = ["literal", names[y]]
    return start(name, "n0", sites, pool, "v5", grant, **more)


def price(make):
    """What a run pays before its last event and what that event asks for, found with plenty."""
    code, lines = evaluate.run(make(dict(W=PLENTY, C=PLENTY)), "ordinary")
    e = [json.loads(x) for x in lines if '"kind":"private-event"' in x][-1]
    return [PLENTY - x for x in e["balances_before"]], e["event_debit"]


def grants(make, kinds):
    before, (w, c) = price(make)
    for kind in kinds.split():
        dw, dc = {"F": (0, 0), "W": (1, 0), "C": (0, 1), "WC": (1, 1), "Z": (0, c)}[kind]
        yield kind, dict(W=before[0] + w - dw, C=before[1] + c - dc)


def documents():
    for op in rows.SEVEN:
        for (x, y), kinds in PAIRS[op]:
            stem = "%s-%s-%s" % (op, text(x), text(y))
            if kinds == "K":
                yield op, simple(op, stem + "-K", x, y, dict(W=1000003, C=5))
                continue
            for kind, grant in grants(lambda g: simple(op, "", x, y, g), kinds):
                yield op, simple(op, "%s-%s" % (stem, kind), x, y, grant)
        for stem, x, y, kinds in WRONG:
            for kind, grant in grants(lambda g: simple(op, "", x, y, g), kinds):
                yield op, simple(op, "%s-%s-%s" % (op, stem, kind), x, y, grant)
        x, y = STOPS[op]
        for after in ("before-quote", "hold", "commit"):
            for _, grant in grants(lambda g: simple(op, "", x, y, g), "F"):
                yield op, simple(op, "%s-stop-%s" % (op, after), x, y, grant, schedule=dict(selection=["d", "n0", 1], after=after, cause="timer"))
    for name, more in PROGRAMS.items():
        yield "programs", program(name, **more)


def program(name, values, root, sites, W=100000, C=1000, offered=None, constants=True, more={}, schedule="no-external-interruption", selection=None):
    pool, names = pool_of(values, constants)
    named = {k: [s[0], names[s[1]]] if s[0] == "literal" else s for k, s in sites.items()}
    others = {d: dict(f, sites={k: [s[0], names[s[1]]] if s[0] == "literal" else s for k, s in f["sites"].items()}) for d, f in more.items()}
    grant = {k: v for k, v in (("W", W), ("C", C)) if v is not None}
    return start(name, root, named, pool, names[values[0] if offered is None else offered], grant, others, schedule, selection, constants)


L, V = lambda v: ["literal", v], lambda b: ["local", b]
OP = lambda op, a, b: ["prim", op, [a, b]]
ZERO_BY = dict(n0=OP("divmod", "n1", "n2"), n1=V("d.p"), n2=OP("sub", "n3", "n4"), n3=L(5), n4=L(5))
MEMBER = dict(n0=["case_of", "n1", "order", [[1, "n2"]], "n3"], n1=OP("compare", "n4", "n5"), n2=L(0), n3=L(1), n4=OP("and", "n6", "n7"), n5=L(0), n6=V("d.p"), n7=OP("shl", "n8", "n9"), n8=L(1), n9=L(2))
PROGRAMS = {
    "computed-zero-divisor": dict(values=[7, 5], root="n0", sites=ZERO_BY),
    "computed-zero-divisor-seeded": dict(values=[7, 5, 0], root="n0", sites=ZERO_BY),
    "computed-zero-dividend": dict(values=[5, 3], root="n0", sites=dict(n0=OP("divmod", "n1", "n2"), n1=OP("sub", "n3", "n3"), n2=L(3), n3=L(5))),
    "zero-by-zero-computed": dict(values=[5], root="n0", sites=dict(n0=OP("divmod", "n1", "n1"), n1=OP("xor", "n3", "n3"), n3=L(5))),
    "equal-values": dict(values=[2, 3, 5], root="n0", sites=dict(n0=["tuple", ["n1", "n2", "n3"]], n1=OP("add", "n4", "n5"), n2=OP("add", "n4b", "n5b"), n3=L(5), n4=L(2), n5=L(3), n4b=L(2), n5b=L(3))),
    "quotient-is-remainder": dict(values=[4, 3], root="n0", sites=dict(n0=OP("divmod", "n1", "n2"), n1=V("d.p"), n2=L(3))),
    "first-of-division": dict(values=[7, 2, 0], root="n0", sites=dict(n0=["get", "n1", "n2"], n1=OP("divmod", "n3", "n4"), n2=L(0), n3=L(7), n4=L(2))),
    "division-in-a-sum": dict(values=[7, 2], root="n0", sites=dict(n0=OP("add", "n1", "n2"), n1=OP("divmod", "n3", "n4"), n2=L(2), n3=L(7), n4=L(2))),
    "let-shared-division": dict(values=[7, 3], root="n0", selection=["d", "n2", 1], sites=dict(n0=["let", "n1", "n2"], n1=OP("divmod", "n3", "n4"), n2=["tuple", ["n5", "n6"]], n3=L(7), n4=L(3), n5=V("d.n0"), n6=V("d.n0"))),
    "fourth-power": dict(values=[3], root="n0", sites=dict(n0=["call", "f", ["n1"]], n1=["call", "f", ["n2"]], n2=V("d.p")), more=dict(f=dict(parameters=["p"], root="m0", sites=dict(m0=OP("mul", "m1", "m2"), m1=V("f.p"), m2=V("f.p"))))),
    "horner": dict(values=[2, 3, 5, 1], root="n0", sites=dict(n0=OP("add", "n1", "n2"), n1=OP("mul", "n3", "n4"), n2=L(1), n3=OP("add", "n5", "n6"), n4=V("d.p"), n5=OP("mul", "n7", "n8"), n6=L(5), n7=L(3), n8=V("d.p"))),
    "member-yes": dict(values=[6, 0, 1, 2], root="n0", selection=["d", "n1", 1], sites=MEMBER),
    "member-no": dict(values=[3, 0, 1, 2], root="n0", selection=["d", "n1", 1], sites=MEMBER),
    "member-cut": dict(values=[6, 0, 1, 2], root="n0", selection=["d", "n1", 1], sites=MEMBER, W=60),
    "member-stopped": dict(values=[6, 0, 1, 2], root="n0", selection=["d", "n1", 1], sites=MEMBER, schedule=dict(selection=["d", "n4", 1], after="commit", cause="timer")),
    "drop-least": dict(values=[6, 1], root="n0", sites=dict(n0=OP("and", "n1", "n2"), n1=V("d.p"), n2=OP("sub", "n3", "n4"), n3=V("d.p"), n4=L(1))),
    "none-goes-up": dict(values=[NONE, 3], root="n0", sites=dict(n0=OP("or", "n1", "n2"), n1=OP("mul", "n3", "n4"), n2=L(3), n3=V("d.p"), n4=L(3))),
    "inner-paid-outer-refused": dict(values=[1, 6], root="n0", sites=dict(n0=OP("shl", "n1", "n2"), n1=OP("shl", "n3", "n4"), n2=L(6), n3=L(1), n4=L(6)), W=119),
    "certified-small-1": dict(values=[1, 4], root="n0", sites=dict(n0=OP("shl", "n1", "n2"), n1=L(1), n2=L(4)), W=4, C=100),
    "certified-small-2": dict(values=[5, 4], root="n0", sites=dict(n0=OP("shl", "n1", "n2"), n1=L(5), n2=L(4)), W=4, C=0),
    "without-constants": dict(values=[5, 9], root="n0", sites=dict(n0=OP("xor", "n1", "n2"), n1=["tuple", []], n2=L(9)), constants=False),
    "length-is-zero-divisor": dict(values=[7], root="n0", sites=dict(n0=OP("divmod", "n1", "n2"), n1=L(7), n2=["length", "n3"], n3=["tuple", []])),
    "unmatched-after-division": dict(values=[7, 3], root="n0", sites=dict(n0=["call", "f", ["n1"]], n1=OP("divmod", "n2", "n3"), n2=L(7), n3=L(3)),
                                     more=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["con", "a", 0, []]], body="m0")], sites=dict(m0=L(3))))),
    "matched-rule": dict(values=[7, 2], root="n0", sites=dict(n0=["call", "f", ["n1", "n2"]], n1=OP("compare", "n3", "n4"), n2=OP("divmod", "n5", "n6"), n3=V("d.p"), n4=L(2), n5=V("d.p"), n6=L(2)),
                         more=dict(f=dict(parameters=["p", "q"], sites=dict(m0=["get", "m1", "m2"], m1=V("f.r1.y"), m2=OP("shr", "m3", "m3"), m3=L(2), m4=V("f.r0.x")),
                                          rules=[dict(patterns=[["con", "order", 0, []], ["var", "x"]], body="m4"), dict(patterns=[["con", "order", 2, []], ["var", "y"]], body="m0")]))),
    "bare-none": dict(values=[3, 1], root="n0", sites=dict(n0=["let", "n1", "n2"], n1=["case_of", "n3", "a", [], "n4"], n2=["tuple", ["n5", "n6"]], n3=OP("or", "n7", "n8"), n4=L(1), n5=["case_of", "n9", "a", [], "n10"],
                      n6=V("d.n0"), n7=V("d.p"), n8=L(1), n9=L(3), n10=L(1)), selection=["d", "n2", 1]),
    "branch-payload": dict(values=[CASE, 3], root="n0", sites=dict(n0=["case_of", "n1", "a", [[1, "n2"]], "n3"], n1=V("d.p"), n2=OP("and", "n4", "n5"), n3=L(3), n4=V("d.n0.b0"), n5=L(3)), selection=["d", "n2", 1]),
    "ruled-call-refused": dict(values=[6, 1], root="n0", W=34, sites=dict(n0=["call", "f", ["n1"]], n1=OP("xor", "n2", "n3"), n2=V("d.p"), n3=L(1)),
                               more=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["var", "x"]], body="m0")], sites=dict(m0=V("f.r0.x"))))),
    "never-selected": dict(values=[6, 3], root="n0", sites=dict(n0=OP("or", "n1", "n2"), n1=V("d.p"), n2=L(3)), selection=["d", "n0", 2]),
    "analysis-as-operand": dict(values=[6, 3], root="n0", sites=dict(n0=OP("mul", "n1", "n2"), n1=["case_of", "n3", "a", [], "n4"], n2=L(3), n3=V("d.p"), n4=L(3))),
    "missing-grant": dict(values=[6, 3], root="n0", sites=dict(n0=OP("mul", "n1", "n2"), n1=V("d.p"), n2=L(3)), C=None),
}


def raw(v):
    return (json.dumps(v, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def build():
    files, checks, met = {}, {}, collections.Counter()
    for folder, s in documents():
        name = s["start"]
        assert name not in checks, name
        files["starts/%s/%s.json" % (folder, name)] = raw(s)
        entry = {"file": "starts/%s/%s.json" % (folder, name), "sha256": hashlib.sha256(raw(s)).hexdigest(), "lines": {}, "record_sha256": {}}
        for observer in ("ordinary", "linked-exact"):
            code, lines = evaluate.run(s, observer)
            entry["exit"] = code
            if code:
                continue
            met += check_records.judge(lines)
            data = "".join(x + "\n" for x in lines).encode()
            entry["lines"][observer], entry["record_sha256"][observer] = len(lines), hashlib.sha256(data).hexdigest()
            if name in WHOLE:
                files["records/%s-%s.jsonl" % (name, observer)] = data
        if not code:
            events = [json.loads(x) for x in lines if '"kind":"private-event"' in x]
            shown = json.loads(lines[-1])
            if events:
                e, v = events[-1], shown["projection"]
                entry.update(ending=e["phase"] if "stop" in v else "failure" if "failure" in v else "return", paid=e["committed_pair"], commits=e["committed_prefix_after"], linked=[v["selected_debit"], v["available"]],
                             **{k: v[k] for k in ("result", "stop", "failure") if k in v})
                entry["last_event"] = {k: e[k] for k in ("event", "site", "requested", "deficits", "event_debit")}
            else:
                entry["ending"] = "pre-entry"
        checks[name] = entry
    missing = set(WHOLE) - set(checks)
    assert not missing, missing
    files["checks.json"] = (json.dumps({"standing": "PROPOSED", "starts": checks}, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode()
    return files, checks, met


def main():
    files, checks, met = build()
    if "--check" in sys.argv:
        there = {str(p.relative_to(HERE)) for d in ("starts", "records") for p in (HERE / d).rglob("*") if p.is_file()} | {"checks.json"}
        bad = sorted(there ^ set(files)) + [n for n, d in files.items() if n in there and (HERE / n).read_bytes() != d]
        if bad:
            sys.exit("differs: %s" % bad[:10])
    else:
        for n, d in files.items():
            (HERE / n).parent.mkdir(parents=True, exist_ok=True)
            (HERE / n).write_bytes(d)
    events = collections.Counter()
    for n, d in files.items():
        if n.startswith("records/"):
            events[n.split("-")[0].split("/")[1]] += 1
    print("%d starts, %d whole records" % (len(checks), sum(events.values())))
    print("endings: " + ", ".join("%s %d" % x for x in sorted(collections.Counter(c.get("ending", "exit 2") for c in checks.values()).items())))
    print("every record has exactly the members of members/table.py. These starts leave %d rows of the table unmet; check_random.py meets those" % len(check_records.unmet(met)))
    return met


if __name__ == "__main__":
    main()
