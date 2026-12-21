#!/usr/bin/env python3
"""Inert, bounded documentary audit. Never import or execute repository code."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import resource
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
PUB = {
    "compiler/fixtures/conformance/claims.json": "0f651697fb4b68c81873dd0d6c30c31df7305d99e980c2e85d6177a9e427fa04",
    "compiler/conformance_data.py": "84e2847a1aaeca1f68c91b6f94bb2b3b3f9fcdd8d67a380745daf8a27c52daa6",
    "compiler/fixtures/conformance/cases.jsonl": "d2120a1af00987b3a95427bc255e9a1c2c0a113bf60cedc496cf62f00ecd3f5d",
}
C, D, X = PUB
MEMORY = 1 << 30
MAX_INPUT = 256 * 1024
MAX_EDGES, MAX_MUTATIONS, MAX_DELETIONS = 5000, 32, 4095
FORM = re.compile(r"B-[FCO][0-9]{2}")
RULE = re.compile(r"EV-[0-9]{3}")
NAT = re.compile(r"0|[1-9][0-9]{0,63}")
RENAME = re.compile(r"(?<![A-Za-z0-9_])row(?=\[)")
FIELDS = ("A", "R", "T", "W", "total")
ROSTER_KINDS = {"missing-id": ("missing", 2), "duplicate-id": ("duplicate", 2), "zero": ("zero compared count", 0)}
KNOWN_STATUSES = {"returned", "refused", "out_of_fuel", "tool_error"}
LOCAL_TARGETS = {
    "argument-order": ("trace.argument-order", "rule", "EV-043", "trace.path", "expected.at[1]"),
    "wrong-offset": ("trace.renamed-offset", "form", "B-F04", "diagnostic.byte_offset", "expected.at[2]"),
}
TERMINALS = {
    "trace.argument-order": (0, (0,), "add"),
    "trace.carry-one-short": (0, (), "add"),
    "trace.borrow-one-short": (0, (), "sub"),
    "paper.F-mul-one-less": (0, (), "mul"),
    "paper.F-left-to-right": (0, (1, 1), "literal"),
    "paper.F-demo-one-less": (1, (), "tuple"),
}
DEMO = {"paper.R-demo", "paper.R-demo-spare", "paper.F-demo-one-less"}
CANONICAL_LOCAL = set(TERMINALS) | DEMO | {"trace.renamed-offset", "trace.renamed-cap-exact", "trace.renamed-cap-short", "paper.R-mul"}

def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def insist(value, message):
    if not value:
        raise ValueError(message)

def bound(actual, limit, name):
    if actual > limit:
        raise ValueError(f"CAPPED {name}: {actual} > {limit}")

def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate key: {k!r}")
        result[k] = v
    return result

def invalid_constant(name):
    raise ValueError(f"non-JSON constant: {name}")

def parse(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid_constant)

def load_fixtures(raw):
    return [parse(row) for row in raw.splitlines()]

def raw_hash(raw):
    return sha256(raw).hexdigest()

def read_capped(path):
    with path.open('rb') as handle:
        raw = handle.read(MAX_INPUT + 1)
    bound(len(raw), MAX_INPUT, "input bytes")
    return raw

def exact_constant(source, key):
    found = re.findall(rf'^\s*{re.escape(key)} = "([0-9a-f]{{64}})"$', source, re.M)
    insist(len(found) == 1, f"constant not unique: {key}")
    return found[0]

def qty(s):
    insist(isinstance(s, str) and NAT.fullmatch(s), f"not a bounded canonical natural: {s!r}")
    return int(s)

def put(path, stuff):
    path.write_text(json.dumps(stuff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def checks_outer(raws, cat):
    # The public endpoints of source lines 14/99 and claims.json line 11/source line 130.
    insist(exact_constant(raws[D].decode("utf-8"), "CATALOG_SHA256") == raw_hash(raws[C]), "catalog digest link differs")
    insist(cat["new_fixtures_sha256"] == raw_hash(raws[X]), "new-fixture digest link differs")
    return {"catalog_link": "equal", "new_fixture_link": "equal",
            "unlisted_digest_endpoints": [k for k in cat if k.endswith("_sha256") and k != "new_fixtures_sha256"]
            + ["CONTRACT_SHA256", "BASE_SNAPSHOT"]}

def catalog_index(raw):
    """Locations for the pinned pretty-printed JSON; verify each indexed edge against parsed data."""
    index = {}
    case = ns = None
    in_cases = False
    for il, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if line == '  "case_clauses": {':
            in_cases = True
            continue
        if not in_cases:
            continue
        if line == '  },':
            break
        here = re.fullmatch(r'    "([^"]+)": \{', line)
        if here:
            case = here[1]
            ns = None
        section = re.fullmatch(r'      "(forms|rules)": \{(?:\},?)?', line)
        if section:
            ns = section[1][:-1]
        edge = re.fullmatch(r'        "([^"]+)": (".*?"),?', line)
        if edge:
            key = (case, ns, edge[1])
            insist(key not in index, "indexed edge duplicated")
            index[key] = (il, parse(edge[2]))
    return index

def words(source):
    """Bounded lexing for source-position corroboration, not a Loom parser or evaluator."""
    insist(isinstance(source, str) and source.isascii() and len(source) <= 256, "local source outside ASCII micro-domain")
    tokens = [(m[0], m.start()) for m in re.finditer(r"[A-Za-z_][A-Za-z_0-9]*|[0-9]+|\S", source)]
    bound(len(tokens), 80, "local source token count")
    return tokens

def written_trees(source):
    tokens = words(source)
    i = 0
    def pop():
        nonlocal i
        insist(i < len(tokens), "unexpected end of local source")
        z = tokens[i]
        i += 1
        return z
    def take(t):
        insist(pop()[0] == t, f"local source projection wants {t!r}")
    def sees(t):
        return i < len(tokens) and tokens[i][0] == t
    def term(depth):
        bound(depth, 8, "local source nesting")
        s, at = pop()
        insist(NAT.fullmatch(s) or re.fullmatch(r"[A-Za-z_]\w*", s, re.ASCII), "invalid token in local term micro-domain")
        args = None
        if sees("["):
            take("[")
            args = []
            if not sees("]"):
                args.append(term(depth + 1))
                while sees(","):
                    take(",")
                    args.append(term(depth + 1))
            take("]")
        return (s, at, args)
    defs = []
    while i < len(tokens):
        take("def")
        name = pop()[0]
        take("[")
        binder = pop()[0]
        take("]")
        take("=")
        defs.append((name, binder, term(0)))
    return defs

def shape(t):
    return t[0] if t[2] is None else [t[0], *[shape(ch) for ch in t[2]]]

def width(n):
    return max(1, n.bit_length())

def literal_or_input(t, x):
    insist(t[2] is None, "operand not a source leaf")
    return x if t[0] == "x" else qty(t[0])

def via(defs, d, p):
    site = defs[d][2]
    for k in p:
        site = site[2][k]
    return site

def projected_value(plain):
    if isinstance(plain, int):
        return {"root": "0", "nodes": [{"id": "0", "kind": "natural", "decimal": str(plain)}]}
    insist(len(set(plain)) == len(plain), "this fixture micro-domain uses distinct output naturals")
    fields = [str(i) for i in range(1, len(plain) + 1)]
    return {"root": "0", "nodes": [{"id": "0", "kind": "tuple", "fields": fields}]
            + [{"id": i, "kind": "natural", "decimal": str(n)} for i, n in zip(fields, plain)]}

def visible_local_roles(rows):
    # conformance_data.py 159–170; does not dereference any helper.
    errors = []
    for row in rows:
        if "historical_source" not in row or "paper_line" in row:
            continue
        name = row["id"]
        adapted, n = RENAME.subn("tuple", row["historical_source"])
        if n != 1 or adapted != row["source"]:
            errors.append(f"L164 historical translation: {name}")
            continue
        size = len(adapted.encode("utf-8"))
        if name == "trace.renamed-offset":
            if row["expected"]["at"][2] != str(adapted.encode().index(b"#")):
                errors.append(f"L167 adapted offset: {name}")
        elif row["argv"][-2:] != ["--max-source-bytes", str(size if name == "trace.renamed-cap-exact" else size - 1)]:
            errors.append(f"L170 adapted cap: {name}")
    return errors

def check_expected(row, cat):
    """Check byte positions, payload consistency and explicitly finite arithmetic projections."""
    name = row["id"]
    p = row["expected"]
    failures = []
    def ck(test, field, why):
        if not test:
            failures.append({"field": field, "why": why})
    src = row["source"]
    argv = row["argv"]
    admit = p["status"] == ("out_of_fuel" if name in TERMINALS else {
        "trace.renamed-offset": "refused", "trace.renamed-cap-short": "tool_error",
    }.get(name, "returned"))
    ck(admit and p["status"] in KNOWN_STATUSES, "expected.status", "does not select the documented fixture boundary")
    ck(len(argv) % 2 == 0 and len(argv) == len(set(argv[::2])) * 2, "argv", "paired unique flags expected")
    a = dict(zip(argv[::2], argv[1::2]))
    ck(a["--program"] == "@PROGRAM@" and p["entry"][0] == a["--entry"] and p["input"] == a["--input"],
       "argv, expected.entry[0], expected.input", "start fields disagree")
    w, spent, left = map(qty, p["balance"])
    ck(w == qty(a["--fuel"]) and spent + left == w, "expected.balance, argv.--fuel", "fuel request or balance conservation disagrees")
    x = qty(a["--input"])
    if "--max-source-bytes" in a:
        ck(p["limits"][0] == a["--max-source-bytes"], "expected.limits[0], argv.--max-source-bytes", "source limit differs")
    ck(p["started"] is (name in TERMINALS or name not in {"trace.renamed-offset", "trace.renamed-cap-short"}),
       "expected.started", "phase differs")
    ck(p["bound"] is (name != "trace.renamed-cap-short"), "expected.bound", "phase differs")
    defs = None
    model = {"input": x, "source_utf8_size": len(src.encode("utf-8")), "python_integer_scope": "only selected literal/start operands; not a Loom evaluation"}
    if name not in {"trace.renamed-offset"}:
        defs = written_trees(src)
        entry_slot = [i for i, d in enumerate(defs) if d[0] == a["--entry"]]
        ck(len(entry_slot) == 1, "source, argv.--entry", "entry declaration is not unique")
        if p["started"]:
            ck(p["entry"][1] == str(entry_slot[0]), "expected.entry[1], source", "declaration slot differs")
    if name in DEMO:
        ck([(n, b, shape(t)) for n, b, t in defs] ==
           [("twice", "x", ["add", "x", "x"]), ("main", "x", ["tuple", ["twice", "x"], ["sub", "2", "5"], ["mul", "7", "7"]])],
           "source", "not the audited twice/sub/mul example")
        model["plain_value"] = [x + x, max(2 - 5, 0), 7*7]
        model["tuple_fee"] = sum(map(width, model["plain_value"])) + len(model["plain_value"]) + 1
    if name == "paper.R-mul":
        ck([(n, b, shape(t)) for n, b, t in defs] == [("main", "x", ["mul", "7", "7"])],
           "source", "not the audited mul literal example")
        model["plain_value"] = 7*7
        ck(cat["decimal_requests"].get(name) == ["mul", "7", "7"], 'claims.json:decimal_requests', "selected decimal operand request differs")
    t = cat.get("finite_traces", {}).get(name)
    model["catalog_trace"] = t
    if name in TERMINALS:
        d, path, ev = TERMINALS[name]
        site = via(defs, d, path)
        token, offset = site[:2]
        ck(ev == token or (ev == "literal" and NAT.fullmatch(token)), "source", f"{ev} does not match term at static path {path}")
        ck(p["code"] == "fuel.insufficient" and p["exit"] == 2 and p["value"] is None,
           "expected.code, expected.exit, expected.value", "unpaid projection differs")
        ck(p["at"] == [str(d), [str(i) for i in path], str(offset)], "expected.at, source", "terminal definition/path/byte tuple differs")
        ck(p["facts"] == {"event": ev, "failed_operation_debit": "0"}, "expected.facts", "terminal event or failed debit differs")
        fields = p["invoice"]
        ns = tuple(qty(fields[k]) for k in FIELDS)
        ck(sum(ns[:-1]) == ns[-1] and ns[-1] > left, "expected.invoice, expected.balance[2]", "invoice is inconsistent or affordable")
        if ev in ("add", "sub", "mul"):
            u, v = [literal_or_input(y, x) for y in site[2]]
            m, n = width(u), width(v)
            model["operands"] = [u, v]
            # Conditional finite invoice model. It predicts the numerals only, not the unlisted tariff.
            a5 = (m + n, max(m, n) + 1, 0, max(m, n)) if ev == "add" else (
                 (m + n, m, 0, max(m, n)) if ev == "sub" else (m + n, m + n, 0, m*n))
            actual_result = u+v if ev == "add" else max(u-v, 0) if ev == "sub" else u*v
            model["actual_result_width"] = width(actual_result)
        elif ev == "literal":
            a5 = (0, 0, 0, 1)
        else:
            a5 = (sum(map(width, model["plain_value"])), len(model["plain_value"]) + 1, 0, 0)
        model["invoice_components"] = dict(zip(FIELDS, a5 + (sum(a5),)))
        ck(a5 == ns[:-1], "expected.invoice, source, argv.--input", "distinct finite numeral model disagrees (conditional, not tariff standing)")
        if t:
            ck(t.get("unpaid") == {"event": ev, "path": list(map(str, path)), "definition": str(d), "invoice": fields},
               "claims.json:finite_traces[*].unpaid, expected.at, expected.invoice", "catalog model and expected terminal disagree")
    if name in TERMINALS or name in DEMO or name == "paper.R-mul":
        ck(isinstance(t, dict) and bool(t.get("paid")), "claims.json:finite_traces[*].paid", "no intended paid prefix for a selected local case")
        if t and t.get("paid"):
            ck(sum(q for _, q in t["paid"]) == spent, "claims.json:finite_traces[*].paid, expected.balance[1]", "the catalog paid numerals do not sum to used fuel")
            if "tuple_fee" in model and name not in TERMINALS:
                ck(t["paid"][-1] == ["tuple", model["tuple_fee"]], "claims.json:finite_traces[*].paid[-1], expected.value", "final tuple hypothesis disagrees")
    if name == "trace.renamed-offset":
        token = cat["diagnostic_tokens"].get(name)
        ck(token == "#" and src.count("#") == 1, "claims.json:diagnostic_tokens, source", "expected one offending byte token")
        byte = src.encode("utf-8").index(b"#")
        model["diagnostic_byte"] = byte
        ck(p["status"] == "refused" and p["code"] == "read.character" and p["exit"] == 3,
           "expected.status, expected.code, expected.exit", "reader refusal projection differs")
        ck(p["at"] == [None, None, str(byte)] and p["facts"] == {"code_point": str(ord("#"))},
           "expected.at, expected.facts.code_point, source", "reader location or code point differs")
    elif name == "trace.renamed-cap-exact":
        model["plain_value"] = []
        ck(shape(defs[0][2]) == ["tuple"] and qty(a["--max-source-bytes"]) == model["source_utf8_size"], "argv, source", "exact empty-tuple cap differs")
    elif name == "trace.renamed-cap-short":
        cap = qty(a["--max-source-bytes"])
        ck(model["source_utf8_size"] == cap + 1 and p["code"] == "tool.source_limit" and p["exit"] == 4
           and p["facts"] == {"limit": str(cap), "observed_at_least": str(cap + 1)} and spent == 0,
           "argv, source, expected.code, expected.exit, expected.facts, expected.balance[1]", "one-short pre-entry cap projection differs")
    if "plain_value" in model and name not in TERMINALS:
        ck(p["status"] == "returned" and p["code"] == "value.returned" and p["exit"] == 0 and p["value"] == projected_value(model["plain_value"]),
           "expected.status, expected.code, expected.exit, expected.value, source", "returned graph differs from the bounded literal/arithmetic projection")
    if name not in TERMINALS:
        ck(p["invoice"] is None, "expected.invoice", "unexpected terminal invoice")
        if name != "trace.renamed-offset":
            ck(p["at"] == [None, None, None], "expected.at", "unexpected terminal source location")
        if name in {"trace.renamed-offset", "trace.renamed-cap-short"}:
            ck(p["value"] is None and p["entry"][1] is None and spent == 0, "expected.value, expected.entry[1], expected.balance[1]", "pre-entry record has a value, slot or debit")
    return model, failures

BAL = r"([0-9]+)/([0-9]+)/([0-9]+)"
INV = BAL + r"/([0-9]+)"
NUM = r"([0-9]+)"
WORD = r"([a-z_]+)"
RETURN_VALUE_FIELD = "expected.value.root, expected.value.nodes[*]"
TRACE_FIELDS = "claims.json:finite_traces[*].paid, claims.json:finite_traces[*].unpaid"
LOC_FIELDS = "expected.at[0..2], source"

def observable(ns, key, sentence, row, model):
    """Match the actual sentence at each selected edge, and check its field-level prediction."""
    p = row["expected"]
    v, facts, invoice = p["value"], p["facts"], p["invoice"]
    ev = facts.get("event")
    bal = tuple(p["balance"])
    f4 = tuple(invoice[k] for k in FIELDS[:4]) if invoice else ()
    total = invoice["total"] if invoice else None
    fields = []
    missing = None
    def match(pat):
        return re.fullmatch(pat, sentence)
    def at(*paths):
        fields.extend(paths)
    def next_stop(event):
        return ev == event and p["status"] == "out_of_fuel" and p["code"] == "fuel.insufficient" and p["exit"] == 2 and p["at"][0] is not None
    def zero_debit():
        return facts.get("failed_operation_debit") == "0"
    def no_value():
        return v is None
    def as_decimal():
        return v["nodes"][0]["decimal"] if v is not None and v["nodes"][0]["kind"] == "natural" else None
    def total_sums():
        return invoice is not None and sum(map(qty, f4)) == qty(total)
    def over():
        return total is not None and qty(total) > qty(bal[-1])
    if ns == "form" and key == "B-C08":
        m = match(r"At " + WORD + r", the prefix has budget/used/left " + BAL + r" and the failed event debits zero\.")
        ok = m and next_stop(m[1]) and m.groups()[1:] == bal and zero_debit()
        at("expected.balance[0..2]", "expected.facts.event", "expected.facts.failed_operation_debit")
    elif ns == "form" and key == "B-O02":
        m = match(r"Execution stops at the specified " + WORD + r" site with fuel\.insufficient and exit 2\.")
        ok = m and next_stop(m[1])
        at("expected.status", "expected.code", "expected.exit", "expected.facts.event", LOC_FIELDS)
    elif ns == "form" and key in {"B-C04","B-C05","B-C07"}:
        m = match(r"The terminal " + WORD + r" invoice reports A/R/T/W " + INV + r"\.")
        m2 = match(r"The first unpaid " + WORD + r" has A/R/T/W " + INV + r" at the specified site\.")
        m3 = match(r"The full-run balance " + BAL + r" and returned natural match the selected " + WORD + r" table\.")
        if m or m2:
            words_ = (m or m2).groups()
            ok = next_stop(words_[0]) and words_[1:] == f4
            at("expected.facts.event", "expected.invoice.{A,R,T,W}", LOC_FIELDS)
        elif m3:
            ok = m3.groups()[:3] == bal and as_decimal() is not None and m3[4] == "mul" and shape(written_trees(row["source"])[0][2])[0] == m3[4]
            at("expected.balance[0..2]", RETURN_VALUE_FIELD, TRACE_FIELDS)
        else:
            ok = (key == "B-C07" and sentence == "The tuple graph and full balance match the field and prospective constructor charges."
                  and v == projected_value(model.get("plain_value", [])) and model.get("tuple_fee") is not None)
            at(RETURN_VALUE_FIELD, "expected.balance[0..2]", TRACE_FIELDS)
            missing = "Graph, total and intended tuple-fee arithmetic agree; the paid per-event components are not observed in the returned payload."
    elif ns == "form" and key == "B-O04":
        ok = sentence == "The returned value matches the expected report-local graph, including its root and ordered node IDs." and p["status"] == "returned" and v == projected_value(model["plain_value"])
        at("expected.status", RETURN_VALUE_FIELD, "source", "argv.--input")
    elif ns == "form" and key == "B-F04":
        m = match(r"(read\.character) at byte " + NUM + r" of the submitted source\.")
        ok = m and m[1] == p["code"] and m[2] == p["at"][2] == str(model["diagnostic_byte"])
        at("expected.code", "expected.at[2]", "source")
    elif ns == "form" and key == "B-O05":
        m = match(r"Refusal (read\.character) with its cause facts and offending site\.")
        ok = m and p["status"] == "refused" and p["code"] == m[1] and facts == {"code_point": "35"} and p["at"][2] == str(model["diagnostic_byte"])
        at("expected.status", "expected.code", "expected.facts.code_point", "expected.at[2]")
    elif ns == "form" and key == "B-O06":
        m = match(r"The driver reports (tool\.source_limit), with the operation or limit and exit 4\.")
        ok = m and p["status"] == "tool_error" and p["code"] == m[1] and p["exit"] == 4 and facts.get("limit") == p["limits"][0]
        at("expected.status", "expected.code", "expected.exit", "expected.facts.limit", "expected.limits[0]")
    elif ns == "rule" and key == "EV-090":
        m = match(r"The unpaid " + WORD + r" invoice reports " + NUM + r", debit zero and the retained balance " + BAL + r"\.")
        ok = m and m[1] == ev and m[2] == total and m.groups()[2:] == bal and zero_debit()
        at("expected.facts.event", "expected.invoice.total", "expected.facts.failed_operation_debit", "expected.balance[0..2]")
    elif ns == "rule" and key == "EV-125":
        m = match(r"The " + WORD + r" invoice total " + NUM + r" equals its four equally weighted components\.")
        ok = m and m[1] == ev and m[2] == total and total_sums()
        at("expected.facts.event", "expected.invoice.{A,R,T,W,total}")
    elif ns == "rule" and key == "EV-086":
        m = match(r"The " + WORD + r" invoice records A=" + NUM + r" from the parts of its actual operands\.")
        ok = m and m[1] == ev and m[2] == invoice["A"] and qty(m[2]) == model["invoice_components"]["A"]
        at("expected.facts.event", "expected.invoice.A", "source", "argv.--input")
        missing = "The numeral equals the conditional source/start operand-width model; actually obtained operand identities or widths are not captured here."
    elif ns == "rule" and key == "EV-087":
        m = match(r"The unpaid " + WORD + r" reports prospective R=" + NUM + r"\.")
        ok = m and m[1] == ev and m[2] == invoice["R"]
        at("expected.facts.event", "expected.invoice.R")
    elif ns == "rule" and key in {"EV-114", "EV-115", "EV-116"}:
        required = {"EV-114": "add", "EV-115": "sub", "EV-116": "mul"}[key]
        m = match(r"The unpaid natural " + WORD + r" reports its operation-specific invoice and no returned value\.")
        if m:
            ok = m[1] == required == ev and no_value() and total_sums() and invoice == {k:str(v_) for k,v_ in model["invoice_components"].items()}
            at("expected.facts.event", "expected.invoice", "expected.value")
        else:
            m = match(r"The returned " + WORD + r"\(" + NUM + r", " + NUM + r"\) is " + NUM + r" at the specified budget\.")
            ok = m and m[1] == required and m[2] == m[3] == "7" and m[4] == as_decimal() == str(model["plain_value"])
            at(RETURN_VALUE_FIELD, "expected.balance", "source")
    elif ns == "rule" and key == "EV-017":
        m = match(r"The unpaid " + WORD + r" reports R=" + NUM + r" and no result\. Internal allocation order is outside this observation\.")
        ok = m and m[1] == ev and m[2] == invoice["R"] and no_value()
        at("expected.facts.event", "expected.invoice.R", "expected.value")
    elif ns == "rule" and key == "EV-020":
        m = match(r"The unaffordable " + WORD + r" stops with no value and zero failed-operation debit\.")
        ok = m and next_stop(m[1]) and zero_debit() and no_value() and over()
        at("expected.facts.{event,failed_operation_debit}", "expected.value", "expected.invoice.total", "expected.balance[2]")
    elif ns == "rule" and key in {"EV-022","EV-089"}:
        m = match(r"The terminal " + WORD + r" lists W=" + NUM + r" separately and includes it in the total\.") if key == "EV-022" else match(
            r"The known B " + WORD + r" work component W=" + NUM + r" is included in the unpaid invoice\.")
        ok = m and m[1] == ev and m[2] == invoice["W"] and total_sums()
        at("expected.facts.event", "expected.invoice.{A,R,T,W,total}")
    elif ns == "rule" and key == "EV-019":
        ok = (sentence == "The reported finite wide-operand invoice equals the independently computed integer bound for these operands."
              and invoice == {k:str(v_) for k,v_ in model["invoice_components"].items()} and model["actual_result_width"] <= qty(invoice["R"]))
        at("expected.invoice", "source", "argv.--input")
        missing = "Independent integer arithmetic and a conditional numeral model agree on these inputs; the authoritative bound rule and cited independent computation artifact are unlisted."
    elif ns == "rule" and key == "EV-043":
        ok = (sentence == "The first unpaid argument site, its event and paid prefix distinguish written left-to-right evaluation."
              and next_stop(ev) and model["catalog_trace"] and p["at"][1] == model["catalog_trace"]["unpaid"]["path"])
        at(LOC_FIELDS, "expected.facts.event", "expected.balance[1]", TRACE_FIELDS)
        missing = "Terminal path and event agree with the intended prefix, but the prior event identities and order are not present in the expected payload or observed."
    elif ns == "rule" and key == "EV-118":
        m = match(r"The candidate source is rejected for (read\.character) at byte " + NUM + r"\.")
        ok = m and m[1] == p["code"] and m[2] == p["at"][2] == str(model["diagnostic_byte"]) and p["status"] == "refused"
        at("expected.status", "expected.code", "expected.at[2]", "source")
    elif ns == "rule" and key == "EV-122":
        m = match(r"The terminal structural " + WORD + r" costs one at the reported definition, path and byte\.")
        ok = m and m[1] == ev and total == "1" and next_stop(ev)
        at(LOC_FIELDS, "expected.invoice.total", "expected.facts.event")
    elif ns == "rule" and key == "EV-135":
        m = match(r"A separate development integer process gives " + NUM + r" for the same " + WORD + r" operands as the native result\.")
        ok = m and m[1] == as_decimal() == str(model["plain_value"]) and m[2] == "mul"
        at(RETURN_VALUE_FIELD, "source", "claims.json:decimal_requests")
        missing = "The 49 numeral is independently corroborated here, but the separate development process, run provenance and native result are unlisted and not run."
    elif ns == "rule" and key == "EV-005":
        ok = sentence == "The returned tuple has the specified field count and the displayed values in their written positions." and p["status"] == "returned" and isinstance(model["plain_value"], list) and v == projected_value(model["plain_value"])
        at(RETURN_VALUE_FIELD, "source")
    elif ns == "rule" and key == "EV-095":
        if sentence == "The terminal tuple invoice sums the field parts, reserves one plus its arity, and has zero T and W.":
            ok = ev == "tuple" and invoice == {k:str(v_) for k,v_ in model["invoice_components"].items()}
            at("expected.facts.event", "expected.invoice", "source", "argv.--input")
            missing = "Numerical tuple parts, arity and zero components match the finite model; the event's actually obtained field values and the rule's standing are not observed."
        else:
            ok = sentence == "The independently traced prefix and complete observed balance include the full final tuple invoice." and p["status"] == "returned" and model.get("tuple_fee") is not None
            at("expected.balance[0..2]", TRACE_FIELDS, RETURN_VALUE_FIELD)
            missing = "Intended trace totals do not provide an observed prefix or an independently captured final tuple bill."
    else:
        return {"status":"MISSING_EVIDENCE","fields":[],"basis":"No independently specified field interpretation for this local clause."}
    if not ok:
        return {"status":"CONTRADICTION","fields":fields,"basis":"Sentence and checked expected row do not agree."}
    if missing:
        return {"status":"MISSING_EVIDENCE","fields":fields,"basis":missing}
    return {"status":"SUPPORT","fields":fields,"basis":"Corroborated in the pinned expected data; no execution or normative standing checked."}

VISIBLE_UNKNOWN = {
    "L25-29/37-38/99": "Imported checksum and duplicate-key hook behavior unavailable; check the public SHA-256 links separately.",
    "L57-68": "Historical original paper payload and imported source extraction are unavailable.",
    "L98,100-129": "Contract, driver build/oracle roles, historical specification and readiness, paper corpus and committed fixture checks involve unlisted inputs.",
    "L131-133,141-158,172-173": "External files determine full chosen fixture set and paper row standing; local/cross-catalog necessary conditions are visible.",
    "L188-193": "Exact roster membership in independently rebuilt chosen fixture set remains unknown; catalog containment necessary.",
}
def visible(cat, rows):
    owners = Counter(n for s in cat["claims"].values() for n in s["cases"])
    declared = set(cat["case_clauses"])
    errs = []
    def ck(v, where):
        if not v:
            errs.append(where)
    visible_ids = [r["id"] for r in rows]
    ck(all(visible_ids) and len(visible_ids) == len(set(visible_ids)), "L41-44/130 duplicate/empty local fixture ID")
    errs.extend(visible_local_roles(rows))
    ck(all(s["cases"] for s in cat["claims"].values()), "L136-137 empty primary claim")
    ck(all(n == 1 for n in owners.values()), "L138-140 duplicate case across/in primary claims")
    ck(len(declared) == 90 and owners.keys() == declared and set(visible_ids) <= declared,
       "L172-173 visible necessary inventory condition (not reconstructed chosen set)")
    got = set()
    doc = set(cat["documentary"])
    rules = set(cat["rules"])
    for n, rel in cat["case_clauses"].items():
        f, r = rel["forms"], rel["rules"]
        ck(f and all(f.values()) and all(r.values()), f"L178 missing/false observable clause: {n}")
        ck(r.keys() <= rules and r.keys().isdisjoint(doc), f"L179-180 unknown or documentary rule credit: {n}")
        got.update(r)
    ck(got | doc == rules, "L182 no listed rule outside union of credited and documentary")
    ck(cat["controls"].keys() == cat["control_targets"].keys(), "L183 control target key universe")
    for control, target in cat["control_targets"].items():
        if target.get("boundary") == "roster":
            continue
        n = target.get("case")
        ck(n in cat["controls"].get(control, []), f"L188 named target outside roster: {control}")
        rel = cat["case_clauses"].get(n, {})
        k = target.get("clause")
        ck(k in rel.get("rules", {}) or k in rel.get("forms", {}), f"L190-191 named target clause absent: {control}")
    ck(all(len(ids) == len(set(ids)) and set(ids) <= declared for ids in cat["controls"].values()),
       "L192-193 duplicate roster ID or impossible selected catalog membership")
    return errs

def form_hints(text):
    groups = set()
    for group in text.split(", "):
        for abr in group.removeprefix("B-").split("/"):
            first, dash, last = abr.partition("–")
            insist(re.fullmatch("[FCO][0-9]{2}", first), f"claim synopsis form token: {abr}")
            if dash:
                insist(re.fullmatch(first[0] + "[0-9]{2}", last), f"claim synopsis form range: {abr}")
                groups.update(f"B-{first[0]}{n:02}" for n in range(int(first[1:]), int(last[1:])+1))
            else:
                groups.add("B-" + first)
    return groups

def audit(cat, rows, locations=None, frozen_forms=None):
    errors = []
    record = {"primary_claims": {}, "case_forward": {}, "clause_inverse": {"form": {}, "rule": {}},
              "controls": {}, "documentary_uncredited": cat["documentary"], "local_cases": {}}
    def err(code, field, basis):
        errors.append({"code":code,"field":field,"basis":basis})
    universe = set(cat["case_clauses"])
    allowners = defaultdict(list)
    known = cat["rules"]
    doc = cat["documentary"]
    count = sum(len(r["rules"]) + len(r["forms"]) for r in cat["case_clauses"].values())
    bound(count, MAX_EDGES, "matrix edges")
    if len(known) != 41 or len(doc) != 5 or not doc.keys() <= known.keys() or len(cat["claims"]) != 8 or len(universe) != 90:
        err("inventory", "rules, documentary, claims, case_clauses", "expected 41, 5, 8 and 90 with documentary rules listed")
    for rid in known:
        if not RULE.fullmatch(rid):
            err("bad_rule_id", rid, "not a recognized rule ID form")
    for k, s in doc.items():
        if not isinstance(s, str) or not s.strip():
            err("vacuous_doc", f"documentary.{k}", "blank documentary explanation")
    for c, s in cat["claims"].items():
        if not s["cases"] or not all(isinstance(s[k],str) and s[k].strip() for k in ("claim", "forms", "nearest_wrong")):
            err("vacuous_claim", f"claims.{c}", "empty primary row or wording")
        hints = form_hints(s["forms"])
        edges = {f for n in s["cases"] if n in universe for f in cat["case_clauses"][n]["forms"]}
        record["primary_claims"][c] = {"cases":s["cases"],"claim":s["claim"],"nearest_wrong":s["nearest_wrong"],
                                       "form_synopsis":s["forms"],"summary_only_forms":sorted(hints-edges),
                                       "edge_forms_not_in_synopsis":sorted(edges-hints)}
        for name in s["cases"]:
            allowners[name].append(c)
    if universe != allowners.keys():
        err("stale_inventory", "claims[*].cases, case_clauses", f"claim-only {sorted(allowners.keys()-universe)}; clause-only {sorted(universe-allowners.keys())}")
    for n, owners in allowners.items():
        if len(owners) != 1:
            err("duplicate_ownership", f"claims.cases[{n}]", f"owner list {owners}")
    locals_ = {}
    for il,r in enumerate(rows,1):
        n = r["id"]
        if n in locals_:
            err("local_duplicate", f"cases.jsonl:{il}", "duplicate fixture ID")
        locals_[n]=(il,r)
    if len(rows) != 12 or set(locals_) != CANONICAL_LOCAL or not locals_.keys() <= universe:
        err("local_join", "cases.jsonl:id, case_clauses", f"12 fixed local IDs expected, baseline difference: {sorted(locals_.keys()^CANONICAL_LOCAL)}")
    existing = cat["existing_cases"]
    local_paper = {n for n,(_, r) in locals_.items() if "paper_line" in r}
    paper_ids = {n for n in universe if n.startswith("paper.")}
    if len(existing) != len(set(existing)) or not set(existing) <= universe or not set(existing).isdisjoint(paper_ids|locals_.keys()):
        err("supplemental_join", "existing_cases", "supplemental labels not a disjoint catalog subset")
    if len(paper_ids) != 74 or len(existing) != 10 or len(local_paper) != 6 or not local_paper <= paper_ids or paper_ids | set(existing) | locals_.keys() != universe:
        err("catalog_partition", "existing_cases, case_clauses, cases.jsonl", "expected 74 paper IDs plus ten existing and six local supplements")
    lines = [r["paper_line"] for _,r in locals_.values() if "paper_line" in r]
    if len(lines) != len(set(lines)) or any(type(k) != int or not 1 <= k <= 74 for k in lines):
        err("paper_line", "cases.jsonl:paper_line", "local paper line labels not distinct within 1..74")
    model = {}
    for n,(il,r) in locals_.items():
        if n not in CANONICAL_LOCAL:
            continue
        try:
            m, mismatch = check_expected(r, cat)
        except (KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
            m, mismatch = {}, [{"field":"source, argv, expected, claims.json companion model","why":str(exc)}]
        model[n] = m
        for q in mismatch:
            err("local_projection", f"cases.jsonl:{il}:{q['field']}", q["why"])
        record["local_cases"][n] = {"fixture_line": il, "paper_line_unverified":r.get("paper_line"),
                                    "expected":r["expected"], "selected_model":m, "field_mismatches":mismatch}
    for failure in visible_local_roles(rows):
        err("local_adaptation", "cases.jsonl", failure)
    for n, rel in cat["case_clauses"].items():
        p = {"owner":allowners.get(n), "fixture_line":locals_.get(n,(None,None))[0], "forms":{},"rules":{}}
        record["case_forward"][n] = p
        if not rel.get("forms"):
            err("missing_form", f"case_clauses.{n}.forms", "no form observable")
        for plur in ("forms", "rules"):
            ns = plur[:-1]
            for k,s in rel[plur].items():
                label = f"case_clauses.{n}.{plur}.{k}"
                if not isinstance(s, str) or not s.strip():
                    err("vacuous_edge", label, "observable wording is empty, nontext, or whitespace")
                if ns == "rule" and (k not in known or k in doc):
                    err("unknown_or_documentary_rule", label, "rule not listed as observable")
                if ns == "form" and (not FORM.fullmatch(k) or (frozen_forms is not None and k not in frozen_forms)):
                    err("unknown_form", label, "wrong form namespace or label outside the frozen observed public vocabulary")
                if n in model:
                    r = locals_[n][1]
                    try:
                        witness = observable(ns, k, s, r, model[n])
                    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
                        witness = {"status":"CONTRADICTION", "fields":["expected","source"], "basis":str(exc)}
                    if witness["status"] == "CONTRADICTION":
                        err("local_sentence", label, f"{witness['basis']} Checked: {witness['fields']}")
                else:
                    witness = {"status":"MISSING_EVIDENCE","fields":[],"basis":"Referenced expected fixture/capture payload unlisted; not run."}
                il = None
                if locations is not None:
                    il, orig = locations[(n,ns,k)]
                    insist(orig == s, f"indexed wording differs at line {il}")
                p[plur][k] = {"sentence":s, "catalog_line":il, **witness}
                record["clause_inverse"][ns].setdefault(k, []).append({"case":n,"sentence":s,"catalog_line":il})
    got = record["clause_inverse"]["rule"].keys()
    if got | doc.keys() != known.keys() or not got.isdisjoint(doc):
        err("missing_rule_coverage", "rules, documentary, case_clauses[*].rules", f"uncovered rules: {sorted(known.keys() - (got|doc.keys()))}")
    if cat["controls"].keys() != cat["control_targets"].keys() or len(cat["controls"]) != 19:
        err("control_inventory", "controls, control_targets", "control/target universe differs from 19 equal keys")
    for c, roster in cat["controls"].items():
        result = {"roster":roster,"target":cat["control_targets"].get(c)}
        record["controls"][c]=result
        target = result["target"] or {}
        if len(roster) != len(set(roster)) or not set(roster) <= universe:
            err("roster", f"controls.{c}", "duplicate or stale roster case")
        if target.get("boundary") == "roster":
            if c not in ROSTER_KINDS or set(target) != {"boundary","field"} or ROSTER_KINDS[c] != (target["field"], len(roster)):
                err("roster_boundary", f"control_targets.{c}", "not the pinned missing/duplicate/zero roster shape")
            result.update(standing="ROSTER_ONLY", clauses_are_not_targets=True)
            continue
        n, k, field = (target.get(f) for f in ("case","clause","field"))
        if n not in roster:
            err("target_containment", f"control_targets.{c}.case", "target is outside the control roster")
        if set(target) != {"case","clause","field"} or not isinstance(field, str) or not field.strip():
            err("target_shape", f"control_targets.{c}", "named target requires case, clause and field")
        relation = cat["case_clauses"].get(n,{})
        ns = [p[:-1] for p in ("forms","rules") if k in relation.get(p,{})]
        if len(ns) != 1:
            err("target_namespace", f"control_targets.{c}.clause", "must resolve to exactly one clause namespace in the target case")
        result["namespace"] = ns[0] if len(ns) == 1 else None
        if c in LOCAL_TARGETS:
            pin_case,pin_ns,pin_k,pin_field,expected_path = LOCAL_TARGETS[c]
            if (n, result["namespace"], k, field) != (pin_case,pin_ns,pin_k,pin_field):
                err("target_field", f"control_targets.{c}", "target does not select the independently mapped local observable")
            p = locals_.get(pin_case, (None,{}))[1].get("expected", {})
            path_field = 1 if c == "argument-order" else 2
            result.update(standing="SUPPORT_EXPECTED_FIELD", field_path=expected_path,
                          payload_value=p.get("at",[None]*3)[path_field],
                          limitation="No capture or selector implementation supplied; clause may also require a paid trace.")
        else:
            result.update(standing="MISSING_EVIDENCE", limitation="Target field in unlisted payload/comparator; not run.")
    record["errors"] = errors
    record["edge_count"] = count
    return record

def losses(m):
    forward = m["case_forward"]
    ids = sorted(forward)
    ss = {("form",k): {e["case"] for e in v} for k,v in m["clause_inverse"]["form"].items()}
    ss.update({("rule",k): {e["case"] for e in v} for k,v in m["clause_inverse"]["rule"].items()})
    ss.update({("claim",k):set(v["cases"]) for k,v in m["primary_claims"].items()})
    R = {k:set(v["roster"]) for k,v in m["controls"].items()}
    T = {k:v["target"]["case"] for k,v in m["controls"].items() if v["standing"] != "ROSTER_ONLY"}
    required = {k:(m["controls"][k]["namespace"], m["controls"][k]["target"]["clause"]) for k in T}
    ss.update({("target",k):{v} for k,v in T.items()})
    roster_only = R.keys()-T.keys()
    memberships = defaultdict(set)
    forward_memberships = defaultdict(set)
    for key,members in ss.items():
        for n in members:
            memberships[n].add(key)
    for n,o in forward.items():
        for k in o["forms"]:
            forward_memberships[n].add(("form",k))
        for k in o["rules"]:
            forward_memberships[n].add(("rule",k))
        for k in o["owner"]:
            forward_memberships[n].add(("claim",k))
    for k,n in T.items():
        forward_memberships[n].add(("target",k))
    insist(forward_memberships == memberships, "forward and inverted memberships differ")
    support_minima = {1: defaultdict(list), 2: defaultdict(list)}
    for (namespace,k), cases in ss.items():
        if len(cases) in (1,2):
            support_minima[len(cases)][tuple(sorted(cases))].append((namespace,k))
    alternate = {}
    for c in sorted(T):
        s = ss[required[c]] - {T[c]}
        alternate[c] = {"designated":T[c],"namespace":required[c][0],"clause":required[c][1],
                        "alternatives_in_roster":sorted(s & R[c]),"alternatives_catalog":sorted(s),
                        "field_witness_equivalence":"not implied by same clause ID"}
        if c == "wrong-sum":
            alternate[c]["local_non_substitute"] = {"case":"trace.carry-one-short",
                "field":"expected.value","value":m["local_cases"]["trace.carry-one-short"]["expected"]["value"],
                "reason":"Unpaid add witnesses the invoice and no value (EV-114); it is not a returned decimal.value witness."}
    count = {"singles":0,"pairs":0}
    results = []
    groups = Counter()
    columns = ["deleted_cases","rules_lost","forms_lost","emptied_claims","named_targets_lost",
               "lost_target_clauses_without_catalog_support","lost_target_clauses_without_roster_support",
               "changed_rosters","newly_empty_rosters","changed_roster_only_controls"]
    for size in (1,2):
        for dr in combinations(ids,size):
            ds = set(dr)
            bound(len(results)+1, MAX_DELETIONS, "deletion scenarios")
            # A: direct support-set subtraction at every published clause, claim and target.
            lost = {key for key, members in ss.items() if not (members - ds)}
            # B: decrement from forward case entries and original support counts.
            delta = Counter(k for n in dr for k in forward_memberships[n])
            from_counts = {k for k, amount in delta.items() if len(ss[k]) == amount}
            # C: independently characterized minimal support; gain nothing by enumerating absent or duplicate IDs.
            from_minima = set(support_minima[1].get((dr[0],), []))
            if size == 2:
                from_minima.update(support_minima[1].get((dr[1],), []))
                from_minima.update(support_minima[2].get(dr, []))
            insist(lost == from_counts == from_minima, f"loss methods disagree for {dr}")
            def take(namespace):
                return sorted(k for ns,k in lost if ns == namespace)
            target_lost = take("target")
            rafter = {c:r-ds for c,r in R.items()}
            invalid_all = sorted(c for c in target_lost if not (ss[required[c]] - ds))
            invalid_roster = sorted(c for c in target_lost if not (ss[required[c]] & rafter[c]))
            changed_rosters = sorted(c for c,r in R.items() if rafter[c] != r)
            empty_rosters = sorted(c for c,r in R.items() if r and not rafter[c])
            changed_roster_only = sorted(set(changed_rosters) & roster_only)
            cross_empty = [c for c,r in sorted(R.items()) if r and all(any(n==removed for removed in ds) for n in r)]
            cross_targets = [c for c,n in sorted(T.items()) if not {n}.isdisjoint(ds)]
            insist(cross_empty == empty_rosters and cross_targets == target_lost, "control loss cross-check disagrees")
            row = [list(dr),take("rule"),take("form"),take("claim"),target_lost,invalid_all,invalid_roster,changed_rosters,empty_rosters,changed_roster_only]
            results.append(row)
            count["singles" if size == 1 else "pairs"] += 1
            for k,arr in zip(columns[1:],row[1:]):
                if arr:
                    groups[f"{size}:{k}"] += 1
    insist(count == {"singles":90,"pairs":4005}, f"unexpected deletion count: {count}")
    return {"counts":count, "cap":MAX_DELETIONS, "standing":"COMPLETE_AT_CAP: exact finite domain exhausted; no scenarios omitted",
            "qualifier":"Catalog support only. Documentary rules are excluded. Named-target loss means removal of the designated case even if another row has the same clause. Roster-only rows are never named targets. Already-empty zero is not newly emptied.",
            "grouped_nonempty_scenario_counts":dict(sorted(groups.items())),
            "minimal_losses_by_support": {str(q):[
                {"cases":list(k), "lost":[list(item) for item in sorted(v)]}
                for k,v in sorted(mp.items())] for q,mp in support_minima.items()},
            "named_target_alternatives":alternate, "scenario_columns":columns, "scenarios":results}

def evolve(obj, path, kind, value=None):
    a = obj
    for p in path[:-1]:
        a = a[p]
    p = path[-1]
    if kind == "set":
        a[p] = value
    elif kind == "append":
        a[p].append(value)
    elif kind == "remove":
        del a[p]
    else:
        raise ValueError(f"unknown mutation kind {kind}")

def mutation_results(cat, rows, frozen_forms, definitions, raw_extra):
    bound(len(definitions), MAX_MUTATIONS, "corruptions")
    ids = set()
    results = []
    base_confs = {r["id"] for r in rows}
    exc = False
    for patch in definitions:
        name = patch["name"]
        insist(name not in ids, "corruption IDs must be unique")
        ids.add(name)
        clone, rr = deepcopy(cat), deepcopy(rows)
        scope = patch["scope"]
        if scope == "wire":
            orig = patch["original"].encode("utf-8")
            update = patch["replacement"].encode("utf-8")
            insist(raw_extra.count(orig) == 1, "wire mutation not singular")
            hit, audit_result = None, "NOT DETECTED"
            try:
                load_fixtures(raw_extra.replace(orig, update, 1))
            except ValueError as e:
                audit_result, hit = "DETECTED", str(e)
            v = "UNKNOWN: external unique_object hook"
            sv = audit_result
            detail = {"strict_loader":hit}
        else:
            obj = clone if scope == "catalog" else {r["id"]:r for r in rr}
            for action in patch["actions"]:
                kind = action[0]
                if kind == "swap":
                    path1,path2 = action[1:]
                    def value(path):
                        y = obj
                        for key in path:
                            y = y[key]
                        return y
                    s1,s2 = value(path1),value(path2)
                    insist(s1 != s2 and len(s1.encode()) == len(s2.encode()), "same-size exchange must swap distinct equal byte-length strings")
                    evolve(obj,path1,"set",s2)
                    evolve(obj,path2,"set",s1)
                elif kind == "clear_rule_support":
                    for c in clone["case_clauses"].values():
                        c["rules"].pop(action[1], None)
                else:
                    evolve(obj,action[1],kind,action[2] if len(action)>2 else None)
            vis = visible(clone, rr)
            stronger = audit(clone, rr, frozen_forms=frozen_forms)["errors"]
            v = "DETECTED" if vis else "NOT DETECTED"
            sv = "DETECTED" if stronger else "NOT DETECTED"
            detail = {"visible_failures":vis,"stronger_failures":stronger,
                      "unlisted_loader_inputs":"UNKNOWN (a visible predicate need not be reached by the real loader)"}
            if scope == "local" and patch.get("check_local_join"):
                detail["local_roster_after"] = sorted({r["id"] for r in rr} ^ base_confs)
        expected = {"visible":patch["visible_prediction"],"stronger":patch["stronger_prediction"]}
        actual = {"visible":v,"stronger":sv}
        if actual != expected:
            exc = True
        results.append({"id":name,"scope":scope,"predicted":expected,"actual":actual,"prediction_matches":actual==expected,
                        "raw_pin_gate_if_this_wire_were_submitted":"changed bytes would fail the original approved SHA-256; in-memory predicate comparison bypasses/rebinds this",
                        **detail})
    return {"count":len(results), "all_predictions_match":not exc, "cases":results}

def gaps_table(m, x):
    fields = ["standing","scope","location","field_paths_or_labels","finding"]
    rows = []
    def row(*values):
        rows.append(values)
    for k,s in m["documentary_uncredited"].items():
        row("SOURCE_DOCUMENTARY",k,"claims.json:1348–1354","documentary." + k,s)
    for k,s in m["primary_claims"].items():
        if s["summary_only_forms"] or s["edge_forms_not_in_synopsis"]:
            row("INFERENCE_INDEX_DELTA",k,"claims.json:347–494,1355–2239",
                "claims[*].forms; case_clauses[*].forms",
                f"Synopsis-only: {','.join(s['summary_only_forms']) or 'none'}; edges-only: {','.join(s['edge_forms_not_in_synopsis']) or 'none'}. No equivalence required by visible loader.")
    for n, e in m["case_forward"].items():
        if e["fixture_line"] is None:
            row("NOT RUN",n,"claims.json:case_clauses","fixture/capture payload",
                "Payload unlisted; edge membership is catalog attribution only.")
            continue
        for ns in ("forms","rules"):
            for k,v in e[ns].items():
                if v["status"] != "SUPPORT":
                    row(v["status"], n + "/" + ns[:-1] + ":" + k, f"claims.json:{v['catalog_line']}; cases.jsonl:{e['fixture_line']}",
                        "; ".join(v["fields"]), v["basis"])
    for k,v in m["controls"].items():
        if v["standing"] != "SUPPORT_EXPECTED_FIELD":
            row(v["standing"],k,"claims.json:507–566,2241–2334",v["target"]["field"],
                "No per-case field selected." if v["standing"] == "ROSTER_ONLY" else v["limitation"])
    row("INFERENCE_NOT_SUBSTITUTE","wrong-sum","claims.json:508–511,2133,2242–2246; cases.jsonl:2",
        "EV-114, expected.value",x["named_target_alternatives"]["wrong-sum"]["local_non_substitute"]["reason"])
    for k,v in VISIBLE_UNKNOWN.items():
        row("UNKNOWN","visible loader",f"conformance_data.py:{k}","unlisted inputs",v)
    return "\t".join(fields)+"\n"+"".join("\t".join(map(str,r))+"\n" for r in rows)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-bytes", type=Path, required=True, help="isolated root containing the three exact repository paths")
    parser.add_argument("--delivery", type=Path, required=True, help="output directory containing SYNTHETIC-FIXTURES.json")
    a = parser.parse_args()
    oldsoft, oldhard = resource.getrlimit(resource.RLIMIT_AS)
    limit = min(v for v in (MEMORY, oldsoft, oldhard) if v != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
    print("BEGIN_AUDIT", utc(), sys.version.split()[0])
    print("LIMITS", {"address_space_bytes":limit,"raw_bytes_per_read":MAX_INPUT,"edges":MAX_EDGES,"corruptions":MAX_MUTATIONS,"deletion_scenarios":MAX_DELETIONS})
    raw = {p: read_capped(a.public_bytes / p) for p in PUB}
    for k,v in raw.items():
        digest = raw_hash(v)
        insist(digest == PUB[k], f"STOP: approved public bytes differ for {k}")
        print("PUBLIC", k, len(v), digest)
    cat, rows = parse(raw[C]), load_fixtures(raw[X])
    digests = checks_outer(raw, cat)
    loc = catalog_index(raw[C])
    visible_failures = visible(cat,rows)
    m = audit(cat, rows, locations=loc)
    insist(m["edge_count"] == len(loc), "location inventory differs from parsed edge count")
    insist(not m["errors"] and not visible_failures, f"baseline errors: {m['errors']} visible: {visible_failures}")
    m["pin"] = PIN
    m["digest_links"] = digests
    m["visible_loader_predicates"] = {"visible_necessary_failures":visible_failures,"unknown":VISIBLE_UNKNOWN}
    # Keep the standing wording and scope, but omit the opaque decision-record reference.
    metadata = deepcopy(cat["rules"])
    row = metadata["EV-135"]
    row["standing_text"], removed = re.subn(
        r" \[decision: [^\[\]\n]+; question 2\]$", "", row["standing_text"]
    )
    insist(removed == 1, "expected one opaque reference at the end of EV-135 standing text")
    m["rules_metadata_unverified_standing"] = metadata
    m["scope"] = "Catalogue, local expected payloads, synthetic tests; no native, evaluator, private inputs or authorization decisions."
    m["counts"] = {"claims":len(m["primary_claims"]), "cases": len(m["case_forward"]), "rules":len(cat["rules"]),
                   "credited_rules":len(m["clause_inverse"]["rule"]), "forms":len(m["clause_inverse"]["form"]),
                   "form_edges":sum(map(len,m["clause_inverse"]["form"].values())),
                   "rule_edges":sum(map(len,m["clause_inverse"]["rule"].values())),
                   "documentary":len(m["documentary_uncredited"]), "controls":len(m["controls"]), "local":len(m["local_cases"]),
                   "local_edges_by_standing": dict(Counter(v["status"] for e in m["case_forward"].values() if e["fixture_line"] is not None
                       for ns in ("forms","rules") for v in e[ns].values())),
                   "unlisted_case_edges": sum(len(e["forms"])+len(e["rules"]) for e in m["case_forward"].values() if e["fixture_line"] is None)}
    x = losses(m)
    tests = parse(read_capped(a.delivery / "SYNTHETIC-FIXTURES.json").decode("utf-8"))
    observed = mutation_results(cat, rows, m["clause_inverse"]["form"].keys(), tests, raw[X])
    put(a.delivery / "MATRIX.json", m)
    # One compact row per scenario, with stable named columns and an introductory object.
    h = {k:v for k,v in x.items() if k != "scenarios"}
    with (a.delivery / "LOSSES.json").open("w",encoding="utf-8",newline="\n") as f:
        f.write(json.dumps(h, ensure_ascii=False, indent=2)[:-2] + ',\n  "scenarios": [\n')
        for i,r in enumerate(x["scenarios"]):
            comma = "," if i+1 < len(x["scenarios"]) else ""
            f.write("    "+json.dumps(r,separators=(",", ":"),ensure_ascii=False)+comma+"\n")
        f.write("  ]\n}\n")
    put(a.delivery / "CORRUPTIONS.json", observed)
    (a.delivery/"GAPS.tsv").write_text(gaps_table(m,x),encoding="utf-8",newline="\n")
    print("INVENTORY", json.dumps(m["counts"],sort_keys=True))
    print("DELETIONS", json.dumps(x["counts"],sort_keys=True))
    print("DETECTION", dict(Counter(z["actual"]["visible"] for z in observed["cases"])),
          dict(Counter(z["actual"]["stronger"] for z in observed["cases"])))
    print("PREDICTIONS", len(observed["cases"]), observed["all_predictions_match"])
    print("PEAK_RSS_KIB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("END_AUDIT", utc())
    insist(observed["all_predictions_match"], "corruption outcome differs; inspect recorded output before drawing conclusions")

if __name__ == "__main__":
    main()
