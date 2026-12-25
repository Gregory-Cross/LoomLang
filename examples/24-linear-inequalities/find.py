"""Finds the evidence for program 24, in exact fractions: python3 find.py my-question.json > my-input.json
The file holds a question as in input-1.json, without evidence and without a claim (or with the claim "largest" or "smallest" and "of"). A small simplex
method: good for tens of rows, not for thousands. What it finds needs no trust: the program checks it."""
import json, sys
from fractions import Fraction


def simplex(M, b, c):
    """The largest c . z with M z <= b and z >= 0, or why there is none: (word, z, y), y one multiplier for each row. Bland's rule, so it ends."""
    m, n = len(M), len(c)
    T = [[*row, *(Fraction(i == j) for j in range(m)), Fraction(-1), v] for i, (row, v) in enumerate(zip(M, b))]
    base, last = [n + i for i in range(m)], n + m
    def pivot(r, k, goal):
        p = T[r][k]; T[r] = [x / p for x in T[r]]; base[r] = k
        for row in [*(T[i] for i in range(m) if i != r), goal]:
            f = row[k]
            if f: row[:] = [x - f * y for x, y in zip(row, T[r])]
    def climb(goal, columns):
        while True:
            k = next((j for j in range(columns) if goal[j] > 0), None)
            if k is None: return True
            rows = [(T[i][-1] / T[i][k], base[i], i) for i in range(m) if T[i][k] > 0]
            if not rows: return False
            pivot(min(rows)[2], k, goal)
    if m and min(b) < 0:                                    # first: how little must all rows give way?
        goal = [Fraction(0)] * (n + m) + [Fraction(-1), Fraction(0)]
        pivot(min(range(m), key=lambda i: T[i][-1]), last, goal)
        climb(goal, n + m + 1)
        if goal[-1] > 0: return "none", None, [-x for x in goal[n:n + m]]
        if last in base:
            r = base.index(last); pivot(r, next(j for j in range(n + m) if T[r][j]), goal)
    goal = [*c, *[Fraction(0)] * (m + 2)]
    for r, k in enumerate(base):
        f = goal[k]
        if f: goal[:] = [x - f * y for x, y in zip(goal, T[r])]
    ok = climb(goal, n + m)
    z = [Fraction(0)] * (n + m + 1)
    for r, k in enumerate(base): z[k] = T[r][-1]
    return ("best" if ok else "unbounded"), z[:n], [-x for x in goal[n:n + m]]


def solve(n, rows, c=None):
    """rows: (numbers, sign, right side). With c: the largest c . x. Returns (word, x, y): y as somebody would write it, one for each row."""
    M, b, of = [], [], []
    for i, (a, s, v) in enumerate(rows):
        for t in {"<=": [1], "<": [1], "=": [1, -1], ">=": [-1], ">": [-1]}[s]:
            strict = Fraction(c is None and s in "<>")      # looking for a point: as much room as possible in the rows with < and >
            M.append([*(t * x for x in a), *(-t * x for x in a), strict]); b.append(t * v); of.append((i, t))
    M.append([Fraction(0)] * (2 * n) + [Fraction(1)]); b.append(Fraction(1))
    word, z, y = simplex(M, b, [*c, *(-x for x in c), Fraction(0)] if c else [Fraction(0)] * (2 * n) + [Fraction(1)])
    x = z and [z[j] - z[n + j] for j in range(n)]
    back = [Fraction(0)] * len(rows)
    for (i, t), v in zip(of, y): back[i] += t * v
    if c is None: word = "none" if word == "none" or z[-1] == 0 and any(s in "<>" for _, s, _ in rows) else "point"
    return word, x, back


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f: q = json.load(f)
    q = q.get("data", q); q = q.get("question", q)
    n, rows = q["unknowns"], [([Fraction(x) for x in a], s, Fraction(v)) for a, s, v in q["rows"]]
    ask = {"unknowns": n, "rows": q["rows"]}
    word, x, y = solve(n, rows)
    text = lambda v: [int(a) if a.denominator == 1 else str(a) for a in v]
    if word == "none": ask["claim"], evidence = "no solution", {"multipliers": text(y)}
    elif "of" not in q: ask["claim"], evidence = "solution", {"point": text(x)}
    else:
        c, turn = [Fraction(v) for v in q["of"]], -1 if q.get("claim") == "smallest" else 1
        word, x, y = solve(n, rows, [turn * v for v in c])
        if word == "unbounded": sys.exit("no best value: it goes on for ever. Program 24 has no yes for that")
        v = sum(a * b for a, b in zip(c, x))
        word, x, _ = solve(n, [*rows, (c, "=", v)])         # a point that keeps the rows with < and > too
        if word == "none": sys.exit(f"no best value: {v} is the border, but no solution reaches it. Program 24 has no yes for that")
        ask.update(claim="smallest" if turn < 0 else "largest", of=q["of"], value=text([v])[0]); evidence = {"point": text(x), "multipliers": text([turn * a for a in y])}
    J = json.dumps
    ask["rows"] = "@"
    out = J({"question": ask, "evidence": evidence}).replace('"@"', "[\n    " + ",\n    ".join(map(J, q["rows"])) + "]").replace(', "claim"', ',\n  "claim"').replace(', "evidence"', ',\n"evidence"')
    print('{"data":\n' + out + ',\n"grant": {"W": 10000000, "C": 10000000}}')


if __name__ == "__main__": main()
