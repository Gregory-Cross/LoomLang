#!/usr/bin/env python3
"""Bounded public descriptor sensitivity model. No Loom code is executed or imported."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
import resource
import sys

CORPUS_SHA = "4c1e4356da34db6cf6c1995fc69c275b96005ca408bf03b2529f90f013c77c20"
MEMORY = 1 << 30
MAX_BITS, MAX_DIGITS, MAX_EVENTS = 16384, 5000, 8
MAX_BLOB_BYTES = 8 << 20
BIGGEST = (1 << (MAX_BITS - 1)) + ((1 << (MAX_BITS - 1)) - 1)
BIGGEST_TEXT = None
GROUPS = ("zero, one and floor", "radix 2^30 boundaries", "beyond-word product")
GROUP_COUNTS = dict(zip(GROUPS, (30, 120, 8)))
FUNDING = ("exact", "one-less")
OPS = ("add", "sub", "mul")
MUTANTS = (
    "M01.low30_add", "M02.low60_mul", "M03.abs_sub", "M04.reverse_sub",
    "M05.zero_width", "M06.add_min_work", "M07.add_no_extra_reserve",
    "M08.sub_right_reserve", "M09.mul_sum_work", "M10.one_unit_overdraft",
    "M11.refuse_equality", "M12.debit_on_shortfall",
)
PROJECTIONS = ("result", "status", "full")
MATH_BODY = re.compile(r"def main\[x\]=(add|sub|mul)\[(x|0|[1-9][0-9]*),(x|0|[1-9][0-9]*)\]", re.ASCII)
DECIMAL = re.compile(r"0|[1-9][0-9]*", re.ASCII)
TOKEN = re.compile(r"[a-z]+|[0-9]+|[][=, ]", re.ASCII)
DESK_FIXTURES = {
    "word.63.product": {
        "exact": 4289, "one-less": 4288,
        "digit_text": "85070591730234615865843651857942052863",
        "bill": [127, 127, 0, 4032, 4286], "unpaid_remaining": 4285,
    },
    "small.sub.2.5": {
        "exact": 13, "one-less": 12, "digit_text": "0",
        "bill": [5, 2, 0, 3, 10], "unpaid_remaining": 9,
    },
}

class Capped(Exception):
    pass

def need(predicate, msg):
    if not predicate:
        raise ValueError(msg)

def limit_process():
    global BIGGEST_TEXT
    old, hard = resource.getrlimit(resource.RLIMIT_AS)
    cap = min(x for x in (old, hard, MEMORY) if x != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    sys.set_int_max_str_digits(MAX_DIGITS)
    BIGGEST_TEXT = str(BIGGEST)

def nat_text(s):
    need(isinstance(s, str) and DECIMAL.fullmatch(s), "not canonical ASCII natural")
    if len(s) > MAX_DIGITS:
        raise Capped("decimal digits")
    return s

def bits_int(n):
    if n.bit_length() > MAX_BITS:
        raise Capped("integer bit length")
    return n

def parse_nat(s):
    # Raise before conversion on the exact bit limit, using a lexical comparison
    # of canonical decimals with the decimal representation of the limit.
    s = nat_text(s)
    if (len(s), s) > (len(BIGGEST_TEXT), BIGGEST_TEXT):
        raise Capped("input integer bit length")
    return bits_int(int(s))

def output_nat(n):
    need(n >= 0, "negative carrier value")
    return nat_text(str(bits_int(n)))

def packet_json(p, obj):
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")

def packet_lines(p, objects):
    with p.open("w", encoding="utf-8", newline="\n") as out:
        for item in objects:
            out.write(json.dumps(item, separators=(",", ":"), ensure_ascii=True) + "\n")

def unique_fields(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "duplicate JSON key: " + k)
        out[k] = v
    return out

def read_corpus(path):
    with path.open("rb") as f:
        data = f.read(MAX_BLOB_BYTES + 1)
    if len(data) > MAX_BLOB_BYTES:
        raise Capped("descriptor bytes")
    need(sha256(data).hexdigest() == CORPUS_SHA, "pinned descriptor hash mismatch: STOP")
    lines = data.splitlines()
    need(len(lines) == 255, "descriptor count")
    ids, pairs, counts = set(), {}, Counter()
    for number, line in enumerate(lines, 1):
        row = json.loads(line, object_pairs_hook=unique_fields)
        ident = row.get("id")
        need(isinstance(ident, str) and ident not in ids, "missing or repeated descriptor ID")
        ids.add(ident)
        group = row["group"]
        if group not in GROUPS:
            continue
        counts[group] += 1
        stem, dot, funding = ident.rpartition(".")
        need(stem and dot and funding in FUNDING and row["fuel"] == funding, "funding suffix mismatch")
        body = tuple(row[k] for k in ("group", "source", "input"))
        if stem not in pairs:
            pairs[stem] = {"stem": stem, "group": group, "source": row["source"], "input": row["input"],
                           "descriptors": {}}
        pair = pairs[stem]
        need(body == tuple(pair[k] for k in ("group", "source", "input")), "pair fields mismatch: " + stem)
        need(funding not in pair["descriptors"], "repeated funding: " + stem)
        pair["descriptors"][funding] = {"id": ident, "line": number}
    need(dict(counts) == GROUP_COUNTS and len(pairs) == 79 and len(ids) == 255, "selection count")
    for pair in pairs.values():
        need(set(pair["descriptors"]) == set(FUNDING), "missing funding for " + pair["stem"])
    return list(pairs.values())

# Mathematical path: whole-body pattern, closed-form budget, decimal-string oracle.
def mathematical_body(pair):
    src = pair["source"]
    m = MATH_BODY.fullmatch(src)
    need(m, "selected body outside modeled slice: " + pair["stem"])
    op, l, r = m.groups()
    # Restrict predictions to the shape whose finite direct rule is derived below.
    need(l == "x" and r != "x", "not the single-read/single-literal selected shape: " + pair["stem"])
    x, y = nat_text(pair["input"]), nat_text(r)
    return op, x, y, (l, r)

def pred_width(s):
    # Width by halving, not CPython bit_length (used by the event price path).
    n, width = parse_nat(s), 0
    while n:
        n //= 2
        width += 1
    return max(width, 1)

def split_decimal(s):
    return [ord(c) - 48 for c in reversed(nat_text(s))]

def render_columns(cols):
    while len(cols) > 1 and cols[-1] == 0:
        cols.pop()
    if len(cols) > MAX_DIGITS:
        raise Capped("decimal column result")
    need(all(0 <= n < 10 for n in cols), "decimal column not normalized")
    # Do not parse or format an integer to construct the result.
    return "".join(chr(48 + n) for n in reversed(cols))

def decimal_columns(op, x, y):
    if op == "sub" and (len(x), x) <= (len(y), y):
        return "0"
    if op == "mul":
        if x == "0" or y == "0":
            return "0"
        if len(x) + len(y) - 1 > MAX_DIGITS:
            raise Capped("decimal product width")
    left, right = split_decimal(x), split_decimal(y)
    if op == "add":
        res, carry = [], 0
        for i in range(max(len(left), len(right))):
            a = left[i] if i < len(left) else 0
            b = right[i] if i < len(right) else 0
            carry, cell = divmod(a + b + carry, 10)
            res.append(cell)
        return render_columns(res + [carry])
    if op == "sub":
        res, borrow = [], 0
        for i, a in enumerate(left):
            b = right[i] if i < len(right) else 0
            val = a - b - borrow
            borrow = int(val < 0)
            res.append(val + 10 * borrow)
        need(not borrow, "decimal underflow after non-floor comparison")
        return render_columns(res)
    need(op == "mul", "unknown decimal arithmetic operation")
    res = [0] * (len(left) + len(right))
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            res[i + j] += a * b
    for i in range(len(res) - 1):
        carry, res[i] = divmod(res[i], 10)
        res[i + 1] += carry
    return render_columns(res)

def prediction_shape(pair):
    op, x, y, written = mathematical_body(pair)
    a, b = pred_width(x), pred_width(y)
    m = max(a, b)
    if op == "add":
        quote, budget = bill(a + b, m + 1, 0, m), a + b + 2*m + 4
    elif op == "sub":
        quote, budget = bill(a + b, a, 0, m), 2*a + b + m + 3
    else:
        quote, budget = bill(a + b, a + b, 0, a*b), 2*(a + b) + a*b + 3
    need(budget - quote["total"] == 3, "closed-form funding disagrees with invoice")
    return op, x, y, written, (a, b), quote, budget

def make_predictions(pairs, out):
    expectations, models = [], []
    cached_digits = {}
    duplicates = defaultdict(list)
    commutative = defaultdict(list)
    for pair in pairs:
        op, x, y, written, widths, quote, budget = prediction_shape(pair)
        key = op, x, y
        duplicates[key].append(pair["stem"])
        if op in ("add", "mul"):
            commutative[op, *sorted((x, y), key=lambda t: (len(t), t))].append(pair["stem"])
        if key not in cached_digits:
            result = decimal_columns(*key)
            parse_nat(result)
            cached_digits[key] = result
        for f in FUNDING:
            funded = budget - int(f == "one-less")
            ident = pair["descriptors"][f]["id"]
            if f == "exact":
                expected = returned(funded, funded, 0, cached_digits[key])
            else:
                expected = refused(funded, 3, funded - 3, "arithmetic." + op,
                                   site([], 12), quote, 0)
            expectations.append({"id": ident, "record": expected})
        models.append({**pair, "operation": op,
                       "written_operands": written, "decimal_operands": [x, y],
                       "measured_widths": widths, "arithmetic_bill": quote,
                       "starting_budgets": {"exact": budget, "one-less": budget - 1}})
    groups = [{"operation": op, "decimal_operands": [x, y], "stems": stems}
              for (op, x, y), stems in duplicates.items() if len(stems) > 1]
    symmetries = [{"operation": op, "sorted_decimal_operands": [x, y], "stems": stems}
                  for (op, x, y), stems in commutative.items() if len(stems) > 1]
    packet_lines(out / "PREDICTED.jsonl", expectations)
    packet_json(out / "PAIRS.json", {
        "descriptor_count": 255, "pairs": models, "duplicate_ordered_computations": groups,
        "duplicate_commutative_computations": symmetries,
        "distinct_ordered_computations": len(cached_digits),
    })
    print(f"PREDICTED {len(expectations)} records / {len(models)} pairs; "
          f"{len(cached_digits)} independent decimal columns; {len(groups)} duplicate ordered keys",
          flush=True)

# Event path: separate token scan, evaluation of two AST leaves, frame-sequenced payment.
def parse_events(source):
    def tokens():
        pos = 0
        while pos < len(source):
            match = TOKEN.match(source, pos)
            need(match is not None, "unrecognized source character")
            yield match.group(), pos  # ASCII matching also makes each offset a byte.
            pos = match.end()

    stream = iter(tokens())

    def take(expected=None):
        actual, offset = next(stream, (None, None))
        need(actual is not None and (expected is None or actual == expected),
             "invalid token, expecting " + str(expected))
        return actual, offset

    for token in ("def", " ", "main", "[", "x", "]", "="):
        take(token)
    op, head = take()
    need(op in OPS, "unrecognized arithmetic tag")
    take("[")
    left, lp = take()
    take(",")
    right, rp = take()
    take("]")
    need(next(stream, None) is None, "trailing token")
    return op, head, (left, lp), (right, rp)

def site(path, offset):
    return {"definition": 0, "path": path, "source_byte": offset}

def bill(a, r, t, w):
    total = a + r + t + w
    return {"A": a, "R": r, "T": t, "W": w, "total": total}

def returned(budget, used, remaining, digits):
    return {"status": "return", "result": digits, "budget": budget, "used": used, "remaining": remaining}

def refused(budget, used, remaining, event, loc, invoice, debit):
    return {"status": "fuel.insufficient", "failed_event": event, "site": loc,
            "invoice": invoice, "failed_operation_debit": debit, "budget": budget,
            "used": used, "remaining": remaining}

BASE_STRUCT = bill(0, 0, 0, 1)
FREE_STRUCT = bill(0, 0, 0, 0)

def quote_event(op, left, right, mutant):
    zero = 0 if mutant == "M05.zero_width" else 1
    a = max(zero, left.bit_length())
    b = max(zero, right.bit_length())
    m = max(a, b)
    if op == "add":
        r = m + (0 if mutant == "M07.add_no_extra_reserve" else 1)
        w = min(a, b) if mutant == "M06.add_min_work" else m
    elif op == "sub":
        r = b if mutant == "M08.sub_right_reserve" else a
        w = m
    else:
        r = a + b
        w = a + b if mutant == "M09.mul_sum_work" else a*b
    return bill(a + b, r, 0, w)

def value_event(op, x, y, mutant):
    if op == "add":
        if x > BIGGEST - y:
            raise Capped("addition upper bound")
        z = x + y
        if mutant == "M01.low30_add":
            z &= (1 << 30) - 1
    elif op == "sub":
        if mutant == "M03.abs_sub":
            z = abs(x - y)
        elif mutant == "M04.reverse_sub":
            z = max(0, y - x)
        else:
            z = max(0, x - y)
    else:
        if y and x > BIGGEST // y:
            raise Capped("multiplication upper bound")
        z = x * y
        if mutant == "M02.low60_mul":
            z &= (1 << 60) - 1
    return bits_int(z)

@dataclass(frozen=True)
class Start:
    ident: str
    stem: str
    group: str
    funding: str
    budget: int
    source: str
    input_text: str

    def key(self):
        return mathematical_body({"source": self.source, "stem": self.stem, "input": self.input_text})[:3]

def run(start, mutant=None):
    op, root_byte, left, right = parse_events(start.source)
    root = site([], root_byte)
    env = {"x": parse_nat(start.input_text)}
    budget = start.budget
    used, remaining, log = 0, budget, []
    stop = None

    def pay(event, loc, invoice):
        nonlocal used, remaining, stop
        if len(log) == MAX_EVENTS:
            raise Capped("event attempts")
        cost = invoice["total"]
        if mutant == "M10.one_unit_overdraft":
            affordable = cost <= remaining + 1
        elif mutant == "M11.refuse_equality":
            affordable = cost < remaining
        else:
            affordable = cost <= remaining
        debit = cost if affordable else remaining if mutant == "M12.debit_on_shortfall" else 0
        per_event = {"event": event, "site": loc, "invoice": invoice, "payment": "commit" if affordable else "refuse",
                     "debit": debit, "used_after": used + debit, "remaining_after": remaining - debit}
        used += debit
        remaining -= debit
        need(used + remaining == budget, "charge accounting no longer conserves balance")
        need(remaining >= (-1 if mutant == "M10.one_unit_overdraft" else 0),
             "balance below chosen modeled lower bound")
        log.append(per_event)
        if not affordable:
            stop = refused(budget, used, remaining, event, loc, invoice, debit)
        return affordable

    if not pay("entry", site(None, None), BASE_STRUCT):
        return stop, log
    operands = []
    for index, (token, offset) in enumerate((left, right)):
        is_variable = token in env
        reached = "read" if is_variable else "literal"
        if not pay(reached, site([index], offset), BASE_STRUCT):
            return stop, log
        operands.append(env[token] if is_variable else parse_nat(token))
    x, y = operands
    event = "arithmetic." + op
    if not pay(event, root, quote_event(op, x, y, mutant)):
        return stop, log
    digits = output_nat(value_event(op, x, y, mutant))
    log[-1]["value"] = digits
    if not pay("return", root, FREE_STRUCT):
        return stop, log
    return returned(budget, used, remaining, digits), log

FIELDS = (
    ("status",), ("result",), ("failed_event",), ("site", "definition"), ("site", "path"),
    ("site", "source_byte"), ("invoice", "A"), ("invoice", "R"), ("invoice", "T"),
    ("invoice", "W"), ("invoice", "total"), ("failed_operation_debit",),
    ("budget",), ("used",), ("remaining",),
)

def field(obj, path):
    for item in path:
        obj = obj.get(item) if isinstance(obj, dict) else None
    return obj

def difference(baseline, baseline_log, variant, variant_log):
    result = baseline["status"] == variant["status"] == "return" and baseline["result"] != variant["result"]
    status = baseline["status"] != variant["status"]
    full = baseline != variant
    if not full:
        return None
    changes = [{"field": ".".join(path), "baseline": field(baseline, path),
                "mutant": field(variant, path)}
               for path in FIELDS if field(baseline, path) != field(variant, path)]
    need(changes, "record divergence without a named observable")
    first_attempt = next((i for i, (a, b) in enumerate(zip(baseline_log, variant_log), 1) if a != b), None)
    if first_attempt is None and len(baseline_log) != len(variant_log):
        first_attempt = min(len(baseline_log), len(variant_log)) + 1
    need(first_attempt is not None, "record divergence without model transition")
    changed_event = (baseline_log if len(baseline_log) >= first_attempt else variant_log)[first_attempt - 1]["event"]
    return {"result": result, "status": status, "full": full,
            "optional_return_value": result or status,
            "first_observable": changes[0]["field"], "record_changes": changes,
            "first_changed_attempt": first_attempt, "first_changed_event": changed_event}

def indexed_starts(pairs):
    return [
        Start(p["descriptors"][f]["id"], p["stem"], p["group"], f,
              p["starting_budgets"][f], p["source"], p["input"])
        for p in pairs for f in FUNDING
    ]

def check_desk_controls(pairs_by_stem, records):
    for stem, row in DESK_FIXTURES.items():
        pair = pairs_by_stem[stem]
        exact = records[pair["descriptors"]["exact"]["id"]]
        short = records[pair["descriptors"]["one-less"]["id"]]
        assert_exact = (exact[0]["budget"] == row["exact"] and exact[0]["used"] == row["exact"]
                        and exact[0]["remaining"] == 0 and exact[0]["result"] == row["digit_text"])
        assert_short = (short[0]["budget"] == row["one-less"] and short[0]["used"] == 3
                        and short[0]["remaining"] == row["unpaid_remaining"]
                        and short[0]["failed_operation_debit"] == 0)
        need(assert_exact and assert_short, "desk case accounts disagree: " + stem)
        need(list(short[0]["invoice"].values()) == row["bill"], "desk quotation mismatch")
        need([e["site"] for e in exact[1]] == [site(None, None), site([0], 16), site([1], 18),
                                              site([], 12), site([], 12)], "desk site mismatch")
    print(f"DESK controls cross-checked: {len(DESK_FIXTURES)} pairs", flush=True)

def validate_baseline(start, record, trace):
    budget = start.budget
    expectation = ["entry", "read", "literal", "arithmetic." + start.key()[0]]
    if start.funding == "exact":
        expectation.append("return")
    need([e["event"] for e in trace] == expectation, "wrong baseline event order")
    need([e["site"] for e in trace] ==
         [site(None, None), site([0], 16), site([1], 18), site([], 12), site([], 12)][:len(expectation)],
         "wrong baseline sites")
    need(record["budget"] == budget and record["used"] + record["remaining"] == budget,
         "wrong baseline accounting")
    need(all(e["used_after"] + e["remaining_after"] == budget for e in trace), "nonconserving prefix")
    need(all(e["payment"] == "commit" and e["debit"] == e["invoice"]["total"] for e in trace[:-1]),
         "noncommitting prefix")
    if start.funding == "exact":
        need(trace[-1]["payment"] == "commit" and trace[-1]["debit"] == 0, "return is not free")
    else:
        failed = trace[-1]
        need(failed["payment"] == "refuse" and failed["debit"] == 0 and "value" not in failed,
             "baseline permitted an unpaid construction or debit")

def scan(starts, mutants):
    results, actual, attempted = {}, {}, Counter()
    for s in starts:
        b, blog = run(s)
        validate_baseline(s, b, blog)
        attempted["baseline_runs"] += 1
        attempted["baseline_event_attempts"] += len(blog)
        actual[s.ident] = (b, blog)
        result = {}
        for m in mutants:
            v, vlog = run(s, m)
            attempted["mutant_runs"] += 1
            attempted["mutant_event_attempts"] += len(vlog)
            result[m] = difference(b, blog, v, vlog)
        results[s.ident] = result
    return actual, results, dict(attempted)

def detected(mask, mutant_ids, projection):
    return [
        name for name in mutant_ids
        if any(entries[name] is not None and entries[name][projection] for entries in mask.values())
    ]

def summary_groups(starts, matrix):
    s_by_group = {group: {s.ident: matrix[s.ident] for s in starts if s.group == group}
                  for group in GROUPS}
    return {group: {p: detected(s_by_group[group], MUTANTS, p) for p in PROJECTIONS}
            for group in GROUPS}

def subsets_recomputed(starts, matrix, per_group):
    all_p = {p: set(detected(matrix, MUTANTS, p)) for p in PROJECTIONS}
    rows = []
    for n in range(len(GROUPS) + 1):
        for subset in combinations(GROUPS, n):
            included = [s for s in starts if s.group in subset]
            _, rerun, counts = scan(included, MUTANTS)  # direct event re-execution, no cached cell
            need(all(matrix[s.ident] == rerun[s.ident] for s in included), "re-run detection differs")
            support = {p: detected(rerun, MUTANTS, p) for p in PROJECTIONS}
            for p in PROJECTIONS:
                predicted_union = {m for g in subset for m in per_group[g][p]}
                need(predicted_union == set(support[p]), "group-union result differs")
            rows.append({"retained": subset, "removed": [g for g in GROUPS if g not in subset],
                         "baselines_recomputed": counts.get("baseline_runs", 0),
                         "mutants_recomputed": counts.get("mutant_runs", 0),
                         "detected": support, "preserves_all": {p: set(support[p]) == all_p[p] for p in PROJECTIONS},
                         "lost": {p: [m for m in MUTANTS if m in all_p[p] and m not in support[p]]
                                  for p in PROJECTIONS}})
    need(len(rows) == 8, "missing subset")
    return rows

def supplemental(survivors, out):
    screened = tuple(m for m in MUTANTS if any(m in survivors[p] for p in PROJECTIONS))
    if not screened:
        return {"reason": "No surviving change in any projection", "baseline_runs": 0, "mutant_runs": 0}
    scalars = ("0", "1", "2", "3", "7", "8", "1073741823", "1073741824")
    rows = []
    for (op, x, y) in product(OPS, scalars, scalars):
        stem = f"grid.{op}.{x}.{y}"
        source = f"def main[x]={op}[x,{y}]"
        info = {"stem": stem, "source": source, "input": x}
        *_, full = prediction_shape(info)
        for f in FUNDING:
            rows.append(Start(stem + "." + f, stem, "synthetic grid", f,
                              full - int(f == "one-less"), source, x))
    need(len(rows) == 384, "incomplete grid")
    baselines, grid, counts = scan(rows, screened)
    digit_checks = 0
    for s in rows:
        if s.funding == "exact":
            need(baselines[s.ident][0]["result"].encode("ascii") == decimal_columns(*s.key()).encode("ascii"),
                 "synthetic-grid decimal disagreement")
            digit_checks += 1
    packet_lines(out / "GRID_FIXTURES.jsonl",
                 ({"id": s.ident, "source": s.source, "input": s.input_text, "funding": s.funding,
                   "frozen_budget": s.budget, "baseline": baselines[s.ident][0],
                   "detected_by_projection": {p: [m for m in survivors[p] if grid[s.ident][m] and grid[s.ident][m][p]]
                                              for p in PROJECTIONS}} for s in rows))
    ruled_out = {p: [m for m in survivors[p] if m in detected(grid, screened, p)] for p in PROJECTIONS}
    return {**counts, "decimal_exact_checks": digit_checks, "screened": screened, "new_detections": ruled_out,
            "search_ceiling_rows": 384, "search_ceiling_reached": True, "finite_grid_exhausted": True,
            "still_surviving": {p: [m for m in survivors[p] if m not in ruled_out[p]] for p in PROJECTIONS},
            "first_new_witness": {
                p: {m: next(s.ident for s in rows if grid[s.ident][m] and grid[s.ident][m][p])
                    for m in ruled_out[p]} for p in PROJECTIONS},
            "reason": "Exhausted every ordered pair of the eight stated scalars for each op, at both funding levels"}


def check(descriptors, out):
    # Rejoin from the pinned corpus to prevent a prepared pair manifest from
    # silently substituting rows. Do not replace the precommitted outputs.
    raw = read_corpus(descriptors)
    frozen = json.loads((out / "PAIRS.json").read_text(encoding="utf-8"))
    pairs = frozen["pairs"]
    need(len(raw) == len(pairs) == 79, "frozen pair count drift")
    for actual, persisted in zip(raw, pairs):
        need(all(persisted[k] == v for k, v in actual.items()), "frozen pair does not match corpus")
        op, x, y, written, widths, quote, b = prediction_shape(actual)
        need(persisted["starting_budgets"] == {"exact": b, "one-less": b - 1}, "frozen budget drift")
        need((persisted["operation"], persisted["decimal_operands"], persisted["written_operands"],
              persisted["measured_widths"], persisted["arithmetic_bill"]) ==
             (op, [x, y], list(written), list(widths), quote), "frozen mathematical descriptor drift")
    starts = indexed_starts(pairs)
    entries = [json.loads(line) for line in (out / "PREDICTED.jsonl").read_text(encoding="utf-8").splitlines()]
    need([s.ident for s in starts] == [e["id"] for e in entries], "predicted ID or order mismatch")
    observed, matrix, scan_counts = scan(starts, MUTANTS)
    for e in entries:
        record, _ = observed[e["id"]]
        need(record == e["record"], f"baseline differs from prediction {e['id']}")
    check_desk_controls({p["stem"]: p for p in pairs}, observed)
    dkeys = {}
    max_result_bits = max_result_digits = max_input_bits = 0
    for s in starts:
        if s.funding == "exact":
            key = s.key()
            if key not in dkeys:
                dkeys[key] = observed[s.ident][0]["result"]
            else:
                need(dkeys[key] == observed[s.ident][0]["result"], "duplicate computation changed result")
            for text in key[1:]:
                max_input_bits = max(max_input_bits, parse_nat(text).bit_length())
            numeral = observed[s.ident][0]["result"]
            max_result_bits = max(max_result_bits, parse_nat(numeral).bit_length())
            max_result_digits = max(max_result_digits, len(numeral))
    need(len(dkeys) == frozen["distinct_ordered_computations"], "distinct mathematical count drift")
    need(all(v.encode("ascii") == decimal_columns(*k).encode("ascii") for k, v in dkeys.items()),
         "exact returned digits differ from independent decimal columns")
    packet_lines(out / "BASELINES.jsonl",
                 ({"id": s.ident, "record": observed[s.ident][0], "attempts": observed[s.ident][1]} for s in starts))
    with (out / "MATRIX.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("id", *MUTANTS))
        for s in starts:
            values = []
            for name in MUTANTS:
                d = matrix[s.ident][name]
                values.append("-" if d is None else
                              ("R" if d["result"] else "S" if d["status"] else "A") + ":" + d["first_observable"])
            writer.writerow([s.ident, *values])
    packet_lines(out / "DETECTIONS.jsonl",
                 ({"id": s.ident, "change": m, **matrix[s.ident][m]}
                  for s in starts for m in MUTANTS if matrix[s.ident][m] is not None))
    tally = {m: {p: sum(1 for row in matrix.values() if row[m] and row[m][p])
                 for p in (*PROJECTIONS, "optional_return_value")} for m in MUTANTS}
    survivors = {p: [m for m in MUTANTS if tally[m][p] == 0] for p in PROJECTIONS}
    first_witness = {p: {m: next(s.ident for s in starts if matrix[s.ident][m] and matrix[s.ident][m][p])
                         for m in MUTANTS if tally[m][p]} for p in PROJECTIONS}
    singleton_columns = {p: {m: first_witness[p][m] for m in MUTANTS if tally[m][p] == 1} for p in PROJECTIONS}
    singleton_rows = {p: {m: [] for m in MUTANTS} for p in PROJECTIONS}
    for s in starts:
        for p in PROJECTIONS:
            touched = [m for m in MUTANTS if matrix[s.ident][m] and matrix[s.ident][m][p]]
            if len(touched) == 1:
                singleton_rows[p][touched[0]].append(s.ident)
    groups = summary_groups(starts, matrix)
    subsets = subsets_recomputed(starts, matrix, groups)
    extra = supplemental(survivors, out)
    summary = {
        "descriptor_count": 255, "selected_pairs": len(pairs),
        "corpus_counts": scan_counts, "exact_return_records": sum(s.funding == "exact" for s in starts),
        "unpaid_arithmetic_records": sum(s.funding == "one-less" for s in starts),
        "distinct_exact_digit_checks": len(dkeys), "max_input_bits": max_input_bits,
        "max_baseline_result_bits": max_result_bits, "max_baseline_result_digits": max_result_digits,
        "max_baseline_attempts": max(len(trace) for _, trace in observed.values()),
        "by_mutant": tally, "survivors": survivors, "first_witness": first_witness,
        "singleton_columns": singleton_columns,
        "singleton_rows": {p: {m: ids for m, ids in rows.items() if ids} for p, rows in singleton_rows.items()},
        "per_group": groups, "subsets": subsets, "supplemental_grid": extra,
    }
    packet_json(out / "SUMMARY.json", summary)
    print(f"MATCH {len(starts)} predicted records; {len(dkeys)} independent exact decimal checks; "
          f"{scan_counts['mutant_runs']} model comparisons / {sum(v['full'] for v in tally.values())} full detections",
          flush=True)
    print(f"SUBSETS {len(subsets)} direct recomputations, "
          f"{sum(s['baselines_recomputed'] for s in subsets)} baseline runs, "
          f"{sum(s['mutants_recomputed'] for s in subsets)} mutant runs", flush=True)
    print(f"GRID {extra['baseline_runs']} baseline runs, {extra['mutant_runs']} mutant runs", flush=True)
    print("LIMITS", resource.getrlimit(resource.RLIMIT_AS), MAX_BITS, MAX_DIGITS, MAX_EVENTS, flush=True)

def main():
    limit_process()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("predict", "check"))
    cli.add_argument("descriptors", type=Path)
    cli.add_argument("--out", type=Path, default=Path("."))
    args = cli.parse_args()
    if args.phase == "predict":
        make_predictions(read_corpus(args.descriptors), args.out)
    else:
        check(args.descriptors, args.out)

if __name__ == "__main__":
    try:
        main()
    except (Capped, MemoryError) as e:
        sys.exit("CAPPED: " + (str(e) or "memory limit"))
    except (ValueError, OSError) as e:
        sys.exit("STOP: " + str(e))
