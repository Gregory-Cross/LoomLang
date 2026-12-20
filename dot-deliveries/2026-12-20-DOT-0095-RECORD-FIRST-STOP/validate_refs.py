#!/usr/bin/env python3
"""Card 0095: static, source-tied table audit; no compiler imports or execution."""
import argparse
from bisect import bisect_right
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import NamedTuple

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
SOURCE = {
    "records": ("compiler/m2/runtime/a1_records.c", "b82b269d6cf843b55ea388bf5269ebca424c8375bd28c0c2b1a8bc8f144affa9"),
    "runtime": ("compiler/m2/runtime/a1_runtime.c", "1a87922274d750a49d6656aeee5b0731724739e137da8a1dee5820fbf61b94aa"),
    "header": ("compiler/m2/runtime/a1.h", "9188936dfcf58b6ccdcab6c2543d0e1029a4bcfb14ea8f5e0ac32d6fd3116fd0"),
    "ledger": ("compiler/m2/OPEN-ITEM.md", "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a"),
}
CAP = 128 * 1024
CENSUS = 13
MAX_MUTATIONS = 24
# Fast lexing of the exact C file: comments and literals are consumed whole,
# never searched for identifiers. Newlines survive as original byte offsets.
TOKEN = re.compile(
    r'(?P<space>\s+)|(?P<block>/\*[\s\S]*?\*/)|(?P<line>//[^\n]*)|'
    r'(?P<lit>"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\')|'
    r'(?P<id>[A-Za-z_][A-Za-z_0-9]*)|(?P<other>.)'
)
SIGNIFICANT = {"lit", "id", "other"}


class Rejected(ValueError):
    def __init__(self, code, detail):
        super().__init__(f"{code}: {detail}")
        self.code = code


def need(ok, code, detail):
    if not ok:
        raise Rejected(code, detail)


def bounded(path):
    with path.open("rb") as stream:
        data = stream.read(CAP + 1)
    need(len(data) <= CAP, "CAPPED", str(path.name))
    return data


def object_without_duplicates(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "JSON_DUPLICATE", key)
        result[key] = value
    return result


class Token(NamedTuple):
    text: str
    start: int
    end: int
    kind: str


class Lexer:
    def __init__(self, code):
        self.code = code
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", code)]
        self.tokens = [
            Token(m[0], m.start(), m.end(), m.lastgroup)
            for m in TOKEN.finditer(code) if m.lastgroup in SIGNIFICANT
        ]
        self.close_to_open = {}
        self.open_to_close = {}
        nesting = []
        tokens = self.tokens
        for i, t in enumerate(tokens):
            if t.text in ("(", "[", "{"):
                nesting.append(i)
            if t.text in (")", "]", "}"):
                need(bool(nesting), "LEX", "unexpected closer")
                start = nesting.pop()
                need(("(", "[", "{").index(tokens[start].text) ==
                     (")", "]", "}").index(t.text), "LEX", "mismatched closer")
                self.close_to_open[i] = start
                self.open_to_close[start] = i
        need(not nesting, "LEX", "unbalanced delimiters")
        self.bodies = {}
        for i, t in enumerate(tokens):
            if t.text != "{" or not i or tokens[i - 1].text != ")":
                continue
            left = self.close_to_open[i - 1]
            # Only look at top-level function bodies; skip control blocks.
            if not left or any(a < i < b for a, b in self.bodies.values()):
                continue
            name = tokens[left - 1]
            if name.kind == "id":
                need(name.text not in self.bodies, "LEX", "duplicate function body")
                self.bodies[name.text] = (i, self.open_to_close[i])

    def at(self, offset):
        line = bisect_right(self.line_starts, offset)
        return line, offset + 1 - self.line_starts[line - 1]

    def calls(self):
        found = []
        defs = []
        for i, t in enumerate(self.tokens[:-1]):
            if t.kind != "id" or t.text != "ref" or self.tokens[i + 1].text != "(":
                continue
            end = self.open_to_close[i + 1]
            enclosing = [
                name for name, (lo, hi) in self.bodies.items() if lo < i < hi
            ]
            line, column = self.at(t.start)
            if not enclosing:
                need(end+1 < len(self.tokens) and self.tokens[end+1].text == "{",
                     "LEX", "unexpected noncall ref occurrence")
                defs.append((line, column))
                continue
            need(len(enclosing) == 1, "LEX", "ambiguous enclosing function")
            args = []
            start = self.tokens[i + 1].end
            j = i + 2
            while j < end:
                token = self.tokens[j]
                if token.text == ",":
                    args.append(self.code[start:token.start].strip())
                    start = token.end
                elif j in self.open_to_close:
                    j = self.open_to_close[j]
                j += 1
            args.append(self.code[start:self.tokens[end].start].strip())
            found.append({"line": line, "column": column, "function": enclosing[0],
                          "expression": self.code[t.start:self.tokens[end].end],
                          "operands": args})
        need(defs == [(93, 13)], "LEX", "expected one definition at 93:13")
        need(len(found) == CENSUS and len({c["line"] for c in found}) == 12,
             "LEX_CENSUS", "expected 13 lexical calls on 12 source lines")
        need(all(len(c["operands"]) == 2 for c in found), "LEX", "ref operand count")
        return found


