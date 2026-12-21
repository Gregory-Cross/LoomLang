#!/usr/bin/env python3
"""Bounded source/argv interpreter and independent hand-prefix check for 0142.

No Loom code is imported or run. Paths inside fixture data are never opened.
Use separate split, predict and compare invocations. Only compare interprets the
expected objects. See REPORT.md for limits, agreements, and unavailable fields.
"""

import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
CASE_SHA = "d2120a1af00987b3a95427bc255e9a1c2c0a113bf60cedc496cf62f00ecd3f5d"
FILE_MAX = 2_000_000
SOURCE_MAX = 1024
LEX_MAX = 256
DEPTH_MAX = 32
DIGITS_MAX = 128
GENERATED_MAX = 512
EVENT_MAX = 128
NODE_MAX = 64
DEFAULT = "1048576"
FLAGS = ("--program", "--entry", "--input", "--fuel",
         "--max-source-bytes", "--max-value-bytes")
WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
NAT = re.compile(r"0|[1-9][0-9]*")
# The final alternative forces a whole-file character check before parsing.
TOKEN = re.compile(r"[ \t\r\n]+|[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[][=,]|.", re.S)
ROLE = {"def": "keyword", "tuple": "constructor",
        "add": "primitive", "sub": "primitive", "mul": "primitive"}
STRUCTURAL = (0, 0, 0, 1)
FREE = (0, 0, 0, 0)
UNAVAILABLE = {
    "contract_manifest_sha256": "Driver_identity field from an unlisted generated identity input",
    "build_snapshot_sha256": "Driver_identity field from an unlisted generated identity input",
}
MISSING = object()


class EvidenceError(Exception):
    """Malformed evidence or input outside this deliberately bounded control."""


class Capped(Exception):
    """Author-model limit, not a Loom result."""


class Failure(Exception):
    """Model-internal transport of a pre-entry refusal or tool fault."""
    def __init__(self, code, at=None, **facts):
        self.code = code
        self.at = site() if at is None else at
        self.facts = facts


class FuelStop(Exception):
    def __init__(self, event):
        self.event = event


def require(ok, why):
    if not ok:
        raise EvidenceError(why)


def cap(ok, why):
    if not ok:
        raise Capped(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    with Path(path).open("rb") as fd:
        data = fd.read(FILE_MAX + 1)
    cap(len(data) <= FILE_MAX, f"input file limit {Path(path).name}")
    return data


def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, f"duplicate JSON key: {k!r}")
        out[k] = v
    return out


def bad_constant(name):
    raise EvidenceError(f"non-JSON numeric constant: {name}")


def decode(data):
    return json.loads(data, object_pairs_hook=unique, parse_constant=bad_constant)


def load(path):
    return decode(read_bytes(path))


def save(path, value):
    with Path(path).open("w", encoding="utf-8", newline="\n") as fd:
        json.dump(value, fd, ensure_ascii=False, indent=2, allow_nan=False)
        fd.write("\n")


def fixture_parts(path, *, expose_expected):
    raw = read_bytes(path)
    require(digest(raw) == CASE_SHA, "fixture SHA mismatch: STOP")
    lines = raw.splitlines()
    require(len(lines) == 12, "not twelve fixture rows")
    inputs, expected = [], {}
    ids = set()
    for line in lines:
        row = decode(line)
        require(type(row) is dict and {"id", "source", "argv", "expected"} <= row.keys(),
                "fixture row schema")
        cid = row["id"]
        require(type(cid) is str and cid not in ids, "missing or duplicate fixture ID")
        ids.add(cid)
        if cid.startswith("trace."):
            allowed = {"id", "source", "argv", "expected", "historical_source"}
        elif cid.startswith("paper."):
            allowed = {"id", "source", "argv", "expected", "group", "paper_line"}
            require(row.get("group") == "reviewed paper" and type(row.get("paper_line")) is int,
                    "paper provenance metadata")
        else:
            raise EvidenceError("unrecognized fixture group")
        require(row.keys() <= allowed, "extra fixture row fields")
        require(type(row["source"]) is str and type(row["argv"]) is list
                and all(type(x) is str for x in row["argv"]), "wrong source/argv types")
        require("historical_source" not in row or type(row["historical_source"]) is str,
                "wrong historical-source type")
        inputs.append({k: v for k, v in row.items() if k != "expected"})
        if expose_expected:
            expected[cid] = row["expected"]
    require(sum(cid.startswith("trace.") for cid in ids) == 6
            and sum(cid.startswith("paper.") for cid in ids) == 6,
            "expected six trace and six paper IDs")
    return inputs, expected


def site(owner=None, path=None, offset=None):
    return {"definition_index": None if owner is None else str(owner),
            "expr_path": None if path is None else list(map(str, path)),
            "source_offset": None if offset is None else str(offset)}


def invoice(components):
    return {name: str(n) for name, n in
            zip(("A", "R", "T", "W", "total"), (*components, sum(components)))}


