#!/usr/bin/env python3
"""Four records worked out by hand from EDITION.md of edition 3 (E3-b, E3-c, E3-e, E3-h).

Nothing is evaluated here. Every pair, balance, name and pending frame below was
worked out by reading the page and is written down as data. The helpers only spell
the parts that every line repeats. The start files are read for the echo alone.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ZERO = ["canonical", "natural-zero"]
NONE = ["builtin", "none"]
EMPTY = ["builtin", "empty-tuple"]
BUILTIN_CHOICES = {"option": 2, "order": 3, "truth": 2}
F1, F2, F3 = ["formed", 1], ["formed", 2], ["formed", 3]


def text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# ---- repeated envelopes -------------------------------------------------

def site(d, o):
    return {"definition": d, "occurrence": o, "site": d + "." + o}


def paid(d, o, visit, ordinal):
    """Every payment of these four starts belongs to activation 1."""
    return dict(site(d, o), visit=visit, activation=1, commit_ordinal=ordinal)


def done(position, reference, event):
    """A completed operand."""
    return {"position": position, "reference": reference, "paid_event": event,
            "site": site(event["definition"], event["occurrence"])}


def frame(d, o, event, position, child, completed, reads=None):
    out = dict(site(d, o), activation=1, event=event, position=position,
               child=child, completed=completed)
    if reads is not None:
        out["contribution_reads"] = reads
    return out


def read(position, reference, contribution):
    return {"access": "argument-contribution", "phase": "OperandObtained",
            "position": position, "reference": reference, "contribution": contribution}


def head(position, reference, contribution, kind, **width):
    return dict({"access": "operand-header", "phase": "Quote", "position": position,
                 "reference": reference, "contribution": contribution, "kind": kind}, **width)


WORK = {"phase": "WorkCheck", "affordable": True}
PAIR = {"phase": "PairCheck", "work_affordable": True, "construction_affordable": True}


def event(name, where, before, pair, after, total, latest_ordinal, source, stage,
          activation=1, quote=None, check=WORK, position_check=None,
          primitives=None, construction=None, primitive=None):
    """One paid private-event line. All amounts are given, none is computed."""
    d, o, visit = where
    n = latest_ordinal
    receipt = paid(d, o, visit, n)
    fragments = [dict({"phase": "Quote", "requested": pair}, **(quote or {})),
                 check,
                 {"phase": "FullHold", "pair": pair, "unreserved": after}]
    if position_check is not None:
        fragments.append(dict({"phase": "PositionCheck"}, **position_check))
    fragments.append(dict({"phase": "Stage"}, **stage))
    fragments.append({"phase": "Commit", "debit": pair, "paid_event": receipt,
                      "publication": stage})
    line = dict(site(d, o), visit=visit, activation=activation, event=name,
                kind="private-event", source=source,
                balances_before=before, requested=pair, deficits=[0, 0], settled=after,
                attempted_debit=pair, debit_attempted=True, event_debit=pair,
                latest_debit=pair, committed_prefix_before=n - 1,
                committed_prefix_after=n, committed_pair=total, fragments=fragments,
                holds_reached=[pair], holds_released=[], holds_consumed=[pair],
                outstanding=[0, 0], held_account=[], request_prefix=[], trail_prefix=[],
                pending_arguments=[], phase="Commit", terminal={"commit": receipt})
    if primitives is not None:
        line["pending_primitives"] = primitives
    if construction is not None:
        line["pending_construction"] = construction
    if primitive is not None:
        line["primitive"] = primitive
    return line


def entry(d, parameter, handle, reference, before, after):
    binder = d + "." + parameter
    return event("entry", (d, "entry", 1), before, [1, 0], after, [1, 0], 1,
                 {"binder": binder, "handle": handle, "reference": reference},
                 {"activation": 1, "definition": d,
                  "bindings": [{"binder": binder, "bound_by_commit": 1,
                                "reference": reference}]},
                 activation=None)


# ---- the four records ---------------------------------------------------

def m30():
    lines = [
        entry("interned", "p", "h", "n", [99, 99], [98, 99]),
        event("local", ("interned", "x", 1), [98, 99], [1, 0], [97, 99], [2, 0], 2,
              {"binder": "interned.p", "bound_by_commit": 1, "reference": "n"},
              {"reference": "n"}),
    ]
    return {"admitted_input": "n", "choices": BUILTIN_CHOICES,
            "meaning_manifest": {"head_coverage": {}, "possible_effects": []}}, \
        lines, 1, [{"access": "natural-payload", "reference": "n"}], [1, 0], [98, 99]


def m20():
    x1, x2 = paid("d", "x", 1, 2), paid("d", "x", 2, 3)
    source = {"binder": "d.p", "bound_by_commit": 1, "reference": "c"}
    lines = [
        entry("d", "p", "h", "c", [99, 99], [98, 99]),
        event("local", ("d", "x", 1), [98, 99], [1, 0], [97, 99], [2, 0], 2,
              source, {"reference": "c"},
              primitives=[frame("d", "a", "add", 1, "x", [])]),
        event("local", ("d", "x", 2), [97, 99], [1, 0], [96, 99], [3, 0], 3,
              source, {"reference": "c"},
              primitives=[frame("d", "a", "add", 2, "x", [done(1, "c", x1)])]),
        # two cases: 1 + 1 + 1 work, nothing constructed, the admitted none
        event("add", ("d", "a", 1), [96, 99], [3, 0], [93, 99], [6, 0], 4,
              {"operands": [done(1, "c", x1), done(2, "c", x2)]},
              {"construction": 0, "reference": NONE},
              quote={"operand_headers": [head(1, "c", 1, "case"), head(2, "c", 1, "case")],
                     "wrong_kind_add_price": {"route": "wrong-kind", "contributions": [1, 1],
                                              "alpha": 2, "R": 0, "T": 0, "gamma": 1}},
              primitive={"position_check": "unreached", "route": "wrong-kind",
                         "result_source": {"kind": "admitted-none", "reference": NONE}}),
    ]
    accesses = [{"access": "construction-header", "reference": NONE},
                {"access": "construction-slot", "reference": NONE, "position": 1,
                 "obtained_reference": EMPTY},
                {"access": "construction-header", "reference": EMPTY}]
    return {"admitted_input": "c", "choices": dict(BUILTIN_CHOICES, a=2),
            "meaning_manifest": {"head_coverage": {}, "possible_effects": []}}, \
        lines, "option.0(⟨⟩)", accesses, [3, 0], [93, 99]


def gap21():
    t, i = paid("d", "n1", 1, 2), paid("d", "n2", 1, 3)
    lines = [
        entry("d", "p", "h0", "e", [7, 0], [6, 0]),
        event("literal", ("d", "n1", 1), [6, 0], [1, 0], [5, 0], [2, 0], 2,
              {"literal": "v3", "reference": "v3"}, {"reference": "v3"},
              primitives=[frame("d", "n0", "get", 1, "n1", [])]),
        event("literal", ("d", "n2", 1), [5, 0], [1, 0], [4, 0], [3, 0], 3,
              {"literal": "v4", "reference": "v4"}, {"reference": "v4"},
              primitives=[frame("d", "n0", "get", 2, "n2", [done(1, "v3", t)])]),
        # inside, i = 2 of j = 3: 2 + bits(2) = 4 work, the last work there is
        event("get", ("d", "n0", 1), [4, 0], [4, 0], [0, 0], [7, 0], 4,
              {"operands": [done(1, "v3", t), done(2, "v4", i)]},
              {"route": "in-range", "reference": ZERO,
               "result_source": {"kind": "field-slot", "reference": ZERO},
               "accesses": [{"access": "field-slot", "phase": "Stage", "position": 1,
                             "index": 2, "reference": "v3", "obtained_reference": ZERO}]},
              quote={"operand_headers": [head(1, "v3", 1, "tuple"),
                                         head(2, "v4", 2, "natural", width=2)]},
              position_check={"arity": 3, "tuple": "v3", "index": "v4", "in_range": True,
                              "accesses": [{"access": "index-value", "phase": "PositionCheck",
                                            "position": 2, "reference": "v4", "value": 2}]}),
    ]
    return {"admitted_input": "e", "choices": dict(BUILTIN_CHOICES, a=2),
            "canonical_zero": ZERO}, \
        lines, 0, [{"access": "natural-payload", "reference": ZERO}], [4, 0], [0, 0]


def g21():
    d = "d0"
    five, six = paid(d, "n2", 1, 2), paid(d, "n3", 1, 3)
    void, none = paid(d, "n5", 1, 4), paid(d, "n4", 1, 5)
    triple, index = paid(d, "n1", 1, 6), paid(d, "n6", 1, 7)
    get_first = [frame(d, "n0", "get", 1, "n1", [])]
    two = [done(1, "v4", five), done(2, "v5", six)]
    two_reads = [read(1, "v4", 3), read(2, "v5", 3)]
    third_field = frame(d, "n1", "tuple", 3, "n4", two, two_reads)
    empty_stage = {"header": {"kind": "tuple", "arity": 0}, "slots": [], "reference": F1}
    none_stage = {"header": {"kind": "case", "choice": "option", "count": 2, "alternative": 0},
                  "slots": [F1], "reference": F2}
    triple_stage = {"header": {"kind": "tuple", "arity": 3}, "slots": ["v4", "v5", F2],
                    "reference": F3}
    lines = [
        entry(d, "p0", "h0", "v2", [40, 7], [39, 7]),
        event("literal", (d, "n2", 1), [39, 7], [1, 0], [38, 7], [2, 0], 2,
              {"literal": "v4", "reference": "v4"}, {"reference": "v4"},
              primitives=get_first,
              construction=[frame(d, "n1", "tuple", 1, "n2", [], [])]),
        event("literal", (d, "n3", 1), [38, 7], [1, 0], [37, 7], [3, 0], 3,
              {"literal": "v5", "reference": "v5"}, {"reference": "v5"},
              primitives=get_first,
              construction=[frame(d, "n1", "tuple", 2, "n3", two[:1], two_reads[:1])]),
        # the empty tuple: (1,1), formed 1, though an equal value is rooted
        event("tuple", (d, "n5", 1), [37, 7], [1, 1], [36, 6], [4, 1], 4,
              {"operands": []}, empty_stage,
              quote={"arity": 0, "contribution_reads": []}, check=PAIR,
              primitives=get_first,
              construction=[third_field, frame(d, "n4", "case", 1, "n5", [], [])]),
        # option.0 over it: (1+2,2), formed 2
        event("case", (d, "n4", 1), [36, 6], [3, 2], [33, 4], [7, 3], 5,
              {"operands": [done(1, F1, void)], "choice": "option", "count": 2,
               "alternative": 0}, none_stage,
              quote={"arity": 1, "contribution_reads": [read(1, F1, 1)]}, check=PAIR,
              primitives=get_first, construction=[third_field]),
        # three fields: (3+3+1 + 3 + 1, 3+1), formed 3
        event("tuple", (d, "n1", 1), [33, 4], [11, 4], [22, 0], [18, 7], 6,
              {"operands": two + [done(3, F2, none)]}, triple_stage,
              quote={"arity": 3, "contribution_reads": two_reads + [read(3, F2, 1)]},
              check=PAIR, primitives=get_first),
        event("local", (d, "n6", 1), [22, 0], [1, 0], [21, 0], [19, 7], 7,
              {"binder": "d0.p0", "bound_by_commit": 1, "reference": "v2"},
              {"reference": "v2"},
              primitives=[frame(d, "n0", "get", 2, "n6", [done(1, F3, triple)])]),
        # inside, i = 2 of j = 3: 2 + bits(2) = 4 work
        event("get", (d, "n0", 1), [21, 0], [4, 0], [17, 0], [23, 7], 8,
              {"operands": [done(1, F3, triple), done(2, "v2", index)]},
              {"route": "in-range", "reference": F2,
               "result_source": {"kind": "field-slot", "reference": F2},
               "accesses": [{"access": "field-slot", "phase": "Stage", "position": 1,
                             "index": 2, "reference": F3, "obtained_reference": F2}]},
              quote={"operand_headers": [head(1, F3, 1, "tuple"),
                                         head(2, "v2", 2, "natural", width=2)]},
              position_check={"arity": 3, "tuple": F3, "index": "v2", "in_range": True,
                              "accesses": [{"access": "index-value", "phase": "PositionCheck",
                                            "position": 2, "reference": "v2", "value": 2}]}),
    ]
    accesses = [{"access": "construction-header", "reference": F2},
                {"access": "construction-slot", "reference": F2, "position": 1,
                 "obtained_reference": F1},
                {"access": "construction-header", "reference": F1}]
    return {"admitted_input": "v2", "choices": BUILTIN_CHOICES, "canonical_zero": ZERO}, \
        lines, "option.0(⟨⟩)", accesses, [4, 0], [17, 0]


def record(start, observer, answer):
    extra, lines, result, accesses, selected, available = answer
    context = dict(start["context"], offered=start["offered"], selection=start["selection"],
                   entry=start["program"]["entry"], grant=start["grant"], **extra)
    key = {"batch": start["batch"], "start": start["start"], "observer": observer}
    initial = [start["grant"]["W"], start["grant"]["C"]]
    out = [dict(line, start_context=context, initial=initial, **key) for line in lines]
    projection = {"result": result, "public_actions": [], "later_readable_state": {}}
    if observer == "linked-exact":
        projection.update(selected_debit=selected, available=available)
    out.append(dict(key, kind="public-projection", projection=projection,
                    private_projection_accesses=[dict(a, phase="Projection", observer=observer)
                                                 for a in accesses]))
    return "".join(text(line) + "\n" for line in out)


def main():
    rows = []
    for name, answer in (("G21-a3a", g21), ("Gap21", gap21),
                         ("M20-two-site", m20), ("M30-one-site", m30)):
        with open(os.path.join(HERE, "starts", name + ".json"), encoding="utf-8") as f:
            start = json.load(f)
        for observer in ("ordinary", "linked-exact"):
            rows.append(text([name, observer, record(start, observer, answer())]) + "\n")
    with open(os.path.join(HERE, "by-page.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.writelines(rows)


if __name__ == "__main__":
    main()
