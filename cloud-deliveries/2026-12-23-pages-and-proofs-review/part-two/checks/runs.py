#!/usr/bin/env python3
"""runs.py EVALUATOR DOCUMENTS [plant]   The reference evaluator beside the two theorems.

Answers and prices are computed here from PAGE.md (remainder by two: the closed form; tuple: the bound) and from the price
table of EDITION.md (tuple: the exact price, round by round), not by the Lean text. Each input is run with the exact price,
one unit of work less, one unit of construction less, one less of both, half of each, and more than enough. `plant` makes the formulas wrong by
one unit, or the answer wrong, for one input each; the check must then fail. Exit 1 on any difference."""
import collections, itertools, json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

random.seed(20)
bits = lambda n: max(1, n.bit_length())
p = lambda a, b: bits(2 * (a + b + 2))
NONE = "none"


def parity_price(n):
    m = n // 2
    W = 28
    for a in range(2, bits(m) + 2):                       # j with a-1 digits, all at once, so that n may be huge
        count = min(m, 2 ** (a - 1) - 1) - 2 ** (a - 2) + 1
        W += max(0, count) * (5 * a + 14 + 4 * bits(2 * a + 6) + 4 * bits(2 * a + 8))
    return W, 2 if n < 2 else m * bits(m) + 3 * m + 3 - 2 ** bits(m)


def h(v):
    return bits(v) if isinstance(v, int) else 1


def compare(x, y):
    a, b = bits(x), bits(y)
    return a + b + 3 + 4 * p(a, b) + 1 + (2 * a if a == b else 0), 2


def add(x, y):
    if not (isinstance(x, int) and isinstance(y, int)):
        return (h(x) + h(y) + 1, 0), NONE
    a, b, m = bits(x), bits(y), max(bits(x), bits(y))
    return (a + b + (m + 1) + 4 * p(a, b) + 2 * (m + 1), bits(x + y)), x + y


def tuple_price(t):
    """The entry, three arguments and the call; then each round and the last test."""
    W, C, s, m = 1 + 3 + 1, 0, 0, len(t)
    for i in range(m + 1):
        w, c = compare(i, m)
        W, C = W + 1 + 1 + 1 + bits(m) + w, C + bits(m) + c           # reads i and t, length, compare
        if i == m:
            return (W + 1, C), s                                      # reads s
        (w1, c1), _ = add(i, 1)
        (w2, c2), s = add(s, t[i])
        W, C = W + 1 + 2 + w1 + 1 + 2 + 2 + bits(i) + w2 + 1, C + c1 + c2


def tuple_bound(t):
    m, L, B = len(t), bits(len(t)), bits(sum(t))
    return (m * (23 + 10 * L + 5 * B + 4 * (bits(4 * L + 4) + bits(2 * L + 6) + bits(4 * B + 4))) + 13 + 5 * L + 4 * bits(4 * L + 4),
            m * (2 * L + B + 2) + L + 2)


def expected(which, x):
    if which == 0:
        return ((6, 0), NONE) if not isinstance(x, int) else (parity_price(x), x % 2)
    return ((11 + h(x), 0), NONE) if not isinstance(x, list) else tuple_price(x)


def start(doc, x, k):
    """The document with another input and grant; the program stays as it is. A case is (choice, count, number, payload)."""
    d = json.loads(doc)
    label = {json.dumps(v): l for l, v in d["pool"].items()}

    def put(v):
        node = v if isinstance(v, int) else ["tuple", [put(f) for f in v]] if isinstance(v, list) else ["case", *v[:3], put(v[3])]
        return label.setdefault(json.dumps(node), f"x{len(label)}")
    d["admissions"] = {"h": put(x)}
    d["pool"] = {l: json.loads(v) for v, l in label.items()}
    d["grant"] = {"W": k[0], "C": k[1]}
    return json.dumps(d, separators=(",", ":")).encode(), f'{d["batch"]}/{d["start"]}'


