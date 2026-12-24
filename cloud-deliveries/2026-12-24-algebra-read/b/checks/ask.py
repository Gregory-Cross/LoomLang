"""My own questions to programs of the kind of shelf 12. ask.py TREE EVALUATOR PROGRAM.json [PROFILE]
Every line of Q was written, with its answer, before anything ran. (2, no): a yes of kind 2 from a program that takes any prime and any degree, else no;
these two pairs were written later, before the mended program ran."""
import json, sys
from pathlib import Path
from types import SimpleNamespace

def setup(tree, ev):
    sys.path.insert(0, str(Path(tree) / 'examples')); import run; run.MAX_STDOUT = 1 << 30; run.TIME = 120      # run.py itself stops at 64 MiB and 30 s
    ev = Path(ev); a = SimpleNamespace(evaluator=ev, sha256=run.sha(ev.read_bytes()), lock=Path('/tmp/wb-ask.lock'))
    def ask(prog, value, profile, W=10**9, C=10**9):
        run.adapt = lambda kind, data: (value, None)
        doc, b, _ = run.make_start(prog, 'raw', {'data': 0, 'grant': {'W': W, 'C': C}}, profile)
        out, err, rc, caps, sec = run.acquire(a.evaluator, a.sha256, a.lock, doc, b)
        if rc or caps or err: return ('NO RUN', caps or err[:200] or rc), None, sec
        end, paid, _ = run.observe(out, doc)
        k, v = next(iter(end.items()))
        return (k, v if k == 'result' else ''), paid, sec
    return run, ask