def anchor(source, line, excerpt):
    return [source, line, excerpt]


def r(line, excerpt):
    return anchor("records", line, excerpt)


def rt(line, excerpt):
    return anchor("runtime", line, excerpt)


# These are source-route contracts for the pin, not entries copied out of the
# table. Snippets are checked against the pin. The bounded checker does not
# infer C control flow or certify that an execution can reach a condition.
REF_FIELD = r(95, "b->id.pool")
PRICE_WIDTH = r(192, "N(b->width)")
STAGE_RESULT_WIDTH = r(241, "e->box->width")
READER_INPUT = r(527, "natural(l,&r->input->n)")
REF_NULL = r(94, "if (!b) { l->failed=true; return; }")
FALLBACK_TESTS = [
    rt(387, "if (r->fault) return false;"),
    rt(388, 'if (r->fallback.failed) { r->resource="stop record storage"; return false; }'),
]
EVENT_TESTS = [
    rt(546, "if (r->fault) goto cancel;"),
    rt(547, "if (record.failed) {"),
    rt(548, "if ((!primitive && s->op!=CALL) || (e.state!=PAID && e.state!=AFTER))"),
    rt(549, 'r->resource="record storage";'),
    rt(558, "e.state=HOST;"),
]
FINISH_TESTS = [
    r(409, "if (l->failed || r->transport_stop) return false;"),
    r(434, "if (!l->failed) ++r->published;"),
    r(435, "bool ok=a1_transport(r,l);"),
    r(436, "free(l->data); *l=(line){0};"),
    r(437, "if (!ok && !r->fault && !r->transport_stop) r->resource=reason;"),
]
TERMINAL_TESTS = [
    rt(721, "if (r.fault) status=M1_INVALID;"),
    rt(722, "else if (r.resource || r.transport_stop)"),
    rt(723, "status=M1_INCOMPLETE;"),
    rt(727, 'r.fault=r.transport_stop?"record transport":r.resource;'),
    rt(728, "else if (status==M1_DONE && r.stop==HOST && !r.planted_guard)"),
]
SINK_TESTS = {
    "reads": [r(171, "line *l=&e->reads;"), rt(428, 'if (e->reads.failed) { r->resource="record storage"; return false; }')],
    "ordinary-record": [rt(507, "line record={0};"), rt(545, "a1_record(r,f,&e,&record);"), *EVENT_TESTS],
    "stop-fallback": [rt(385, "e->state=HOST;"), rt(386, "a1_record(r,f,e,&r->fallback);"), *FALLBACK_TESTS],
    "public-projection": [r(493, "line out={0},*l=&out;"), r(499, "if (b) access_value(l,r,b);"), r(507, 'if (!finish_line(r,l,"record storage")) return false;')],
    "check-reader": [r(512, "if (!o->reading) return true;"), r(530, "access_value(l,r,r->input);"), r(537, 'return finish_line(r,l,"reader storage");')],
}
CALL_GUARDS = {
    (118, 56): r(115, "if (!c->box || c->index>=r->im->capacity)"),
    (239, 13): r(237, "if (e->x)"),
}
GATES = {
    "completed": [r(115, "if (!c->box || c->index>=r->im->capacity)")],
    "a1_bit": [r(171, "event *e=data; line *l=&e->reads;")],
    "price": [r(190, "for (unsigned i=1;i<=2;++i)"), r(251, "if (e->x) price(l,e,p->op==ADD);")],
    "evidence": [r(263, "if (e->state==WORK)"), r(264, "if (e->x) evidence(l,r,e,p);")],
    "publication": [r(263, "if (e->state==WORK)"), r(274, "if (e->state==CONSTRUCTION)"),
                    r(282, "if (e->state==HOST)"), r(286, "publication(l,r,f,e,p,true)"),
                    r(288, "publication(l,r,f,e,p,false)")],
    "context": [r(297, "if (o->reading)"), r(389, "context(l,r);")],
    "access_value": [r(495, 'if (!b && r->stop==PAID)'),
                     r(499, "if (b) access_value(l,r,b);"), r(512, "if (!o->reading) return true;"),
                     r(530, "if (b) {")],
}
RECORD_GATES = {
    354: [r(321, "bool ok=e->state==PAID || e->state==AFTER;"), r(349, "if (e->x) {"), r(351, "if (!ok)")],
    387: [r(359, "if (e->x) {"), r(361, "else if (p->op==CALL)"), r(373, "} else {")],
}


