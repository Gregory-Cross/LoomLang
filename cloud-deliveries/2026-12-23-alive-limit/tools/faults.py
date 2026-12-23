"""faults.py DRAWS : plants one fault at a time in alive.py and counts the starts on which it shows, on the contributor's draws and on 1,000 of gen.py."""
import sys, json, pathlib, multiprocessing
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H)); src = (H / 'alive.py').read_text()
from gen import gen; import alive
F = {
 'frame forgets the parameters': ("return 1 + len(z['params']) + s.r(d, z['root'])", "return 1 + s.r(d, z['root'])"),
 'rule variables not counted in F': ("max(sum(map(pvars, u['patterns'])) + s.r(d, u['body'])", "max(s.r(d, u['body'])"),
 'only the first rule counted in F': ("for u in z['rules'])\n    def event", "for u in z['rules'][:1])\n    def event"),
 'else not counted in F': ("+ ([s.r(d, a[4])] if a[4] is not None else [])", ""),
 'a waiting operand not counted': ("[i + s.r(d, y) for", "[s.r(d, y) for"),
 'rule argument let go at the match': ("if s.keep:", "if False:"),
 'binder kept to the return': ("act.n -= 1; s.drop(i); return r", "act.n -= 1; return r"),
 'frame kept after a return': ("s.R -= room; return r", "return r"),
 'any last call reuses the frame': ("e['site']", "e['site']"),
 'equal formations share a block': (None, None),
 'subject kept through the arm': ("p = s.own(v[3]); s.drop(i); act.n += 1", "p = s.own(v[3]); act.n += 1"),
 'limit checked at >= ': ("ask > s.L", "ask >= s.L"),
 'limit before construction': ("'construction' if s.paid[1] + c > s.d['C'] else 'live' if lim", "'live' if lim else 'construction' if s.paid[1] + c > s.d['C']"),
 'limit before work': ("why = 'work' if", "why = 'live' if lim else 'work' if"),
}
F = {k: v for k, v in F.items() if v[0] and v[0] != v[1]}
def one(a):
    k, path = a; x, y = F[k]; assert src.count(x) == 1, k
    m = {'__name__': 'planted'}; exec(compile(src.replace(x, y), k, 'exec'), m); res = []
    def go():
        for ds in ([json.loads(l) for l in open(path)], G()):
            n = 0
            for d in ds:
                try: n += m['Run'](d).run() != alive.Run(d).run()
                except Exception: n += 1
            res.append(n)
    alive.big(go); return k, res
def G():
    import random
    for i in [*range(800), *range(5000, 5200)]:
        d = gen(i); g = random.Random(i); r = alive.Run(d).run(); w, c = r['paid']; yield d; yield {**d, 'L': r['peak']}; yield {**d, 'W': g.randrange(w + 2), 'C': g.randrange(c + 2), 'L': g.randrange(r['peak'] + 2)}
if __name__ == '__main__':
    print('%-36s %12s %12s' % ('planted fault', 'their 2,000', 'my 3,000'))
    with multiprocessing.Pool(2) as p:
        for k, r in p.imap(one, [(k, sys.argv[1]) for k in F]): print('%-36s %12d %12d' % (k, *r), flush=True)
