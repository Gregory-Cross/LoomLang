"""Build bounded H4/H6 start documents for a3b-pair. This is not a compiler."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGING = {"W": 10**7, "C": 10**7}  # author-model census ceiling, not a delivered positive grant


def V(var):
    return ("local", var)


def L(value):
    return ("literal", value)


def T(*fields):
    return ("tuple", fields)


def G(values, i):
    return ("get", values, i)


def A(x, y):
    return ("prim", "add", (x, y))


def Eq(x, y, yes, no):
    return ("case_of", ("prim", "compare", (x, y)), "order", ((1, "_ignored", yes),), no)


def C(name, *args):
    return ("call", name, args)


def Let(name, value, body):
    return ("let", name, value, body)


def Cons(x, rest):
    return T(x, rest)


def Head(xs):
    return G(xs, L(0))


def Tail(xs):
    return G(xs, L(1))


def Inc(n):
    return A(n, L(1))


def matchings(rest):
    """Enumerate mate tuples in first-free-vertex order (host input generation only)."""
    t = len(rest)
    def extend(available, mates):
        if not available:
            yield tuple(mates)
            return
        a, *other = available
        for b in other:
            mates[a], mates[b] = b, a
            yield from extend([q for q in other if q != b], mates)
    assert rest == list(range(t))
    return tuple(extend(rest, [0] * t))


def data_expr(value, use_literal):
    if use_literal or type(value) is int:
        return L(value)
    return T(*(data_expr(v, False) for v in value))


def functions(t, mates_literal, xor_literal, table_guard, wrong):
    """Readable resolved definitions. V... names are displaced by lexical site IDs."""
    m = {4: 3, 6: 15}[t]
    match_data = matchings(list(range(t)))
    assert len(match_data) == m
    table_data = ((0, 1), (1, 1 if wrong else 0))
    empty = T()
    jump = Let("at", G(V("b"), G(V("a"), V("v"))),
               Let("dnext", A(V("d"), L(2)),
                   Eq(V("at"), L(0),
                      Eq(V("dnext"), V("t"), L(1), L(0)),
                      C("walk", V("a"), V("b"), V("t"), V("at"), V("dnext")))))
    row = Eq(V("j"), V("m"), V("acc"),
             Let("b", G(V("pairs"), V("j")),
                 Let("bit", C("walk", V("a"), V("b"), V("t"), L(0), L(0)),
                     C("row", V("pairs"), V("m"), V("t"), V("a"), Inc(V("j")),
                       Cons(V("bit"), V("acc"))))))
    rows = Eq(V("i"), V("m"), V("acc"),
              Let("a", G(V("pairs"), V("i")),
                  Let("nextrow", C("row", V("pairs"), V("m"), V("t"), V("a"), L(0), T()),
                      C("rows", V("pairs"), V("m"), V("t"), Inc(V("i")),
                        Cons(V("nextrow"), V("acc"))))))
    # The row extractor starts with the remaining column index h; reaching m means [].
    # This recursion is NOT tail-recursive: the returned list is used in Cons.
    comb = Eq(V("h"), V("m"), T(),
              Cons(G(G(V("xor"), Head(V("a"))), Head(V("b"))),
                   C("comb", V("xor"), Tail(V("a")), Tail(V("b")), Inc(V("h")), V("m"))))
    # A column is scanned once. Earlier zero-head rows are already emitted; when the
    # first one appears, keep its tail as pivot and omit that row. Subsequent one-head
    # rows XOR their tails with it. After a pass, restart from the reversed row list.
    recur = lambda i, out, nout, present, pivot, rank: C(
        "elim", V("xor"), V("m"), V("h"), V("rowsleft"), V("limit"), i,
        out, nout, present, pivot, rank)
    more = lambda rt: recur(Inc(V("i")), Cons(rt, V("out")), Inc(V("nout")),
                            V("present"), V("pivot"), V("rank"))
    body = Eq(Head(V("thisrow")), L(0),
              more(V("rowtail")),
              Eq(V("present"), L(0),
                 recur(Inc(V("i")), V("out"), V("nout"), L(1), V("rowtail"), Inc(V("rank"))),
                 Let("sumtail", C("comb", V("xor"), V("rowtail"), V("pivot"),
                                  Inc(V("h")), V("m")), more(V("sumtail")))))
    elim = Eq(V("h"), V("m"), V("rank"),
              Eq(V("i"), V("limit"),
                 C("elim", V("xor"), V("m"), Inc(V("h")), V("out"), V("nout"), L(0),
                   T(), L(0), L(0), T(), V("rank")),
                 Let("thisrow", Head(V("rowsleft")),
                     Let("restrows", Tail(V("rowsleft")),
                         Let("rowtail", Tail(V("thisrow")),
                             # The outgoing call's remaining rows = restrows.
                             # Shadowing here is intentionally resolved by written sites.
                             Let("rowsleft", V("restrows"), body))))))
    desired = ("case", "tablecheck", 0, V("xor"))
    denied = ("case", "tablecheck", 1, L(0))
    for i, j, want in reversed(((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))):
        desired = Eq(G(G(V("xor"), L(i)), L(j)), L(want), desired, denied)

    def run(xor):
        return Let("raw", C("rows", V("matching"), L(m), L(t), L(0), empty),
                   C("elim", xor, L(m), L(0), V("raw"), L(m), L(0), empty, L(0),
                     L(0), empty, L(0)))

    table = data_expr(table_data, xor_literal)
    if table_guard:
        run_selected = ("case_of", C("check", table), "tablecheck",
                        ((0, "checked_table", run(V("checked_table"))), (1, "bad", L(99))), None)
        # A final paid natural witness makes W-1 and C-1 controls hit the same event.
        # Do not add this deliberately paid witness in the closer-to-model comparison.
        entry = A(Let("matching", data_expr(match_data, mates_literal), run_selected), L(0))
    else:
        entry = Let("matching", data_expr(match_data, mates_literal),
                    Let("xor", table, run(V("xor"))))
    defs = {
        "main": (("input",), entry),
        "walk": (("a", "b", "t", "v", "d"), jump),
        "row": (("pairs", "m", "t", "a", "j", "acc"), row),
        "rows": (("pairs", "m", "t", "i", "acc"), rows),
        "comb": (("xor", "a", "b", "h", "m"), comb),
        "elim": (("xor", "m", "h", "rowsleft", "limit", "i", "out", "nout",
                  "present", "pivot", "rank"), elim),
    }
    if table_guard:
        defs["check"] = (("xor",), desired)
    return defs


class Pack:
    def __init__(self):
        self.pool = {}
        self.ids = {}

    def pool_ref(self, value):
        if value in self.ids:
            return self.ids[value]
        if type(value) is int and value >= 0:
            row = value
        elif type(value) is tuple:
            row = ["tuple", [self.pool_ref(x) for x in value]]
        else:
            raise ValueError("expected natural or tuple input")
        name = f"v{len(self.pool)}"
        self.ids[value] = name
        self.pool[name] = row
        return name

    def definition(self, d, params, body):
        sites = {}
        def write(ex, env):
            tag, *a = ex
            n = f"s{len(sites):04d}"
            sites[n] = None
            if tag == "local":
                row = [tag, env[a[0]]]
            elif tag == "literal":
                row = [tag, self.pool_ref(a[0])]
            elif tag in ("tuple",):
                row = [tag, [write(child, env) for child in a[0]]]
            elif tag in ("call", "prim"):
                row = [tag, a[0], [write(child, env) for child in a[1]]]
            elif tag == "let":
                row = [tag, write(a[1], env), write(a[2], {**env, a[0]: f"{d}.{n}"})]
            elif tag == "get":
                row = [tag, write(a[0], env), write(a[1], env)]
            elif tag == "case":
                row = [tag, a[0], a[1], write(a[2], env)]
            elif tag == "case_of":
                row = [tag, write(a[0], env), a[1],
                       [[j, write(child, {**env, var: f"{d}.{n}.b{i}"})]
                        for i, (j, var, child) in enumerate(a[2])],
                       None if a[3] is None else write(a[3], env)]
            else:
                raise ValueError("unknown DSL operation " + tag)
            sites[n] = row
            return n
        root = write(body, {x: f"{d}.{x}" for x in params})
        return {"parameters": list(params), "root": root, "sites": sites}


def doc(t, ml, xl, guard, wrong, name):
    p = Pack()
    start_zero = p.pool_ref(0)
    f = {d: p.definition(d, args, ex)
         for d, (args, ex) in functions(t, ml, xl, guard, wrong).items()}
    # Root in a guarded positive is the actual final paid Add. Less similar
    # comparison roots are structural, so sample the first written call of rows.
    selected = f["main"]["root"] if guard else next(
        s for s, row in f["main"]["sites"].items() if row[:2] == ["call", "rows"])
    return {
        "batch": "DOT0176",
        "start": name,
        "context": {
            "admission": "a3b-paper",
            "admission_map": "h0=" + start_zero,
            "build": "paper-no-installed-image",
            "descriptors": {"canonical": "A3B-paper", "hash": sha256((HERE / "PROFILE.md").read_bytes()).hexdigest(),
                            "profile": "a3b-pair"},
            "export": "b",
            "program": name,
            "schedule": "no-external-interruption",
            "scope": "serial-root",
        },
        "pool": p.pool,
        "admissions": {"h0": start_zero},
        "offered": ["h0"],
        "grant": STAGING.copy(),
        "declarations": {"tablecheck": 2} if guard else {},
        "builtin_pool": [],
        "program": {"entry": "main", "definitions": f},
        "selection": ["main", selected, 1],
    }


def make():
    for t in (4, 6):
        for lane, literal in (("FORM", False), ("LITERAL", True)):
            name = f"H{t}-{lane}"
            yield "programs", name, doc(t, literal, literal, True, False, name)
        name = f"H{t}-TABLE-ONLY"
        yield "comparison", name, doc(t, False, True, False, False, name)
    name = "H6-BAD-XOR"
    yield "programs", name, doc(6, True, True, True, True, name)


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, ensure_ascii=True, allow_nan=False, indent=2) + "\n"
    path.write_bytes(raw.encode("ascii"))


def main():
    from meter import evaluate
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("--out", type=Path, default=HERE)
    a = arg.parse_args()
    pos = {}
    for folder, name, d in make():
        r = evaluate(d)
        balanced = {k: d["grant"][k] - r["available"][k] for k in ("W", "C")}
        if r.get("status") != "returned":
            raise ValueError("the bounded calibration did not return: " + name)
        d["grant"] = balanced
        write(a.out / folder / (name + ".json"), d)
        pos[name] = d
    d = pos["H4-FORM"]
    for short in ("W", "C", "WC"):
        name = "H4-SHORT-" + short
        cut = {**d, "start": name, "context": {**d["context"], "program": name},
               "grant": {k: v - (k in short) for k, v in d["grant"].items()}}
        write(a.out / "programs" / (name + ".json"), cut)


if __name__ == "__main__":
    main()