def row_route(call):
    line, name = call["line"], call["function"]
    if name == "a1_bit":
        return ["reads"]
    if name == "access_value":
        return ["public-projection", "check-reader"]
    if name in {"completed", "price", "context"}:
        return ["ordinary-record", "stop-fallback"]
    if name in {"evidence", "publication", "a1_record"} and line in {
        218, 232, 239, 240, 245, 354, 387
    }:
        return ["ordinary-record"]
    raise Rejected("ROUTE_CONTRACT", f"unknown ref context at {line}")


def uses(call):
    line = call["line"]
    if line in {194, 218, 239, 240}:
        return [PRICE_WIDTH, REF_FIELD]
    if line == 245:
        return [STAGE_RESULT_WIDTH, REF_FIELD]
    if line == 354:
        return [STAGE_RESULT_WIDTH, REF_FIELD]
    if line == 486:
        return [READER_INPUT, REF_FIELD]
    return [REF_FIELD]


def checked_anchor(anch, sources):
    need(type(anch) is list and len(anch) == 3, "ANCHOR", repr(anch))
    file, i, excerpt = anch
    need(file in sources and type(i) is int and 1 <= i <= len(sources[file]) and
         type(excerpt) is str and bool(excerpt) and excerpt in sources[file][i-1],
         "ANCHOR", repr(anch))
    return i, sources[file][i-1].index(excerpt) + 1


def ident(call):
    return f'{call["line"]}:{call["column"]}'


def nonempty_string(v):
    return type(v) is str and bool(v.strip())


