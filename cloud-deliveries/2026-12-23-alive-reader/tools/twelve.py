"""python3 twelve.py IMAGE PROFILE : the twelve programs, second counting and image side by side."""
import sys; sys.dont_write_bytecode = True
from note import program, document; from count import count, show; from image import same
S = lambda v: ('#', 'option', 1, v)
T = [("main(x) = f(x) + f(f(x))\nf(y) = y+1", 3),
 ("main(x) = <p(x), let t = p(x) in q(t), q(p(x))>\np(a) = <a,a>\nq(b) = len(b)", 5),
 ("main(x) = sw(x)[k(x)]\nsw(p) = <p[1],p[0]>\nk(p) = case cmp(p[0],p[1]) of order {0(l) -> 0} else 1", (6, 9)),
 ("main(x) = twice(add, twice(add, f(x)))\nf(y) = y+1", 0),
 ("main(x) = <x+1, case wrap(x) of option {1(b) -> <g(b),b>} else 0>\nwrap(y) = opt.1(<y,y>)\ng(p) = len(p)", 4),
 ("main(x) = <x+x, un(<x>, opt.0(<>))>\nun(opt.1(v), w) = v\nun(a, opt.1(u)) = u", 1),
 ("main(x) = go(x,<>)\ngo(opt.1(v), acc) = go(v, <v, len(acc)>)\ngo(z, acc) = acc", S(S(0))),
 ("main(x) = sum(x)\nsum(n) = case cmp(n,0) of order {1(e) -> 0} else n + sum(n-1)", 3),
 ("main(x) = let a = <x+1, len(x)> in let b = a[0] in <b, a[5], twice(add,a), x-b>", 6),
 ("main(x) = f(x,x)\nf(n,k) = let d = n-1 in case cmp(d,0) of order {1(e) -> <d,k>} else f(d, k+d)", 3),
 ("main(x) = k3(<x>, let u = x+x in k3(x,u,u), k3(<x,x>, x, <>))\nk3(a,b,c) = <b, id(c)>\nid(z) = z", 1),
 ("main(x) = ev(opt.1(opt.1(x)))\nev(opt.1(v)) = od(v)\nev(z) = truth.1(z)\nod(opt.1(v)) = ev(v)\nod(z) = truth.0(z)", 0)]
if __name__ == '__main__':
    for n, (text, x) in enumerate(T, 1):
        for L in [10**6] + ([11] if n == 10 else []):
            d = document(program(text), x, {'W': 10**6, 'C': 10**6, 'L': L}, sys.argv[2]); m = count(d); i, off = same(d, sys.argv[1], m)
            print(n, 'largest', m.largest, 'image', i.get('largest'), m.end, show(m.result) if m.result else '⟨args⟩ ' + ' '.join(map(show, m.args)) if m.args else m.checks[-1], 'DIFFER ' + str(off) + i.get('why', '') if off else 'same')
            print('  ', ' · '.join('%d+%d+%d=%d' % (v, k, g, v + k + g) for _, v, k, g, _ in i.get('checks', [])))
            if i.get('blocks'): print('   blocks', i['blocks'], i['roots'])