def balance(budget, used):
    return {"used": str(used), "remaining": str(budget - used)}


def natural(text):
    cap(len(text) <= DIGITS_MAX, "natural text digits")
    return int(text)


def label(value):
    """Ledger values: decimal strings, arrays in field order, or a none tag."""
    if value is MISSING:
        return None
    if type(value) is int:
        cap(value.bit_length() <= DIGITS_MAX * 4, "natural result width")
        return str(value)
    if value is None:
        return {"kind": "none"}
    return [label(field) for field in value]


def parse_argv(argv, context):
    """DRIVER.md:13–15; driver.ml:3–47. @PROGRAM@ is an inert source slot."""
    cap(len(argv) <= 2 * len(FLAGS) + 2, "argument count")
    fields = {}
    problem = None
    i = 0
    while i < len(argv):
        flag = argv[i]
        if flag not in FLAGS:
            problem = Failure("invoke.arguments.unknown_flag", token=flag, argv_index=str(i))
        elif flag in fields:
            problem = Failure("invoke.arguments.duplicate_flag", flag=flag, argv_index=str(i))
        elif i + 1 == len(argv) or argv[i + 1].startswith("--"):
            problem = Failure("invoke.arguments.missing_value", flag=flag, argv_index=str(i))
        if problem is not None:
            break
        fields[flag] = argv[i + 1]
        i += 2
    for flag, member, form in (("--entry", "entry", WORD), ("--input", "input", NAT),
                               ("--fuel", "budget", NAT), ("--max-source-bytes", "cap", NAT),
                               ("--max-value-bytes", "value_cap", NAT)):
        if flag in fields and form.fullmatch(fields[flag]):
            context[member] = fields[flag]
    if problem is not None:
        raise problem
    for flag in FLAGS[:4]:
        if flag not in fields:
            raise Failure("invoke.arguments.missing_flag", flag=flag)
    for flag, member, code in (("--entry", "entry", "invoke.arguments.malformed_entry"),
                               ("--input", "input", "invoke.bad_input"),
                               ("--fuel", "budget", "invoke.bad_fuel")):
        if context[member] is None:
            raise Failure(code, token=fields[flag])
    for flag in FLAGS[4:]:
        if flag in fields and not NAT.fullmatch(fields[flag]):
            raise Failure("invoke.arguments.bad_tool_limit", flag=flag, token=fields[flag])
    require(fields["--program"] == "@PROGRAM@", "this control only supports @PROGRAM@ as bytes")


@dataclass(frozen=True)
class WordToken:
    text: str
    offset: int
    kind: str


@dataclass(frozen=True)
class Expr:
    kind: str
    data: object
    offset: int
    children: tuple = ()


@dataclass(frozen=True)
class Decl:
    name: WordToken
    params: tuple
    body: Expr


def tokens(raw, audit):
    """READER.md:9–40; reader.ml:122–187; driver.ml:85–97."""
    try:
        source = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as e:
        audit["refusal_byte"] = {"offset": str(e.start), "hex": raw[e.start:e.start + 1].hex()}
        raise Failure("read.encoding", site(offset=e.start)) from None
    bytepos = 0
    out = []
    for match in TOKEN.finditer(source):
        s = match.group()
        here = bytepos
        bytepos += len(s.encode("utf-8"))
        if s[0] in " \t\r\n":
            continue
        if WORD.fullmatch(s):
            kind = "word"
        elif "0" <= s[0] <= "9":
            if not NAT.fullmatch(s):
                raise Failure("read.noncanonical_natural", site(offset=here), token=s)
            kind = "natural"
        elif s in "[],=":
            kind = s
        else:
            audit["refusal_byte"] = {"offset": str(here), "hex": raw[here:here + 1].hex(),
                                      "code_point": str(ord(s))}
            raise Failure("read.character", site(offset=here), code_point=str(ord(s)))
        cap(len(out) < LEX_MAX, "token count")
        out.append(WordToken(s, here, kind))
    out.append(WordToken("<EOF>", bytepos, "eof"))
    return out


def parse(ts):
    """READER.md:11–19; reader.ml:194–270. No grammar outside this subset."""
    cursor = 0

    def peek():
        return ts[cursor]

    def fail(expected):
        tok = peek()
        raise Failure("read.syntax", site(offset=tok.offset), expected=expected, actual=tok.text)

    def take(kind, expected=None, spelling=None):
        nonlocal cursor
        tok = peek()
        if tok.kind != kind or (spelling is not None and tok.text != spelling):
            fail(expected if expected is not None else kind)
        cursor += 1
        return tok

    def listing(kind, item):
        if peek().kind == "]":
            return ()
        items = [item(kind + " or ]")]
        while peek().kind != "]":
            if peek().kind != ",":
                fail(", or ]")
            take(",")
            items.append(item(kind))
        return tuple(items)

    def expression(expected, depth):
        cap(depth <= DEPTH_MAX, "expression depth")
        t = peek()
        if t.kind == "natural":
            take("natural")
            return Expr("literal", natural(t.text), t.offset)
        if t.kind != "word":
            fail(expected)
        take("word")
        if peek().kind != "[":
            return Expr("bare", t.text, t.offset)
        take("[")
        children = listing("expression", lambda role: expression(role, depth + 1))
        take("]")
        return Expr("application", t.text, t.offset, children)

    def parameter(expected):
        return take("word", expected)

    program = []
    while peek().kind != "eof":
        take("word", "def", "def")
        name = take("word")
        take("[")
        params = listing("word", parameter)
        take("]")
        take("=")
        program.append(Decl(name, params, expression("expression", 0)))
    return program


