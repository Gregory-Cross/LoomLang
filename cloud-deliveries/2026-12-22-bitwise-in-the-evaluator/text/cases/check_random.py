"""A grid of small operands and random starts of a4-pair. Run: python3 -B check_random.py [COUNT [SIDE]]

The grid has all pairs below SIDE (16) for each of the ten binary operations, each at four grants drawn around the price.

Each record is held against ../members/table.py, and the events of the nine binary operations against a second reading of the rules, written
here with other means: strings of digits, sets listed member by member, a division carried out as in ../division. The balances are followed
from line to line. At the end every row of the member table must have been met, and every member with a condition also have been absent.
"""
import collections
import functools
from concurrent.futures import ProcessPoolExecutor
import json
import random
import sys

import make_cases
import check_records
import evaluate
from random_starts import make
import rows

SIDE = int(sys.argv[2]) if len(sys.argv) > 2 else 16
OPS = ("add", "sub", "compare") + rows.SEVEN * 2
EXPECT = {"mul": lambda x, y: x * y, "and": lambda x, y: x & y, "or": lambda x, y: x | y, "xor": lambda x, y: x ^ y, "shl": lambda x, y: x * 2 ** y, "shr": lambda x, y: x // 2 ** y,
          "add": lambda x, y: x + y, "sub": lambda x, y: x - y if x > y else 0}


def size(x): return len(bin(x)) - 2


def spread(s):
    if s["kind"] == "set":
        return set(s["members"])
    if isinstance(s["upper"], dict):
        return None
    return set(range(s["lower"], s["upper"] + 1)) | ({s["point"]} if "point" in s else set())


def work(op, x, y):
    """w and c by a long way: the cells and steps are counted, not taken from a formula of rows.py."""
    a, b = size(x), size(y)
    p = size(2 * (a + b + 2))
    if op == "mul":
        steps = 2 * (sum(b for _ in range(a)) + a + b)
        return a + b + (a + b) + 8 * p + steps, size(x * y)
    if op == "divmod":
        if y == 0:
            return a + b + 4, 3
        q, r = divmod(x, y)
        if a < b:
            return a + b + 3 * (a + 4) + 8 * p, 3 + 1 + a
        steps = 3
        for _ in range(2):
            steps += (b + 1) + b + sum(3 * (b + 1) + 1 for _ in range(b, a + 1))
        return a + b + (a + 4) + (b + 1 + 8 * p) + steps, 3 + size(q) + size(r)
    if op == "shl":
        R = a + int("1" * b, 2)
        return a + b + R + 4 * size(2 * R + 4) + b + 1 + R, a + y if x else 1
    if op == "shr":
        far = b > size(a)
        R = 1 if far else max(1, a - (0 if b == 1 else int("1" + "0" * (b - 1), 2)))
        return a + b + R + 4 * size(2 * a + 4) + (0 if far else b) + R, max(1, a - y)
    if op == "compare":
        return a + b + 3 + 4 * p + 1 + (2 * a if a == b else 0), 2
    m = max(a, b)
    R = {"add": m + 1, "sub": a, "and": min(a, b)}.get(op, m)
    return a + b + R + 4 * p + 2 * m + 2, size(EXPECT[op](x, y))


@functools.lru_cache(None)
def attained(op, a, b):
    """Every construction that some operands of these widths have, by trying all of them."""
    of = lambda n: range(2 ** (n - 1) if n > 1 else 0, 2 ** n)
    return {work(op, x, y)[1] for x in of(a) for y in of(b)}


def digits(ranges, position, sweep=None):
    out = []
    for r in ranges:
        if r["position"] == position and (sweep is None or r["sweep"] == sweep):
            out += list(range(r["first"], r["last"] + 1)) if r["first"] <= r["last"] else list(range(r["first"], r["last"] - 1, -1))
    return out


