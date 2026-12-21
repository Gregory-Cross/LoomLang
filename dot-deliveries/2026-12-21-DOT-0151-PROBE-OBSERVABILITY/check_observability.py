#!/usr/bin/env python3
"""Desk model, not a compiler, reader implementation, or harness replay."""
import argparse
import copy
import datetime
import hashlib
import json
import re
import resource
import sys
from collections import Counter, defaultdict
from pathlib import Path

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
MAX_NODES = 256
MAX_ALTERATIONS = 16384
MAX_COMPRESSED = 64
MEMORY_BYTES = 1 << 30
COORDS = ("source_offset", "line", "column")
ENDPOINTS = ("start", "end")
TOK = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[\[\],=]")
PRIM = ("add", "sub", "mul")
RESERVED = {"def": "keyword", "tuple": "constructor", **dict.fromkeys(PRIM, "primitive")}
DESCRIBE = {
    "Reserved_global": ("check.reserved_global", ("name", "declaration_index")),
    "Duplicate_global": ("check.duplicate_global", ("name", "first_index", "second_index")),
    "Unsupported_definition_arity": ("check.unsupported_definition_arity", ("name", "actual")),
    "Reserved_binder": ("check.reserved_binder", ("name", "definition_index")),
    "Binder_global_collision": ("check.binder_global_collision", ("name", "definition_index", "global_index")),
    "Unbound_variable": ("resolve.unbound_variable", ("name",)),
    "Unknown_call": ("resolve.unknown_call", ("name",)),
    "Wrong_role": ("resolve.wrong_role", ("name", "actual_role", "required_role")),
    "Primitive_arity": ("resolve.primitive_arity", ("name", "expected", "actual")),
    "Named_arity": ("resolve.named_arity", ("name", "expected", "actual")),
    "Entry_missing": ("invoke.entry_missing", ("name",)),
    "Entry_wrong_role": ("invoke.entry_wrong_role", ("name", "actual_role")),
}


def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def need(test, message):
    if not test:
        raise RuntimeError(message)


def cap(test, name):
    if not test:
        raise RuntimeError("CAPPED: " + name)


def write_json(path, obj):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        f.write("\n")


def positions(s):
    """ASCII-only byte positions, CRLF counted as one line and tab as one column."""
    result, line, col, seen_cr = [], 1, 1, False
    for i, c in enumerate(s):
        result.append([i, line, col])
        if c == "\r":
            line, col = line + 1, 1
        elif c == "\n":
            if not seen_cr:
                line, col = line + 1, 1
        else:
            col += 1
        seen_cr = c == "\r"
    result.append([len(s), line, col])
    return result


class DeskParser:
    """Parses just the descriptor spelling subset. No file indirection."""

    def __init__(self, source):
        need(source.isascii() and len(source) <= 4096, "outside ordinary modeled alphabet/length")
        self.source, self.pos = source, positions(source)
        self.tokens, self.i, self.nodes = [], 0, 0
        last = 0
        for m in TOK.finditer(source):
            need(not source[last:m.start()].strip(" \t\r\n"), "unmodeled lexical gap")
            self.tokens.append((m.group(), m.start(), m.end()))
            last = m.end()
        need(not source[last:].strip(" \t\r\n"), "unmodeled lexical tail")

    def head(self):
        return self.tokens[self.i][0] if self.i < len(self.tokens) else None

    def eat(self, text=None):
        need(self.i < len(self.tokens), "unmodeled EOF")
        t = self.tokens[self.i]
        if text is not None:
            need(t[0] == text, "unmodeled token: " + t[0])
        self.i += 1
        return t

    def span(self, start, end):
        return [self.pos[start], self.pos[end]]

    def word(self, token):
        text, a, b = token
        need(text[0].isalpha() or text[0] == "_", "expected modeled word")
        return {"spelling": text, "span": self.span(a, b)}

    def separated(self, item):
        self.eat("[")
        values = []
        if self.head() != "]":
            values.append(item())
            while self.head() == ",":
                self.eat(",")
                values.append(item())
        return values, self.eat("]")[2]

    def expression(self):
        self.nodes += 1
        cap(self.nodes <= MAX_NODES, "ordinary expression count")
        token = self.eat()
        name, a, b = token
        if name.isdecimal():
            need(name == "0" or not name.startswith("0"), "unmodeled noncanonical natural")
            return {"tag": "lit", "digits": name, "span": self.span(a, b), "children": []}
        word = self.word(token)
        if self.head() != "[":
            return {"tag": "ref", "word": word, "span": self.span(a, b), "children": []}
        children, end = self.separated(self.expression)
        return {"tag": "apply", "word": word, "span": self.span(a, end), "children": children}

    def program(self):
        definitions = []
        while self.head() is not None:
            start = self.eat("def")[1]
            name = self.word(self.eat())
            params, _ = self.separated(lambda: self.word(self.eat()))
            self.eat("=")
            body = self.expression()
            definitions.append({"name": name, "params": params, "body": body,
                                "span": [self.pos[start], body["span"][1]]})
        return {"source": self.source, "eof": self.pos[-1], "definitions": definitions}


