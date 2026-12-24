"""Planted faults for drawn.py: one entry or operation of a program is changed; the same 300 questions must show it.
usage: plant.py EVALUATOR a|b|c|d"""
import copy, json, subprocess, sys, tempfile
from pathlib import Path
import drawn

def sites(d, op): return [s for s, v in d['sites'].items() if v[0] == 'prim' and v[1] == op]
def change(t, f): u = copy.deepcopy(t); f(u, u['program']['definitions']); return u
def lit(u, n):
    for k, v in u['pool'].items():
        if v == n: return k
    u['pool']['z%d' % n] = n; return 'z%d' % n
def other(u, d, name, old, new):       # the first literal `old` of a definition becomes `new`
    for s, v in d[name]['sites'].items():
        if v[0] == 'literal' and u['pool'][v[1]] == old: d[name]['sites'][s] = ['literal', lit(u, new)]; return
    raise SystemExit('nothing to change')
def swap_op(d, name, old, new, which=0): d[name]['sites'][sites(d[name], old)[which]][1] = new
FAULTS = {
 'a': {'the points may stand in any order': lambda u, d: d['cliquePairs']['sites'].__setitem__('s21', ['call', 'neverLess', d['cliquePairs']['sites']['s21'][2]]) or d.__setitem__('neverLess', {**copy.deepcopy(d['ltResult']), 'sites': {'yes': ['literal', lit(u, 1)], 'no': ['literal', lit(u, 1)]}}),
       'the check of symmetry says 1': lambda u, d: other(u, d, 'sym', 3, 1),
       'a wrong colour is let through': lambda u, d: other(u, d, 'edges', 4, 1)},
 'b': {'or in place of xor': lambda u, d: swap_op(d, 'gateOp', 'xor', 'or'),
       'not without the mask': lambda u, d: swap_op(d, 'gateOp', 'xor', 'or', 1),
       'the two outputs joined by and': lambda u, d: swap_op(d, 'crun', 'xor', 'and')},
 'c': {'the rows are not compared': lambda u, d: other(u, d, 'rows', 0, 1),
       'the changed joins are not searched': lambda u, d: d['added']['sites'].__setitem__(d['added']['root'], ['literal', 'yes']) or d['added'].__setitem__('sites', {d['added']['root']: ['literal', 'yes']}),
       'removed joins kill every turn': lambda u, d: swap_op(d, 'kill', 'and', 'or')},
 'd': {'the first remainder is not looked at': lambda u, d: other(u, d, 'gcd', 0, 1),
       'add in place of mul': lambda u, d: [swap_op(d, 'gcd', 'mul', 'add') for _ in sites(d['gcd'], 'mul')],
       'a right equation is not enough': lambda u, d: other(u, d, 'gcd', 1, 0)}}
w = sys.argv[2]; t = json.loads(next((drawn.HERE / 'programs').glob(w + '-*.json')).read_text()); missed = 0
for name, f in FAULTS[w].items():
    with tempfile.NamedTemporaryFile('w', suffix='.json') as p:
        json.dump(change(t, f), p); p.flush()
        r = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('drawn.py')), sys.argv[1], w, '--program', p.name], capture_output=True, text=True)
    last = (r.stdout.strip().split('\n') or [''])[-1]; ok = r.returncode == 1 and 'WRONG' in last and 'exit' not in r.stdout; missed += not ok
    print(w, '|', name, '|', 'noticed' if ok else 'MISSED', '|', last if ok else r.stdout[-600:] + r.stderr[-300:], flush=True)
sys.exit(missed > 0)