chain = lambda xs: () if not xs else (xs[0], chain(xs[1:]))
z = lambda i: ('case', 'zrow', 0, i) if i >= 0 else ('case', 'zrow', 1, -i - 1)
poly = lambda f: chain([z(i) for i in f])
claim = lambda j, c: ('case', 'claim', j, c)
P = lambda g, h: claim(0, (poly(g), poly(h)))                       # a product
E = lambda p, s: claim(1, (p, s))                                   # Eisenstein
M = lambda *rows: claim(2, chain([(p, chain([chain(q) for q in qs])) for p, *qs in rows]))      # modulo primes
no = ('0', 'option.0(⟨⟩)')
Q = [  # name, f, evidence, answer: 0, 1, 2 a yes of that kind; no: anything that isn't a yes
 ('x - 3, degree 1', [-3, 1], M((2, [1, 1])), 2),
 ('x, degree 1', [0, 1], M((7, [0, 1])), 2),
 ('x - 6, Eisenstein at degree 1', [-6, 1], E(2, 0), 1),
 ('golden ratio', [-1, -1, 1], M((2, [1, 1, 1])), 2),
 ('doubling the cube, x^3 - 2', [-2, 0, 0, 1], E(2, 0), 1),
 ('trisecting 60 degrees, x^3 - 3x - 1', [-1, -3, 0, 1], M((2, [1, 1, 0, 1])), 2),
 ('heptagon, x^3 + x^2 - 2x - 1', [-1, -2, 1, 1], M((2, [1, 0, 1, 1])), 2),
 ('fifth roots of 1, shift', [1]*5, E(5, 1), 1),
 ('seventh roots of 1, shift', [1]*7, E(7, 1), 1),
 ('fifth roots of 1, modulo 2', [1]*5, M((2, [1]*5)), 2),
 ('x^4 + 1, shift', [1, 0, 0, 0, 1], E(2, 1), 1),
 ('sqrt(1+sqrt 2), shift', [-1, 0, -2, 0, 1], E(2, 1), 1),
 ('x^5 - x - 1, no formula with roots', [-1, -1, 0, 0, 0, 1], M((3, [2, 2, 0, 0, 0, 1])), 2),
 ('x^5 - x - 1, by two primes', [-1, -1, 0, 0, 0, 1], M((2, [1, 1, 1], [1, 0, 1, 1]), (3, [2, 2, 0, 0, 0, 1])), 2),
 ('x^5 - 4x + 2', [2, -4, 0, 0, 0, 1], E(2, 0), 1),
 ('x^4 + 3x^3 - 7x^2 + 1, two primes needed', [1, 0, -7, 3, 1], M((2, [1, 1], [1, 1, 0, 1]), (3, [1, 0, 1], [1, 0, 1])), 2),
 ('x^3 + 10^30 x + 6', [6, 10**30, 0, 1], E(2, 0), 1),
 ('x^2 + 1 mod 3, last degree 2', [1, 0, 1], M((3, [1, 0, 1])), 2),
 ('x^3 - x + 1 mod 3', [1, -1, 0, 1], M((3, [1, 2, 0, 1])), 2),
 ('x^2 - 1 splits', [-1, 0, 1], P([-1, 1], [1, 1]), 0),
 ('x^4 + 4 splits though it has no root', [4, 0, 0, 0, 1], P([2, -2, 1], [2, 2, 1]), 0),
 ('x^4 + x^2 + 1 splits', [1, 0, 1, 0, 1], P([1, 1, 1], [1, -1, 1]), 0),
 ('x^6 - 1 = (x^3-1)(x^3+1)', [-1, 0, 0, 0, 0, 0, 1], P([-1, 0, 0, 1], [1, 0, 0, 1]), 0),
 ('x^9 - 1, above degree 6', [-1] + [0]*8 + [1], P([-1, 1], [1]*9), 0),
 ('x^2 = x times x', [0, 0, 1], P([0, 1], [0, 1]), 0),
 ('(x - 10^20)(x + 10^20)', [-10**40, 0, 1], P([-10**20, 1], [10**20, 1]), 0),
 ('true, no evidence: x^4 - 10x^2 + 1, mod 3', [1, 0, -10, 0, 1], M((3, [1, 0, 1], [1, 0, 1])), no),
 ('true, no evidence: the same, 2, 3, 5, 7', [1, 0, -10, 0, 1], M((2, *[[1, 1]]*4), (3, [1, 0, 1], [1, 0, 1]), (5, [2, 0, 1], [3, 0, 1]), (7, [6, 1, 1], [6, 6, 1])), no),
 ('true, degree 7: x^7 - x - 1 mod 2', [-1, -1, 0, 0, 0, 0, 0, 1], M((2, [1, 1, 0, 0, 0, 0, 0, 1])), (2, no)),
 ('true, prime 11: x^2 + 11', [11, 0, 1], E(11, 0), (1, no)),
 # wrong evidence; behind the name what a careless check would do
 ('W p = 4 for x^2 - 4 = (x-2)(x+2)', [-4, 0, 1], E(4, 0), no),
 ('W p = 9 for x^2 - 9', [-9, 0, 1], E(9, 0), no),
 ('W p = 6 for x^2 + 12x + 6 (true)', [6, 12, 1], E(6, 0), no),
 ('W p = 1', [-1, 0, 1], E(1, 0), no),
 ('W p = 0', [0, 0, 1], E(0, 0), no),
 ('W 4 divides the constant', [4, 0, 1], E(2, 0), no),
 ('W shift 2', [6, -2, 1], E(2, 2), no),
 ('W mod 4', [-1, 0, 1], M((4, [3, 0, 1])), no),
 ('W mod 1', [-1, 0, 1], M((1, [0, 0, 1])), no),
 ('W the part x^2 - 1 can be split mod 3', [-1, 0, 1], M((3, [2, 0, 1])), no),
 ('W a part missing', [-1, 0, 1], M((3, [1, 1])), no),
 ('W product of the parts is another polynomial', [1, 0, 1], M((3, [2, 1, 1])), no),
 ('W a coefficient 3 modulo 3', [1, 0, 1], M((3, [1, 3, 1])), no),
 ('W no rows', [-1, 0, 1], M(), no),
 ('W a row without parts', [-1, 0, 1], M((2,)), no),
 ('W degree 2 stays possible', [1, 0, 1, 0, 1], M((2, [1, 1, 1], [1, 1, 1])), no),
 ('W 2x^2 + 3x + 1, last coefficient 2, mod 2', [1, 3, 2], M((2, [1, 1])), no),
 ('W the constant 1', [1], M((2, [1])), no),
 ('W the constant 5, Eisenstein', [5], E(5, 0), no),
 ('W the zero polynomial', [], P([], [0, 1]), no),
 ('W a zero at the end', [2, 0, 1, 0], E(2, 0), no),
 ('W a factor 1', [2, 0, 1], P([1], [2, 0, 1]), no),
 ('W factors that end in -1 (right, refused)', [-1, 0, 1], P([-1, -1], [1, -1]), no),
 ('W wrong product', [2, 0, 1], P([1, 1], [2, 1]), no),
 ('W product right, factor with a zero at its end', [-1, 0, 1], P([-1, 1, 0], [1, 1]), no),
]
rawpairs = [  # wrong shapes: no yes
 ('S f is a number', 5, E(2, 0)), ('S f is a flat tuple', (z(2), z(0), z(1)), E(2, 0)), ('S f holds bare numbers', chain([2, 0, 1]), E(2, 0)),
 ('S p is a tuple', poly([2, 0, 1]), claim(1, ((), 0))), ('S three fields', poly([2, 0, 1]), claim(1, (2, 0, 0))), ('S evidence is a number', poly([2, 0, 1]), 2),
 ('S another choice', poly([2, 0, 1]), ('case', 'answer', 1, ())), ('S a row is a number', poly([2, 0, 1]), claim(2, (2, ()))),
 ('S product of one', poly([-1, 0, 1]), claim(0, (poly([-1, 0, 1]),))), ('S rows not a chain', poly([1, 0, 1]), claim(2, ((3, chain([chain([1, 0, 1])])),)))]

if __name__ == '__main__':
    tree, ev, prog = sys.argv[1:4]; profile = sys.argv[4] if len(sys.argv) > 4 else 'a4-pair'
    run, ask = setup(tree, ev); t = json.loads(Path(prog).read_text()); bad = 0; narrow = 'f_nodiv' not in t['program']['definitions']
    print(len([q for q in Q if q[0][0:2] != 'W ']), 'questions,', len([q for q in Q if q[0][0:2] == 'W ']), 'wrong pieces of evidence,', len(rawpairs), 'wrong shapes')
    rows = [(n, (poly(f), c), a if a is no or type(a) is int else a[narrow]) for n, f, c, a in Q] + [(n, (f, c), no) for n, f, c in rawpairs] + [('S the input is a number', 7, no), ('S three fields in the input', (poly([2, 0, 1]), E(2, 0), 0), no)]
    for name, v, want in rows:
        (kind, got), paid, sec = ask(t, v, profile)
        good = kind == 'result' and (str(got) in no if want is no else got == f'answer.{want}(⟨⟩)')
        bad += not good
        print('ok   ' if good else 'WRONG', name, '|', kind, got, paid, f'{sec:.1f}s')
    print(f'{len(rows)-bad} of {len(rows)} as written before'); sys.exit(bad > 0)