class Refusal(Exception):
    def __init__(self, kind, payload, at):
        self.kind, self.payload, self.at = kind, payload, at


class Gate(Exception):
    pass


def refus(kind, values, definition=None, path=None, word=None):
    at = None if definition is None else {
        "definition": definition,
        "path": None if path is None else list(path),
        "position": word["span"][0],
    }
    raise Refusal(kind, values, at)


def resolve(original, entry):
    definitions = original["definitions"]
    globals_ = {}
    for i, d in enumerate(definitions):
        w = d["name"]
        n = w["spelling"]
        if n in RESERVED:
            refus("Reserved_global", (n, i), i, word=w)
        if n in globals_:
            refus("Duplicate_global", (n, globals_[n], i), i, word=w)
        globals_[n] = i
    for i, d in enumerate(definitions):
        if len(d["params"]) != 1:
            w = d["name"]
            refus("Unsupported_definition_arity", (w["spelling"], len(d["params"])), i, word=w)
    for i, d in enumerate(definitions):
        w = d["params"][0]
        n = w["spelling"]
        if n in RESERVED:
            refus("Reserved_binder", (n, i), i, word=w)
        if n in globals_:
            refus("Binder_global_collision", (n, i, globals_[n]), i, word=w)

    def node(raw, local, i, path):
        def made(tag, value, children=()):
            return {"tag": tag, "value": value, "span": raw["span"], "children": list(children)}

        if raw["tag"] == "lit":
            return made("lit", raw["digits"])
        w, children = raw["word"], raw["children"]
        name = w["spelling"]
        role = "local" if name == local else RESERVED.get(name, "definition" if name in globals_ else None)
        if raw["tag"] == "ref":
            if role == "local":
                return made("slot", 0)
            if role is None:
                refus("Unbound_variable", (name,), i, path, w)
            refus("Wrong_role", (name, role, "local"), i, path, w)
        if role is None:
            refus("Unknown_call", (name,), i, path, w)
        if role in ("local", "keyword"):
            refus("Wrong_role", (name, role, "callable"), i, path, w)
        if role == "primitive":
            if len(children) != 2:
                refus("Primitive_arity", (name, 2, len(children)), i, path, w)
            tag, value = "arith", name
        elif role == "definition":
            if len(children) != 1:
                refus("Named_arity", (name, 1, len(children)), i, path, w)
            tag, value = "call", globals_[name]
        else:
            tag, value = "tuple", None
        return made(tag, value, [node(c, local, i, path + (j,)) for j, c in enumerate(children)])

    checked = []
    for i, d in enumerate(definitions):
        param = d["params"][0]
        checked.append({"name": d["name"], "parameter": param, "span": d["span"],
                        "body": node(d["body"], param["spelling"], i, ())})
    if entry in RESERVED:
        refus("Entry_wrong_role", (entry, RESERVED[entry]))
    if entry not in globals_:
        refus("Entry_missing", (entry,))
    # Break all reader/checker metadata aliases before any synthetic mutation.
    return copy.deepcopy({"source": original["source"], "entry": globals_[entry],
                          "definitions": checked})


def accessor(p, i):
    override = p.get("overrides", {})
    if i in override:
        return override[i]
    return p["definitions"][i] if 0 <= i < len(p["definitions"]) else None


def needs_definition(p, i):
    d = accessor(p, i)
    if d is None:
        raise Gate("missing-definition")
    return d


def valid_natural(value):
    return isinstance(value, str) and value.isascii() and value.isdecimal() and (
        value == "0" or not value.startswith("0")
    )


def verify(raw, p):
    defs = raw["definitions"]
    ndefs = len(p["definitions"])
    if p["source"] != raw["source"] or ndefs != len(defs) or (
        accessor(p, -1) is not None or accessor(p, ndefs) is not None
    ):
        return "bounds-source"
    try:
        for i, d in enumerate(defs):
            actual = needs_definition(p, i)
            if actual["name"] != d["name"] or [actual["parameter"]] != d["params"] or actual["span"] != d["span"]:
                return "metadata"
            pending = [(d["body"], actual["body"])]
            while pending:
                r, c = pending.pop()
                if r["span"] != c["span"]:
                    return "expr-span"
                # Natural structural values only, no opaque store identity claim.
                if r["tag"] == "lit" and (c["tag"] != "lit" or c["value"] != r["digits"]):
                    return "literal"
                rc, cc = r["children"], c["children"]
                if len(rc) != len(cc):
                    return "child-count"
                pending.extend(zip(rc, cc, strict=True))  # cons then pop: rightmost first
    except Gate as e:
        return str(e)
    return "pass"


def shape(node):
    tag, value, items = node["tag"], node["value"], node["children"]
    if tag == "lit":
        if not valid_natural(value):
            raise Gate("natural-format")
        return "n" + value
    if tag == "slot":
        return "$" + str(value)
    if tag == "tuple":
        return "tuple[" + ",".join(shape(x) for x in items) + "]"
    if tag == "arith":
        return value + "(" + shape(items[0]) + "," + shape(items[1]) + ")"
    if tag == "call":
        return f"call#{value}(" + shape(items[0]) + ")"
    raise Gate("unexpected-modeled-form")


