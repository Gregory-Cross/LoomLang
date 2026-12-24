"""The starts: each kind of event with each stop and each lack, and the neighbouring events.

python3 -B tools/starts.py  writes starts.jsonl and expected.tsv, records from hand.py."""
import json, hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

POOL = {'one': 1, 'two': 2, 'three': 3, 'five': 5, 'six': 6, 'seven': 7, 'twelve': 12, 'thirteen': 13, 'hundred': 100, 'long': 1000, 'zero': 0,
        't': ['tuple', ['five', 'six']], 'e': ['tuple', []], 'a0': ['case', 'a', 2, 0, 'five']}
op = lambda o, x, y: (['prim', o, ['n1', 'n2']], [x, y])
# row: (site n0, labels of the literals n1, n2, .., rules of f if any)
ROWS = {
 'literal': (['literal', 'five'], []), 'local': (['local', 'd.p'], []),
 'call.plain': (['call', 'f', ['n1']], ['five']), 'call.fits': (['call', 'f', ['n1']], ['a0']), 'call.unmatched': (['call', 'f', ['n1']], ['a0']),
 'tuple': (['tuple', ['n1', 'n2']], ['five', 'zero']), 'tuple.empty': (['tuple', []], []), 'case': (['case', 'a', 1, 'n1'], ['five']),
 'length.tuple': (['length', 'n1'], ['t']), 'length.wrong': (['length', 'n1'], ['five']),
 'get.inside': (['get', 'n1', 'n2'], ['t', 'one']), 'get.outside': (['get', 'n1', 'n2'], ['t', 'two']),
 'get.wrong': (['get', 'n1', 'n2'], ['five', 'two']), 'get.wrong-index': (['get', 'n1', 'n2'], ['t', 'a0']),
 'compare.same': op('compare', 'five', 'six'), 'compare.different': op('compare', 'five', 'one'), 'compare.wrong': op('compare', 'five', 't'),
 'add': op('add', 'three', 'one'), 'add.wrong': op('add', 'three', 't'), 'sub': op('sub', 'five', 'one'), 'sub.wrong': op('sub', 'a0', 'one'),
 'mul': op('mul', 'three', 'three'), 'mul.wrong': op('mul', 't', 'three'),
 'divmod.funded': op('divmod', 'thirteen', 'three'), 'divmod.short': op('divmod', 'one', 'two'), 'divmod.zero': op('divmod', 'seven', 'zero'), 'divmod.wrong': op('divmod', 't', 'zero'),
 'shl': op('shl', 'three', 'two'), 'shl.zero': op('shl', 'zero', 'long'), 'shl.certified': op('shl', 'one', 'long'), 'shl.wrong': op('shl', 't', 'long'),
 'shr.near': op('shr', 'twelve', 'one'), 'shr.far': op('shr', 'five', 'hundred'), 'shr.wrong': op('shr', 'five', 't'),
 'and': op('and', 'thirteen', 'six'), 'and.wrong': op('and', 'a0', 'six'), 'or': op('or', 'five', 'six'), 'or.wrong': op('or', 'five', 'a0'),
 'xor': op('xor', 'five', 'six'), 'xor.wrong': op('xor', 't', 't')}
# w and c of the row, worked out by hand with table E3-b and table E4-b
PRICE = {'entry': (1, 0), 'literal': (1, 0), 'local': (1, 0), 'call.plain': (1, 0), 'call.fits': (1, 0), 'call.unmatched': (1, 0),
 'tuple': (7, 3), 'tuple.empty': (1, 1), 'case': (5, 2), 'length.tuple': (3, 2), 'length.wrong': (4, 0), 'get.inside': (3, 0), 'get.outside': (4, 0),
 'get.wrong': (6, 0), 'get.wrong-index': (3, 0), 'compare.same': (36, 2), 'compare.different': (24, 2), 'compare.wrong': (5, 0),
 'add': (28, 3), 'add.wrong': (4, 0), 'sub': (31, 3), 'sub.wrong': (3, 0), 'mul': (56, 4), 'mul.wrong': (4, 0), 'divmod.funded': (85, 7), 'divmod.short': (45, 5),
 'divmod.zero': (8, 3), 'divmod.wrong': (3, 0), 'shl': (32, 4), 'shl.zero': (25, 1), 'shl.certified': (None, None), 'shl.wrong': (12, 0),
 'shr.near': (30, 3), 'shr.far': (28, 1), 'shr.wrong': (5, 0), 'and': (34, 3), 'and.wrong': (5, 0), 'or': (33, 3), 'or.wrong': (5, 0), 'xor': (33, 2), 'xor.wrong': (3, 0)}
STOPS = {'': None, 'Q': 'before-quote', 'H': 'hold', 'M': 'commit'}

def doc(name, sites, W, C, at=None, after=None, more=None, select='n0', declare=True, pool=None):
    defs = {'d': {'parameters': ['p'], 'root': 'n0', 'sites': sites}, **(more or {})}
    sch = 'no-external-interruption' if not after else {'selection': ['d', at, 1], 'after': after, 'cause': 'planned'}
    return {'batch': 'two', 'start': name, 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a4-pair'},
            'export': 'b', 'program': 'P', 'schedule': sch, 'scope': 'serial-root'}, 'pool': pool or POOL, 'admissions': {'h': 'five'}, 'offered': ['h'], 'builtin_pool': [],
            'grant': {'W': W, 'C': C}, 'declarations': [['a', 2]], 'program': {'entry': 'd', 'definitions': defs}, 'selection': ['d', select, 1]}
