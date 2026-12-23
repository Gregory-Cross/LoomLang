"""wall.py DIR_0435 IMAGE: the generator checker.py takes any N, but base 2^22 carries only while N*255^2 < 2^22, i.e. N <= 64.
At N = 65 a wrong product, built here with one carry, is accepted. The sizes 64 (their largest) and 65 are both run."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); sys.path.insert(1, sys.argv[1])
import checker as K, ev; from mini import Prog
for n in (64, 65):
    P = K.Program('a4-pair'); P.common(); P.matrix(n); A = [[255]*n for _ in range(n)]; B = [[255]*n for _ in range(n)]
    s = n*255*255; M = 1 << 22; row = [s]*n; carry = 0; out = []
    for x in row: x += carry; out.append(x % M); carry = x // M
    C = [out[:] for _ in range(n)]; bp = [sum(255 << 22*i for i in range(n))]*n
    true = C == [[s]*n for _ in range(n)]; v = None
    if carry: B = [[255]*(n-1) + [0] for _ in range(n)]; bp = [sum(x << 22*i for i, x in enumerate(B[0]))]*n; x = 0; out = []
    if carry:
        c = 0
        for y in [s]*(n-1) + [0]: y += c; out.append(y % M); c = y // M
        C = [out[:] for _ in range(n)]; true = C == [[s]*(n-1) + [0]]*n; assert c == 0
    d = P.document([A, B, C, bp], f'wall{n}', 10**13, 10**11)
    r = Prog(d).run(); c, o, e, t = ev.run(sys.argv[2], d, limit=300)
    print(f'N={n}: largest true entry {s}, base {M}; certificate is the true product: {true}; my reader answers {r}; evaluator exit {c} answers', ev.last(o)['projection'].get('result') if o else e, 'first entries claimed', C[0][:2])
