"""The programs of 01-hand.md in the page's format; checks the frozen numbers and prints the other rules beside them."""
import json, sys, pathlib
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from alive import Run, big
def build(defs, pool, arg, entry='f'):
    out = {}
    for n, z in defs.items():
        k = [0]; sites = {}
        def e(x):
            k[0] += 1; s = 's%d' % k[0]
            if isinstance(x, str): sites[s] = ['literal', x[1:]] if x[0] == '#' else ['local', x]; return s
            t = x[0]
            if t == 'let': sites[s] = [t, x[1], e(x[2]), e(x[3])]
            elif t == 'an': sites[s] = ['analysis', e(x[1]), x[2], [[c, b, e(y)] for c, b, y in x[3]], e(x[4]) if len(x) > 4 and x[4] else None]
            elif t == 'tuple': sites[s] = [t, [e(y) for y in x[1:]]]
            elif t == 'case': sites[s] = [t, x[1], x[2], e(x[3])]
            elif t in ('add', 'sub', 'compare'): sites[s] = ['prim', t, [e(x[1]), e(x[2])]]
            elif t == 'call': sites[s] = [t, x[1], [e(y) for y in x[2:]]]
            elif t == 'length': sites[s] = [t, e(x[1])]
            elif t == 'get': sites[s] = [t, e(x[1]), e(x[2])]
            return s
        params, body = z
        out[n] = {'params': params, 'sites': sites}
        if isinstance(body, list): out[n]['rules'] = [{'patterns': p, 'body': e(b)} for p, b in body]
        else: out[n]['root'] = e(body)
    return {'id': 'x', 'W': 10**6, 'C': 10**6, 'L': None, 'pool': pool, 'defs': out, 'entry': entry, 'arg': arg}
T = lambda *a: ('tuple',) + a
O = 'option'
two = {'e': ['tuple', []], 'n': ['case', O, 0, 'e'], 'o': ['case', O, 1, 'n'], 'x': ['case', O, 1, 'o']}
N = lambda n: {'x': n, 'zero': 0, 'one': 1, 'seven': 7}
def nest(k, base='n'):
    p = {'e': ['tuple', []], 'n': ['case', O, 0, 'e'], 'zero': 0, 'one': 1}; last = 'n'
    for i in range(k): p['o%d' % i] = ['case', O, 1, last]; last = 'o%d' % i
    return p, last
acc = lambda step: ('an', 'n', O, [[1, 'p', ('call', 'g', 'p', step)], [0, 'q', 'a']])
P = {
 'P1': build({'f': (['n'], ('an', 'n', O, [[1, 'p', ('call', 'b', 'p')], [0, 'q', 'n']])), 'b': (['n'], ('an', 'n', O, [[1, 'p', ('call', 'f', 'p')], [0, 'q', 'n']]))}, two, 'x'),
 'P2': build({'f': (['x'], ('let', 't', T('x', 'x'), T('t', 't')))}, N(2), 'x'),
 'P3': build({'f': (['x'], ('let', 'a', T('x', 'x', 'x'), ('let', 'b', '#seven', T('x'))))}, N(1), 'x'),
 'P4': build({'f': (['x'], T(('call', 'g', 'x'), ('call', 'g', 'x'))), 'g': (['y'], ('add', 'y', '#one'))}, N(3), 'x'),
 'P5': build({'f': (['x'], ('call', 'g', 'x', T())), 'g': (['n', 'a'], acc(T('a')))}, two, 'x'),
 'P6': build({'f': (['x'], ('call', 'g', 'x', '#zero')), 'g': (['n', 'a'], acc(('add', 'a', '#one')))}, {**two, 'zero': 0, 'one': 1}, 'x'),
 'P7': build({'f': (['n'], ('an', 'n', O, [[1, 'p', T(('call', 'f', 'p'))], [0, 'q', T()]]))}, two, 'x'),
 'P8': build({'f': (['x'], ('an', ('an', 'x', O, [[1, 'p', ('case', O, 1, T('p'))], [0, 'q', ('case', O, 0, 'q')]]), O, [[1, 'y', T('y', 'y')], [0, 'z', 'z']]))}, {'v': 5, 'x': ['case', O, 1, 'v']}, 'x'),
 'P9': build({'f': (['x'], ('call', 'r', ('case', O, 1, T('x')))), 'r': (['h'], [([['case', O, 1, ['var', 'y']]], T('y')), ([['var', 'z']], 'z')])}, N(2), 'x'),
 'P10': build({'f': (['x'], T(T('x'), ('call', 'r', T('x', 'x')))), 'r': (['h'], [([['case', O, 1, ['var', 'y']]], 'y')])}, N(2), 'x'),
 'P11': build({'f': (['x'], T(*['x'] * 8))}, N(2), 'x'),
 'P12': build({'f': (['x'], ('an', 'x', O, [[1, 'p', 'p'], [0, 'q', T(*['q'] * 8)]]))}, {'v': 3, 'x': ['case', O, 1, 'v']}, 'x'),
 'P13': build({'f': (['x'], ('get', T(T('x'), 'x'), '#zero'))}, N(2), 'x'),
}
# name: (asks at entry, calls and formations, live at the end with the frame gone, peak)
HAND = {'P1': ([4, 8, 12], 0, 12), 'P2': ([5, 8, 11], 6, 11), 'P3': ([5, 9, 11], 2, 11), 'P4': ([4, 8, 11, 11, 14, 13], 9, 14),
 'P5': ([4, 5, 11, 13, 15], 5, 15), 'P6': ([4, 11, 12, 14], 2, 14), 'P7': ([4, 8, 12, 13, 11, 9], 5, 13), 'P8': ([5, 7, 9, 10], 5, 10),
 'P9': ([3, 5, 7, 11, 13], 4, 13), 'P10': ([5, 7, 10, 14], None, 14), 'P11': ([10, 19], 9, 19), 'P12': ([11], 0, 11), 'P13': ([4, 6, 9], 2, 9)}
def main():
    bad = 0
    print('%-4s %5s %5s %5s %5s   hand' % ('', 'path', 'one', 'call', 'held'))
    for n, d in P.items():
        r = Run(d); o = r.run(); asks = [e['V'] + e['R'] + e['g'] for e in o['events'] if e['g']]
        end = r.endV if o['outcome'] == 'return' else None
        ok = (asks, end, o['peak']) == HAND[n]; bad += not ok
        print('%-4s %5d %5d %5d %5d   %s' % (n, *[Run(d, p).run()['peak'] for p in ('path', 'one', 'call', 'held')], 'agrees' if ok else 'DIFFERS %s %s' % ((asks, end, o['peak']), HAND[n])))
    r = Run(P['P9'], keep_args=False).run(); print('P9 with the argument let go at the match:', r['peak'], '(with F still counting it)')
    print('differences', bad)
if __name__ == '__main__': big(main)