def show_program(p):
    rows = ["ok|entry=" + str(p["entry"])]
    for i in range(len(p["definitions"])):
        d = needs_definition(p, i)
        rows.append(f'{i}:{d["name"]["spelling"]}[{d["parameter"]["spelling"]}]=' + shape(d["body"]))
    return "|".join(rows)


def describe(cause, control="plain"):
    kind = cause.kind
    if control == "wrong-cause":
        if kind != "Unknown_call":
            raise Gate("wrong-cause-guard")
        kind = "Unbound_variable"
    code, fields = DESCRIBE[kind]
    return {"code": code, "facts": [[k, str(v)] for k, v in zip(fields, cause.payload, strict=True)],
            "at": copy.deepcopy(cause.at)}


def show_location(at, short_zeros=None):
    if at is None:
        return "entry"
    path = at["path"]
    if short_zeros is not None:
        length, exceptions = short_zeros
        if exceptions:
            raise Gate("wrong-deep-path")
        path_string = f"zeros({length})"
    elif path is None:
        path_string = "-"
    else:
        path_string = "[" + ",".join(map(str, path)) + "]"
    return f'{at["definition"]}:{path_string}@' + "/".join(map(str, at["position"]))


def show_refusal(row, short_zeros=None):
    return "|".join([row["code"], "at=" + show_location(row["at"], short_zeros)] +
                    [key + "=" + value for key, value in row["facts"]])


def compare_string(shown, expected):
    """A separate, hypothetical exact comparator, not supplied harness code."""
    return "match" if shown == expected else "mismatch"


def shadow(fn, expected):
    try:
        s = fn()
        return ("same" if compare_string(s, expected) == "match" else "different"), s
    except Gate as e:
        return "error:" + str(e), None


def outcomes(gate, visibility, same_objects):
    expected = "not-reached"
    if gate == "infeasible":
        return expected, "infeasible"
    if gate not in ("pass", "bypass"):
        return expected, "internal_rejection"
    if visibility.startswith("error:"):
        return expected, "projection_rejection"
    expected = "match" if visibility == "same" else "mismatch"
    if expected == "mismatch":
        return expected, "changed_output"
    return expected, "unchanged" if same_objects else "undetected_difference"


def expression_at(program, address):
    i, path = address
    node = program["definitions"][i]["body"]
    for child in path:
        node = node["children"][child]
    return node


def walk(expr, path=()):
    yield path, expr
    for i, c in enumerate(expr["children"]):
        yield from walk(c, path + (i,))


def signature(node):
    """Declarative structural key independent of the string formatter."""
    return [node["tag"], node["value"], [signature(c) for c in node["children"]]]


def literal_at_changed(old, new):
    return old["tag"] == "lit" and (new["tag"] != "lit" or old["value"] != new["value"])


def expected_swap_literals(old, new):
    # Independent declarative traversal for the bounded shape-isomorphic swaps.
    return any(literal_at_changed(x, y) for (_, x), (_, y) in zip(walk(old), walk(new), strict=True))


def restamp(dst, src):
    # Same shape of ordered child positions is a premise, not inferred by mutation.
    need(len(dst["children"]) == len(src["children"]), "unaligned metadata-fixed swap")
    result = dict(src, span=dst["span"])
    result["children"] = [restamp(d, s) for d, s in zip(dst["children"], src["children"], strict=True)]
    return result


def arity_skeleton(n):
    return tuple(arity_skeleton(c) for c in n["children"])


def increment(span, endpoint, coordinate):
    span = copy.deepcopy(span)
    span[endpoint][coordinate] += 1
    return span


class Ledger:
    FIELDS = ["field", "address", "before", "after", "verify", "shadow_projection",
              "modeled_expect", "outcome"]

    def __init__(self, map_rules):
        self.map = map_rules
        self.ordinary = {}
        self.fcounts, self.stages = defaultdict(Counter), Counter()
        self.total = 0
        self.compared = 0
        self.smallest = {}

    def add(self, case_id, field, location, before, after, gates, project,
            same_objects=False, *, map_gate=None, map_shadow=None):
        self.total += 1
        cap(self.total <= MAX_ALTERATIONS, "ordinary + compressed alteration count")
        v, s = gates, project
        pv, ps = self.map[field]
        pv, ps = map_gate or pv, map_shadow or ps
        need((v, s) == (pv, ps),
             "%s %s %s: map predicted %s, projector gave %s" % (
                 case_id, field, location, (pv, ps), (v, s)))
        self.compared += 1
        e, result = outcomes(v, s, same_objects)
        self.stages[result] += 1
        self.fcounts[field][result] += 1
        line = [field, location, before, after, v, s, e, result]
        self.ordinary.setdefault(case_id, []).append(line)
        return line

    def note_small(self, group, case_id, line, projected, expect):
        candidate = {"id": case_id, "edit": line, "shadow": projected, "expect": expect}
        size = len(expect)
        if group not in self.smallest or size < len(self.smallest[group]["expect"]):
            self.smallest[group] = candidate