def validate(doc, found, sources, lexer):
    need(doc.get("schema") == "loom-n1-ref-table-v1" and doc.get("source_commit") == PIN,
         "PIN", "table schema or public pin")
    need(doc.get("ref_null") == {
        "anchor": REF_NULL, "sets": "destination.failed", "sets_run_fault": False,
        "returns_from": "ref"
    }, "NULL_EFFECT", "ref's local failed-line flag is not a run fault")
    checked_anchor(REF_NULL, sources)
    need(doc.get("terminal_decisions") == TERMINAL_TESTS, "TERMINAL_ORDER",
         "run fault wins; transport reason wins over resource when no fault")
    need(doc.get("finish_line_decisions") == FINISH_TESTS, "FINISH_ORDER",
         "finish_line must preserve failed-line versus transport versus fault")
    need(doc.get("sink_first_consumers") == SINK_TESTS, "FIRST_CONSUMER",
         "ordered detection and local line identity")
    for anch in TERMINAL_TESTS + FINISH_TESTS + [x for group in SINK_TESTS.values() for x in group]:
        checked_anchor(anch, sources)
    rows = doc.get("rows")
    need(type(rows) is list and len(rows) == len(found), "CALL_CENSUS", "one row per lexical call")
    for row, call in zip(rows, found):
        rid = ident(call)
        for key in ("line", "column"):
            need(type(row.get(key)) is int and row[key] == call[key],
                 "CALL_COORDINATE", f"{rid} {key}")
        for key in ("function", "expression"):
            need(row.get(key) == call[key], "CALL_SPELLING", f"{rid} {key}")
        need(row.get("operands") == call["operands"], "OPERAND_ORDER", rid)
        need(row.get("line_objects") == row_route(call), "LINE_OBJECT", rid)
        gates = RECORD_GATES[call["line"]] if call["function"] == "a1_record" else GATES[call["function"]]
        need(row.get("path_anchors") == gates, "PATH_GATE", rid)
        for anch in gates:
            checked_anchor(anch, sources)
        reads = uses(call)
        need(row.get("first_use_anchors") == reads, "FIRST_USE", rid)
        for anch in reads:
            checked_anchor(anch, sources)
        guard = row.get("caller_nonnull_witness")
        expected = CALL_GUARDS.get((call["line"], call["column"]))
        classification = row.get("classification")
        if classification == "proven guarded":
            need(guard is not None, "PROOF_WITNESS", rid)
            where = checked_anchor(guard, sources)
            lo, hi = lexer.bodies[call["function"]]
            body_start = lexer.at(lexer.tokens[lo].start)
            body_end = lexer.at(lexer.tokens[hi].start)
            need(guard[0] == "records" and body_start < where < (call["line"], call["column"]) < body_end,
                 "GUARD_ORDER", rid)
            need(expected is not None and guard == expected, "PROOF_WITNESS", rid)
            need(row.get("first_missing_edge") is None, "PROOF_WITNESS", rid)
        else:
            stance = "unresolved" if call["function"] == "a1_bit" else "conditional on caller premise"
            need(expected is None and classification == stance and guard is None and
                 nonempty_string(row.get("first_missing_edge")), "PROOF_SCOPE", rid)
        for key in ("block_source", "branch_condition", "earliest_required_dereference",
                    "preceding_refusal_or_invariant", "destination_field", "failure_note"):
            need(nonempty_string(row.get(key)), "ROW_ACCOUNT", f"{rid} {key}")


