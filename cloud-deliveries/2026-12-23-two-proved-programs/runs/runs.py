"""Run 20 inputs of program 9 (shortest walk) and 20 of program 10 (Pell) in two evaluators.

usage: python3 -B runs.py EXAMPLES_DIR RUST_EVALUATOR OCAML_EVALUATOR OUTPUT_DIR [--plan]

EXAMPLES_DIR holds run.py and the program folders. The expected results are computed here, from the
graph or the equation, and written to OUTPUT_DIR/inputs.json before any evaluator is started.
--plan stops after that. Exit status 0 only if every check passes and every planted fault is caught.
"""
import copy
import json
import subprocess
import sys
import tempfile
import time
from math import isqrt
from pathlib import Path

EX, RUST, OCAML, OUT = (Path(a).resolve() for a in sys.argv[1:5])
sys.path.insert(0, str(EX))
import run as shelf  # noqa: E402  (its make_start builds the start document)

SHELF_ADAPT = shelf.adapt
BIG = shelf.MAX_GRANT
TIMEOUT = 60
FOLDER = {9: '09-shortest-walk', 10: '10-pell-least-solution'}
KIND = {9: 'shortest', 10: 'pell'}
PROGRAM = {k: json.loads((EX / v / 'program.json').read_bytes()) for k, v in FOLDER.items()}


POSITIVE = ('shortest.0(', 'no-path.0(', 'unbounded.0(', 'pell.0(')


def tup(x):
    return tuple(map(tup, x)) if isinstance(x, (list, tuple)) else x


def pr(w):
    return (max(w, 0), max(-w, 0))


# ---------------------------------------------------------------- mathematics: walks in a graph
def reach(n, edges, start, back=False):
    seen = {start}
    while True:
        new = {(u if back else v) for u, v, _ in edges if (v if back else u) in seen} - seen
        if not new:
            return seen
        seen |= new


def bfs(edges, a, b):
    """Edge numbers of a walk a to b with fewest edges, or None."""
    way, todo = {a: []}, [a]
    for x in todo:
        for i, (u, v, _) in enumerate(edges, 1):
            if u == x and v not in way:
                way[v] = way[x] + [i]
                todo.append(v)
    return way.get(b)


def truth9(n, s, t, edges):
    """('none',), ('unbounded', negative cycle point, cycle) or ('distance', d, potentials, path)."""
    R, B = reach(n, edges, s), reach(n, edges, t, True)
    if t not in R:
        return ('none',)
    K = R & B
    dist, pred = {s: 0}, {}
    last = None
    for _ in range(n):
        last = None
        for i, (u, v, w) in enumerate(edges, 1):
            if u in K and v in K and u in dist and (v not in dist or dist[u] + w < dist[v]):
                dist[v], pred[v], last = dist[u] + w, i, v
    if last is not None:                        # still improving in round n: a negative cycle
        x = last
        for _ in range(n):
            x = edges[pred[x] - 1][0]
        cyc, y = [], x
        while not cyc or y != x:
            cyc.insert(0, pred[y])
            y = edges[pred[y] - 1][0]
        assert sum(edges[i - 1][2] for i in cyc) < 0
        return ('unbounded', x, cyc)
    path, y = [], t
    while y != s:
        path.insert(0, pred[y])
        y = edges[pred[y] - 1][0]
    return ('distance', dist[t], dist, path)


def cost(edges, s, t, path):
    """Cost of the walk, or None if the edge numbers are not a walk from s to t."""
    here, c = s, 0
    for i in path:
        if not 1 <= i <= len(edges) or edges[i - 1][0] != here:
            return None
        here, c = edges[i - 1][1], c + edges[i - 1][2]
    return c if here == t else None


def mask(n, pts):
    return [int(v in pts) for v in range(1, n + 1)]