def check_admission(case, raw, p, ledger):
    ident, expected = case["id"], case["expect"]
    ndefs = len(p["definitions"])

    def emit(field, address, before, after, changed=None, *, raw_alt=None, gate=None, vis=None):
        if changed is None:
            row = ledger.add(ident, field, address, before, after, "infeasible", "not-run")
            return row
        reference = raw if raw_alt is None else raw_alt
        cap(sum(1 for d in changed["definitions"] for _ in walk(d["body"])) <= MAX_NODES,
            "synthetic ordinary expression count")
        v = verify(reference, changed)
        s, rendered = shadow(lambda: show_program(changed), expected)
        row = ledger.add(ident, field, address, before, after, v, s,
                         changed == p and reference == raw, map_gate=gate, map_shadow=vis)
        outcome = row[-1]
        if outcome == "internal_rejection" and s == "same":
            ledger.note_small("internal_only", ident, row, rendered, expected)
        if outcome in ("changed_output", "undetected_difference", "unchanged"):
            ledger.note_small(outcome, ident, row, rendered, expected)
        return row

    for i, c in enumerate(p["source"]):
        q = copy.deepcopy(p)
        q["source"] = p["source"][:i] + chr(ord(c) ^ 1) + p["source"][i+1:]
        emit("source_byte", [i], ord(c), ord(q["source"][i]), q)
    emit("equal_source_value", [], p["source"], p["source"], copy.deepcopy(p))
    r = copy.deepcopy(raw)
    r["eof"] = list(raw["eof"])
    r["eof"][0] += 1
    emit("raw_eof", ["eof", COORDS[0]], raw["eof"][0], r["eof"][0], p, raw_alt=r)

    if ndefs < 2:
        emit("definition_order_fewer_than_two", [], ndefs, "two distinct definitions")
    for i, d in enumerate(p["definitions"]):
        for j in range(i+1, ndefs):
            q = copy.deepcopy(p)
            a = q["definitions"]
            names_before = [a[i]["name"]["spelling"], a[j]["name"]["spelling"]]
            a[i], a[j] = a[j], a[i]
            emit("definition_order", [i, j], names_before, names_before[::-1], q)
        q = copy.deepcopy(p)
        del q["definitions"][i]
        emit("definition_table_count", [i], ndefs, ndefs-1, q)
        for key, field in (("name", "definition_name"), ("parameter", "parameter_spelling")):
            q = copy.deepcopy(p)
            word = q["definitions"][i][key]
            before = word["spelling"]
            word["spelling"] += "_changed"
            emit(field, [i], before, word["spelling"], q)
        for endpoint in range(2):
            for coord in range(3):
                for part in ("name", "parameter", "declaration"):
                    q = copy.deepcopy(p)
                    changed = q["definitions"][i]
                    if part != "declaration":
                        changed = changed[part]
                    span = changed["span"]
                    changed["span"] = increment(span, endpoint, coord)
                    emit("declaration_span" if part == "declaration" else "word_span",
                         [i, part, ENDPOINTS[endpoint], COORDS[coord]],
                         span[endpoint][coord], changed["span"][endpoint][coord], q)

    for e in range(-1, ndefs+1):
        if e != p["entry"]:
            q = copy.deepcopy(p)
            q["entry"] = e
            emit("entry_index", [], p["entry"], e, q)
    for index, field in ((-1, "accessor_minus_one"), (ndefs, "accessor_at_count"), (0, "accessor_in_range")):
        # Fake accessor return in the model only; a normal array cannot have this fault.
        q = copy.deepcopy(p)
        q["overrides"] = {index: p["definitions"][0] if index != 0 else None}
        emit(field, [index], "None" if index != 0 else "Some", "Some" if index != 0 else "None", q)

    all_expr = [(i, path, n) for i, d in enumerate(p["definitions"]) for path, n in walk(d["body"])]
    cap(len(all_expr) <= MAX_NODES, "admission expression count")
    for idx, (i, path, n) in enumerate(all_expr):
        loc = (i, path)
        tag, value, kids = n["tag"], n["value"], n["children"]
        arity = len(kids)
        for endpoint in range(2):
            for coord in range(3):
                q = copy.deepcopy(p)
                target = expression_at(q, loc)
                target["span"] = increment(n["span"], endpoint, coord)
                emit("expression_span", [i, path, ENDPOINTS[endpoint], COORDS[coord]],
                     n["span"][endpoint][coord], target["span"][endpoint][coord], q)

        raw_source_node = expression_at(raw, loc)
        if raw_source_node["tag"] != "lit":
            r = copy.deepcopy(raw)
            t = expression_at(r, loc)
            before = t["word"]["spelling"]
            t["word"]["spelling"] += "_changed"
            emit("raw_word", loc, before, t["word"]["spelling"], p, raw_alt=r)
            for endpoint in range(2):
                for coord in range(3):
                    r = copy.deepcopy(raw)
                    w = expression_at(r, loc)["word"]
                    old = w["span"]
                    w["span"] = increment(old, endpoint, coord)
                    emit("raw_word_span", [i, path, ENDPOINTS[endpoint], COORDS[coord]],
                         old[endpoint][coord], w["span"][endpoint][coord], p, raw_alt=r)

        if tag in ("lit", "slot", "call", "arith"):
            if tag == "lit":
                alts = [("literal", str(int(value) + 1)), ("literal_non_natural", None)]
            elif tag == "slot":
                alts = [("slot_index", -1), ("slot_index", 1)]
            elif tag == "call":
                alts = [("call_target", d) for d in range(-1, ndefs+1) if d != value]
            else:
                alts = [("primitive_tag", op) for op in PRIM if op != value]
            for field, alternative in alts:
                q = copy.deepcopy(p)
                expression_at(q, loc)["value"] = alternative
                emit(field, loc, value, alternative, q)

        if arity < 2:
            emit("child_order_fixed_arity", loc, arity, "needs at least two children")
        for a in range(arity):
            for b in range(a+1, arity):
                before = [signature(kids[a]), signature(kids[b])]
                projection = "same" if before[0] == before[1] else "different"
                q = copy.deepcopy(p)
                t = expression_at(q, loc)["children"]
                t[a], t[b] = t[b], t[a]
                emit("child_order_whole", [i, path, a, b], before, before[::-1], q, vis=projection)
                if arity_skeleton(kids[a]) != arity_skeleton(kids[b]):
                    emit("child_order_metadata_unaligned", [i, path, a, b],
                         arity_skeleton(kids[a]), arity_skeleton(kids[b]))
                else:
                    q = copy.deepcopy(p)
                    target = expression_at(q, loc)["children"]
                    target[a], target[b] = restamp(target[a], kids[b]), restamp(target[b], kids[a])
                    violated = expected_swap_literals(kids[a], target[a]) or expected_swap_literals(kids[b], target[b])
                    emit("child_order_metadata_fixed", [i, path, a, b], before, before[::-1], q,
                         gate="literal" if violated else "pass", vis=projection)

        dummy = {"tag": "slot", "value": 0, "span": n["span"], "children": []}
        if tag == "tuple":
            for j in range(arity+1):
                q = copy.deepcopy(p)
                expression_at(q, loc)["children"].insert(j, dummy)
                emit("child_count_tuple", [i, path, "insert", j], arity, arity+1, q)
            for j in range(arity):
                q = copy.deepcopy(p)
                del expression_at(q, loc)["children"][j]
                emit("child_count_tuple", [i, path, "delete", j], arity, arity-1, q)
        else:
            emit("child_count_fixed_variant", loc, [tag, arity], [tag, arity+1])
            q = copy.deepcopy(p)
            t = expression_at(q, loc)
            t.update(tag="tuple", value=None)
            t["children"].append(dummy)
            emit("child_count_retag", loc, [tag, arity], ["tuple", arity+1], q,
                 gate="literal" if tag == "lit" else "child-count")

        alternatives = [("tuple", None)]
        alternatives.extend({0: [("lit", "0"), ("slot", 0)],
                             1: [("call", 0)], 2: [("arith", "add")]}.get(arity, []))
        for tag_alt, val_alt in alternatives:
            if tag_alt != tag:
                q = copy.deepcopy(p)
                t = expression_at(q, loc)
                t.update(tag=tag_alt, value=val_alt)
                emit("same_arity_form", loc, [tag, value], [tag_alt, val_alt], q,
                     gate="literal" if tag == "lit" else "pass")

        for j, other_path, other in all_expr[idx+1:]:
            other_header = [other["tag"], other["value"]]
            own_header = [tag, value]
            if len(other["children"]) != arity or other_header == own_header:
                continue
            q = copy.deepcopy(p)
            expression_at(q, loc).update(tag=other_header[0], value=other_header[1])
            expression_at(q, (j, other_path)).update(tag=tag, value=value)
            emit("same_arity_pair_swap", [loc, [j, other_path]], [own_header, other_header],
                 [other_header, own_header], q,
                 gate="literal" if "lit" in (tag, other["tag"]) else "pass")
    return Counter(n["tag"] for _, _, n in all_expr)