def mutants(doc):
    def edit(label, code, fn):
        d = deepcopy(doc)
        fn(d)
        return label, code, d

    def find(d, line, column=None):
        return next(row for row in d["rows"] if row["line"] == line and
                    (column is None or row["column"] == column))

    def alter(line, key, value, col=None):
        return lambda d: find(d, line, col).__setitem__(key, value)

    def as_guarded(line, witness):
        def apply(d):
            find(d, line).update(classification="proven guarded", caller_nonnull_witness=witness,
                                 first_missing_edge=None)
        return apply

    def swap_same_line(d):
        i = d["rows"].index(find(d, 218, 61))
        d["rows"][i], d["rows"][i+1] = d["rows"][i+1], d["rows"][i]

    yield edit("drop same-line right call", "CALL_CENSUS",
               lambda d: d["rows"].remove(find(d, 218, 82)))
    yield edit("swap same-line call order", "CALL_COORDINATE", swap_same_line)
    yield edit("duplicate left coordinate over right", "CALL_COORDINATE",
               alter(218, "column", 61, 82))
    yield edit("swap two operands", "OPERAND_ORDER", alter(118, "operands", ["c->box", "l"]))
    yield edit("rewrite selected operand", "OPERAND_ORDER", alter(177, "operands", ["l", "e->x"]))
    yield edit("merge reads into the ordinary record", "LINE_OBJECT",
               alter(177, "line_objects", ["ordinary-record"]))
    yield edit("omit independent fallback route", "LINE_OBJECT", alter(194, "line_objects", ["ordinary-record"]))
    yield edit("collapse projection and reader passes", "LINE_OBJECT",
               alter(486, "line_objects", ["public-projection"]))
    yield edit("move completed guard after use", "GUARD_ORDER",
               alter(118, "caller_nonnull_witness", r(119, "if (primitive)")))
    yield edit("treat callee null guard as dominating price's earlier width use", "GUARD_ORDER",
               as_guarded(194, REF_NULL))
    yield edit("forget earlier price width use", "FIRST_USE", alter(194, "first_use_anchors", [REF_FIELD]))
    yield edit("forget earlier reader member use", "FIRST_USE", alter(486, "first_use_anchors", [REF_FIELD]))
    yield edit("erase ordinary-record fault priority", "FIRST_CONSUMER",
               lambda d: d["sink_first_consumers"]["ordinary-record"].pop(2))
    yield edit("flip fallback fault and storage checks", "FIRST_CONSUMER",
               lambda d: d["sink_first_consumers"]["stop-fallback"].reverse())
    yield edit("lose final fault precedence", "TERMINAL_ORDER", lambda d: d["terminal_decisions"].pop(0))
    yield edit("promote unresolved callback without witness", "PROOF_WITNESS", as_guarded(177, None))
    yield edit("mislabel local line failure as run fault", "NULL_EFFECT",
               lambda d: d["ref_null"].__setitem__("sets_run_fault", True))
    yield edit("omit HOST publication gate", "PATH_GATE",
               alter(245, "path_anchors", [x for x in GATES["publication"] if x[1] != 282]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("sources", type=Path, help="tree of the four exact public blobs")
    ap.add_argument("--table", type=Path, default=Path(__file__).with_name("ref_calls.json"))
    ap.add_argument("--census", action="store_true", help="print lexical calls without opening table")
    args = ap.parse_args()
    contents = {}
    for role, (path, digest) in SOURCE.items():
        raw = bounded(args.sources / path)
        need(sha256(raw).hexdigest() == digest, "SOURCE_HASH", path)
        contents[role] = raw.decode("ascii" if role == "records" else "utf-8")
    source_lines = {role: data.splitlines() for role, data in contents.items()}
    lex = Lexer(contents["records"])
    calls = lex.calls()
    if args.census:
        print(json.dumps(calls, indent=2))
        return
    doc = json.loads(bounded(args.table), object_pairs_hook=object_without_duplicates)
    validate(doc, calls, source_lines, lex)
    status = dict(Counter(row["classification"] for row in doc["rows"]))
    print(f"PASS original table: {len(calls)} calls on {len({c['line'] for c in calls})} lines; status {status}")
    print(f"Same-line order: {', '.join(c['operands'][1] for c in calls if c['line'] == 218)}")
    n = 0
    for label, expected, bad in mutants(doc):
        need(n < MAX_MUTATIONS, "CAPPED", "mutation maximum")
        try:
            validate(bad, calls, source_lines, lex)
        except Rejected as rejected:
            need(rejected.code == expected, "WRONG_DETECTOR", f"{label}: {rejected}")
            print(f"REFUSED {label}: {rejected.code}")
            n += 1
        else:
            raise Rejected("MISSED_MUTATION", label)
    print(f"PASS {n}/{n} isolated table mutations; cap {MAX_MUTATIONS}, not reached")
    print("NOT RUN: compiler, runtime, recorder, executable fault cases, native suite; static evidence only")


if __name__ == "__main__":
    try:
        main()
    except Rejected as exc:
        raise SystemExit(str(exc)) from exc
