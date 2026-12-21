#!/usr/bin/env python3
"""Standalone bounded translation of two public Loom readings; no Loom import."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from bisect import bisect_right
from hashlib import sha256
from itertools import accumulate, product
import argparse
import json
import re

PIN = "554bea9417426cbcedfb2d0117e2b274058d5a66"
A_TEXT = ("x", "7", "add[x,1]", "tuple[x,x]", "sub[0,x]", "mul[tuple[],x]")
B_TEXT = ("0", "t", "tuple[t,t]", "tuple[tuple[t,t],t]", "add[t,t]", "sub[t,1]")
INPUTS = (0, 7, 1 << 30)
SUMMARY_NONE = "none"
BUDGET_CAP, EVENT_CAP, VALUE_CAP = 50_000, 64, 256


# Independent reference term grammar: these are not derived from the text parser.
def con(name, *children):
    return (name,) + children


A_SPEC = (
    "x", 7, con("add", "x", 1), con("tuple", "x", "x"),
    con("sub", 0, "x"), con("mul", con("tuple"), "x"),
)
B_SPEC = (
    0, "t", con("tuple", "t", "t"), con("tuple", con("tuple", "t", "t"), "t"),
    con("add", "t", "t"), con("sub", "t", 1),
)


def subst(term, replacement):
    if type(term) is tuple:
        return (term[0],) + tuple(subst(child, replacement) for child in term[1:])
    return replacement if term == "t" else term


def specs(a, b):
    return ((con("f", A_SPEC[a]), B_SPEC[b]), (subst(B_SPEC[b], A_SPEC[a]), B_SPEC[b]))


def source(a, b, inline):
    original = f"f[{A_TEXT[a]}]"
    # Whole token replacement, not naive replacement inside the word tuple.
    replaced = re.sub(r"(?<![a-zA-Z0-9_])t(?![a-zA-Z0-9_])", A_TEXT[a], B_TEXT[b])
    return f"def main[x]={replaced if inline else original}\ndef f[t]={B_TEXT[b]}\n"


# Source/implementation-shaped interpretation: parse positions from the actual bytes.
TOK = re.compile(rb"[a-z]+|[0-9]+|[\[\],=]|[ \n]")


@dataclass(frozen=True)
class Node:
    tag: str
    arg: object
    children: tuple
    lo: int
    hi: int


class FromBytes:
    def __init__(self, text):
        data = text.encode("ascii")
        tokens = list(TOK.finditer(data))
        assert b"".join(x[0] for x in tokens) == data
        self.tokens = [x for x in tokens if x[0] != b" "]
        self.i = 0

    def take(self, name=None):
        tok = self.tokens[self.i]
        self.i += 1
        if name is not None:
            assert tok[0].decode() == name
        return tok

    def peek(self):
        return self.tokens[self.i][0]

    def term(self, param):
        tok = self.take()
        word = tok[0].decode()
        if word.isdigit():
            return Node("Literal", int(word), (), tok.start(), tok.end())
        if self.peek() != b"[":
            assert word == param
            return Node("Local_slot", 0, (), tok.start(), tok.end())
        self.take("[")
        children = []
        if self.peek() != b"]":
            children.append(self.term(param))
            while self.peek() == b",":
                self.take(",")
                children.append(self.term(param))
        close = self.take("]")
        if word == "tuple":
            tag, arg = "Tuple", None
        elif word == "f":
            assert len(children) == 1
            tag, arg = "Call", 1
        else:
            assert word in ("add", "sub", "mul") and len(children) == 2
            tag, arg = "Arithmetic", word
        return Node(tag, arg, tuple(children), tok.start(), close.end())

    def program(self):
        bodies = []
        for name, param in (("main", "x"), ("f", "t")):
            for token in ("def", name, "[", param, "]", "="):
                self.take(token)
            bodies.append(self.term(param))
            self.take("\n")
        assert self.i == len(self.tokens)
        return tuple(bodies)


def rows_from_ast(ast):
    out = []

    def node(n, definition, path):
        out.append((definition, path, n.lo, n.hi, n.tag, n.arg, len(n.children)))
        for i, child in enumerate(n.children):
            node(child, definition, path + (i,))

    for i, n in enumerate(ast):
        node(n, i, ())
    return out


# Documentation-shaped layout: independently emit terms from separate shape constants.
def emit_program(shapes):
    fragments, found, positions = [], {}, 0

    def text(s):
        nonlocal positions
        fragments.append(s)
        positions += len(s)

    def node(term, d, p):
        lo = positions
        if type(term) is tuple:
            head, *kids = term
            text(head + "[")
            for j, child in enumerate(kids):
                if j:
                    text(",")
                node(child, d, p + (j,))
            text("]")
            kind, payload = {"f": ("Call", 1), "tuple": ("Tuple", None)}.get(
                head, ("Arithmetic", head)
            )
        else:
            kids = ()
            text(str(term))
            if type(term) is int:
                kind, payload = "Literal", term
            else:
                kind, payload = "Local_slot", 0
        found[d, p] = (d, p, lo, positions, kind, payload, len(kids))

    text("def main[x]=")
    node(shapes[0], 0, ())
    text("\ndef f[t]=")
    node(shapes[1], 1, ())
    text("\n")
    return "".join(fragments), found


# Source selectors from meter.ml 34–44; implementations of selector meanings
# encode meter.ml 64–104. The independent documentation interpreter below
# directly implements its equations without reading/dispatching this table.
PRODUCTION = {
    "entry": ("Zero", "Zero", "Zero", "One"),
    "literal": ("Zero", "Zero", "Zero", "One"),
    "variable": ("Zero", "Zero", "Zero", "One"),
    "call": ("Zero", "Zero", "Zero", "One"),
    "return": ("Zero", "Zero", "Zero", "Zero"),
    "arithmetic.add": ("Sum_parts", "Max_plus_one", "Zero", "Max_part"),
    "arithmetic.sub": ("Sum_parts", "Left_part", "Zero", "Max_part"),
    "arithmetic.mul": ("Sum_parts", "Sum_parts", "Zero", "Product_parts"),
    "wrong_kind": ("Sum_parts", "Zero", "Zero", "One"),
    "tuple": ("Field_sum", "Width_plus_one", "Zero", "Zero"),
}


def source_measure(v):
    if type(v) is not int:
        return 1
    width = v.bit_length()
    return width if width else 1


def production_invoice(event, args=()):
    table_row = "wrong_kind" if event.startswith("wrong_kind.") else event
    parts = tuple(map(source_measure, args))
    a, b = parts if len(parts) == 2 else (0, 0)
    values = {"Zero": 0, "One": 1, "Left_part": a, "Sum_parts": a+b,
              "Max_part": max(a, b), "Max_plus_one": max(a, b)+1,
              "Product_parts": a*b, "Field_sum": sum(parts),
              "Width_plus_one": len(args)+1}
    return tuple(values[selector] for selector in PRODUCTION[table_row])


def event_record(kind, loc, bill):
    return (kind, *loc, *bill, sum(bill))


def construct(op, args):
    a, b = args
    if type(a) is not int or type(b) is not int:
        return SUMMARY_NONE
    if op == "add":
        return a + b
    if op == "sub":
        return 0 if a < b else a - b
    assert op == "mul"
    return a * b


def count_tree(v):
    if type(v) is tuple:
        return 1 + sum(count_tree(child) for child in v)
    return 1


def count_literals(n):
    return int(n.tag == "Literal") + sum(map(count_literals, n.children))


class Unpaid(Exception):
    def __init__(self, event):
        self.event, self.retagged = event, False


class Direct:
    def __init__(self, ast, supplied, budget=None, mutant="", sites=()):
        self.ast, self.budget, self.used = ast, budget, 0
        self.supplied, self.mutant, self.sites = supplied, mutant, set(sites)
        self.events, self.value_nodes = [], 1 + sum(map(count_literals, ast))
        self.cached = False
        self.cache = None

    def pay(self, event, loc, callback, args=()):
        bill = production_invoice(event, args)
        if self.mutant == "drop_call_debit" and event == "call":
            bill = (0, 0, 0, 0)
        row = event_record(event, loc, bill)
        assert len(self.events) < EVENT_CAP, "CAPPED events"
        if self.budget is not None and row[-1] > self.budget - self.used:
            raise Unpaid(row)
        self.events.append(row)
        self.used += row[-1]
        return callback()

    def build(self, value):
        self.value_nodes += count_tree(value)
        assert self.value_nodes <= VALUE_CAP, "CAPPED value nodes"
        return value

    def enter(self, definition, arg):
        root = self.ast[definition]
        v = self.visit(root, definition, (), arg)
        return self.pay("return", (definition, (), root.lo), lambda: v)

    def visit(self, node, definition, path, arg):
        if self.mutant == "duplicate_paid_once" and definition == 0 and path in self.sites:
            if self.cached:
                return self.cache
            self.cache = self.perform(node, definition, path, arg)
            self.cached = True
            return self.cache
        return self.perform(node, definition, path, arg)

    def perform(self, n, d, p, arg):
        loc = (d, p, n.lo)

        def child(i):
            try:
                return self.visit(n.children[i], d, p + (i,), arg)
            except Unpaid as ex:
                if self.mutant == "blame_enclosing" and not ex.retagged:
                    ex.event = event_record(ex.event[0], loc, ex.event[4:8])
                    ex.retagged = True
                raise

        if n.tag == "Literal":
            return self.pay("literal", loc, lambda: n.arg)
        if n.tag == "Local_slot":
            return self.pay("variable", loc, lambda: arg)
        if n.tag == "Call":
            if self.mutant == "call_before_argument":
                self.pay("call", loc, lambda: None)
                return self.enter(n.arg, child(0))
            if self.mutant == "skip_unused_argument" and self.ast[n.arg].tag == "Literal":
                v = 0
            else:
                v = child(0)
            return self.pay("call", loc, lambda: self.enter(n.arg, v))
        obtained = tuple(child(i) for i in range(len(n.children)))
        if n.tag == "Tuple":
            return self.pay("tuple", loc, lambda: self.build(obtained), obtained)
        assert n.tag == "Arithmetic"
        kind = "arithmetic" if all(type(v) is int for v in obtained) else "wrong_kind"
        return self.pay(f"{kind}.{n.arg}", loc,
                        lambda: self.build(construct(n.arg, obtained)) if kind == "arithmetic" else SUMMARY_NONE,
                        obtained)

    def run(self):
        try:
            v = self.pay("entry", (0, None, None), lambda: self.enter(0, self.supplied))
        except Unpaid as ex:
            assert self.budget is not None
            return {
                "status": "stop", "value": None, "failed": ex.event, "code": "fuel.insufficient",
                "used": self.used, "remaining": self.budget - self.used,
                "failed_operation_debit": 0, "paid": tuple(self.events),
            }
        return {
            "status": "return", "value": v, "failed": None, "code": None,
            "used": self.used, "remaining": None if self.budget is None else self.budget - self.used,
            "failed_operation_debit": None, "paid": tuple(self.events),
        }


# Independent environment substitution computes mathematical results, no payment.
def interpreted(term, env, defs):
    if type(term) is int:
        return term
    if type(term) is str:
        return env[term]
    head, *children = term
    vals = tuple(interpreted(c, env, defs) for c in children)
    if head == "f":
        return interpreted(defs[1], {"t": vals[0]}, defs)
    if head == "tuple":
        return vals
    if any(type(v) is not int for v in vals):
        return "none"
    u, v = vals
    return {"add": lambda: u+v, "sub": lambda: max(u-v, 0), "mul": lambda: u*v}[head]()


def parts_doc(value):
    return len(f"{value:b}") if type(value) is int else 1


def reference(shapes, where, x):
    structural = (0, 0, 0, 1)
    free = (0, 0, 0, 0)
    events = [("entry", 0, None, None, 0, 0, 0, 1, 1)]

    def add(event, d, p, invoice):
        events.append((event, d, p, where[d, p][2], *invoice, sum(invoice)))

    def term(t, env, d, p):
        if type(t) is int:
            add("literal", d, p, structural)
        elif type(t) is str:
            add("variable", d, p, structural)
        else:
            head, *children = t
            for j, child in enumerate(children):
                term(child, env, d, p + (j,))
            arguments = [interpreted(child, env, shapes) for child in children]
            if head == "f":
                add("call", d, p, structural)
                term(shapes[1], {"t": arguments[0]}, 1, ())
                add("return", 1, (), free)
            elif head == "tuple":
                add("tuple", d, p, (sum(map(parts_doc, arguments)), len(arguments)+1, 0, 0))
            else:
                a, b = map(parts_doc, arguments)
                k = a if a > b else b
                natural = sum(type(v) is int for v in arguments) == 2
                if not natural:
                    invoice = (a+b, 0, 0, 1)
                elif head == "add":
                    invoice = (a+b, k+1, 0, k)
                elif head == "sub":
                    invoice = (a+b, a, 0, k)
                else:
                    assert head == "mul"
                    invoice = (a+b, a+b, 0, a*b)
                add(("arithmetic." if natural else "wrong_kind.")+head, d, p, invoice)

    term(shapes[0], {"x": x}, 0, ())
    add("return", 0, (), free)
    assert len(events) <= EVENT_CAP, "CAPPED events"
    return tuple(events), interpreted(shapes[0], {"x": x}, shapes)


def prefix(trace, result, budget, cumulative):
    # The failed event follows the last affordable prefix, including any free events.
    n = bisect_right(cumulative, budget)
    stopped = n < len(trace)
    used = cumulative[n-1] if n else 0
    return {"status": "stop" if stopped else "return",
            "value": None if stopped else result, "failed": trace[n] if stopped else None,
            "code": "fuel.insufficient" if stopped else None, "used": used,
            "remaining": budget-used, "failed_operation_debit": 0 if stopped else None,
            "paid": trace[:n]}


def payment_trace(trace, locations=False, positive=False, kinds=True):
    def row(r):
        if locations:
            return r
        return (r[0], *r[4:]) if kinds else r[4:]
    return tuple(row(r) for r in trace if not positive or r[-1])


def operational_observation(result, locations):
    failed = result["failed"]
    if failed is not None and not locations:
        failed = (failed[0], *failed[4:])
    return (result["status"], result["value"], result["code"], failed,
            result["used"], result["remaining"], result["failed_operation_debit"])


def classify(left, right):
    raw = operational_observation(left, True) != operational_observation(right, True)
    slim = operational_observation(left, False) != operational_observation(right, False)
    paid = left["paid"] != right["paid"]
    classes = ["raw_different" if raw else "raw_equal",
               "no_locations_different" if slim else "no_locations_equal"]
    if paid:
        classes.append("paid_trace_different")
        if not raw:
            classes.append("paid_trace_only")
    if raw and not slim:
        classes.append("location_only")
        if all(e[0] != "call" for e in left["paid"]):
            classes.append("location_only_before_call_paid")
    if left["status"] != right["status"]:
        classes.extend(("completion_split",
                        "original_only_returns" if left["status"] == "return" else "inline_only_returns"))
    elif left["status"] == "return":
        classes.append("both_return")
        if left["value"] != right["value"]:
            classes.append("different_completed_values")
        elif slim:
            classes.append("both_return_accounting_diff")
    else:
        f, g = left["failed"], right["failed"]
        if f[0] != g[0]:
            classes.append("different_unpaid_kind")
        if f[4:] != g[4:]:
            classes.append("different_unpaid_invoice")
        if f[1:4] != g[1:4]:
            classes.append("different_unpaid_site")
        if f[1] != g[1]:
            classes.append("different_unpaid_definition")
    if left["used"] != right["used"]:
        classes.append("prior_debit_diff")
    return sorted(classes)


def use_paths(term, path=()):
    if type(term) is tuple:
        return tuple(p for i, child in enumerate(term[1:]) for p in use_paths(child, path + (i,)))
    return (path,) if term == "t" else ()


def compact(result):
    st = result["status"]
    return [st, len(result["paid"]) if st == "stop" else None,
            result["used"], result["remaining"], result["failed_operation_debit"]]


def fixture_json(folder, document):
    (folder / "SUBSTITUTION.json").write_text(
        json.dumps(document, separators=(",", ":"), ensure_ascii=True) + "\n",
        encoding="utf-8", newline="\n"
    )


def tsv(folder, name, headers, records):
    with (folder / name).open("w", encoding="utf-8", newline="\n") as f:
        print("\t".join(headers), file=f)
        for r in records:
            print("\t".join(str(x) for x in r), file=f)


def verify_inputs(input_root, bindings_path):
    obj = json.loads(bindings_path.read_text(encoding="utf-8"))
    assert obj["repository"] == "Gregory-Cross/LoomLang" and obj["commit"] == PIN
    files = {x["path"]: x["sha256"] for x in obj["files"]}
    exact = ("compiler/EVALUATOR.md", "compiler/METER.md", "compiler/PRIMITIVES.md",
             "compiler/src/eval.ml", "compiler/src/meter.ml", "compiler/src/primitives.ml",
             "compiler/src/checker.mli")
    assert sorted(files) == sorted(exact)
    count = 0
    for path, expect in files.items():
        data = (input_root / path).read_bytes()
        assert sha256(data).hexdigest() == expect, "pinned input mismatch: " + path
        count += 1
        print("SOURCE", path, expect, len(data))
        if path == "compiler/src/meter.ml":
            sheet = re.search(r"let provisional_prices = \[(.*?)\]", data.decode(), re.S)
            rows = dict(re.findall(r"([A-Za-z_]+)_row,\s*\(([^)]+)\);", sheet[1]))
            source_map = {"Add": "arithmetic.add", "Sub": "arithmetic.sub",
                          "Mul": "arithmetic.mul"}
            parsed = {source_map.get(k, k.lower()): tuple(z.strip() for z in v.split(","))
                      for k, v in rows.items()}
            assert parsed == PRODUCTION, "source selector translation discrepancy"
    return count


def run():
    layouts, pairs, minima, stats, witness_rows, layouts_ast = [], [], {}, {}, [], {}
    caps = {"paired_budgets": 0, "max_attempted_events": 0, "max_value_nodes": 0}
    args_costs = {}
    for a, b in product(range(len(A_TEXT)), range(len(B_TEXT))):
        label = f"A{a+1}B{b+1}"
        sources, asts, locs, supplied_shapes = [], [], [], specs(a, b)
        for i, shape in enumerate(supplied_shapes):
            s = source(a, b, bool(i))
            ast = FromBytes(s).program()
            emitted, where = emit_program(shape)
            assert s == emitted
            assert {r[:2]: r for r in rows_from_ast(ast)} == where
            sources.append(s)
            asts.append(ast)
            locs.append(where)
        layouts.append({"label": label, "argument": A_TEXT[a], "body": B_TEXT[b],
                        "sources": sources, "checked_nodes": [rows_from_ast(ast) for ast in asts],
                        "inline_argument_root_paths": use_paths(B_SPEC[b])})
        layouts_ast[a, b] = asts
        for x in INPUTS:
            trace, values, totals = [], [], []
            sites = use_paths(B_SPEC[b])
            for i, ast in enumerate(asts):
                d = Direct(ast, x)
                full = d.run()
                rt, rv = reference(supplied_shapes[i], locs[i], x)
                assert full["paid"] == rt and full["value"] == rv
                assert full["used"] == sum(e[-1] for e in rt)
                trace.append(rt)
                values.append(rv)
                totals.append(full["used"])
                caps["max_attempted_events"] = max(caps["max_attempted_events"], len(rt))
                caps["max_value_nodes"] = max(caps["max_value_nodes"], d.value_nodes)
            bound_to = interpreted(A_SPEC[a], {"x": x}, supplied_shapes[0])
            independent_result = interpreted(B_SPEC[b], {"t": bound_to}, supplied_shapes[0])
            assert values[0] == values[1] == independent_result
            call_index = next(j for j, event in enumerate(trace[0]) if event[0] == "call")
            p = sum(row[-1] for row in trace[0][1:call_index])
            n = len(sites)
            diff = totals[1] - totals[0]
            assert diff == (n-1)*p - n - 1
            args_costs.setdefault(A_TEXT[a], {})[str(x)] = p
            cost_class = "inline_cheaper" if diff < 0 else "inline_dearer" if diff else "equal_totals"
            stats[cost_class] = stats.get(cost_class, 0) + 1
            cumulatives = [tuple(accumulate(e[-1] for e in t)) for t in trace]
            checkpoints = {0}
            for c in cumulatives:
                for threshold in set(c) - {0}:
                    checkpoints.update((threshold-1, threshold, threshold+1))
            p_minima, budget_rows = {}, []
            for budget in sorted(checkpoints):
                caps["paired_budgets"] += 1
                assert caps["paired_budgets"] <= BUDGET_CAP, "CAPPED paired budgets"
                direct = [Direct(ast, x, budget).run() for ast in asts]
                expected = [prefix(t, v, budget, c) for t, v, c in zip(trace, values, cumulatives)]
                assert direct == expected, (label, x, budget, direct, expected)
                assert all(d["remaining"] + d["used"] == budget for d in direct)
                classes = classify(*direct)
                budget_rows.append([budget, compact(direct[0]), compact(direct[1]), classes])
                for k in classes:
                    stats[k] = stats.get(k, 0) + 1
                    p_minima.setdefault(k, budget)
                    if k not in minima or minima[k]["budget"] > budget:
                        minima[k] = {"case": label, "argument": A_TEXT[a], "body": B_TEXT[b],
                                     "input": x, "budget": budget,
                                     "original": operational_observation(direct[0], True),
                                     "inline": operational_observation(direct[1], True),
                                     "original_paid": len(direct[0]["paid"]),
                                     "inline_paid": len(direct[1]["paid"])}
            pair = {"label": label, "input": x, "result": values[0], "r": n, "argument_payment": p,
                    "totals": totals, "inline_minus_original": diff, "traces": trace,
                    "complete_ordered_payments_equal": payment_trace(trace[0]) == payment_trace(trace[1]),
                    "complete_ordered_components_equal": payment_trace(trace[0], kinds=False) == payment_trace(trace[1], kinds=False),
                    "positive_ordered_payments_equal": payment_trace(trace[0], positive=True) == payment_trace(trace[1], positive=True),
                    "cumulative": cumulatives, "budget_trials": budget_rows, "minima": p_minima}
            pairs.append(pair)
            witness_rows.append([label, A_TEXT[a], B_TEXT[b], x, p, n, *totals, diff,
                                 p_minima.get("location_only", "-"), p_minima.get("completion_split", "-")])
    controls = []
    for mutant, a, b, x, style, budget in (
        ("skip_unused_argument", 0, 0, 0, 0, 1),
        ("duplicate_paid_once", 2, 2, 7, 1, 14),
        ("drop_call_debit", 0, 1, 0, 0, 2),
        ("call_before_argument", 0, 1, 0, 0, 1),
        ("blame_enclosing", 0, 1, 0, 0, 1),
    ):
        ast = layouts_ast[a, b][style]
        shape = specs(a, b)[style]
        _, where = emit_program(shape)
        rt, rv = reference(shape, where, x)
        independent = prefix(rt, rv, budget, tuple(accumulate(e[-1] for e in rt)))
        healthy = Direct(ast, x, budget).run()
        broken = Direct(ast, x, budget, mutant, use_paths(B_SPEC[b])).run()
        assert healthy == independent and broken != independent, mutant
        assert operational_observation(broken, True) != operational_observation(healthy, True), mutant
        controls.append({"mutant": mutant, "case": f"A{a+1}B{b+1}", "input": x, "budget": budget,
                         "style": "substitution" if style else "original",
                         "expected": operational_observation(independent, True),
                         "observed": operational_observation(broken, True),
                         "classes": classify(healthy, broken), "detected": True})
    assert len(layouts) == 36 and len(pairs) == 108 and len(controls) == 5
    document = {
        "pin": PIN, "scope": "assumed admitted ASCII unary finite shapes; no native execution",
        "legend": {"order": ["original", "substitution"],
                   "checked_node": ["definition", "path", "offset_lo", "offset_hi_exclusive", "form", "payload", "arity"],
                   "event": ["kind", "definition", "path", "offset", "A", "R", "T", "W", "total"],
                   "trial": ["budget", "original", "substitution", "classes"],
                   "trial_arm": ["status", "unpaid_trace_index", "used", "remaining", "failed_operation_debit"],
                   "stop": "When status is stop, code is fuel.insufficient; use unpaid_trace_index in the arm's full trace for the complete location/invoice. Paid prefix excludes that row. For return all rows paid (including zero charges) and shared pair result obtained.",
                   "observation": ["status", "value_if_returned", "cause_code", "unpaid_event", "used", "remaining", "failed_operation_debit"],
                   "value_encoding": "JSON integers are naturals; arrays are tuples; string none is builtin none; JSON null is absence, not none"},
        "limits": {"paired_budgets": BUDGET_CAP, "events_per_run": EVENT_CAP, "value_nodes_per_run": VALUE_CAP},
        "observed": caps, "counts": stats, "minimum_witnesses": minima,
        "argument_costs": args_costs, "layouts": layouts, "pairs": pairs, "mutations": controls,
    }
    return document, witness_rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("."))
    p.add_argument("--check", action="store_true")
    p.add_argument("--public-input-dir", type=Path)
    opts = p.parse_args()
    if opts.public_input_dir:
        assert verify_inputs(opts.public_input_dir, opts.out / "INPUT_BINDINGS.json") == 7
    obj, table = run()
    if opts.check:
        saved = json.loads((opts.out / "SUBSTITUTION.json").read_text(encoding="utf-8"))
        assert saved == json.loads(json.dumps(obj)), "sealed result drift"
    else:
        fixture_json(opts.out, obj)
        tsv(opts.out, "WITNESSES.tsv",
            ("pair", "argument", "body", "input", "argument_cost", "uses", "original_total",
             "inline_total", "delta", "first_location_only", "first_completion_split"), table)
        obs = obj["minimum_witnesses"]
        tsv(opts.out, "MINIMA.tsv",
            ("class", "minimum_budget", "pair", "argument", "body", "input", "original_observation", "inline_observation"),
            ([k, v["budget"], v["case"], v["argument"], v["body"], v["input"],
              json.dumps(v["original"], separators=(",", ":")), json.dumps(v["inline"], separators=(",", ":"))]
             for k, v in sorted(obs.items())))
    print(json.dumps({"observed": obj["observed"], "counts": obj["counts"],
                      "minima": {k: v["budget"] for k, v in obj["minimum_witnesses"].items()},
                      "mutations": [{k: m[k] for k in ("mutant", "case", "budget", "detected")}
                                    for m in obj["mutations"]]}, sort_keys=True))


if __name__ == "__main__":
    main()
