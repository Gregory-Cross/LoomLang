"""opcheck.py: are the operations of the twins those of the Loom program?
For input-1 and input-2 of each program:
1. the interpreter in trace.py is checked against the evaluator's record: same events at the same sites, same order;
2. its list of (operation, operands, result) is compared, in order, with the record of each twin.
Loom writes a truth value as 0 or 1 and then compares it with 1. A twin branches at once. Those
comparisons ("flag tests") are the only ones left out, and they are counted."""
import collections, glob, json, os, subprocess, sys
import prep, trace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TMP = HERE + '/tmp'
OPS = 'add sub mul divmod shl shr and or xor compare'.split()
FLAG = {'16': {'and'}, '18': {'eq', 'lt', 'valid'},
        '12': {'q_nat_eq', 'q_order_eq', 'q_isint', 'q_isnat'} | {'f_' + x for x in
               'valid monic eq prime eisenlower eisen nlist_eq resvalid nz enum digits irdegrees irred factorsok '
               'rowok rowsok subset allallow exclude mod bridge'.split()}}

def flag_sites(p, doc):
    """compare(X, one) where X is itself a truth value: the call of a yes/no definition, or in 16 an `and` of such."""
    r = set()
    for name, d in doc['program']['definitions'].items():
        for s, e in d['sites'].items():
            if e[:2] == ['prim', 'compare'] and d['sites'][e[2][1]] == ['literal', 'one']:
                x = d['sites'][e[2][0]]
                if x[0] == 'call' and x[1] in FLAG.get(p, ()) or p == '16' and x[:2] == ['prim', 'and'] and name in ('gate', 'check'):
                    r.add(name + '.' + s)
    return r

def lines(events, skip):
    out = []
    for ev, args, r, at in events:
        if ev in OPS and at not in skip:
            res = ('less', 'equal', 'greater')[r[2]] if ev == 'compare' else '%d %d' % r if ev == 'divmod' else str(r)
            out.append('%s %d %d %s' % (ev, args[0], args[1], res))
    return out

def evaluate(path):
    b = open(path, 'rb').read()
    d = json.loads(b)
    q = subprocess.run([ROOT + '/ev/evaluator', d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(b))],
                       input=b, capture_output=True)
    assert q.returncode == 0, q.stderr[:300]
    return d, q.stdout.decode()

def main():
    good = True
    for p in ('08', '12', '16', '18', '19'):
        for i in '12':
            path, = [f for f in glob.glob(ROOT + '/shelf/%s-*input-%s.start.json' % (p, i)) if 'edition-3' not in f]
            doc, rec = evaluate(path)
            want = []
            for l in rec.splitlines():
                e = json.loads(l)
                if e.get('event') and e['event'] != 'entry':
                    want.append((e['event'], e['site']))
            _, events = trace.trace(doc)
            same = want == [(e[0], e[3]) for e in events]
            skip = flag_sites(p, doc)
            loom = lines(events, skip)
            flags = sum(e[3] in skip for e in events)
            txt = TMP + '/op-%s-%s.txt' % (p, i)
            with open(txt, 'w') as f:
                f.write(prep.text(doc))
            print(p, 'input-' + i, 'interpreter = record:', same, '|', len(want), 'paid events,',
                  sum(e[0] in OPS for e in want), 'arithmetic, of these', flags, 'flag tests')
            good &= same
            for cmd in (['python3', '-B', HERE + '/p%s.py' % p], [HERE + '/bin/p' + p]):
                if not os.path.exists(cmd[-1]): continue
                got = subprocess.run(cmd + [txt, '1', 'record'], capture_output=True, text=True, check=True).stdout.splitlines()[:-1]
                eq = got == loom
                good &= eq
                print('   ', os.path.basename(cmd[-1]), 'writes', len(got), 'lines, the same operations, operands, results and order:', eq,
                      dict(collections.Counter(l.split()[0] for l in got)) if i == '1' else '')
                if not eq:
                    k = next((k for k, (a, b) in enumerate(zip(got, loom)) if a != b), min(len(got), len(loom)))
                    print('      first difference at line', k + 1, got[k:k + 2], loom[k:k + 2])
    print('ALL THE SAME' if good else 'DIFFERENCE')
    return not good

if __name__ == '__main__':
    sys.exit(main())