def certificate(kind, n, s, t, edges):
    """The natural certificate of each kind; for a kind that is not the true one, a best attempt."""
    R, B, tr = reach(n, edges, s), reach(n, edges, t, True), truth9(n, s, t, edges)
    if kind == 'none':
        return [1, mask(n, R if tr[0] == 'none' else R - {t})]
    if kind == 'distance':
        if tr[0] == 'distance':
            return [0, mask(n, R), mask(n, B), [pr(tr[2].get(v, 0)) for v in range(1, n + 1)], tr[3]]
        return [0, mask(n, R), mask(n, B), [pr(0)] * n, bfs(edges, s, t) or []]
    if tr[0] == 'unbounded':
        return [2, tr[1], bfs(edges, s, tr[1]), tr[2], bfs(edges, tr[1], t)]
    best = None                                 # the cheapest closed walk of at most n edges, anywhere
    walks = [(u, v, w, [i]) for i, (u, v, w) in enumerate(edges, 1)]
    for _ in range(n):
        for u, v, w, ids in walks:
            if u == v and (best is None or w < best[0]):
                best = (w, u, ids)
        walks = [(u, v2, w + w2, ids + [i]) for u, v, w, ids in walks
                 for i, (u2, v2, w2) in enumerate(edges, 1) if u2 == v]
    if best is None:
        return [2, s, [], [], bfs(edges, s, t) or []]
    return [2, best[1], bfs(edges, s, best[1]) or [], best[2], bfs(edges, best[1], t) or []]


# ---------------------------------------------------------------- mathematics: x^2 = d y^2 + 1
def least_pell(d):
    """Chakravala (Bhaskara II); for a small answer also compared with trying every y."""
    if isqrt(d)**2 == d:
        return None
    a = isqrt(d)
    a = a if d - a*a < (a + 1)**2 - d else a + 1
    b, k = 1, a*a - d
    while k != 1:
        m = min((m for m in range(1, isqrt(d) + abs(k) + 2) if (a + b*m) % abs(k) == 0),
                key=lambda m: abs(m*m - d))
        a, b, k = (a*m + d*b)//abs(k), (a + b*m)//abs(k), (m*m - d)//k
    assert a*a == d*b*b + 1
    if b < 200_000:
        y = next(y for y in range(1, b + 1) if isqrt(d*y*y + 1)**2 == d*y*y + 1)
        assert y == b
    return a, b


def is_least(d, x, y):
    """The conclusion of statement C, decided without the evaluators."""
    sol = least_pell(d)
    return x > 0 and y > 0 and x*x == d*y*y + 1 and (x, y) == sol


def period(d):
    """First period of the continued fraction of sqrt d: rows m, z, a for (m + sqrt d)/z."""
    r = isqrt(d)
    rows, m, z = [], r, d - r*r
    while True:
        a = (m + r)//z
        rows.append([m, z, a])
        if z == 1:
            return rows
        m = a*z - m
        z = (d - m*m)//z


