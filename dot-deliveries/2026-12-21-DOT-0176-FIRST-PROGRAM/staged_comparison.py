"""Tagged-cons reconstruction with a disclosed, unpriced host normalization seam.

Only needed to compare prior literal-XOR value model's event/depth convention.
It is deliberately not any of the four single-start a3b program documents.
"""
from pathlib import Path
from hashlib import sha256
import json

from build_pack import A, C, Eq, G, Head, L, Let, Pack, T, Tail, V, matchings
from meter import Engine, Tag, DEFAULT_ENTRY_SLOT

TABLE = ((0, 1), (1, 0))
HERE = Path(__file__).resolve().parent


def nil():
    return ("case", "conslist", 0, T())


def cons(x, xs):
    return ("case", "conslist", 1, T(x, xs))


def split(subject, empty, pair_name, cons_arm):
    return ("case_of", subject, "conslist",
            ((0, "_unit", empty), (1, pair_name, cons_arm)), None)


def defs(t):
    data = nil()
    for m in reversed(matchings(list(range(t)))):
        data = cons(T(*(L(x) for x in m)), data)
    walk = Let("y", G(V("b"), G(V("a"), V("x"))),
               Let("m", A(V("n"), L(2)),
                   Eq(V("y"), L(0), V("m"),
                      C("walk", V("a"), V("b"), V("y"), V("m")))))
    row = split(V("ms"), V("acc"), "node",
                C("row", V("a"), Tail(V("node")), V("t"),
                  cons(Eq(C("walk", V("a"), Head(V("node")), L(0), L(0)),
                          V("t"), L(1), L(0)), V("acc"))))
    rows = split(V("ls"), V("acc"), "node",
                 C("rows", Tail(V("node")), V("ms"), V("t"),
                   cons(C("row", Head(V("node")), V("ms"), V("t"), nil()),
                        V("acc"))))
    # The table is a written literal at every reached position of comb.
    comb = split(V("xs"), nil(), "xn",
                 split(V("ys"), nil(), "yn",
                       cons(G(G(L(TABLE), Head(V("xn"))), Head(V("yn"))),
                            C("comb", Tail(V("xn")), Tail(V("yn"))))))
    finish_or_restart = split(V("acc"), V("r"), "an",
                              C("elim", L(0), V("acc"), nil(), nil(), V("r")))
    bit_zero = C("elim", V("s"), V("rest"), cons(V("xs"), V("acc")),
                 V("piv"), V("r"))
    first_pivot = C("elim", L(1), V("rest"), V("acc"), V("xs"), A(V("r"), L(1)))
    with_pivot = C("elim", V("s"), V("rest"),
                   cons(C("comb", V("xs"), V("piv")), V("acc")), V("piv"), V("r"))
    elim = split(V("rs"), finish_or_restart, "rn",
                 Let("rest", Tail(V("rn")),
                     split(Head(V("rn")), V("r"), "hn",
                           Let("xs", Tail(V("hn")),
                               Eq(Head(V("hn")), L(0), bit_zero,
                                  Eq(V("s"), L(0), first_pivot, with_pivot))))))
    return {
        # Both host functions are represented as resolvable unary definitions,
        # even though this seam invokes them independently without a new P-Top.
        "build": (("input",), data),
        "walk": (("a", "b", "x", "n"), walk),
        "row": (("a", "ms", "t", "acc"), row),
        "rows": (("ls", "ms", "t", "acc"), rows),
        "comb": (("xs", "ys"), comb),
        "elim": (("s", "rs", "acc", "piv", "r"), elim),
        "matrix_host": (("mats",), C("rows", V("mats"), V("mats"), L(t), nil())),
        "elim_host": (("matrix",), C("elim", L(0), V("matrix"), nil(), nil(), L(0))),
    }


def reverse_decode(conslist):
    accum = []
    while conslist.case == 1:
        head, conslist = conslist.payload
        accum.append(head)
        assert len(accum) <= 15
    assert conslist.case == 0 and conslist.payload == ()
    return list(reversed(accum))


def attach(items):
    acc = Tag("conslist", 0, ())
    for x in reversed(items):
        acc = Tag("conslist", 1, (x, acc))
    return acc


def run(t):
    pack = Pack()
    v0 = pack.pool_ref(0)
    programs = {k: pack.definition(k, params, expression)
                for k, (params, expression) in defs(t).items()}
    d = {
        "batch": "DOT0176",
        "start": f"H{t}-STAGED",
        "context": {"admission": "paper", "admission_map": "h0=" + v0, "build": "paper",
                    "descriptors": {"canonical": "paper",
                                    "hash": sha256((HERE / "PROFILE.md").read_bytes()).hexdigest(),
                                    "profile": "a3b-pair"},
                    "export": "b", "program": f"H{t}-STAGED",
                    "schedule": "no-external-interruption", "scope": "serial-root"},
        "pool": pack.pool,
        "admissions": {"h0": v0},
        "offered": ["h0"],
        "grant": {"W": 10**7, "C": 10**7},
        "declarations": {"conslist": 2},
        "builtin_pool": [],
        "program": {"entry": "build", "definitions": programs},
        "selection": ["matrix_host", programs["matrix_host"]["root"], 1],
    }
    e = Engine(d)

    # Retain one ordinary P-Top if the experiment's enclosing host activation
    # is counted as an admitted document entry. Disclose it separately.
    e.activation = 1
    e.pay("entry", "build", DEFAULT_ENTRY_SLOT, 1, 1, 1, 0)
    stages = {}
    def stage(name, target, argument):
        prev = (e.ordinal, *e.account.values())
        start_counts = e.paid.copy()
        result = e.invoke(target, (argument,), 1, 1).value
        stages[name] = {"paid_steps": e.ordinal - prev[0], "W": prev[1] - e.account["W"],
                        "C": prev[2] - e.account["C"],
                        "paid_by_operation": dict(sorted((e.paid - start_counts).items()))}
        return result

    pairings = stage("matching_setup", "build", 0)
    raw = stage("matrix", "matrix_host", pairings)
    # Rows and columns were each accumulated by prepending; model's host reverses
    # both and rebuilds those case/tuple nodes, without graph-level program events.
    normalized = [reverse_decode(i) for i in reverse_decode(raw)]
    restore = attach([attach(i) for i in normalized])
    result = stage("elimination", "elim_host", restore)
    assert result == {4: 2, 6: 4}[t]
    assert stages["matching_setup"]["paid_steps"] == {4: 23, 6: 137}[t]
    return {
        "vertex_count": t, "result": result, "host_normalized_matrix": normalized,
        "with_one_semantic_entry": e.ordinal, "without_semantic_entry": e.ordinal - 1,
        "depth_including_host": e.max_frames, "own_event_count_includes_host_reassembly": False,
        "tail_self_reuses": e.tail_reuse, "node_reaches": e.dispatches, "stages": stages,
        "author_event_digest": e.digest.hexdigest(), "arithmetic_and_depth_caps": "not reached",
    }


if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out", type=Path, default=HERE / "STAGED-COMPARISON.json")
    p = a.parse_args()
    results = [run(t) for t in (4, 6)]
    p.out.write_bytes((json.dumps(results, indent=2, sort_keys=True) + "\n").encode("ascii"))
    for r in results:
        print(r["vertex_count"], r["result"], r["without_semantic_entry"],
              r["with_one_semantic_entry"], r["depth_including_host"],
              {k: v["paid_steps"] for k, v in r["stages"].items()})