def check_refusal(case, r, ledger):
    ident, expected = case["id"], case["expect"]
    base = describe(r)
    loc = base["at"]

    def edit(field, address, before, after, q):
        d, _ = shadow(lambda: show_refusal(q), expected)
        ledger.add(ident, field, address, before, after, "bypass", d)

    if loc is not None:
        q = copy.deepcopy(base)
        q["at"]["definition"] += 1
        edit("refusal_definition_index", ["at", "definition_index"], loc["definition"],
             q["at"]["definition"], q)
        for i, coordinate in enumerate(COORDS):
            q = copy.deepcopy(base)
            q["at"]["position"][i] += 1
            edit("refusal_" + coordinate, ["at", coordinate], loc["position"][i], q["at"]["position"][i], q)
        for j, i in enumerate(loc["path"] or []):
            q = copy.deepcopy(base)
            q["at"]["path"][j] = i+1
            edit("refusal_path_coordinate", ["at", "expr_path", j], i, i+1, q)
        q = copy.deepcopy(base)
        q["at"]["path"] = [] if loc["path"] is None else None
        edit("refusal_path_value", ["at", "expr_path"], loc["path"], q["at"]["path"], q)
    for i, (key, value) in enumerate(base["facts"]):
        if value.isdecimal():
            after = str(int(value) + 1)
        elif key == "required_role":
            after = "callable" if value == "local" else "local"
        elif key == "actual_role":
            after = "definition" if value != "definition" else "primitive"
        else:
            after = value + "_changed"
        q = copy.deepcopy(base)
        q["facts"][i][1] = after
        edit("refusal_fact", ["fact", key], value, after, q)
    code_only_other = {
        "resolve.unknown_call": "resolve.unbound_variable",
        "resolve.unbound_variable": "resolve.unknown_call",
        "resolve.primitive_arity": "resolve.named_arity",
        "resolve.named_arity": "resolve.primitive_arity",
    }
    q = copy.deepcopy(base)
    q["code"] = code_only_other.get(base["code"], "test.code_only")
    edit("refusal_code", ["code"], base["code"], q["code"], q)
    return base