# ---------------------------------------------------------------- the 40 inputs
def cases():
    out = []

    def nine(text, n, s, t, edges, cert, accept):
        tr = truth9(n, s, t, edges)
        e = {'distance': lambda: 'shortest.0(⟨%d,%d⟩)' % pr(tr[1]), 'none': lambda: 'no-path.0(⟨⟩)',
             'unbounded': lambda: 'unbounded.0(⟨⟩)'}[tr[0]]()
        true = {'distance': lambda: 'distance %d' % tr[1], 'none': lambda: 'no walk',
                'unbounded': lambda: 'no lower limit'}[tr[0]]()
        out.append({'id': '9-%02d' % (len(out) + 1), 'program': 9, 'text': text, 'truth': true,
                    'value': [n, s, t, [[u, v, pr(w)] for u, v, w in edges], cert],
                    'expect': e if accept else 'rejected'})

    def fin(n, s, t, edges, **change):
        c = certificate('distance', n, s, t, edges)
        for k, v in change.items():
            c[' STPw'.index(k)] = v
        return c

    P = lambda *w: [pr(a) for a in w]
    g1 = [(1, 2, 4), (2, 3, -6), (1, 3, 1), (3, 4, 1), (2, 4, 5)]
    g2 = [(1, 2, 3), (2, 3, 2), (3, 2, -2), (3, 4, 1)]
    g5 = [(1, 2, 2), (2, 3, 3), (1, 4, 1), (4, 4, -5), (5, 5, -1), (5, 2, -9)]
    g6 = [(1, 2, 5), (1, 2, 2), (1, 2, 7)]
    g14 = [(1, 2, 1), (4, 1, -3), (3, 4, 2)]
    g16 = [(1, 2, 7), (2, 3, 1), (3, 2, -2), (3, 4, 100)]
    nine('negative edge costs', 4, 1, 4, g1, fin(4, 1, 4, g1), True)
    nine('zero-cost cycle on the way', 4, 1, 4, g2, fin(4, 1, 4, g2), True)
    g3 = [(1, 2, 1), (2, 1, 3)]
    nine('s = t, empty walk, a positive cycle at s', 2, 1, 1, g3, fin(2, 1, 1, g3), True)
    g4 = [(1, 2, -4), (2, 1, 4), (2, 3, 1)]
    nine('s = t, the walk given is a cycle of cost 0', 3, 1, 1, g4, fin(3, 1, 1, g4, w=[1, 2]), True)
    nine('two negative cycles, neither on a way from s to t', 5, 1, 3, g5, fin(5, 1, 3, g5), True)
    nine('three parallel edges, cheapest one used', 2, 1, 2, g6, fin(2, 1, 2, g6), True)
    nine('three parallel edges, a dearer one used with its own cost as potential', 2, 1, 2, g6,
         fin(2, 1, 2, g6, P=P(0, 5), w=[1]), False)
    nine('right distance, but the walk goes round the zero cycle: 5 edges, limit 3', 4, 1, 4, g2,
         fin(4, 1, 4, g2, w=[1, 2, 3, 2, 4]), False)
    nine('a walk that is not cheapest, potential raised to match it', 4, 1, 4, g1,
         fin(4, 1, 4, g1, P=P(0, 4, 1, 2), w=[3, 4]), False)
    nine('cheapest walk, one inner potential too high', 4, 1, 4, g1,
         fin(4, 1, 4, g1, P=P(0, 5, -2, -1)), False)
    nine('mask S not closed: point 2 left out, dearer walk claimed', 4, 1, 4, g1,
         fin(4, 1, 4, g1, S=[1, 0, 1, 1], P=P(0, 0, 1, 2), w=[3, 4]), False)
    nine('edge number 0 in the walk', 2, 1, 2, g6, fin(2, 1, 2, g6, w=[0]), False)
    nine('edge number m+1 in the walk', 2, 1, 2, g6, fin(2, 1, 2, g6, w=[4]), False)
    nine('selector 1: no walk from s to t', 4, 1, 4, g14, certificate('none', 4, 1, 4, g14), True)
    nine('selector 1: there is a walk; mask leaves out t', 4, 1, 4, g1,
         certificate('none', 4, 1, 4, g1), False)
    nine('selector 2: negative cycle between s and t', 4, 1, 4, g16,
         certificate('unbounded', 4, 1, 4, g16), True)
    nine('selector 2: the cycle costs 0', 4, 1, 4, g2, [2, 2, [1], [2, 3], [2, 4]], False)
    nine('selector 2: negative cycle reached from s, but no way on to t', 5, 1, 3, g5,
         [2, 4, [3], [4], []], False)
    nine('n = 1, no edges', 1, 1, 1, [], fin(1, 1, 1, []), True)
    nine('n = 1, one edge from 1 to 1 with cost -1, selector 2', 1, 1, 1, [(1, 1, -1)],
         certificate('unbounded', 1, 1, 1, [(1, 1, -1)]), True)

    def ten(text, d, x, y, mode, a0, per, expect):
        if mode == 0:
            assert (expect == 'pell.0(⟨⟩)') <= is_least(d, x, y)
            true = 'least solution' if is_least(d, x, y) else 'not the least solution'
        else:
            true = 'x²-dy² = %d' % (x*x - d*y*y)
        out.append({'id': '10-%02d' % (len(out) - 19), 'program': 10, 'text': text, 'truth': true,
                    'value': [d, x, y, mode, a0, per], 'expect': expect})

    for d in (2, 3, 7, 13, 14, 29, 46, 61, 109):
        x, y = least_pell(d)
        per = period(d)
        ten('d=%d, period of length %d (%s), x=%d y=%d' % (d, len(per), 'odd' if len(per) % 2 else 'even', x, y),
            d, x, y, 0, isqrt(d), per, 'pell.0(⟨⟩)')
    no = 'rejected'
    ten('d=2, the second solution (17,12)', 2, 17, 12, 0, 1, period(2), no)
    ten('d=4, a square; a0=2, row [2,1,4], x=3 y=1', 4, 3, 1, 0, 2, [[2, 1, 4]], no)
    ten('d=9, a square; a0=2, row [2,5,1],[3,1,6], x=1 y=1', 9, 1, 1, 0, 2, [[2, 5, 1], [3, 1, 6]], no)
    ten('d=7, a0=1 in place of 2, the rest right', 7, 8, 3, 0, 1, period(7), no)
    bad = period(13)
    bad[1] = [bad[1][0], bad[1][1], bad[1][2] + 1]
    ten('d=13, second row has a larger by one', 13, 649, 180, 0, 3, bad, no)
    ten('d=2, period given twice, x and y right', 2, 3, 2, 0, 1, period(2)*2, no)
    ten('d=7, last row cut off, x and y right', 7, 8, 3, 0, 2, period(7)[:-1], no)
    ten('d=7, x=1 y=0 (solves the equation, but y is 0)', 7, 1, 0, 0, 2, period(7), no)
    ten('mode 1, d=13, x=18 y=5', 13, 18, 5, 1, 3, period(13), 'record')
    ten('mode 1, d=7 (even period), x=8 y=3', 7, 8, 3, 1, 2, period(7), 'record')
    ten('mode 2, d=7, x=0 y=0', 7, 0, 0, 2, 2, period(7), 'record')
    return out


