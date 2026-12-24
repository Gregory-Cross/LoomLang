"""check.py [--faults]: the twins against the Loom evaluator.

For every input: the start document (run.py --prepare, or made here for claims that run.py doesn't offer),
the evaluator's own answer, the answers of both twins (plain and with `record`), every line of their
records computed again, and the records compared with the operations of the Loom program (trace.py).
Then bignum.h alone against Python's numbers. With --faults: one planted fault in each twin, on a copy.
Writes only below ./tmp and ./bin."""
import json, os, random, shutil, subprocess, sys, tempfile
import opcheck, prep, trace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHELF = ROOT + '/full/examples'
TMP, BIN = HERE + '/tmp', HERE + '/bin'
NAME = {'08': '08-prime-proof-tree', '12': '12-irreducible-polynomial', '16': '16-proth-prime',
        '18': '18-sorting-network', '19': '19-primes-below'}
GRANT = {'W': 10 ** 8, 'C': 10 ** 7}

# ---- inputs

def cert(n, g=None, drop=0):
    """a right certificate, or with g one with that g, or without its last `drop` factors"""
    if n == 2:
        return {'leaf': True}
    m, fs, q = n - 1, [], 2
    while m > 1:
        k = 0
        while m % q == 0:
            m //= q; k += 1
        if k: fs.append((q, k))
        q += 1
    if g is None:
        g = next(g for g in range(2, n) if pow(g, n - 1, n) == 1 and all(pow(g, (n - 1) // q, n) != 1 for q, _ in fs))
    return {'g': g, 'factors': [{'q': q, 'k': k, 't': (n - 1) // q, 'proof': cert(q)} for q, k in fs[:len(fs) - drop]]}

def prime(n, c=None): return {'question': {'n': n, 'claim': 'prime'}, 'evidence': {'proof': c or cert(n)}}
def eisen(f, p, s): return {'question': {'coefficients': f, 'claim': 'eisenstein'}, 'evidence': {'prime': p, 'shift': s}}
def mod(f, *rows): return {'question': {'coefficients': f, 'claim': 'mod'},
                           'evidence': {'rows': [{'prime': p, 'factors': fs} for p, fs in rows]}}

def link(xs):
    r = ()
    for x in reversed(xs): r = (x, r)
    return r
def poly(xs): return link([('case', 'zrow', 0, x) if x >= 0 else ('case', 'zrow', 1, -x - 1) for x in xs])
def product(f, a, b): return (poly(f), ('case', 'claim', 0, (poly(a), poly(b))))
def claim(n, j, c): return (n, ('case', 'claim', j, c))

twice = {'g': 2, 'factors': [{'q': 2, 'k': 1, 't': 2, 'proof': {'leaf': True}}] * 2}      # 5 - 1 = 2 * 2, not in rising order
turned = {'g': 3, 'factors': cert(7)['factors'][::-1]}
N5 = [[0, 1], [3, 4], [2, 4], [2, 3], [1, 4], [0, 3], [0, 2], [1, 3], [1, 2]]
N6 = [[1, 2], [4, 5], [0, 2], [3, 5], [0, 1], [3, 4], [2, 5], [0, 3], [1, 4], [2, 4], [1, 3], [2, 3]]
P50 = json.load(open(SHELF + '/16-proth-prime/input-1.json'))['data']

# (data for run.py, or a value for `VALUE`)
class VALUE:
    def __init__(self, v): self.v = v

INPUTS = {
    '08': [prime(2), prime(5), prime(13), prime(31), prime(97), prime(5, twice), prime(7, turned), prime(7, cert(7, 2)),
           prime(7, cert(7, 6)), prime(13, cert(13, 2, 1)), prime(9, {'g': 2, 'factors': [{'q': 2, 'k': 3, 't': 4, 'proof': {'leaf': True}}]}),
           prime(3, {'leaf': True}), prime(7, cert(7, 7)), prime(7, cert(7, 0)), prime(8, cert(7)), prime(1009),
           VALUE(claim(91, 1, (7, 13))), VALUE(claim(91, 1, (13, 7))), VALUE(claim(91, 1, (7, 12))), VALUE(claim(7, 1, (7, 1))),
           VALUE(claim(7, 2, ())), VALUE(claim(7, 2, (1,))), VALUE((7,))],
    '12': [eisen([4, 0, 1], 2, 0), eisen([1, 0, 1], 2, 1), eisen([1, 0, 0, 0, 1], 2, 1), eisen([1, 0, 0, 1, 0, 0, 1], 3, 1),
           eisen([3, -9, 0, 1], 3, 0), eisen([-9, 3, 1], 3, 0), eisen([-2, -4, 6, 1], 2, 0), eisen([11, 0, 1], 11, 0), eisen([2, 0, 1], 2, 2), eisen([-7, 14, 0, -21, 1], 7, 0),
           mod([1, 1, 1], (2, [[1, 1, 1]])), mod([1, 1, 0, 1], (2, [[1, 1, 0, 1]])), mod([1, 0, 1], (2, [[1, 0, 1]])),
           mod([2, 0, 1], (5, [[2, 0, 1]])), mod([-6, 0, 1], (7, [[1, 0, 1]])), mod([1, 0, 1], (2, [[1, 1], [1, 1]])),
           mod([1, 0, 1], (7, [[2, 0, 1]])), mod([1, 0, -7, 3, 1], (2, [[1, 1], [1, 1, 0, 1]])), mod([1, 0, 1], (3, [[1, 0, 1]]), (4, [[1, 0, 1]])),
           mod([1, 1, 1], ), mod([1] + [0] * 7 + [1], (2, [[1, 1]])), mod([1, 1, 0, 0, 1], (2, [[1, 1, 0, 0, 1]])),
           VALUE(product([-2, -1, 1], [1, 1], [-2, 1])), VALUE(product([-2, -1, 1], [1, 1], [2, 1])),
           VALUE(product([15, -8, 1], [-3, 1], [-5, 1])), VALUE(product([-1000000, 0, 1], [1000, 1], [-1000, 1])), VALUE(product([-2, -1, 1], [-2, -1, 1], [1]))],
    '16': [[17, 1, 4, 3], [17, 1, 4, 2], [97, 3, 5, 5], [13, 3, 2, 2], [17, 2, 3, 3], [41, 5, 3, 3], [41, 5, 3, 0], [41, 5, 3, 41], [41, 5, 2, 3],
           [9, 1, 3, 2], [25, 3, 3, 2], [7, 3, 1, 3], [3, 1, 1, 2], [17, 16, 0, 3], [0, 0, 0, 0], P50[:3] + [2], P50[:3] + [7], [P50[0] + 2] + P50[1:], P50[:3] + [P50[0] - 1],
           json.load(open(SHELF + '/16-proth-prime/digits-100.json'))['data']],
    '18': [json.load(open(SHELF + '/18-sorting-network/wires-8.json'))['data'], [5, N5], [6, N6], [6, N6[:-1]], [5, N5[1:]], [5, N5[:-2]], [3, [[0, 1], [1, 2]]], [3, [[1, 2], [0, 1], [1, 2]]],
           [2, []], [1, []], [0, []], [2, [[1, 0]]], [2, [[0, 2]]], [3, [[0, 1], [0, 1, 2]]], [4, [[0, 1], [2, 2]]], [7, N6]],
    '19': [0, 1, 2, 3, 4, 5, 9, 10, 25, 26, 29, 31, 64, 65, 97, 98, 100, 1000, 3000],
}

def starts(p, only=None):
    """yield (label, start document)"""
    for i in '12':
        path, = [x for x in (ROOT + '/shelf/%s-input-%s.start.json' % (NAME[p], i),) if os.path.exists(x)]
        yield 'input-' + i, json.load(open(path))
    base = None
    folder = tempfile.mkdtemp(dir=TMP, prefix='in%s-' % p)
    for k, d in enumerate(INPUTS[p]):
        if isinstance(d, VALUE):
            doc = install(json.load(open(path)), d.v)
        else:
            f = '%s/%d.json' % (folder, k)
            with open(f, 'w') as o: json.dump({'data': d, 'grant': GRANT}, o)
            q = subprocess.run([sys.executable, '-B', SHELF + '/run.py', NAME[p], '--input', f, '--prepare', '--records', '%s/r%d' % (folder, k),
                                '--lock', folder + '/lock'], capture_output=True, text=True)
            made = '%s/r%d/%s-%d.start.json' % (folder, k, NAME[p], k)
            assert q.returncode == 0 and os.path.exists(made), (p, k, q.stdout, q.stderr)
            doc = json.load(open(made))
        yield 'extra-%d' % (k + 1), doc
    shutil.rmtree(folder)

def install(doc, value):
    """put another input into the pool of a start document; equal values must have one name"""
    pool, get = doc['pool'], trace.decode(doc)
    by = {repr(get(k)): k for k in pool}
    def put(v):
        if repr(v) not in by:
            node = v if isinstance(v, int) else ['case', v[1], dict(doc['declarations'])[v[1]], v[2], put(v[3])] if trace.is_case(v) \
                else ['tuple', [put(x) for x in v]]
            by[repr(v)] = name = 'made_%d' % len(pool)
            pool[name] = node
        return by[repr(v)]
    doc['admissions'] = {'input': put(value)}
    doc['grant'] = GRANT
    return doc

# ---- answers

def show(v):
    if isinstance(v, int): return str(v)
    if trace.is_case(v): return '%s.%d(%s)' % (v[1], v[2], show(v[3]))
    return '⟨' + ','.join(map(show, v)) + '⟩'

def evaluator(doc):
    b = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    with subprocess.Popen([ROOT + '/ev/evaluator', doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as q:
        q.stdin.write(b); q.stdin.close()
        last = b''
        for last in q.stdout: pass                # the record may be long: keep only its last line
        assert q.wait() == 0, q.stderr.read()[:500]
    r = json.loads(last)['projection']['result']
    return r if isinstance(r, str) else str(r)

def again(line):
    """is this line of a record right?"""
    op, a, b, *r = line.split()
    a, b = int(a), int(b)
    if op == 'compare': return r == ['less' if a < b else 'equal' if a == b else 'greater']
    if op == 'divmod': return list(map(int, r)) == list(divmod(a, b))
    return int(r[0]) == {'add': lambda: a + b, 'sub': lambda: a - b, 'mul': lambda: a * b, 'shl': lambda: a << b, 'shr': lambda: a >> b,
                         'and': lambda: a & b, 'or': lambda: a | b, 'xor': lambda: a ^ b}[op]()

def twin(cmd, txt, *more):
    try: q = subprocess.run([*cmd, txt, *more], capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired: return ['no end within 30 seconds']
    return q.stdout.splitlines() if q.returncode == 0 and float(q.stderr) >= 0 else ['stopped: ' + (q.stderr.strip().splitlines() or [str(q.returncode)])[-1]]

def build(p, src=HERE, out=BIN):
    subprocess.run(['gcc', '-O2', '-Wall', '-Wextra', '-Werror', '-o', out + '/p' + p, src + '/p%s.c' % p], check=True)

def commands(p, src=HERE, out=BIN):
    return {'Python': [sys.executable, '-B', src + '/p%s.py' % p], 'C': [out + '/p' + p]}

def numbers():
    """bignum.h alone, with limbs that make long division hard"""
    subprocess.run(['gcc', '-O2', '-Wall', '-o', BIN + '/bntest', HERE + '/bntest.c'], check=True)
    rnd = random.Random(1)
    def number(n):
        r = 0
        for _ in range(rnd.randrange(n + 1)): r = r << 32 | rnd.choice([0, 1, 2, 2 ** 31, 2 ** 31 - 1, 2 ** 32 - 1, 2 ** 32 - 2, rnd.getrandbits(32), rnd.getrandbits(32)])
        return r
    ask, want = [], []
    for k in range(60000):
        op = opcheck.OPS[k % 10]
        a, b = number(12), number(8)
        if k % 7 == 0: b = a + rnd.randrange(3)
        if op == 'divmod' and k % 3 == 0 and b: a = b * number(6) + rnd.choice([0, b - 1, b // 2])
        if op in ('shl', 'shr'): b = rnd.randrange(400)
        ask.append('%s %d %d\n' % (op, a, b))
        want.append('%d %d' % ((a // b, a % b) if b else (0, a)) if op == 'divmod' else str((a > b) - (a < b) + 1) if op == 'compare' else str(trace.prim(op, a, b)))
    got = subprocess.run([BIN + '/bntest'], input=''.join(ask), capture_output=True, text=True).stdout.splitlines()
    return got == want, len(want)

FAULTS = {      # program: (Python: old, new), (C: old, new)
    '08': (('if q > prev:', 'if q >= prev:'), ('if (EQ(F(power)(g, r->t, n), 1)) return 0;', '(void)F(power)(g, r->t, n);')),
    '12': (('        return 0\n    return p - r', '        return 0\n    return r'), ('if (LE(step, t.r))', 'if (LT(step, t.r))')),
    '16': (('((k & 1) == 1)', '((k & 1) <= 1)'), ('if (odd) F(mmul)(r, r, a, n);', 'if (odd) F(mmul)(r, r, &a2, n);')),
    '18': (('(mask ^ b)', 'b'), ('lo = ADD(lo, half);', 'lo = ADD(lo, 1);')),
    '19': (('q = p + 1', 'q = p + 2'), ('if (!LT(sq, n)) return;', 'if (!LT(ADD(sq, p), n)) return;')),
}

def main():
    os.makedirs(TMP, exist_ok=True); os.makedirs(BIN, exist_ok=True)
    good = True
    ok, n = numbers()
    good &= ok
    print('bignum.h against Python:', n, 'operations,', 'all right' if ok else 'WRONG')
    cases = {}
    for p in sys.argv[1:] and [a for a in sys.argv[1:] if a[0] != '-'] or NAME:
        build(p)
        cases[p] = []
        tally = {}
        for label, doc in starts(p):
            truth = evaluator(doc)
            value, events = trace.trace(doc)
            txt = '%s/%s-%s.txt' % (TMP, p, label)
            with open(txt, 'w') as f: f.write(prep.text(doc))
            cases[p].append((label, txt, truth))
            tally[truth] = tally.get(truth, 0) + 1
            loom = opcheck.lines(events, opcheck.flag_sites(p, doc))
            wrong = [] if show(value) == truth else ['the interpreter says ' + show(value)]
            for who, cmd in commands(p).items():
                a = twin(cmd, txt, '2')
                if a != [truth]: wrong.append('%s says %s' % (who, a[-1:]))
                b = twin(cmd, txt, '1', 'record')
                if b[-1:] != [truth]: wrong.append('%s with record says %s' % (who, b[-1:]))
                if not all(map(again, b[:-1])): wrong.append(who + ' has a wrong line in its record')
                if b[:-1] != loom: wrong.append(who + ' has other operations than Loom')
            good &= not wrong
            if wrong: print('  ', p, label, 'evaluator:', truth, '|', '; '.join(wrong))
        print(p, len(cases[p]), 'inputs; answers of the evaluator:', ', '.join('%s x%d' % x for x in tally.items()))
    print('both twins of every program agree everywhere' if good else 'DIFFERENCES')
    if '--faults' in sys.argv:
        noticed = 0
        for p in cases:
            for k, who in enumerate(('Python', 'C')):
                old, new = FAULTS[p][k]
                d = tempfile.mkdtemp(dir=TMP, prefix='fault-')
                for f in ('twin.py', 'twin.h', 'bignum.h', 'p%s.py' % p, 'p%s.c' % p): shutil.copy(HERE + '/' + f, d)
                f = d + '/p%s.%s' % (p, 'py' if who == 'Python' else 'c')
                s = open(f, encoding='utf-8').read()
                assert s.count(old) == 1, (p, who, old)
                open(f, 'w', encoding='utf-8').write(s.replace(old, new))
                if who == 'C': build(p, d, d)
                bad = [(l, truth, twin(commands(p, d, d)[who], txt, '1')) for l, txt, truth in cases[p]]
                bad = [(l, t, a[-1] if a else '') for l, t, a in bad if a != [t]]
                noticed += bool(bad)
                print('fault in', p, who + ':', repr(old.strip()), '->', repr(new.strip()), '|',
                      'noticed on %d inputs, first %s: %s instead of %s' % (len(bad), bad[0][0], bad[0][2], bad[0][1]) if bad else 'NOT NOTICED')
                shutil.rmtree(d)
        print(noticed, 'of', 2 * len(cases), 'planted faults noticed')
        good &= noticed == 2 * len(cases)
    return not good

if __name__ == '__main__':
    sys.exit(main())