def chain_projection(depth, defects, leaf, definitions, entry):
    if definitions != 1:
        raise Gate("wrong-deep-definition-count")
    if defects or leaf != ["slot", 0]:
        raise Gate("wrong-deep-graph")
    return f"ok|entry={entry}|call_depth={depth}|leaf=$0"


def compact(case_chain, case_error, synthetic, ledger):
    layout = synthetic["compressed_layout"]
    c_depth, e_depth = case_chain["call_depth"], case_error["call_depth"]
    entry = layout["entry_index"]
    need(case_chain["leaf"] == layout["valid_reference"], "chain leaf premise")
    need(case_error["leaf"] not in RESERVED and case_error["leaf"] != layout["valid_reference"],
         "deep error leaf premise")
    need(case_chain["entry"] == case_error["entry"] == "a", "single-entry schematic premise")
    base_cases = {}
    c = chain_projection(c_depth, {}, ["slot", 0], layout["definition_count"], entry)
    # Inferred no-whitespace, one-definition schematic; deep bytes never allocated.
    off = len(layout["declaration_prefix"].encode("ascii")) + e_depth*len(layout["call_open"].encode("ascii"))
    r = {"code": "resolve.unbound_variable", "at": {"definition": 0, "path": [], "position": [off, 1, off+1]},
         "facts": [["name", case_error["leaf"]]]}
    e = show_refusal(r, (e_depth, {}))
    for case, value in ((case_chain, c), (case_error, e)):
        need(compare_string(value, case["expect"]) == "match", f"conditional deep baseline mismatch: {case['id']}")
        base_cases[case["id"]] = {
            "kind": "conditional-compressed-descriptor",
            "expect": case["expect"], "prediction": value, "comparison": "match",
            "depth": case["call_depth"], "modeled_input_bytes": False,
        }

    result = []
    for view, field, arg in synthetic["compressed_controls"]:
        cap(len(result) < MAX_COMPRESSED, "compressed control count")
        cap(ledger.total + len(result) + 1 <= MAX_ALTERATIONS, "all alteration count")
        if view == "chain":
            delta, raw_delta, defects, leaf, defs, ent, span_edit = 0, 0, {}, ["slot", 0], 1, entry, False
            if field == "depth_fixed_raw":
                delta = arg
                where, before, after = [min(c_depth, c_depth+delta)], c_depth, c_depth+delta
            elif field == "depth_paired":
                delta = raw_delta = arg
                where, before, after = ["both depths"], [c_depth, c_depth], [c_depth+delta]*2
            elif field == "middle_target":
                middle = c_depth//2
                defects[middle] = arg
                where, before, after = [middle, "target"], 0, arg
            elif field in ("wrong_leaf_slot", "same_arity_wrong_leaf_form"):
                leaf = ["slot", arg] if field == "wrong_leaf_slot" else ["tuple", []]
                where, before, after = [c_depth, "leaf"], ["slot", 0], leaf
            elif field == "wrong_definitions":
                defs = arg
                where, before, after = ["count"], 1, defs
            elif field == "entry_index":
                ent = arg
                where, before, after = ["entry"], entry, ent
            elif field == "node_span":
                span_edit = True
                where, before, after = [c_depth//2, "span"], "same endpoints", arg
            else:
                raise RuntimeError("unknown chain control")
            # At the first divergent depth the node span is explicitly held fixed.
            v = ("bounds-source" if defs != 1 else "expr-span" if span_edit else
                 "child-count" if delta != raw_delta else "pass")
            expected = case_chain["expect"]
            s, render = shadow(lambda: chain_projection(c_depth+delta, defects, leaf, defs, ent), expected)
        else:
            n, exceptions, q = e_depth, {}, copy.deepcopy(r)
            if field == "path_length":
                n += arg
                where, before, after = ["path length"], e_depth, n
            elif field == "middle_component":
                middle = n//2
                exceptions[middle] = arg
                where, before, after = [middle, "expr path"], 0, arg
            elif field == "leaf_fact":
                before = q["facts"][0][1]
                q["facts"][0][1] = arg
                where, after = ["name"], arg
            elif field == "source_offset":
                q["at"]["position"][0] += arg
                where, before, after = ["source_offset"], off, off+arg
            else:
                raise RuntimeError("unknown deep-error control")
            v, expected = "bypass", case_error["expect"]
            s, render = shadow(lambda: show_refusal(q, (n, exceptions)), expected)
        comp, outcome = outcomes(v, s, False)
        result.append({"view": view, "field": field, "address": where, "before": before, "after": after,
                       "verify": v, "shadow_projection": s, "modeled_expect": comp, "outcome": outcome,
                       "render": render, "expect": expected})
    l = Counter((x["view"], x["field"], x["verify"], x["shadow_projection"]) for x in result)
    required = {
        ("chain","depth_fixed_raw","child-count","different"): 2,
        ("chain","depth_paired","pass","different"): 2,
        ("chain","middle_target","pass","error:wrong-deep-graph"): 1,
        ("chain","wrong_leaf_slot","pass","error:wrong-deep-graph"): 1,
        ("chain","same_arity_wrong_leaf_form","pass","error:wrong-deep-graph"): 1,
        ("chain","wrong_definitions","bounds-source","error:wrong-deep-definition-count"): 1,
        ("chain","entry_index","pass","different"): 1,
        ("chain","node_span","expr-span","same"): 1,
        ("deep-error","path_length","bypass","different"): 2,
        ("deep-error","middle_component","bypass","error:wrong-deep-path"): 1,
        ("deep-error","leaf_fact","bypass","different"): 1,
        ("deep-error","source_offset","bypass","different"): 1,
    }
    need(l == required, "compressed witness cross-check mismatch")
    return base_cases, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--delivery", required=True, type=Path)
    args = parser.parse_args()
    _, hard = resource.getrlimit(resource.RLIMIT_AS)
    soft = min(hard, MEMORY_BYTES) if hard != resource.RLIM_INFINITY else MEMORY_BYTES
    resource.setrlimit(resource.RLIMIT_AS, (soft, hard))
    print(f"{timestamp()} python={sys.version.split()[0]} bytes_AS_limit={soft}", flush=True)
    bind = json.loads((args.delivery / "INPUT_BINDINGS.json").read_text(encoding="utf8"))
    need(bind["commit"] == PIN and len(bind["inputs"]) == 6, "public binding set disagrees")
    selected = {}
    for item in bind["inputs"]:
        path = item["path"]
        file = args.inputs / path
        cap(file.stat().st_size <= 65536, f"public object length: {path}")
        raw = file.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == item["sha256"], "public SHA-256 mismatch: " + path)
        selected[path] = raw
    print(f"{timestamp()} verified_public_blobs={len(selected)} commit={PIN}", flush=True)
    source_rows = selected["compiler/fixtures/checker/cases.jsonl"].decode("utf-8").split("\n")
    cases = [json.loads(line) for line in source_rows if line]
    need(len(cases) == len({row["id"] for row in cases}) == 82, "descriptor partition changed")
    field_rules = json.loads((args.delivery / "FIELD-MAP.json").read_text(encoding="utf8"))["rules"]
    synthetic = json.loads((args.delivery / "SYNTHETIC-FIXTURES.json").read_text(encoding="utf8"))
    ledger = Ledger(field_rules)
    baseline, admitted, causes = {}, {}, {}
    expr_counts, refusal_counts = Counter(), Counter()
    compact_rows = {}
    largest = 0
    raw_admit_total = 0
    for row in cases:
        ident = row["id"]
        if "view" in row:
            need(row["view"] not in compact_rows, "duplicate compressed view")
            compact_rows[row["view"]] = row
            continue
        desk = DeskParser(row["source"])
        raw = desk.program()
        largest = max(largest, desk.nodes)
        try:
            p = resolve(raw, row["entry"])
        except Refusal as refusal:
            causes[ident] = refusal
            described = check_refusal(row, refusal, ledger)
            output = show_refusal(described)
            refusal_counts[described["code"]] += 1
            kind, gate = "refusal", "bypass"
        else:
            gate = verify(raw, p)
            need(gate == "pass", "synthetic baseline did not verify: " + ident)
            output = show_program(p)
            admitted[ident] = {"raw": raw, "resolved": p}
            raw_admit_total += desk.nodes
            expr_counts.update(check_admission(row, raw, p, ledger))
            kind = "admission"
        comparison = compare_string(output, row["expect"])
        need(comparison == "match", "ordinary expected string mismatch: " + ident)
        baseline[ident] = {"kind": kind, "verify": gate, "prediction": output, "comparison": comparison,
                           "expect": row["expect"], "nodes": desk.nodes}
    need(set(compact_rows) == {"chain","deep-error"}, "missing compressed descriptor")
    need(len(admitted) == 13 and len(causes) == 67, "ordinary partition disagrees")
    need(raw_admit_total == sum(expr_counts.values()) == 51 and sum(
        len(a["raw"]["definitions"]) for a in admitted.values()) == 22, "independent paper census disagrees")
    need(dict(expr_counts) == {"lit": 11, "slot": 19, "tuple": 7, "arith": 5, "call": 9},
         "independent paper term census disagrees")
    actual_refusal_counts = Counter()
    for c in causes.values():
        actual_refusal_counts["facts"] += len(c.payload)
        if c.at is None:
            actual_refusal_counts["entry"] += 1
        else:
            actual_refusal_counts["in_definition"] += 1
            path = c.at["path"]
            actual_refusal_counts["absent_path" if path is None else "nonempty_path" if path else "empty_path"] += 1
            actual_refusal_counts["path_components"] += len(path or [])
    need(actual_refusal_counts == {
        "facts": 137, "entry": 8, "in_definition": 59, "absent_path": 26,
        "nonempty_path": 20, "empty_path": 13, "path_components": 25,
    }, "independent descriptor census disagrees")
    for x in synthetic["named_admission_controls"]:
        need(any(json.dumps(y[:4]) == json.dumps(
            [x["field"], x["address"], x["before"], x["after"]])
            for y in ledger.ordinary[x["case"]]), "named control did not occur: " + x["field"])
    deep_baseline, compressed_controls = compact(compact_rows["chain"], compact_rows["deep-error"],
                                                synthetic, ledger)
    baseline.update(deep_baseline)
    wrong_cause = []
    for ident, want in (("control.planted-wrong-cause", "different"),
                        ("P-unbound-variable", "error:wrong-cause-guard")):
        expected = baseline[ident]["expect"]
        original = describe(causes[ident])
        mode = lambda: show_refusal(describe(causes[ident], "wrong-cause"))
        v, actual = shadow(mode, expected)
        need(v == want, "wrong-cause control disagreement")
        cap(ledger.total + len(compressed_controls) + len(wrong_cause) < MAX_ALTERATIONS, "all alteration count")
        changed = None if actual is None else describe(causes[ident], "wrong-cause")
        if changed is not None:
            need((changed["at"], changed["facts"]) == (original["at"], original["facts"]),
                 "wrong-cause control changed a location or fact")
        comp, outcome = outcomes("bypass", v, False)
        wrong_cause.append({"case": ident, "expect": expected, "render": actual, "shadow_projection": v,
                            "modeled_expect": comp, "outcome": outcome})
    stage_pipeline_ordinary = {
        "verification_reached": dict(Counter(x[4] for rows in ledger.ordinary.values() for x in rows)),
        "comparisons_reached": dict(Counter(x[6] for rows in ledger.ordinary.values() for x in rows)),
        "shadow_not_actual_output": dict(Counter(x[5] for rows in ledger.ordinary.values() for x in rows)),
    }
    applicable = ledger.total - ledger.stages["infeasible"]
    all_attempts = ledger.total + len(compressed_controls) + len(wrong_cause)
    counts = {
        "public_blobs": len(selected), "descriptors": len(cases), "ordinary_admissions": len(admitted),
        "ordinary_refusals": len(causes), "conditional_deep_baselines": len(deep_baseline),
        "matched_baselines": len(baseline), "ordinary_attempts": ledger.total,
        "ordinary_altered_or_control_objects": applicable, "all_attempts_or_controls": all_attempts,
        "compressed_controls": len(compressed_controls), "wrong_cause_controls": len(wrong_cause),
        "max_expression_nodes_per_ordinary_source": largest, "ordinary_map_agreements": ledger.compared,
        "compressed_map_agreements": len(compressed_controls), "caps_reached": 0,
        "admitted_expression_counts": expr_counts, "refusal_code_counts": refusal_counts,
        "refusal_field_counts": actual_refusal_counts,
        "ordinary_final_outcomes": ledger.stages, "ordinary_stage_counts": stage_pipeline_ordinary,
        "compressed_final_outcomes": Counter(x["outcome"] for x in compressed_controls),
        "wrong_cause_outcomes": Counter(x["outcome"] for x in wrong_cause),
    }
    evidence = {
        "schema_version": 1, "commit": PIN, "counts": counts,
        "scope": "Public descriptor desk model. Shadow is diagnostic only and not a completed probe output.",
        "ordinary_witness_columns": Ledger.FIELDS, "ordinary_witnesses_by_case": ledger.ordinary,
        "ordinary_field_outcomes": ledger.fcounts, "smallest_surviving_or_layer_witnesses": ledger.smallest,
        "baselines_by_case": baseline, "compressed_witnesses": compressed_controls,
        "wrong_cause_witnesses": wrong_cause,
        "not_run": [
            "Real Reader stages, source paths and exact native Reader span endpoints",
            "Actual compiler, probe, fixture and unlisted harness behavior",
            "Unlisted deep generator and actual selected request files or captures",
            "Physical Value identity or unavailable store operations",
        ],
    }
    write_json(args.delivery / "OBSERVATIONS.json", evidence)
    write_json(args.delivery / "ADMISSION-TREES.json", admitted)
    print(timestamp() + " " + json.dumps(counts, separators=(",", ":"), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
