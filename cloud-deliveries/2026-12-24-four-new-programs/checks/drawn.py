"""300 drawn questions for each program, right and wrong evidence, judged by plain Python that shares nothing with the programs.
usage: drawn.py EVALUATOR a|b|c|d [--program FILE] [--count N]"""
import argparse, json, random, re, sys
from collections import Counter
from itertools import combinations, product
from math import gcd
from pathlib import Path
import loom

HERE = Path(__file__).resolve().parent.parent
rnd = random.Random()

# ---- a: colours. Evidence is right if it is what the page says; and then the least number of colours, found by trying, must be k.
def least_colours(n, joined):
    for k in range(n + 1):
        def go(i, c): return i == n or any(all(not joined[i][j] or c[j] != a for j in range(i)) and go(i + 1, c + [a]) for a in range(min(k, i + 1)))
        if go(0, []): return k

def draw_a():
    n = rnd.randint(0, 9); k = rnd.randint(1, n) if n else 0
    colour = [i if i < k else rnd.randrange(k) for i in range(n)]; order = list(range(n)); rnd.shuffle(order)
    c = [colour[order[i]] for i in range(n)]; q = sorted(i for i in range(n) if order[i] < k)
    e = [[int(c[i] != c[j] and ((i in q and j in q) or rnd.random() < .5)) for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i): e[i][j] = e[j][i]
    x = [n, k, [sum(b << j for j, b in enumerate(r)) for r in e], c, q]
    fault = rnd.choice(['none'] * 5 + ['swap colour', 'join', 'part', 'q twice', 'q order', 'k-1', 'k+1', 'one way', 'self', 'wide row', 'short', 'q out', 'colour k', 'kind', 'ring'])
    if n == 0 and fault != 'kind': return x
    i, j = rnd.randrange(max(n, 1)), rnd.randrange(max(n, 1))
    if fault == 'swap colour': x[3][i] = rnd.randrange(k)
    if fault == 'join' and i != j: x[2][i] |= 1 << j; x[2][j] |= 1 << i
    if fault == 'part': x[2][i] &= ~(1 << j); x[2][j] &= ~(1 << i)
    if fault == 'q twice': x[4][-1] = x[4][0]
    if fault == 'q order': x[4].reverse()
    if fault == 'k-1': x[1] -= 1; x[4].pop()
    if fault == 'k+1': x[1] += 1; x[4].append(n - 1)
    if fault == 'one way': x[2][i] ^= 1 << j
    if fault == 'self': x[2][i] |= 1 << i
    if fault == 'wide row': x[2][i] |= 1 << n
    if fault == 'short': x[rnd.choice([2, 3, 4])].pop()
    if fault == 'q out': x[4][-1] = n
    if fault == 'colour k': x[3][i] = k
    if fault == 'kind': x[rnd.randrange(5)] = rnd.choice([[], [[]], 1, [n]])
    if fault == 'ring':   # an odd ring needs 3 colours and has no three points all joined
        n = 2 * rnd.randint(2, 4) + 1; x = [n, 3, [1 << (i + 1) % n | 1 << (i - 1) % n for i in range(n)], [2 if i == n - 1 else i % 2 for i in range(n)], [0, 1, 2]]
    return x

def judge_a(x, said):
    def right():
        n, k, rows, c, q = x
        if type(n) is not int or type(k) is not int or any(type(v) is not list for v in (rows, c, q)): return False
        if any(type(v) is not int for v in rows + c + q) or not (len(rows) == len(c) == n and len(q) == k): return False
        e = {(i, j) for i in range(n) for j in range(rows[i].bit_length()) if rows[i] >> j & 1}
        return all(j < n and i != j and (j, i) in e and c[i] != c[j] for i, j in e) and all(v < k for v in c) \
            and all(v < n for v in q) and q == sorted(set(q)) and all((a, b) in e for a, b in combinations(q, 2))
    r = right()
    if r and least_colours(x[0], [[x[2][i] >> j & 1 for j in range(x[0])] for i in range(x[0])]) != x[1]: return 'the mathematics is wrong'
    return ('yes' if r else 'no') if (said == '1') == r and said in '12345' else 'WRONG'

# ---- b: circuits. A walk through every input, gate by gate.
def value(n, gates, bits):
    line = list(bits)
    for op, a, b in gates: line.append([line[a] & line[b], line[a] | line[b], line[a] ^ line[b], 1 - line[a]][op])
    return line[-1]

def draw_b():
    n = rnd.randint(1, 5); gates = lambda m, s=n: [(lambda op, a, b: [op, a, a if op == 3 else b])(rnd.randrange(4), rnd.randrange(s + i), rnd.randrange(s + i)) for i in range(m)]
    a = gates(rnd.randint(0, 6)); how = rnd.choice(['same', 'same', 'de morgan', 'twice not', 'one gate', 'one gate', 'other', 'forward', 'op', 'not two', 'zero', 'kind'])
    b = [list(g) for g in a]
    if how == 'de morgan' and a and a[-1][0] < 2:   # x and y = not (not x or not y)
        op, p, q = b.pop(); m = n + len(b); b += [[3, p, p], [3, q, q], [1 - op, m, m + 1], [3, m + 2, m + 2]]
    if how == 'twice not': m = n + len(b); b += [[3, m - 1, m - 1], [3, m, m]]
    if how == 'one gate' and b: i = rnd.randrange(len(b)); b[i] = gates(i + 1)[-1]
    if how == 'other': b = gates(rnd.randint(0, 6))
    if how == 'forward': b.append([0, 0, n + len(b)])
    if how == 'op': b.append([4, 0, 0])
    if how == 'not two' and n > 1: b.append([3, 0, 1])
    if how == 'zero': return [0, a, b]
    if how == 'kind': return rnd.choice([[n, a], [n, 3, b], [[n], a, b], [n, a, b + [[1, 0]]], [n, a, b + [[0, [], 0]]]])
    return [n, a, b] if rnd.random() < .5 else [n, b, a]

def judge_b(x, said):
    def good(n, g): return type(g) is list and all(type(r) is list and len(r) == 3 and all(type(v) is int for v in r) and r[0] < 4 and max(r[1:]) < n + i and (r[0] != 3 or r[1] == r[2]) for i, r in enumerate(g))
    if len(x) != 3 or type(x[0]) is not int or x[0] == 0 or not good(x[0], x[1]) or not good(x[0], x[2]): return 'refused' if said == 'truth.0(⟨⟩)' else 'WRONG'
    n, a, b = x; bad = [j for j in range(2 ** n) if value(n, a, [j >> i & 1 for i in range(n)]) != value(n, b, [j >> i & 1 for i in range(n)])]
    if not bad: return 'yes' if said == 'circuit.0(⟨⟩)' else 'WRONG'
    m = re.fullmatch(r'circuit\.1\((\d+)\)', said); return 'no, and the input named is one' if m and int(m[1]) in bad else 'WRONG'

# ---- c: the circle with changes. The graph in the question is searched as it stands; no circle, no table.
DIST = {5: {1}, 17: {1, 2, 4, 8}, 43: {1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21}}
SIXTEEN = [(4, 5), (5, 6), (6, 7), (7, 8), (13, 14), (14, 15), (15, 16), (16, 17), (23, 24), (24, 25), (30, 31), (33, 34), (39, 40), (40, 41), (41, 42), (11, 32)]
def circle(p): return [sum(1 << j for j in range(p) if min((i - j) % p, (j - i) % p) in DIST[p]) for i in range(p)]
def flipped(p, edits):
    r = circle(p)
    for u, v in edits: r[u] ^= 1 << v; r[v] ^= 1 << u
    return r

def draw_c():
    p = rnd.choice([5, 17, 43]); pairs = list(combinations(range(p), 2)); full = 2 ** p - 1
    if p == 43: edits = rnd.choice([SIXTEEN, SIXTEEN[1:], [e for e in SIXTEEN if rnd.random() < .9]]); live = full - 1; extra = rnd.randint(0, 2)
    else: edits = []; live = full; extra = rnd.randint(0, 4)
    edits = list(dict.fromkeys(list(edits) + rnd.sample(pairs, extra)))
    if rnd.random() < .5: live &= ~sum(1 << rnd.randrange(p) for _ in range(rnd.randint(1, 3 if p < 43 else 25)))
    rows = flipped(p, edits); edits = [list(e) for e in edits]; how = rnd.choice(['none'] * 6 + ['row', 'twice', 'order', 'out', 'live', 'p', 'short'])
    if how == 'row': rows[rnd.randrange(p)] ^= 1 << rnd.randrange(p)
    if how == 'twice': edits += [[0, 1], [0, 1]]
    if how == 'order': edits.append([3, 2])
    if how == 'out': edits.append([1, p])
    if how == 'live': live += 2 ** p
    if how == 'p': p += 2
    if how == 'short': rows.pop()
    return [p, live, rows, edits]

def spoiler(rows, live, k, red):
    def go(c, k):
        if k == 0: return True
        while c:
            i = (c & -c).bit_length() - 1; c &= c - 1
            if go(c & (rows[i] if red else ~rows[i]), k - 1): return True
        return False
    return go(live, k)

def judge_c(x, said):
    p, live, rows, edits = x
    ok = p in DIST and live < 2 ** p and len(rows) == p and all(u < v < p for u, v in edits) and len({tuple(e) for e in edits}) == len(edits) and rows == flipped(p, edits)
    if not ok: return 'refused' if said == 'truth.0(⟨⟩)' else 'WRONG'
    k = {5: 3, 17: 4, 43: 5}[p]
    m = re.fullmatch(r'ramsey\.([12])\((\d+)\)', said)
    if m:
        s = int(m[2]); t = [i for i in range(p) if s >> i & 1]
        return 'no, and the points named are so' if s & ~live == 0 and len(t) == k and all((rows[i] >> j & 1) == (m[1] == '1') for i, j in combinations(t, 2)) else 'WRONG'
    return 'yes' if said == 'ramsey.0(⟨⟩)' and not spoiler(rows, live, k, True) and not spoiler(rows, live, k, False) else 'WRONG'

# ---- d: the divisor. Judged by Python's own gcd and by the two equations.
def draw_d():
    size = rnd.choice([3, 8, 40]); f = rnd.choice([1, 1, 6, 35]); a, b = f * rnd.randrange(2 ** size), f * rnd.randrange(2 ** size)
    if rnd.random() < .1: a = 0
    if rnd.random() < .1: b = 0
    r, s, t, q = a, b, (1, 0), (0, 1)
    while s: h = r // s; r, s, t, q = s, r - h * s, q, (t[0] - h * q[0], t[1] - h * q[1])
    u, v = t; x = [a, b, r, 0, u, -v] if u >= 0 >= v else [a, b, r, 1, -u, v]
    how = rnd.choice(['none'] * 4 + ['g', 'u', 'v', 's', 's2', 'divisor', 'multiple', 'swap'])
    if how in 'guv': i = {'g': 2, 'u': 4, 'v': 5}[how]; x[i] = max(0, x[i] + rnd.choice([-1, 1]))
    if how == 's': x[3] = 1 - x[3]
    if how == 's2': x[3] = 2
    if how == 'divisor' and r > 1: x[2] = next((r // e for e in (2, 3, 5, 7) if r % e == 0), 1)
    if how == 'multiple': m = rnd.randint(2, 5); x[2] *= m; x[4] *= m; x[5] *= m   # the equation still holds, the division doesn't
    if how == 'swap': x[0], x[1] = x[1], x[0]
    return x

def judge_d(x, said):
    a, b, g, s, u, v = x
    right = (a == b == 0) if g == 0 else a % g == b % g == 0 and ((s == 0 and a * u == b * v + g) or (s == 1 and b * v == a * u + g))
    if right and g != gcd(a, b): return 'the mathematics is wrong'
    return ('yes' if right else 'no') if said == str(int(right)) else 'WRONG'

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('ev'); ap.add_argument('which', choices='abcd'); ap.add_argument('--program'); ap.add_argument('--count', type=int, default=300)
    o = ap.parse_args(); rnd.seed('2026-12-24 ' + o.which)
    t = json.loads(Path(o.program or next((HERE / 'programs').glob(o.which + '-*.json'))).read_text())
    seen = {}
    while len(seen) < o.count: x = globals()['draw_' + o.which](); seen[json.dumps(x)] = x
    xs = list(seen.values()); out = loom.many(o.ev, t, xs); verdicts = Counter()
    for x, r in zip(xs, out):
        v = globals()['judge_' + o.which](x, r[0]); verdicts[v] += 1
        if v == 'WRONG' or v.startswith('the'):
            if verdicts[v] <= 3: print('  ', json.dumps(x)[:300], '->', r[0][:200])
    print(o.which, len(xs), 'different questions:', dict(verdicts), '| most work', max(r[1] for r in out), '| longest record', max(r[4] for r in out), 'bytes')
    sys.exit(any(v == 'WRONG' or v.startswith('the') for v in verdicts))