def run(program, doc, x, k):
    """Kind of the end, answer or kind that was short, paid, left."""
    raw, key = start(doc, x, k)
    q = subprocess.Popen([program, key, "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    q.stdin.write(raw); q.stdin.close()
    left, last, W, C = None, b"", 0, 0
    for line in q.stdout:                                             # streamed: a long run writes many megabytes
        last, e = line, json.loads(line)
        left = tuple(e["settled"]) if e["kind"] == "private-event" else left
        if "commit" in e.get("terminal", ()):                         # what is paid: our own sum over the paid events
            W, C = W + e["event_debit"][0], C + e["event_debit"][1]
    err = q.stderr.read().decode()
    if q.wait():
        return ("refused before entry", err.strip()[-90:], None, None)
    b = json.loads(last)
    if b["kind"] == "pre-entry":
        return ("refused before entry", b["report"]["cause"], None, None)
    got = b["projection"]
    if "stop" in got:
        return ("cut", got["stop"]["axis"], (W, C), left)
    r = got["result"]
    return ("return", NONE if r == "option.0(⟨⟩)" else r, (W, C), left)


def inputs():
    near = lambda k: [2 ** k - 1, 2 ** k, 2 ** k + 1]
    n = sorted({*range(40), *itertools.chain(*map(near, range(1, 13))), 999, 1000, 5000, *(random.randrange(3000) for _ in range(40))})
    yield from ((0, x) for x in n)
    yield from ((0, x) for x in ([], [4], [1, 2], [[]], ("option", 2, 0, []), ("option", 2, 1, 7), ("order", 3, 2, []), ("truth", 2, 1, [5])))
    t = [[], [0], [1], [2], [7], [2 ** 64], [0, 0], [1, 1], [1, 0], [0, 1], [2 ** 200, 1], [1, 2 ** 200], [2 ** 200 - 1, 1], [10 ** 40] * 5,
         [0] * 100, [1] * 100, [2 ** i for i in range(64)], [2 ** i for i in range(64)][::-1], [2 ** 400] * 20, list(range(300)),
         [0] * 500 + [2 ** 300], [2 ** 300] + [0] * 500, [3] * 1000]
    t += [[1] * m for k in range(1, 9) for m in near(k)] + [[2 ** k - 1, 1] for k in range(1, 40, 3)]
    t += [[random.randrange(2 ** random.randrange(1, 90)) for _ in range(random.randrange(1, 40))] for _ in range(60)]
    yield from ((1, x) for x in t)
    yield from ((1, x) for x in ([[]], [1, [], 2], [[1, 2], 3], [1, 2, ("option", 2, 0, [])], [("truth", 2, 1, [])] * 3, [5, [], [], 6], [[]] * 40))
    yield from ((1, x) for x in (0, 1, 2 ** 70, 1023, 1024, ("option", 2, 0, []), ("option", 2, 1, 2 ** 90), ("order", 3, 1, [])))


def main():
    program, docs = sys.argv[1], open(sys.argv[2]).read().splitlines()
    plant = "plant" in sys.argv[3:]
    count, bad, todo = collections.Counter(), [], []
    for i, (which, x) in enumerate(inputs()):
        price, answer = expected(which, x)
        if which and isinstance(x, list) and all(isinstance(v, int) for v in x):
            b = tuple_bound(x)
            assert price[0] <= b[0] and price[1] <= b[1], "the page's bound"
            count["tuples of naturals within the page's bound"] += 1
        if plant and i in (30, 170, 171):
            price = {30: (price[0] + 1, price[1]), 170: (price[0], price[1] + 1), 171: price}[i]
            answer = answer if i != 171 else (answer + 1 if isinstance(answer, int) else 0)
        count["inputs of " + ("parity", "sum")[which] + (", outside its domain" if answer == NONE else "")] += 1
        W, C = price
        grants = {(W, C), (W - 1, C), (W // 2, C // 2), (0, 0), (W + 1000, C + 7), (W + 1, C)}
        if C:
            grants |= {(W, C - 1), (W - 1, C - 1), (W + 5, C - 1)}
        todo += [(which, x, price, answer, k) for k in sorted(grants)]

    def one(a):
        which, x, (W, C), answer, k = a
        end, said, paid, left = run(program, docs[which], x, k)
        if k[0] >= W and k[1] >= C:
            good = (end, said, paid, left) == ("return", answer, (W, C), (k[0] - W, k[1] - C))
            what = "exact price: returned" if k == (W, C) else "more than the price: returned"
        else:
            short = {"work": k[0] < W, "construction": k[1] < C}
            good = end == "cut" and short[said] and paid[0] + left[0] == k[0] and paid[1] + left[1] == k[1] and paid[0] <= W and paid[1] <= C
            what = {(W - 1, C): "one work less: ", (W, C - 1): "one construction less: "}.get(k, "other grant below the price: ") + f"cut for {said}"
        return good, what, (which, str(x)[:60], (W, C), answer if isinstance(answer, str) else str(answer)[:30], k, (end, str(said)[:60], paid, left))

    with ThreadPoolExecutor(4) as pool:
        for good, what, row in pool.map(one, todo):
            count[what if good else "DIFFERENT"] += 1
            if not good:
                bad.append(row)
    print(f"runs {len(todo)}")
    for k, v in sorted(count.items()):
        print(f"{v:6} {k}")
    for row in bad[:12]:
        print("DIFFERENT", row)
    if not plant:                                                     # inputs that the theorems speak of and a start cannot, or that no run ends
        for which, x, k, why in ((0, 10 ** 30, (10 ** 5, 10 ** 4), "a natural of 100 digits, grant far below the price"),
                                 (0, ("colour", 3, 1, []), (50, 5), "a case of a choice that the document doesn't declare"),
                                 (0, ("option", 2, 5, []), (50, 5), "a case whose number is not below the count"),
                                 (1, [1, ("colour", 3, 1, [])], (900, 90), "such a case as a field")):
            end = run(program, docs[which], x, k)
            print(f"{why}: price by the theorem {expected(which, x)[0] if which == 0 else tuple_price(x)[0]}, grant {k}: {end}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
