#!/usr/bin/env python3
"""Serial, count-only check of the pinned quote selectors and fresh payment boundary."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import resource
import sys

OPS = ("Add", "Sub", "Mul")
WIDTHS = (1, 2, 2**31, 2**62 - 1, 2**62, 2**62 + 1, 2**100 + 3)
ZERO_PAIRS = ((0, 1), (1, 0), (0, 0))
OFFSETS = (-1, 0, 1)
LABELS = ("C-1", "C", "C+1")
CAP = 256
LIMIT = int("f" * 64, 16)
BASE = 2**30
MEM = 1024**3
Z, ONE = (), (1,)
PATHS = ("compiler/METER.md", "compiler/src/meter.ml", "compiler/src/meter.mli",
         "compiler/src/natural.ml", "compiler/src/checker.mli")
ROOT = Path(__file__).resolve().parent
MAX_BITS = 0


class Capped(Exception):
    pass


class InvalidWidth(Exception):
    pass


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def bounded(value):
    global MAX_BITS
    require(type(value) is int and value >= 0, "not a natural count")
    bits = value.bit_length()
    if bits > CAP:
        raise Capped(f"modeled integer exceeded {CAP} bits")
    MAX_BITS = max(MAX_BITS, bits)
    return value


def plus(x, y):
    if x > LIMIT - y:
        raise Capped("sum exceeds bit ceiling")
    return bounded(x + y)


def times(x, y):
    if x and y > LIMIT // x:
        raise Capped("product exceeds bit ceiling")
    return bounded(x * y)


def read_small(path):
    with path.open("rb") as f:
        data = f.read(65537)
    if len(data) > 65536:
        raise Capped(f"input exceeded 64 KiB: {path.name}")
    return data


def count(text):
    require(isinstance(text, str) and re.fullmatch(r"0|[1-9][0-9]*", text),
            "count must be canonical decimal")
    limit = str(LIMIT)
    if (len(text), text) > (len(limit), limit):
        raise Capped("decimal input exceeds bit ceiling")
    return bounded(int(text))


# Equation oracle: handwritten from the three document rows, no selector input.
def equations(op, a, b):
    m = max(a, b)
    if op == "Add":
        fields = (plus(a, b), plus(m, 1), 0, m)
    elif op == "Sub":
        fields = (plus(a, b), a, 0, m)
    else:
        require(op == "Mul", "unknown equation")
        fields = (plus(a, b), plus(a, b), 0, times(a, b))
    return (*fields, plus(plus(fields[0], fields[1]), plus(fields[2], fields[3])))


# Interpreter arithmetic: normalized little-endian radix-2^30 counts.
# Integer reconstruction is for checking/reporting and the safety ceiling only.
def enc(n):
    bounded(n)
    out = []
    while n:
        n, digit = divmod(n, BASE)
        out.append(digit)
    return tuple(out)


def dec(digits):
    require(not digits or digits[-1] != 0, "noncanonical limbs")
    n = 0
    for digit in reversed(digits):
        require(0 <= digit < BASE, "limb out of range")
        n = plus(times(n, BASE), digit)
    return bounded(n)


def normalize(out):
    while out and out[-1] == 0:
        out.pop()
    digits = tuple(out)
    dec(digits)
    return digits


def cmp(x, y):
    if len(x) != len(y):
        return (len(x) > len(y)) - (len(x) < len(y))
    for a, b in zip(reversed(x), reversed(y)):
        if a != b:
            return (a > b) - (a < b)
    return 0


def digit(x, i):
    return x[i] if i < len(x) else 0


def add(x, y):
    if dec(x) > LIMIT - dec(y):
        raise Capped("limb sum exceeds bit ceiling")
    out, carry = [], 0
    for i in range(max(len(x), len(y))):
        carry, low = divmod(bounded(digit(x, i) + digit(y, i) + carry), BASE)
        out.append(low)
    return normalize(out + [carry])


def sub(x, y):
    if cmp(x, y) <= 0:
        return Z
    out, borrow = [], 0
    for i, a in enumerate(x):
        raw = a - digit(y, i) - borrow
        require(-BASE <= raw < BASE, "borrow bound")
        borrow = int(raw < 0)
        out.append(raw + BASE * borrow)
    require(borrow == 0, "final borrow")
    return normalize(out)


def mul(x, y):
    dx, dy = dec(x), dec(y)
    if dx and dy > LIMIT // dx:
        raise Capped("limb product exceeds bit ceiling")
    if not x or not y:
        return Z
    out = [0] * (len(x) + len(y))
    for i, a in enumerate(x):
        carry = 0
        for j, b in enumerate(y):
            part = bounded(a * b + out[i + j] + carry)
            require(part < BASE**2, "product partial bound")
            carry, out[i + j] = divmod(part, BASE)
        require(out[i + len(y)] == 0, "row-end slot was not fresh")
        out[i + len(y)] = carry
    return normalize(out)


def selected_blocks(source, mli, nat, checker, doc):
    require(re.search(r"^type primitive = Add \| Sub \| Mul$", checker, re.M),
            "primitive interface premise changed")
    for where, anchors in (
        (doc, ("ell(0) = 1", "A + R + T + W", "m+1", "a*b", "used + remaining = budget")),
        (mli, ("Zero is an invalid measurement.", "commit the entire debit before calling")),
        (nat, ("let limb_bits = 30", "let zero = [||]", "let one = [| 1 |]",
               "let compare left right", "let add left right", "let sub left right",
               "let mul left right", "let bit_length value")),
        (source, ('if Natural.compare left Natural.zero = 0 || Natural.compare right Natural.zero = 0 then',
                  'invalid_arg "Meter.natural_bits requires positive measured widths";',
                  'price (Arithmetic op) { empty with left; right }',
                  'maximum Natural.one (Natural.bit_length n)',
                  'Some _, Some _ -> natural_bits op ~left ~right',
                  'let total = Natural.add (Natural.add a r) (Natural.add t w)',
                  'if Natural.compare balance.remaining cost < 0',
                  'used = Natural.add balance.used cost',
                  'remaining = Natural.sub balance.remaining cost',
                  'failed_operation_debit = Natural.zero; accounting = balance',
                  'then Ok bill else reserve ()', '| Ok bill -> Ok (build bill)')),
    ):
        for anchor in anchors:
            require(anchor in where, f"missing inspected premise: {anchor}")

    table = re.search(r"^let provisional_prices = \[\n(.*?)^\]", source, re.M | re.S)
    routes = re.search(r"^let row_of = function\n(.*?)^type measures", source, re.M | re.S)
    require(table and routes, "could not locate selector blocks")
    rows = {}
    for line in table[1].splitlines():
        match = re.fullmatch(r"\s*(\w+),\s*\((\w+),\s*(\w+),\s*(\w+),\s*(\w+)\);", line)
        require(match is not None and match[1] not in rows, "bad selector table entry")
        rows[match[1]] = match.groups()[1:]
    route_pairs = re.findall(r"^\s*\| Arithmetic Checker\.(\w+) -> (\w+)\s*$", routes[1], re.M)
    route = dict(route_pairs)
    require(len(route_pairs) == len(route) == len(OPS) and set(route) == set(OPS)
            and set(route.values()) <= set(rows), "bad arithmetic routes")
    selectors = source.split("let component = function\n", 1)[1].split("\n  in", 1)[0]
    arms = dict(re.findall(r"^\s*\| (\w+) -> (.+)$", selectors, re.M))
    require({k: arms.get(k) for k in ("Zero", "Left_part", "Sum_parts", "Max_part",
                                     "Max_plus_one", "Product_parts")} == {
                  "Zero": "Natural.zero", "Left_part": "measures.left",
                  "Sum_parts": "Natural.add measures.left measures.right",
                  "Max_part": "maximum measures.left measures.right",
                  "Max_plus_one": "Natural.add (maximum measures.left measures.right) Natural.one",
                  "Product_parts": "Natural.mul measures.left measures.right",
            }, "selector expressions changed")
    return route, rows


def quote(op, a, b, route, rows, change=None):
    left, right = enc(a), enc(b)
    if cmp(left, Z) == 0 or cmp(right, Z) == 0:
        raise InvalidWidth("Meter.natural_bits requires positive measured widths")
    row = route[op]
    tokens = rows[row]
    largest = left if cmp(left, right) >= 0 else right
    semantics = {
        "Zero": lambda: Z,
        "Left_part": lambda: right if change == "swap" else left,
        "Sum_parts": lambda: add(left, right),
        "Max_part": lambda: largest,
        "Max_plus_one": lambda: largest if change == "no-plus-one" else add(largest, ONE),
        "Product_parts": lambda: largest if change == "max-work" else mul(left, right),
    }
    arg, result, temp, work = (semantics[t]() for t in tokens)
    total = add(add(arg, result), add(temp, work))
    return row, tokens, (arg, result, temp, work, total)


def event(op):
    return {"kind": "Arithmetic", "primitive": op}


def invoice(fields):
    return dict(zip(("A", "R", "T", "W", "total"), map(str, fields)))


def acct(budget, used, remaining):
    return dict(zip(("budget", "used", "remaining"), map(str, (budget, used, remaining))))


def payment_record(op, at, budgets, debit, stop, calls, snapshot):
    return {
        "event": event(op), "at": at, "request_count": 1,
        "initial": acct(budgets[0], 0, budgets[0]), "final": acct(*budgets),
        "outcome": "stop" if stop else "callback-returned", "stop": stop,
        "debit": str(debit), "failed_operation_debit": "0" if stop else None,
        "callback_count": calls, "callback": snapshot,
    }


def insufficient(op, bill, at):
    return {"cause": "Insufficient", "code": "fuel.insufficient",
            "failed_event": event(op), "at": at, "invoice": bill}


def one_request(op, fields, budget, at, strict=False):
    avail = enc(budget)
    balance = (avail, Z, avail)
    cost = fields[-1]
    bill = invoice(tuple(map(dec, fields)))
    calls, snapshot, stop = 0, None, None

    def build():
        nonlocal calls, snapshot
        calls += 1
        snapshot = {"event": event(op), "invoice": bill, "accounting": acct(*map(dec, balance))}

    ordering = cmp(avail, cost)
    if ordering < 0 or (strict and ordering == 0):
        stop = insufficient(op, bill, at)
    else:
        if cmp(cost, Z) != 0:
            balance = (avail, add(balance[1], cost), sub(balance[2], cost))
        build()
    final = tuple(map(dec, balance))
    require(plus(final[1], final[2]) == budget, f"conservation: {at}")
    return payment_record(op, at, final, final[1], stop, calls, snapshot)


def expected_payment(op, fields, budget, at):
    cost = fields[-1]
    bill = invoice(fields)
    if budget < cost:
        return payment_record(op, at, (budget, 0, budget), 0, insufficient(op, bill, at), 0, None)
    final = (budget, cost, bounded(budget - cost))
    snapshot = {"event": event(op), "invoice": bill, "accounting": acct(*final)}
    return payment_record(op, at, final, cost, None, 1, snapshot)


def rejection(op, a, b, route, rows):
    # No meter is created or payment entered when quotation raises.
    try:
        quote(op, a, b, route, rows)
    except InvalidWidth as err:
        return {"requested_event": event(op), "left": str(a), "right": str(b),
                "quote": None, "event": None, "payment_requests": 0, "callback_count": 0,
                "failed_operation_debit": None, "stop": None, "accounting": None,
                "exception": "Invalid_argument", "message": str(err)}
    raise AssertionError("zero count produced a quote")


def mutant_controls(route, rows, measured):
    mod = 2**62
    cases = (
        ("width-modulo", "Add", mod + 1, 1, 5, 3 * mod + 5, 5, "stop", "callback-returned"),
        ("swap", "Sub", 1, 2, 6, 6, 7, "callback-returned", "stop"),
        ("swap", "Sub", 2, 1, 6, 7, 6, "stop", "callback-returned"),
        ("max-work", "Mul", 2, 2, 10, 12, 10, "stop", "callback-returned"),
        ("no-plus-one", "Add", 1, 1, 4, 5, 4, "stop", "callback-returned"),
        ("strict", "Add", 1, 1, 5, 5, 5, "callback-returned", "stop"),
    )
    results, extra_baselines = [], 0
    for name, op, a, b, budget, true_cost, mutant_cost, true_status, mutant_status in cases:
        truth = measured[op, a, b]
        genuine_invoice = truth["selector_invoice"]
        true_pay = next((p for p in truth["payments"] if p["initial"]["budget"] == str(budget)), None)
        if true_pay is None:
            at = "control-baseline/" + name
            _, _, ofields = quote(op, a, b, route, rows)
            true_pay = one_request(op, ofields, budget, at)
            require(true_pay == expected_payment(op, equations(op, a, b), budget, at),
                    f"baseline outside C±1: {name}")
            extra_baselines += 1
        if name == "width-modulo":
            mutant_inputs = (a % mod, b % mod)
        else:
            mutant_inputs = (a, b)
        change = name if name in ("swap", "max-work", "no-plus-one") else None
        _, _, mfield = quote(op, *mutant_inputs, route, rows, change)
        mutant_invoice = invoice(tuple(map(dec, mfield)))
        mutated = one_request(op, mfield, budget, "control/" + name, strict=name == "strict")
        require(genuine_invoice["total"] == str(true_cost) and mutant_invoice["total"] == str(mutant_cost)
                and true_pay["outcome"] == true_status and mutated["outcome"] == mutant_status,
                f"mutation did not give the predicted separation: {name}")
        results.append({"mutation": name, "left": str(a), "right": str(b),
                        "modeled_left": str(mutant_inputs[0]), "modeled_right": str(mutant_inputs[1]),
                        "original_invoice": genuine_invoice, "mutant_invoice": mutant_invoice,
                        "original_payment": true_pay, "mutant_payment": mutated})
    original = measured["Add", mod, 1]["selector_invoice"]
    results.append({"mutation": "width-modulo", "left": str(mod), "right": "1",
                    "original_invoice": original, "mutant_rejection": rejection("Add", 0, 1, route, rows)})
    require(extra_baselines == 2, "additional baseline count")
    return results, len(cases) + extra_baselines


def run(public, output):
    manifest = json.loads(read_small(ROOT / "INPUT_BINDINGS.json"))
    entries = manifest["inputs"]
    require(tuple(item["path"] for item in entries) == PATHS, "wrong source boundary")
    sources = {}
    for item in entries:
        raw = read_small(public / item["path"])
        require(hashlib.sha256(raw).hexdigest() == item["sha256"],
                f"public input mismatch: {item['path']}")
        sources[item["path"]] = raw.decode("utf-8")
    doc, source, mli, nat, checker = (sources[p] for p in PATHS)
    route, rows = selected_blocks(source, mli, nat, checker, doc)

    fixture = json.loads(read_small(ROOT / "CASES.json"))
    widths = tuple(count(row["count"]) for row in fixture["widths"])
    zeros = tuple(tuple(map(count, pair)) for pair in fixture["zero_width_pairs"])
    require(widths == WIDTHS and zeros == ZERO_PAIRS and tuple(fixture["operations"]) == OPS
            and tuple(fixture["fresh_balance_offsets"]) == OFFSETS
            and fixture["maximum_modeled_bits"] == CAP, "fixture domain changed")
    modeled = {}
    statuses = Counter()
    max_fields = [0] * 5
    max_budget = callbacks = trials = 0
    for op in OPS:
        for a in widths:
            for b in widths:
                at = f"width-quote/{op}/{a}/{b}"
                wanted = equations(op, a, b)
                row, tokens, fields = quote(op, a, b, route, rows)
                got = tuple(map(dec, fields))
                require(got == wanted, f"component/total mismatch: {at}")
                require(got[-1] > 0, f"nonpositive cost: {at}")
                max_fields = [max(old, new) for old, new in zip(max_fields, got)]
                payments = []
                for label, offset in zip(LABELS, OFFSETS):
                    budget = plus(wanted[-1], offset) if offset >= 0 else bounded(wanted[-1] + offset)
                    max_budget = max(max_budget, budget)
                    observed = one_request(op, fields, budget, at + "/" + label)
                    expected = expected_payment(op, wanted, budget, at + "/" + label)
                    require(observed == expected, f"payment mismatch: {at}/{label}")
                    payments.append({"balance": label, **observed})
                    callbacks += observed["callback_count"]
                    trials += observed["request_count"]
                    statuses[observed["outcome"]] += 1
                modeled[op, a, b] = {
                    "event": event(op), "left": str(a), "right": str(b), "row": row,
                    "selectors": list(tokens), "document_invoice": invoice(wanted),
                    "selector_invoice": invoice(got), "payments": payments,
                }
    invalid = [rejection(op, a, b, route, rows) for op in OPS for a, b in zeros]
    controls, control_requests = mutant_controls(route, rows, modeled)
    require((len(modeled), trials, statuses["stop"], statuses["callback-returned"],
             callbacks, len(invalid), len(controls), MAX_BITS) ==
            (147, 441, 147, 294, 294, 9, 7, 201), "count or size prediction failed")
    require(max_fields[-1] == plus(times(widths[-1], widths[-1]), times(4, widths[-1]))
            and max_budget == plus(max_fields[-1], 1), "max invoice prediction failed")
    maxima = invoice(max_fields)
    summary = {"invoice_comparisons": len(modeled), "fresh_payment_requests": trials,
               "shortfalls": statuses["stop"], "successes": statuses["callback-returned"],
               "valid_trial_callbacks": callbacks, "zero_width_rejections": len(invalid),
               "control_records": len(controls), "control_extra_payment_requests": control_requests,
               "control_extra_rejections": 1, "cap_bits": CAP, "max_modeled_bits": MAX_BITS,
               "max_balance": str(max_budget), "max_components_and_total": maxima}
    result = {"summary": summary, "widths": list(map(str, widths)),
              "invoices": list(modeled.values()), "rejections": invalid, "controls": controls}
    with output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, ensure_ascii=True, allow_nan=False)
        f.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    current, hard = resource.getrlimit(resource.RLIMIT_AS)
    ceiling = min([MEM] + [v for v in (current, hard) if v != resource.RLIM_INFINITY])
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, hard))
    print(f"RLIMIT_AS={ceiling} bytes")
    try:
        run(args.public_inputs, args.output)
    except (Capped, MemoryError) as ex:
        print(f"CAPPED: {ex}", file=sys.stderr)
        sys.exit(2)
