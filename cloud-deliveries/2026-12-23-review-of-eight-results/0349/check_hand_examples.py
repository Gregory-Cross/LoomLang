"""Reviewer's check of examples A, B and C in COMPARISON.md of 0349, against the reference evaluator.
Usage: python3 -I check_hand_examples.py EVALUATOR REPO [--fault price|name|order]
Writes nothing. Exit 0 if every check holds, 1 at the first that does not."""
import json, subprocess, sys
EV, REPO = sys.argv[1:3]
FAULT = sys.argv[4] if len(sys.argv) > 4 else None
BASE = json.load(open(REPO + '/compiler/m2/editions/E3/prices/CaseHit-F.json'))
done = 0

def check(label, got, want):
    global done
    if got != want:
        print('BAD', label, 'got', got, 'expected', want)
        sys.exit(1)
    done += 1
    print('ok ', label, got)

def run(name, sites, W, C, pool=None, declarations=()):
    s = json.loads(json.dumps(BASE))
    s.update(start=name, declarations=[list(d) for d in declarations], admissions={'h0': 'two'},
             pool={'e': ['tuple', []], 'none': ['case', 'option', 2, 0, 'e'], 'two': 2, 'three': 3, **(pool or {})},
             grant={'W': W, 'C': C}, selection=['d', 'n0', 1],
             program={'definitions': {'d': {'parameters': ['p'], 'root': 'n0', 'sites': sites}}, 'entry': 'd'})
    s['context']['program'], s['context']['admission_map'] = 'P' + name, 'M' + name
    raw = json.dumps(s, separators=(',', ':'), sort_keys=True, ensure_ascii=False).encode()
    r = subprocess.run([EV, 'E3/' + name, 'linked-exact', 'program', raw.hex()], capture_output=True)
    if r.returncode:
        sys.exit('evaluator exit %d: %s' % (r.returncode, r.stderr.decode()[:300]))
    return r.stdout, [json.loads(x) for x in r.stdout.splitlines()]

def bits(n):
    return max(1, n.bit_length())

def event(rec, occurrence):
    return [x for x in rec if x['kind'] == 'private-event' and x['occurrence'] == occurrence][0]

# A: Add(2,3) by the row add.natural of E3-b.
a = b = 2
m, p = max(a, b), bits(2 * (a + b + 2))
w, c = a + b + (m + 1) + (3 if FAULT == 'price' else 4) * p + 2 * (m + 1), bits(5)
sites = {'n0': ['prim', 'add', ['n1', 'n2']], 'n1': ['local', 'd.p'], 'n2': ['literal', 'three']}
before = 3  # entry, one local read, one literal read: work 1 each
_, r = run('A-funded', sites, before + w, c)
check('A funded: debit of the event', r[-1]['projection']['selected_debit'], [w, c])
check('A funded: result, balance left', (r[-1]['projection']['result'], r[-1]['projection']['available']), (5, [0, 0]))
_, r = run('A-short', sites, before + w - 1, c - 1)
e = event(r, 'n0')
check('A one less on each axis: requested, deficits', (e['requested'], e['deficits']), ([w, c], [1, 1]))
check('A one less: nothing paid, stop on work', (r[-1]['projection']['selected_debit'], r[-1]['projection']['stop']),
      ([0, 0], {'axis': 'work'}))
check('A one less: no hold, no sizing', [f['phase'] for f in e['fragments'] if 'Hold' in f['phase'] or 'Construction' in f['phase']], [])

# B: 5 formed twice at two sites.
two = {'n0': ['tuple', ['x', 'y']], 'x': ['prim', 'add', ['x1', 'x2']], 'x1': ['local', 'd.p'], 'x2': ['literal', 'three'],
       'y': ['prim', 'add', ['y1', 'y2']], 'y1': ['local', 'd.p'], 'y2': ['literal', 'three']}
_, r = run('B', two, 500, 500)
def staged(o):
    f = [f for f in event(r, o)['fragments'] if f['phase'] == 'Stage'][0]
    text = json.dumps(f)
    return ('"interned": true' in text, '["formed", 1]' in text)
check('B first formation: interned, name formed 1', staged('x'), (False, True))
check('B second formation: interned, name formed 1', staged('y'), (FAULT != 'name', True))
check('B both pay the full price', (event(r, 'x')['event_debit'], event(r, 'y')['event_debit']), ([29, 3], [29, 3]))

# C: key order and exact naturals. Choice names are keys of start_context.choices, so the case does arise in E3.
k1, k2 = '\ue000', '\U00010000'
utf16 = sorted([k1, k2], key=lambda s: s.encode('utf-16-be'))
utf8 = sorted([k1, k2], key=lambda s: s.encode('utf-8'))
check('C the two orders differ', utf16 == utf8, False)
big = 9007199254740993
raw, r = run('C', {'n0': ['literal', 'big']}, 50, 5, {'big': big}, [(k1, 1), (k2, 1)])
line = raw.splitlines()[-1].decode() if k1 in raw.splitlines()[-1].decode() else [x.decode() for x in raw.splitlines() if k1 in x.decode()][0]
seen = sorted([k1, k2], key=line.index)
check('C record keeps UTF-8 order', seen == (utf16 if FAULT == 'order' else utf8), True)
check('C binary64 would lose the natural', (r[-1]['projection']['result'], int(float(big)) == big), (big, False))
print(done, 'checks, all hold')