def admit(decls, name):
    """CHECKER.md:9–37; checker.ml:64–88,100–148,170–244."""
    names = {}
    for owner, d in enumerate(decls):
        n = d.name.text
        at = site(owner, None, d.name.offset)
        if n in ROLE:
            raise Failure("check.reserved_global", at, name=n, declaration_index=str(owner))
        if n in names:
            raise Failure("check.duplicate_global", at, name=n, first_index=str(names[n]),
                          second_index=str(owner))
        names[n] = owner
    for owner, d in enumerate(decls):
        if len(d.params) != 1:
            raise Failure("check.unsupported_definition_arity",
                          site(owner, None, d.name.offset), name=d.name.text, actual=str(len(d.params)))
    for owner, d in enumerate(decls):
        p = d.params[0]
        at = site(owner, None, p.offset)
        if p.text in ROLE:
            raise Failure("check.reserved_binder", at, name=p.text, definition_index=str(owner))
        if p.text in names:
            raise Failure("check.binder_global_collision", at, name=p.text, definition_index=str(owner),
                          global_index=str(names[p.text]))

    def resolve(node, owner, local, path):
        if node.kind == "literal":
            return node
        word = node.data
        role = ("local" if word == local else "definition" if word in names else ROLE.get(word))
        at = site(owner, path, node.offset)
        if node.kind == "bare":
            if role is None:
                raise Failure("resolve.unbound_variable", at, name=word)
            if role != "local":
                raise Failure("resolve.wrong_role", at, name=word, actual_role=role, required_role="local")
            return Expr("variable", 0, node.offset)
        if role is None:
            raise Failure("resolve.unknown_call", at, name=word)
        if role in ("local", "keyword"):
            raise Failure("resolve.wrong_role", at, name=word, actual_role=role, required_role="callable")
        kind, tag, arity = {
            "definition": ("call", names.get(word), 1),
            "constructor": ("tuple", None, None),
            "primitive": ("arithmetic", word, 2),
        }[role]
        if arity is not None and arity != len(node.children):
            code = "primitive_arity" if role == "primitive" else "named_arity"
            raise Failure("resolve." + code, at, name=word, expected=str(arity),
                          actual=str(len(node.children)))
        children = tuple(resolve(ch, owner, local, (*path, i)) for i, ch in enumerate(node.children))
        return Expr(kind, tag, node.offset, children)

    bodies = [resolve(d.body, i, d.params[0].text, ()) for i, d in enumerate(decls)]
    if name in ROLE:
        raise Failure("invoke.entry_wrong_role", name=name, actual_role=ROLE[name])
    if name not in names:
        raise Failure("invoke.entry_missing", name=name)
    return names[name], bodies