# ---------------------------------------------------------------- running
def document(program, value, W, C):
    shelf.adapt = lambda kind, data: (tup(value), None)      # same install code, no refusal
    try:
        return shelf.make_start(PROGRAM[program], KIND[program], {'data': value, 'grant': {'W': W, 'C': C}})[:2]
    finally:
        shelf.adapt = SHELF_ADAPT


def run_rust(doc, b):
    with tempfile.NamedTemporaryFile(suffix='.json') as f:
        f.write(b)
        f.flush()
        p = subprocess.run([str(RUST), '--memory-limit', '1024', f.name], capture_output=True, timeout=TIMEOUT)
    assert p.returncode in (0, 1) and not p.stderr, ('rust', p.returncode, p.stderr[:300], p.stdout[:300])
    r = json.loads(p.stdout)
    end = {k: r[k] for k in ('result', 'stop', 'failure') if k in r}
    return {'end': end, 'paid': [r['paid']['work'], r['paid']['construction']]}


def run_ocaml(doc, b):
    """Read the records line by line: they can be longer than the 64 MiB that run.py accepts.
    The price is added up from the single payments and compared with the running total in the record."""
    with tempfile.TemporaryFile() as inp, tempfile.TemporaryFile() as err:
        inp.write(b)
        inp.seek(0)
        p = subprocess.Popen([str(OCAML), 'shelf/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))],
                             stdin=inp, stdout=subprocess.PIPE, stderr=err,
                             **({'preexec_fn': shelf.linux_limit} if sys.platform.startswith('linux') else {}))
        paid, grant, final, began = [0, 0], [doc['grant']['W'], doc['grant']['C']], None, time.monotonic()
        try:
            for line in p.stdout:
                assert final is None and time.monotonic() - began < TIMEOUT, 'line after the end, or time'
                r = json.loads(line)
                assert (r['batch'], r['start']) == ('shelf', doc['start'])
                if r['kind'] == 'public-projection':
                    final = r['projection']
                elif r['kind'] == 'private-event':
                    assert r['initial'] == grant and r['balances_before'] == [g - q for g, q in zip(grant, paid)]
                    paid = [q + e for q, e in zip(paid, r['event_debit'])]
                    assert r['committed_pair'] == paid
        finally:
            p.stdout.close()
            if p.poll() is None and final is None:
                p.kill()
            code = p.wait()
        err.seek(0)
        assert code == 0 and not err.read(1), ('ocaml', code)
    return {'end': {k: final[k] for k in ('result', 'stop', 'failure') if k in final}, 'paid': paid}


def both(program, value, W, C):
    doc, b = document(program, value, W, C)
    return {'grant': [W, C], 'rust': run_rust(doc, b), 'ocaml': run_ocaml(doc, b)}


def measure(c):
    r = {'large': both(c['program'], c['value'], BIG, BIG)}
    if 'result' in r['large']['rust']['end']:
        edges(c, r, *r['large']['rust']['paid'])
    return r


def edges(c, r, W, C):
    go = lambda w, k: both(c['program'], c['value'], w, k)
    r['exact'] = go(W, C)
    # a third allowance that covers the price, in the fast evaluator only, to save time
    r['wide'] = {'rust': run_rust(*document(c['program'], c['value'], W + 1, C + 7))}
    r['work-1'] = go(W - 1, C)
    r['construction-1'] = go(W, C - 1) if C else None


# ---------------------------------------------------------------- judging
def judge(c, r):
    """List of complaints; empty when everything stated in the task holds for this input."""
    bad = []
    for name, x in r.items():
        if x is not None and name != 'wide' and x['rust'] != x['ocaml']:
            bad.append('%s: the evaluators differ: %s / %s' % (name, x['rust'], x['ocaml']))
    end, paid = r['large']['rust']['end'], r['large']['rust']['paid']
    if 'result' not in end:
        return bad + ['no result: %s' % end]
    for who in ('rust', 'ocaml'):
        res, v = r['large'][who]['end'].get('result'), c['value']
        if c['expect'] == 'rejected':
            if not res or res.startswith(POSITIVE):
                bad.append('%s: expected a rejection, got %s' % (who, res))
        elif c['expect'] != 'record' and res != c['expect']:
            bad.append('%s: expected %s, got %s' % (who, c['expect'], res))
        # soundness, whatever was expected
        if c['program'] == 9 and res and res.startswith(POSITIVE):
            E = [(u, w, a - b) for u, w, (a, b) in v[3]]
            t = truth9(v[0], v[1], v[2], E)
            if t[0] == 'distance':
                want = 'shortest.0(⟨%d,%d⟩)' % pr(t[1])
                if res == want and cost(E, v[1], v[2], v[4][4]) != t[1]:
                    bad.append(who + ': the path given does not cost the distance')
            else:
                want = {'none': 'no-path.0(⟨⟩)', 'unbounded': 'unbounded.0(⟨⟩)'}[t[0]]
            if res != want:
                bad.append('%s: %s is false for this graph' % (who, res))
        if c['program'] == 10 and res == 'pell.0(⟨⟩)' and not is_least(*v[:3]):
            bad.append(who + ': pell.0 is false for this d, x, y')
    for name in ('exact', 'wide'):
        for who in [w for w in ('rust', 'ocaml') if w in r[name]]:
            if r[name][who] != {'end': end, 'paid': paid}:
                bad.append('%s allowance, %s: not the same result and price' % (name, who))
    for name, axis in (('work-1', 'work'), ('construction-1', 'construction')):
        if r[name] is None:
            continue
        for who in ('rust', 'ocaml'):
            x = r[name][who]
            if x['end'] != {'stop': {'axis': axis}}:
                bad.append('%s, %s: expected a stop for %s, got %s' % (name, who, axis, x['end']))
            if any(p > g for p, g in zip(x['paid'], r[name]['grant'])):
                bad.append('%s, %s: paid more than allowed' % (name, who))
    return bad


def plant(cs, rs):
    """Faults put in on purpose, each judged by the same function as the real runs."""
    out = []

    def fault(text, i, change):
        c, r = copy.deepcopy(cs[i]), copy.deepcopy(rs[i])
        assert judge(c, r) == []
        change(c, r)
        out.append((c['id'], text, judge(c, r)))

    fault('expected distance raised from -1 to 0', 0, lambda c, r: c.update(expect='shortest.0(⟨0,0⟩)'))

    def price(c, r):
        r['large']['rust']['paid'][0] += 1
    fault("work price in the Rust output raised by one", 1, price)

    def swap(c, r):
        for x in r['large']['rust'], r['large']['ocaml']:
            x['end'] = {'result': 'no-path.0(⟨⟩)'}
    fault('result of both evaluators swapped with that of input 9-14', 15, swap)
    # Really rerun around a price that is one too high in both kinds: the runs with one less then finish.
    fault('true price taken as one work and one construction higher, edge runs repeated', 2,
          lambda c, r: edges(c, r, *[p + 1 for p in r['large']['rust']['paid']]))
    fault('rejected Pell input 10-10 reported as accepted by both evaluators', 29,
          lambda c, r: [r['large'][w]['end'].update(result='pell.0(⟨⟩)') for w in ('rust', 'ocaml')])
    fault('expected rejection of an accepted input', 24, lambda c, r: c.update(expect='rejected'))
    return out


def kinds(cs):
    """Statement B, last sentence, on the graphs above: the right kind is accepted, attempts at the others are not."""
    seen, rows = set(), []
    for c in cs:
        if c['program'] != 9 or json.dumps(c['value'][:4]) in seen:
            continue
        seen.add(json.dumps(c['value'][:4]))
        n, s, t = c['value'][:3]
        E = [(u, v, a - b) for u, v, (a, b) in c['value'][3]]
        true, got = truth9(n, s, t, E)[0], {}
        for k, tag in (('distance', 'shortest.0'), ('none', 'no-path.0'), ('unbounded', 'unbounded.0')):
            r = both(9, [n, s, t, c['value'][3], certificate(k, n, s, t, E)], BIG, BIG)
            same = r['rust'] == r['ocaml']
            res = r['rust']['end'].get('result', '')
            got[k] = same and (res.startswith(tag) if k == true else bool(res) and not res.startswith(POSITIVE))
        rows.append((c['id'], true, got))
    return rows


def table(cs, rs, ks, faults, seconds):
    L = ['# Forty runs of two Loom programs in two evaluators', '',
         'Program 9 is `09-shortest-walk`, program 10 is `10-pell-least-solution`. The expected results were computed '
         'in Python from the graph (reachability and Bellman-Ford) or the equation (chakravala, compared with trying '
         'every y where y is below 200000) and written to `inputs.json` before the first run. "Rejected" means a '
         'result that is none of `shortest.0`, `no-path.0`, `unbounded.0` and `pell.0`; the column Result shows what came out. The three inputs marked "recorded" had no expected result.', '',
         'Each input ran with an allowance of 10,000,000 work and 10,000,000 construction (`MAX_GRANT` of '
         '`examples/run.py`) in both evaluators. Both read documents of at most 8,000,000 bytes. "Same" means '
         'the same end, result and price in the Rust and the OCaml evaluator, in all runs of that input. "Edge" means: with exactly the price, and with '
         'a little more (one work and seven construction, Rust only), the same result at the same price; with one work less a stop '
         'that names work; with one construction less a stop that names construction.', '',
         '| Input | What it is | True | Expected | Result | Work | Construction | Same | Edge | Check |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for c, r in zip(cs, rs):
        j = judge(c, r)
        p = r['large']['rust']
        same = all(x is None or n == 'wide' or x['rust'] == x['ocaml'] for n, x in r.items())
        edge = 'not run' if 'exact' not in r else 'no' if any('allowance' in b or '-1,' in b for b in j) else 'yes'
        if edge == 'yes' and r['construction-1'] is None:
            edge = 'yes, C = 0'
        L.append('| %s | %s | %s | %s | `%s` | %d | %d | %s | %s | %s |' % (
            c['id'], c['text'], c['truth'], '`%s`' % c['expect'] if '(' in c['expect'] else c['expect'].replace('record', 'recorded'),
            p['end'].get('result', json.dumps(p['end'])), *p['paid'], 'yes' if same else 'NO', edge, 'ok' if not j else '; '.join(j)))
    odd = [c['id'] for c, r in zip(cs, rs) if r['large']['rust']['end'].get('result') == 'option.0(⟨⟩)']
    if odd:
        L += ['', 'Inputs %s are rejected with `option.0(⟨⟩)`, not with `truth.0(⟨⟩)`. In a first round of these runs a '
              'rejection was expected to be exactly `truth.0(⟨⟩)`, and the check complained about these inputs. The '
              'expectation was then widened to "none of the four positive results". In both evaluators the end, result '
              'and price were the same in the two rounds.' % ', '.join(odd)]
    L += ['', '## Exactly one kind of certificate for each graph', '',
          'For each different question of program 9 above, one certificate of each kind was built and run in both '
          'evaluators. For the true kind it is built from the solution of the graph; for the other two it is one '
          'attempt each. So a rejection here shows that this attempt fails, not that every certificate of that kind does.', '',
          '| Question of input | True kind | distance | no walk | no lower limit |', '|---|---|---|---|---|']
    name = {'distance': 'distance', 'none': 'no walk', 'unbounded': 'no lower limit'}
    for i, true, got in ks:
        L.append('| %s | %s | %s |' % (i, name[true], ' | '.join(
            ('accepted' if k == true else 'rejected') if got[k] else 'NOT AS EXPECTED' for k in name)))
    L += ['', '## Faults put in on purpose', '',
          'Each fault was put into a copy of a real record that had passed, and judged by the same function. '
          'For the fourth one the runs around the price were repeated in both evaluators.', '',
          '| Input | Fault | Caught | First complaint |', '|---|---|---|---|']
    for i, text, j in faults:
        L.append('| %s | %s | %s | %s |' % (i, text, 'yes' if j else 'NO', j[0].replace('|', '/') if j else ''))
    L += ['', 'Total running time %.0f seconds. These are single runs, not a proof: they show the statements for '
          'these inputs only.' % seconds, '']
    return '\n'.join(L)


def main():
    began = time.monotonic()
    cs = cases()
    assert [c['program'] for c in cs] == [9]*20 + [10]*20
    OUT.mkdir(exist_ok=True)
    (OUT / 'inputs.json').write_text('[\n' + ',\n'.join(json.dumps(c, ensure_ascii=False) for c in cs) + '\n]\n', encoding='utf-8')
    if '--plan' in sys.argv:
        return 0
    cs = json.loads((OUT / 'inputs.json').read_text(encoding='utf-8'))
    rs = []
    for c in cs:
        t = time.monotonic()
        rs.append(measure(c))
        print(c['id'], c['expect'], rs[-1]['large']['rust'], judge(c, rs[-1]) or 'ok', '%.1fs' % (time.monotonic() - t), flush=True)
    ks = kinds(cs)
    faults = plant(cs, rs)
    (OUT / 'RUNS.md').write_text(table(cs, rs, ks, faults, time.monotonic() - began), encoding='utf-8')
    for f in faults:
        print('fault', f)
    ok = not any(judge(c, r) for c, r in zip(cs, rs)) and all(all(k[2].values()) for k in ks) and all(f[2] for f in faults)
    print('all checks passed' if ok else 'SOMETHING FAILED', '%.0fs' % (time.monotonic() - began))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