def audit(lines, seen):
    """The binary events of one record, against the second reading."""
    values, formed, left = {}, 0, None
    lines = [json.loads(x) for x in lines]
    for e in lines[:-1]:
        if e["kind"] != "private-event":
            continue
        if left is None:
            left = e["initial"]
            context = e["start_context"]
        assert e["balances_before"] == left, "balances"
        left = e["settled"]
        stage = next((f for f in e["fragments"] if f["phase"] == "Stage"), None)
        if e["phase"] == "Commit":
            assert e["settled"] == [u - v for u, v in zip(e["balances_before"], e["event_debit"])], "payment"
        else:
            assert e["settled"] == e["balances_before"] and stage is None, "no payment"
        # the k-th value formed has the name k: every new name is the next one
        if stage:
            new = [s["reference"] for s in stage.get("natural_stages", [])] + [stage.get("reference")]
            if e["event"] in ("tuple", "case") or (e["event"] in OPS and "slots" in stage) or "natural" in stage or stage.get("route") == "tuple":
                for r in new:
                    formed += 1
                    assert r == ["formed", formed], "name %s" % r
        if e["event"] not in OPS or not e["fragments"]:
            continue
        op, quoted = e["event"], e["fragments"][0]
        heads = quoted["operand_headers"]
        W, C = e["balances_before"]
        if any(h["kind"] != "natural" for h in heads):
            w = sum(h["width"] if h["kind"] == "natural" else 1 for h in heads) + 1
            assert e["requested"] == [w, 0] and e["phase"] in (("Commit", "HostStop") if w <= W else ("WorkCheck",)), "wrong kind"
            seen[op, "wrong-kind", e["phase"]] += 1
            continue
        x, y = (values_of(h["reference"], lines, context) for h in heads)
        a, b = size(x), size(y)
        assert [h["width"] for h in heads] == [a, b], "widths"
        price = quoted.get("e4_price", {})
        seen[op, price.get("route", op), e["phase"]] += 1
        if op == "shl" and b >= size(W) + 2:
            assert "work_certificate" in e["fragments"][-1] and e["requested"] == [None, None] and 2 ** (b - 1) > W, "certificate"
            continue
        w, c = work(op, x, y)
        assert quoted["requested"][0] == w, "work %s %d %d" % (op, x, y)
        if "gamma" in price:
            assert w == price["alpha"] + price["R"] + price["T"] + price["gamma"] and c <= price["R"], "parts"
        last = e["phase"]
        paired = op == "compare" or op == "divmod" and (y == 0 or a < b)
        want = ("PairCheck" if w > W or c > C else None) if paired else "WorkCheck" if w > W else "ConstructionCheck" if c > C else None
        assert last == want if want else last in ("Commit", "HostStop"), "ending %s" % last
        if want:
            assert e["terminal"]["stop"]["axis"] == ("work" if w > W else "construction"), "work first"
        if want == "WorkCheck":
            f = e["fragments"][-1]["width_evidence"]
            S, D = spread(f["possible_widths"]), spread(f["deficit_image"])
            assert c in S and D == {max(0, s - C) for s in S}, "S and D"
            if op == "divmod":
                assert S == ({a + 4} if b == 1 else set(range(5, a + 5))), "S of a division"
            elif a <= 4 and b <= 4:
                assert S == attained(op, a, b), "S is exact"
            assert f["minimum"] == min(D) and f["exact_deficit"] == (min(D) if len(D) == 1 else None) and f["exact_width"] == (min(S) if len(S) == 1 else None), "one number"
            assert e["deficits"] == [w - W, f["exact_deficit"]] and e["requested"] == [w, f["exact_width"]], "deficits"
            assert f["classification"] == ("short" if min(D) else "undetermined" if max(D) else "sufficient"), "classification"
            continue
        assert e["requested"] == [w, c], "request"
        sized = next((f for f in e["fragments"] if f["phase"] == "SizePass"), None)
        assert (sized is None) == (paired or op == "shr" and b > size(a)), "size pass"
        if sized:
            assert sized["construction"] == c, "size"
            reads(op, x, y, a, b, sized["digit_ranges"], True)
        if stage:
            if op == "divmod":
                assert [n["natural"] for n in stage.get("natural_stages", [])] == ([] if y == 0 else list(divmod(x, y))), "division"
                assert stage["slots"] == ([["canonical", "natural-zero"], heads[0]["reference"]] if y == 0 else [n["reference"] for n in stage["natural_stages"]]), "slots"
            elif op == "compare":
                assert stage["header"]["alternative"] == (x > y) - (x < y) + 1, "order"
            else:
                assert stage["natural"] == EXPECT[op](x, y) and int(stage["binary_digits"], 2) == stage["natural"] and stage["width"] == c == len(stage["binary_digits"]), "value"
            if "digit_ranges" in stage:
                reads(op, x, y, a, b, stage["digit_ranges"], False)