class Run:
    """EVALUATOR.md:9–30; eval.ml:25–99; meter.ml:34–45,83–104,121–148."""
    def __init__(self, budget, bodies):
        self.budget = budget
        self.used = 0
        self.bodies = bodies
        self.attempts = []

    def pay(self, event, owner, path, offset, components, operands=(),
            callback=None, construction=None, operation=None):
        cap(len(self.attempts) < EVENT_MAX, "attempt count")
        before = balance(self.budget, self.used)
        cost = sum(components)
        paid = self.budget - self.used >= cost
        if paid:
            self.used += cost
        record = {
            "ordinal": str(len(self.attempts) + 1),
            "event": event, "operation": operation, "at": site(owner, path, offset),
            "invoice": invoice(components), "operands": [label(v) for v in operands],
            "before": before, "after": balance(self.budget, self.used),
            "paid": paid, "debit": str(cost if paid else 0), "delivered": None, "construction": None,
        }
        self.attempts.append(record)
        if not paid:
            raise FuelStop(record)
        value = callback() if callback is not None else MISSING
        record["delivered"] = label(value)
        if construction is not None:
            record["construction"] = {"action": construction, "value": label(value)}
        return value

    def execute(self, owner, value):
        self.pay("entry", owner, None, None, STRUCTURAL, (value,))
        return self.enter(owner, value, 0)

    def enter(self, owner, value, call_depth):
        cap(call_depth <= DEPTH_MAX, "active-call depth")
        body = self.bodies[owner]
        result = self.visit(body, owner, (), value, call_depth)
        return self.pay("return", owner, (), body.offset, FREE, (result,), lambda: result)

    @staticmethod
    def width(value):
        return max(1, value.bit_length()) if type(value) is int else 1

    def visit(self, expr, owner, path, argument, call_depth):
        kind = expr.kind
        here = (owner, path, expr.offset)
        if kind == "literal":
            return self.pay(kind, *here, STRUCTURAL, callback=lambda: expr.data)
        if kind == "variable":
            return self.pay(kind, *here, STRUCTURAL, callback=lambda: argument)
        items = [self.visit(ch, owner, (*path, i), argument, call_depth)
                 for i, ch in enumerate(expr.children)]
        if kind == "call":
            self.pay(kind, *here, STRUCTURAL, items)
            return self.enter(expr.data, items[0], call_depth + 1)
        if kind == "tuple":
            q = (sum(map(self.width, items)), len(items) + 1, 0, 0)
            return self.pay(kind, *here, q, items, lambda: tuple(items), "tuple_lookup_or_construct")
        require(kind == "arithmetic", "unexpected checked model form")
        left, right = items
        a, b = map(self.width, items)
        m = max(a, b)
        op = expr.data
        if type(left) is not int or type(right) is not int:
            return self.pay("wrong-kind", *here, (a + b, 0, 0, 1), items, lambda: None,
                            "none_existing", op)
        if op == "add":
            q, compute = (a + b, m + 1, 0, m), lambda: left + right
        elif op == "sub":
            q, compute = (a + b, a, 0, m), lambda: max(0, left - right)
        else:
            require(op == "mul", "unknown checked primitive")
            q, compute = (a + b, a + b, 0, a * b), lambda: left * right
        return self.pay(op, *here, q, items, compute, "natural_lookup_or_construct")


def render_graph(value):
    """DRIVER.md:43; run_record.ml:129–185: equality, preorder IDs, all edges."""
    ids = {}
    ordered = []

    def visit(v):
        if v in ids:
            return ids[v]
        cap(len(ordered) < NODE_MAX, "graph node count")
        nid = str(len(ordered))
        ids[v] = nid
        node = {"id": nid}
        ordered.append(node)
        if type(v) is int:
            node.update(kind="natural", decimal=label(v))
        elif v is None:
            node.update(kind="none")
        else:
            node.update(kind="tuple", fields=[visit(x) for x in v])
        return nid

    return {"root": visit(value), "nodes": ordered}