PLAIN = {'parameters': ['q'], 'root': 'r', 'sites': {'r': ['local', 'f.q']}}
FITS = {'parameters': ['q'], 'rules': [{'patterns': [['con', 'a', 0, [['var', 'x']]]], 'body': 'r'}], 'sites': {'r': ['local', 'f.r0.x']}}
NOFIT = {'parameters': ['q'], 'rules': [{'patterns': [['con', 'a', 1, [['var', 'x']]]], 'body': 'r'}], 'sites': {'r': ['local', 'f.r0.x']}}
MORE = {'call.plain': {'f': PLAIN}, 'call.fits': {'f': FITS}, 'call.unmatched': {'f': NOFIT}}

def grid():
    for row, (w, c) in PRICE.items():
        site, lits = ROWS.get(row, (['local', 'd.p'], []))
        sites = {'n0': site, **{'n%d' % i: ['literal', l] for i, l in enumerate(lits, 1)}}
        before = 0 if row == 'entry' else 1 + len(lits); at = 'entry' if row == 'entry' else 'n0'
        for lack in ('', 'W', 'C', 'WC'):
            if row == 'shl.certified':                                 # never without W; C = 2000 is above every c
                if 'W' not in lack: continue
                W, C = before + 3, 0 if 'C' in lack else 2000
            else:
                if 'C' in lack and c == 0: continue
                W, C = before + w - ('W' in lack), c - ('C' in lack)
                if not lack and row in ('call.plain', 'call.fits'): W += 1  # the read in the body
                if not lack and row == 'entry': W += 1
            for q, after in STOPS.items():
                yield doc('.'.join(x for x in (row.replace('.', '-'), q, lack.lower()) if x), sites, W, C, at, after, MORE.get(row), at)

def near():
    lit = lambda l: ['literal', l]
    T = {'n0': ['tuple', ['n1']], 'n1': lit('five')}
    yield doc('next-M-then-lack', T, 2, 0, 'n1', 'commit')
    yield doc('next-M-alone', T, 9, 9, 'n1', 'commit')
    yield doc('next-lack-alone', T, 2, 0)
    yield doc('operand-lack-then-Q', T, 1, 0, 'n0', 'before-quote')
    yield doc('operand-funded-then-Q', T, 2, 0, 'n0', 'before-quote')
    A = {'n0': ['prim', 'add', ['n1', 'n2']], 'n1': ['call', 'f', ['n3']], 'n2': lit('one'), 'n3': lit('a0')}
    for q, a in STOPS.items(): yield doc('operand-unmatched' + (q and '-' + q), A, 40, 9, 'n0', a, {'f': NOFIT})
    B = {'n0': ['call', 'f', ['n1']], 'n1': lit('five')}
    yield doc('call-M-body-lack', B, 3, 0, 'n0', 'commit', {'f': PLAIN})
    yield doc('call-body-lack', B, 3, 0, None, None, {'f': PLAIN})
    O = {'n0': ['case_of', 'n1', 'a', [[0, 'n4'], [1, 'n5']], None], 'n4': ['local', 'd.n0.b0'], 'n5': ['local', 'd.n0.b1']}
    S = {**O, 'n1': lit('a0')}
    for lack, W in (('', 3), ('-lack', 1)):
        for q, a in STOPS.items(): yield doc('subject-read' + (q and '-' + q) + lack, S, W, 0, 'n1', a, select='n1')
    for kind, F in (('fits', {**FITS, 'sites': {'r': ['literal', 'a0']}}), ('unmatched', NOFIT)):
        R = {**O, 'n1': ['call', 'f', ['n2']], 'n2': lit('a0')}
        for lack, W in (('', 5), ('-lack', 2)):
            for q, a in STOPS.items(): yield doc('subject-call-' + kind + (q and '-' + q) + lack, R, W, 0, 'n1', a, {'f': F}, select='n1')

def everything(): return list(grid()) + list(near())
line = lambda d: json.dumps(d, separators=(',', ':'), ensure_ascii=False) + '\n'
if __name__ == '__main__':
    ds = everything(); names = [d['start'] for d in ds]; assert len(set(names)) == len(names)
    for d in ds:                                                    # the hand prices against the writer
        r = d['start'].split('.')
        if len(r) == 1 and r[0].replace('-', '.', 1) in PRICE:
            e = [x for x in map(json.loads, hand.record(d, 'ordinary').splitlines()) if x['kind'] == 'private-event' and x['occurrence'] in ('n0', 'entry')]
            assert e[-1]['requested'] == list(PRICE[r[0].replace('-', '.', 1)]), r
    with open(HERE + '/starts.jsonl', 'w', encoding='utf-8', newline='\n') as f: f.writelines(map(line, ds))
    with open(HERE + '/expected.tsv', 'w', encoding='utf-8', newline='\n') as f:
        f.write('start\tends by\tphases of the last event\trequested\tdeficits\tsettled\tSHA-256 ordinary\tSHA-256 linked-exact\n')
        for d in ds:
            r = {o: hand.record(d, o) for o in ('ordinary', 'linked-exact')}
            ls = [json.loads(x) for x in r['ordinary'].splitlines()]; e = [x for x in ls if x['kind'] == 'private-event'][-1]; p = ls[-1]['projection']
            how = p['stop'] if 'stop' in p else {k: p[k] for k in ('result', 'failure') if k in p}
            f.write('\t'.join([d['start'], json.dumps(how, ensure_ascii=False), ','.join(x['phase'] for x in e['fragments']) or '-',
                json.dumps(e['requested']), json.dumps(e['deficits']), json.dumps(e['settled'])] + [hashlib.sha256(r[o].encode()).hexdigest() for o in r]) + '\n')
    print(len(ds), 'starts')