def reads(op, x, y, a, b, ranges, sizing):
    """The digits are enough for the result: changing any digit outside the ranges changes nothing that the pass finds."""
    one, two = digits(ranges, 1), digits(ranges, 2)
    assert all(0 <= i < a for i in one) and all(0 <= i < b for i in two), "a digit above the width"
    if op == "mul" and not sizing:
        written = range(size(x * y))                   # the columns of the result; a column above a width reads nothing
        assert one == [i for i in written if i < a] and two == [i for i in written if i < b], "columns of the product"
    elif op in ("mul", "add", "sub"):
        assert one == list(range(a)) and two == list(range(b)), "columns"
    elif op == "divmod":
        assert one == list(range(a))[::-1], "dividend"
        if a >= b:
            assert digits(ranges, 2, "compare") == list(range(b))[::-1] and digits(ranges, 2, "subtract") == (list(range(b)) if x >= y else []), "divisor"
        else:
            assert not two, "short"
    elif op == "shl":
        assert (two == list(range(b))[::-1] and one == ([0] if a == 1 else [])) if sizing else (one == (list(range(a)) if x else []) and not two), "shl"
    elif op == "shr":
        assert (two == list(range(b))[::-1] and not one) if sizing else (one == [i for i in range(a) if i >= y] and not two), "shr"
    elif op in ("and", "or", "xor"):
        z = EXPECT[op](x, y)
        c = size(z)
        columns = range((min(a, b) if op == "and" else max(a, b)) - 1, c - 2, -1) if sizing else range(c)
        assert one == [i for i in columns if i < a] and two == [i for i in columns if i < b], "columns of digits"


def values_of(ref, lines, context, memo={}):
    """The number that a name stands for, from the record and the start alone."""
    key = (id(lines), json.dumps(ref))
    if ref == ["canonical", "natural-zero"]:
        return 0
    if isinstance(ref, str):
        e = audit.pool[ref]
        return e if isinstance(e, int) else int(e[2][::-1], 2)
    if memo.get("lines") is not lines:
        memo.clear()
        memo["lines"] = lines
        for line in lines:
            for f in line.get("fragments", []):
                if f["phase"] == "Stage":
                    for n in f.get("natural_stages", [f]):
                        if "natural" in n:
                            memo[n["reference"][1]] = n["natural"]
                    if f.get("route") == "tuple":
                        memo[f["reference"][1]] = f["arity"]
    return memo[ref[1]]


def grid(op):
    r = random.Random(op)
    for x in range(SIDE):
        for y in range(SIDE):
            w, c = work(op, x, y)
            for _ in range(4):
                yield make_cases.simple(op, "%s-%d-%d" % (op, x, y), x, y, dict(W=3 + r.choice([w, w, w + 3, w - 1, r.randint(0, w)]), C=r.choice([c, c, c + 2, c - 1, r.randint(0, c)])))


def part(job):
    met, seen, runs = collections.Counter(), collections.Counter(), collections.Counter()
    starts = grid(job) if isinstance(job, str) else (make(i, OPS, "a4-pair", batch="E4", big=i % 5 == 0) for i in range(*job))
    for s in starts:
        for observer in ("ordinary", "linked-exact"):
            code, lines = evaluate.run(s, observer)
            if code:
                runs["exit 2"] += 1
                continue
            met += check_records.judge(lines)
            runs["runs"] += 1
            if '"kind":"private-event"' in lines[0]:
                audit.pool = s["pool"]
                try:
                    audit(lines, seen)
                except AssertionError as why:
                    raise AssertionError("%s %s: %s" % (s["start"], observer, why))
    return met, seen, runs


def main(count):
    met, seen, runs = collections.Counter(), collections.Counter(), collections.Counter()
    _, _, here = make_cases.build()
    met += here
    step = max(1, count // 32)
    jobs = sorted(set(OPS)) + [(i, min(count, i + step)) for i in range(0, count, step)]
    with ProcessPoolExecutor(4) as pool:
        try:
            for m, s, r in pool.map(part, jobs):
                met, seen, runs = met + m, seen + s, runs + r
        except Exception:
            pool.shutdown(cancel_futures=True)         # one fault is enough
            raise
    print("grid of %d starts, random starts %d: %s" % (len(set(OPS)) * 4 * SIDE ** 2, count, ", ".join("%s %d" % x for x in sorted(runs.items()))))
    print("events held against the second reading:")
    for (op, row, phase), n in sorted(seen.items()):
        print("  %-8s %-18s %-18s %d" % (op, row, phase, n))
    left = check_records.unmet(met)
    print("rows of the member table not met, here or in checks.json: %s" % (left or "none"))
    return 1 if left and len(sys.argv) < 3 else 0          # a smaller grid need not meet every row


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1500))