def compact_size(v):
    return len(json.dumps(v, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8"))


def model(row):
    # driver.ml:51–83,116–143; run_record.ml:38–125.
    context = dict(entry=None, input=None, budget=None, cap=DEFAULT, value_cap=DEFAULT)
    raw = row["source"].encode("utf-8")
    cap(len(raw) <= SOURCE_MAX, "supplied source byte count")
    audit = {"complete_source": False, "first_disallowed_count": None,
             "first_disallowed_byte_hex": None, "refusal_byte": None}
    source_sha = source_bytes = entry_index = run = None
    status, code, at, bill, facts, value, exit_code = "returned", "value.returned", site(), None, {}, None, 0
    try:
        parse_argv(row["argv"], context)
        limit = natural(context["cap"])
        if len(raw) > limit:
            audit.update(first_disallowed_count=str(limit + 1),
                         first_disallowed_byte_hex=raw[limit:limit + 1].hex())
            raise Failure("tool.source_limit", limit=str(limit), observed_at_least=str(limit + 1))
        audit["complete_source"] = True
        source_bytes = str(len(raw))
        source_sha = digest(raw)
        entry_index, bodies = admit(parse(tokens(raw, audit)), context["entry"])
        run = Run(natural(context["budget"]), bodies)
        graph = render_graph(run.execute(entry_index, natural(context["input"])))
        if compact_size(graph) > natural(context["value_cap"]):
            raise Failure("tool.value_limit", evaluation_status="returned")
        value = graph
    except Failure as err:
        tool = err.code.startswith("tool.")
        status, code, at, facts, exit_code = ("tool_error" if tool else "refused"), err.code, err.at, err.facts, (4 if tool else 3)
    except FuelStop as err:
        ev = err.event
        status, code, at, bill, exit_code = "out_of_fuel", "fuel.insufficient", ev["at"], ev["invoice"], 2
        facts = {"event": ev["event"], "failed_operation_debit": "0"}
        if ev["operation"] is not None:
            facts["operation"] = ev["operation"]

    budget = context["budget"]
    execution = ({"started": False, "budget": budget, "used": "0", "remaining": budget}
                 if run is None else {"started": True, "budget": budget, **balance(run.budget, run.used)})
    report = {"schema": "loom-b-report/1-candidate", "status": status, "code": code,
              "profile": "milestone-b-forms/1-candidate", "meter": "milestone-b-ARTW/1-candidate",
              "source_sha256": source_sha, "source_bytes": source_bytes,
              "entry": {"name": context["entry"], "definition_index": None if entry_index is None else str(entry_index)},
              "input": context["input"], "checking": dict.fromkeys(("reading", "resolving", "checking"), "unmetered"),
              "reporting": "unmetered",
              "limits": {"source_bytes": context["cap"], "value_bytes": context["value_cap"]},
              "execution": execution, "at": at, "invoice": bill, "value": value, "facts": facts}
    return {"exit": exit_code, "report": report}, {"source": audit, "attempts": [] if run is None else run.attempts}


def argv_pairs(argv):
    return list(zip(argv[0::2], argv[1::2]))


def cut_key(row):
    return row["source"].encode("utf-8"), tuple((k, v) for k, v in argv_pairs(row["argv"]) if k != "--fuel")


def suite(inputs, hand):
    """Input-only joins for the independently entered full-cost table."""
    by_id = {row["id"]: row for row in inputs}
    fixtures_seen, cut_seen = set(), set()
    generated = []
    groups = {}
    for group in hand["groups"]:
        row = by_id[group["fixtures"][0]]
        key = cut_key(row)
        require(key not in groups, "duplicate hand start")
        groups[key] = group
        cap(len(group["events"]) <= EVENT_MAX, "hand event count")
        cap(len(group["graph"]["nodes"]) <= NODE_MAX, "hand graph node count")
        for ref in group["fixtures"]:
            require(ref not in fixtures_seen and cut_key(by_id[ref]) == key, "contradictory hand group")
            fixtures_seen.add(ref)
        previous, budgets = 0, {0}
        for _, _, _, _, q, cumulative, _, _, _ in group["events"]:
            require(cumulative == previous + sum(q), "wrong cumulative hand annotation")
            if cumulative > previous:
                budgets.update((cumulative - 1, cumulative, cumulative + 1))
            previous = cumulative
        for fuel in sorted(budgets):
            test_key = (*key, fuel)
            require(test_key not in cut_seen, "duplicate generated case")
            cut_seen.add(test_key)
            cap(len(generated) < GENERATED_MAX, "generated case count")
            argv = [x for k, v in argv_pairs(row["argv"]) for x in (k, str(fuel) if k == "--fuel" else v)]
            generated.append({"id": f"boundary.{group['name']}.{fuel}", "hand_group": group["name"],
                              "source": row["source"], "argv": argv})
    require(len(groups) == 7 and len(fixtures_seen) == 10, "hand coverage not seven admitted groups")
    return generated, groups


def hand_prediction(row, g):
    """Prefix calculation does NOT resolve, quote, evaluate, or render a graph.

    Uses separate manual cumulative thresholds, explicitly recorded locations,
    operand observations, projection/result and (for returns) emitted graph.
    Packaging helpers quote JSON scalars only.
    """
    args = dict(argv_pairs(row["argv"]))
    b = int(args["--fuel"])
    used = 0
    attempts = []
    failed = None
    for ordinal, entry in enumerate(g["events"], 1):
        event, owner, path, offset, components, total, operands, yielded, construct = entry
        affordable = total <= b
        spent = total - used if affordable else 0
        loc = site(owner, path, offset)
        bill = invoice(components)
        attempts.append({
            "ordinal": str(ordinal), "event": event, "operation": None, "at": loc,
            "invoice": bill, "operands": operands,
            "before": {"used": str(used), "remaining": str(b - used)},
            "after": {"used": str(used + spent), "remaining": str(b - used - spent)},
            "paid": affordable, "debit": str(spent),
            "delivered": yielded if affordable else None,
            "construction": {"action": construct, "value": yielded} if affordable and construct else None,
        })
        if not affordable:
            failed = (event, loc, bill)
            break
        used = total
    raw = row["source"].encode("utf-8")
    record = {
        "schema": "loom-b-report/1-candidate", "profile": "milestone-b-forms/1-candidate",
        "meter": "milestone-b-ARTW/1-candidate", "source_bytes": str(len(raw)), "source_sha256": digest(raw),
        "entry": {"name": args["--entry"], "definition_index": str(g["entry"])},
        "input": args["--input"], "checking": {"reading": "unmetered", "resolving": "unmetered", "checking": "unmetered"},
        "reporting": "unmetered", "limits": {"source_bytes": args.get("--max-source-bytes", "1048576"),
                                            "value_bytes": args.get("--max-value-bytes", "1048576")},
        "execution": {"started": True, "budget": str(b), "used": str(used), "remaining": str(b - used)},
    }
    if failed is None:
        code = 0
        record.update(status="returned", code="value.returned", at=site(), invoice=None, facts={}, value=g["graph"])
    else:
        event, loc, bill = failed
        code = 2
        record.update(status="out_of_fuel", code="fuel.insufficient", at=loc, invoice=bill, value=None,
                      facts={"event": event, "failed_operation_debit": "0"})
    return {"exit": code, "report": record}, {
        "source": {"complete_source": True, "first_disallowed_count": None,
                   "first_disallowed_byte_hex": None, "refusal_byte": None},
        "attempts": attempts,
    }


def predictions():
    inputs = load("INPUT-ONLY.json")["cases"]
    require(len(inputs) == 12 and all("expected" not in r for r in inputs), "input-only isolation")
    hand = load("HAND-TABLE.json")
    generated, groups = suite(inputs, hand)
    projected = {}
    ledgers = {}
    for row in [*inputs, *generated]:
        mid = row["id"]
        got, ledger = model(row)
        hand_values = hand_prediction(row, groups[cut_key(row)]) if cut_key(row) in groups else (None, None)
        projected[mid] = {"model": got, "hand_prefix": hand_values[0]}
        ledgers[mid] = {"model": ledger, "hand_prefix": hand_values[1]}
    save("GENERATED.json", {"pin": PIN, "deduplicated_cases": len(generated), "cases": generated})
    save("LEDGER.json", {"pin": PIN, "count": len(ledgers),
                          "construction_status": "paid callbacks only: lookup or construction, not allocation counts",
                          "cases": ledgers})
    save("PREDICTIONS.json", {"pin": PIN, "input_projection_sha256": digest(read_bytes("INPUT-ONLY.json")),
                               "hand_table_sha256": digest(read_bytes("HAND-TABLE.json")),
                               "generated_sha256": digest(read_bytes("GENERATED.json")),
                               "ledger_sha256": digest(read_bytes("LEDGER.json")),
                               "native_identity_fields_not_available": UNAVAILABLE,
                               "cases": projected})
    print(f"Frozen from input-only split: {len(inputs)} baseline, {len(generated)} generated, "
          f"prediction SHA-256 {digest(read_bytes('PREDICTIONS.json'))}.")


def fixture_projection(invocation):
    """The corpus' closed projection of the frozen development report.

    This adapter was bound to the fixture key/shape interface, not its values.
    'bound' means availability of complete-source byte length and SHA together.
    It does not mean admitted, started, or a particular build identity.
    """
    r = invocation["report"]
    e, x, l, a = (r[k] for k in ("entry", "execution", "limits", "at"))
    return {"status": r["status"], "code": r["code"], "exit": invocation["exit"],
            "entry": [e["name"], e["definition_index"]], "input": r["input"],
            "balance": [x["budget"], x["used"], x["remaining"]], "started": x["started"],
            "bound": r["source_bytes"] is not None and r["source_sha256"] is not None,
            "limits": [l["source_bytes"], l["value_bytes"]],
            "at": [a["definition_index"], a["expr_path"], a["source_offset"]],
            "invoice": r["invoice"], "value": r["value"], "facts": r["facts"]}


def diff(expected, actual):
    """Compare the entire closed structure, including JSON types and array order."""
    mismatches = []
    checked = 0

    def add(path, reason, left, right):
        problem = {"path": path, "kind": reason}
        if left is not MISSING:
            problem["expected"] = left
        if right is not MISSING:
            problem["actual"] = right
        mismatches.append(problem)

    def visit(a, b, at):
        nonlocal checked
        checked += 1
        if type(a) is not type(b):
            add(at, "type", a, b)
        elif type(a) is dict:
            for k in a.keys() | b.keys():
                require(type(k) is str, "non-string comparison key")
            for k in a:
                p = at + "/" + k.replace("~", "~0").replace("/", "~1")
                if k in b:
                    visit(a[k], b[k], p)
                else:
                    add(p, "missing_field", a[k], MISSING)
            for k in sorted(b.keys() - a.keys()):
                p = at + "/" + k.replace("~", "~0").replace("/", "~1")
                add(p, "extra_field", MISSING, b[k])
        elif type(a) is list:
            if len(a) != len(b):
                add(at, "array_length", len(a), len(b))
            for i, (p, q) in enumerate(zip(a, b)):
                visit(p, q, at + "/" + str(i))
        elif a != b:
            add(at, "value", a, b)
    visit(expected, actual, "")
    return {"match": not mismatches, "positions_checked": checked,
            "difference_count": len(mismatches),
            "first_difference": mismatches[0] if mismatches else None}


def negative_controls(expected, ps, ls, input_rows):
    evidence = []

    def one_change(name, cid, authority, change, selection, pointer, kind="value"):
        original = authority[cid]
        changed = deepcopy(original)
        change(changed)
        good = diff(original, original)
        d = diff(original, changed)
        evidence.append({"control": name, "case": cid, "changed_selection": selection,
                         "original_passed": good["match"], "comparison": d,
                         "detected": bool(d["first_difference"] and
                                          d["first_difference"]["path"] == pointer and
                                          d["first_difference"]["kind"] == kind)})

    oracle = {k: v["hand_prefix"]["attempts"] for k, v in ls.items() if v["hand_prefix"] is not None}
    # Original expected-side objects are semantically matched separately, and
    # hand-ledger rows are matched against the real model in a generated cut.
    one_change("premature-debit", "trace.carry-one-short", expected,
               lambda d: d["facts"].__setitem__("failed_operation_debit", "1"),
               "charge one unit to the first unpaid Add", "/facts/failed_operation_debit")
    one_change("wrong-owner", "boundary.demo.3", oracle,
               lambda events: events[3]["at"].__setitem__("definition_index", "1"),
               "substitute caller index for the callee's first unpaid read", "/3/at/definition_index")
    one_change("reversed-operands", "boundary.demo.68", oracle,
               lambda events: events[9]["operands"].reverse(),
               "reverse obtained 2,5 at the Sub quote while retaining the invoice", "/9/operands/0")
    one_change("omit-repeated-occurrence", "boundary.demo.68", oracle,
               lambda events: events.pop(4),
               "remove callee's second written x read (the bound value is equal)", "", "array_length")
    one_change("off-by-one-cap", "trace.renamed-cap-short", expected,
               lambda d: d["facts"].__setitem__("observed_at_least", d["facts"]["limit"]),
               "report allowed count rather than first disallowed count", "/facts/observed_at_least")
    historical = {row["id"]: row.get("historical_source") for row in input_rows}
    old_hash = str(historical["trace.renamed-offset"].encode("utf-8").index(b"#"))
    one_change("stale-offset", "trace.renamed-offset", expected,
               lambda d: d["at"].__setitem__(2, old_hash),
               "substitute the historical '#' byte offset", "/at/2")
    one_change("graph-order", "paper.R-demo", expected,
               lambda d: d["value"]["nodes"].__setitem__(slice(1, 3), d["value"]["nodes"][1:3][::-1]),
               "swap the first pair of leaf node records without changing IDs or edges", "/value/nodes/1/id")
    one_change("graph-edge-order", "paper.R-demo", expected,
               lambda d: d["value"]["nodes"][0]["fields"].__setitem__(
                   slice(0, 2), d["value"]["nodes"][0]["fields"][0:2][::-1]),
               "swap two root field references without changing nodes", "/value/nodes/0/fields/0")
    one_change("wrong-numeric-spelling", "paper.R-mul", expected,
               lambda d: d["value"]["nodes"][0].__setitem__("decimal", "0" + d["value"]["nodes"][0]["decimal"]),
               "prepend a zero to a mathematically equal quoted natural", "/value/nodes/0/decimal")
    one_change("unquoted-numeric", "paper.R-mul", expected,
               lambda d: d["value"]["nodes"][0].__setitem__("decimal", int(d["value"]["nodes"][0]["decimal"])),
               "replace string with equal JSON integer", "/value/nodes/0/decimal", "type")
    one_change("extra-field", "paper.R-mul", expected,
               lambda d: d["value"]["nodes"][0].__setitem__("extra", False),
               "insert an unexpected nested field", "/value/nodes/0/extra", "extra_field")
    one_change("null-omitted", "trace.renamed-offset", expected,
               lambda d: d.pop("invoice"),
               "omit the explicit null invoice", "/invoice", "missing_field")
    sample = json.dumps(expected["trace.argument-order"], separators=(",", ":"))
    require('"event":' in sample, "duplicate key injection cannot find known event")
    duplicate = sample.replace('"event":', '"event":"add","event":', 1)
    good_original = decode(sample) == expected["trace.argument-order"]
    problem = None
    try:
        decode(duplicate)
    except EvidenceError as err:
        problem = str(err)
    evidence.append({"control": "duplicate-nested-key", "case": "trace.argument-order",
                     "changed_selection": "repeat the event key with the same value",
                     "original_passed": good_original, "decode_diagnostic": problem,
                     "detected": problem == "duplicate JSON key: 'event'"})
    # Every report control uses the independently obtained matching projection.
    for result in evidence:
        cid = result["case"]
        if cid in expected:
            agrees = diff(fixture_projection(ps[cid]["model"]), expected[cid])["match"]
        else:
            agrees = diff(oracle[cid], ls[cid]["model"]["attempts"])["match"]
        result["authority_matched_unmodified"] = agrees
    return evidence


def compare(fixture_path):
    inputs, expected = fixture_parts(fixture_path, expose_expected=True)
    stored_inputs = load("INPUT-ONLY.json")
    require(stored_inputs == {"pin": PIN, "cases": inputs}, "input/expected separation changed case input")
    sealed = load("PREDICTIONS.json")
    require(sealed["pin"] == PIN, "prediction pin changed")
    for path, field in (("INPUT-ONLY.json", "input_projection_sha256"),
                        ("HAND-TABLE.json", "hand_table_sha256"),
                        ("GENERATED.json", "generated_sha256"),
                        ("LEDGER.json", "ledger_sha256")):
        require(digest(read_bytes(path)) == sealed[field], "frozen input or prediction drift: " + path)
    generated = load("GENERATED.json")["cases"]
    predicted = sealed["cases"]
    ledgers = load("LEDGER.json")["cases"]
    require(len(predicted) == len(ledgers) == len(inputs) + len(generated), "prediction population mismatch")
    results, stats, group_stats = {}, {}, {}
    for classification, cases in (("baseline", inputs), ("generated", generated)):
        tally = Counter()
        for row in cases:
            cid = row["id"]
            pred = predicted[cid]
            obtained = pred["model"]
            ledger = ledgers[cid]
            attempts = ledger["model"]["attempts"]
            graph = obtained["report"]["value"]
            state = obtained["report"]["status"]
            node_count = 0 if graph is None else len(graph["nodes"])
            cap(len(attempts) <= EVENT_MAX and node_count <= NODE_MAX, "comparison case limits")
            fixture_cmp = diff(fixture_projection(obtained), expected[cid]) if classification == "baseline" else None
            manual_report_cmp = None if pred["hand_prefix"] is None else diff(pred["hand_prefix"], obtained)
            manual_ledger_cmp = None if ledger["hand_prefix"] is None else diff(ledger["hand_prefix"], ledger["model"])
            checks = (fixture_cmp, manual_report_cmp, manual_ledger_cmp)
            all_match = all(x is None or x["match"] for x in checks)
            results[cid] = {"classification": classification, "status": "MATCH" if all_match else "DIFF",
                            "field_comparison": fixture_cmp, "hand_prefix_report": manual_report_cmp,
                            "hand_prefix_ledger": manual_ledger_cmp,
                            "attempts": len(attempts), "graph_nodes": node_count,
                            "first_unpaid": next((a["at"] for a in attempts if not a["paid"]), None)}
            tally.update({"cases": 1, state: 1, "matches": int(all_match),
                          "attempts": len(attempts), "unpaid": sum(not a["paid"] for a in attempts),
                          "paid_positive": sum(a["paid"] and a["debit"] != "0" for a in attempts),
                          "covered_returns": sum(a["event"] == "return" for a in attempts),
                          "fixture_positions_checked": 0 if fixture_cmp is None else fixture_cmp["positions_checked"]})
            tally["max_attempts"] = max(tally["max_attempts"], len(attempts))
            tally["max_graph_nodes"] = max(tally["max_graph_nodes"], node_count)
            if classification == "generated":
                part = group_stats.setdefault(row["hand_group"], Counter())
                part.update({"cases": 1, state: 1, "matches": int(all_match), "attempts": len(attempts)})
        stats[classification] = dict(tally)

    controls = negative_controls(expected, predicted, ledgers, inputs)
    report = {
        "pin": PIN, "fixture_sha256": CASE_SHA, "predictions_sha256": digest(read_bytes("PREDICTIONS.json")),
        "standing": "author-only source/argv replay; not native evidence",
        "caps": {"generated_cases": GENERATED_MAX, "attempts_per_case": EVENT_MAX, "graph_nodes_per_case": NODE_MAX},
        "coverage": stats, "generated_group_coverage": group_stats,
        "comparisons": results,
        "controls": {"detected": sum(c["detected"] for c in controls), "total": len(controls)},
        "not_run": ["native compiler/evaluator/driver", "whole suite", "unlisted build and contract identities",
                    "execution of historical spellings", "independent review"],
    }
    save("REPLAY.json", report)
    save("CONTROLS.json", {"controls": controls})
    print(json.dumps({"coverage": stats, "generated_groups": group_stats,
                      "controls": report["controls"]}, separators=(",", ":")))
    for cid, result in results.items():
        if result["status"] == "DIFF":
            print(f"DIFF {cid}: {json.dumps(result)}")
    require(all(r["status"] == "MATCH" for r in results.values()), "projection/hand mismatch; see REPLAY.json")
    require(all(c["original_passed"] and c["detected"] and c["authority_matched_unmodified"] for c in controls),
            "negative control did not separate its intended edit; see CONTROLS.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="phase", required=True)
    for phase in ("split", "compare"):
        arg = actions.add_parser(phase)
        arg.add_argument("cases")
    actions.add_parser("predict")
    args = parser.parse_args()
    try:
        if args.phase == "split":
            inputs, _ = fixture_parts(args.cases, expose_expected=False)
            save("INPUT-ONLY.json", {"pin": PIN, "cases": inputs})
            print("12 input-only rows (six trace, six paper). Fixture is visible; no blindness claim.")
        elif args.phase == "predict":
            predictions()
        else:
            compare(args.cases)
    except Capped as err:
        print(f"CAPPED: {err}", file=sys.stderr)
        return 2
    except (EvidenceError, json.JSONDecodeError, UnicodeError, OSError) as err:
        print(f"FAIL: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
