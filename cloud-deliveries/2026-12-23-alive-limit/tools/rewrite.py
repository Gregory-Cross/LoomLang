"""rewrite.py [IMAGE] : what each rule for the size of an open call says of pairs of programs with the same result, and of its worst case."""
import sys
sys.dont_write_bytecode = True
from hand import build, T; from alive import Run, big
import e3, cost
O = 'option'; N = {'x': 5, 'one': 1, 'zero': 0, 'e': ['tuple', []]}; K = ('path', 'one', 'call', 'held')
W = lambda n: T(*['x'] * n)
def f(body, pool=N): return build({'f': (['x'], body)}, pool, 'x')
opt = {'v': 3, 'x': ['case', O, 1, 'v'], 'zero': 0}
def rec(w, k, first=False):
    # h(n) = case compare(n,0) of 2(z) => length([n, .., n (w times), h(sub(n,1))]); else 0
    c = ('call', 'f', ('sub', 'n', '#one')); o = ['n'] * w; body = ('length', T(c, *o) if first else T(*o, c))
    return build({'f': (['n'], ('an', ('compare', 'n', '#zero'), 'order', [[2, 'z', body]], '#zero'))}, {**N, 'x': k}, 'x')
five = T('x', 'x', 'x', 'x', 'x')
R = [('x', f('x')), ('let y=x; y', f(('let', 'y', 'x', 'y'))),
     ('let a=[x*5]; let b=x; [a,b]', f(('let', 'a', five, ('let', 'b', 'x', T('a', 'b'))))), ('  the two lets swapped', f(('let', 'b', 'x', ('let', 'a', five, T('a', 'b'))))),
     ('case x of 1(p)=>p; 0(q)=>q', f(('an', 'x', O, [[1, 'p', 'p'], [0, 'q', 'q']]), opt)), ('  0(q)=>[q*200] instead, not taken', f(('an', 'x', O, [[1, 'p', 'p'], [0, 'q', T(*['q'] * 200)]]), opt)),
     ('[[x,x],x]', f(T(T('x', 'x'), 'x'))), ('  the inner tuple by a helper', build({'f': (['x'], T(('call', 'g', 'x'), 'x')), 'g': (['y'], T('y', 'y'))}, N, 'x')),
     ('  a dead helper wide 200 in the program', build({'f': (['x'], T(T('x', 'x'), 'x')), 'g': (['y'], T(*['y'] * 200))}, N, 'x')),
     ('200 reads, one tuple', f(W(200))), ('recursion 20 deep, 50 operands wait', rec(50, 20)), ('  the call written first', rec(50, 20, True))]
def main():
    print('%-42s' % 'program', *['%6s' % k for k in K])
    for n, d in R: print('%-42s' % n, *['%6d' % Run(d, k).run()['peak'] for k in K])
    if len(sys.argv) > 1:
        print('\nresident MB of the real evaluator, against the peaks')
        for w, k in ((1, 100), (1, 200), (1, 400), (50, 100)):
            d = rec(w, k); r = {p: Run(d, p).run()['peak'] for p in K}; print('recursion %5d deep, %3d wait: %4d MB' % (k, w, cost.go(sys.argv[1], e3.start(d), True)[2]), r, flush=True)
if __name__ == '__main__': big(main)
