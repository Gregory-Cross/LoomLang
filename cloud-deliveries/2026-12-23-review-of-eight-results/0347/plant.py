"""Plant faults in pictures; check_picture.py must report each. usage: plant.py REC_DIR SVG_DIR"""
import re, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_picture import check
rec, svg = Path(sys.argv[1]), Path(sys.argv[2])
def sub(a, b): return lambda s: s.replace(a, b, 1)
def drop(n): return lambda s: re.sub(rf'<text[^>]*>{n}\. .*?(?=<text[^>]*>{n+1}\. )', '', s, flags=re.S)
def swap(a, b): return lambda s: s.replace(a, '\0', 1).replace(b, a, 1).replace('\0', b, 1)
P = {'A-calls-ok.linked-exact': {
  'price': sub('paid 9, 3; left 38', 'paid 8, 3; left 38'), 'balance': sub('left 37, 17', 'left 37, 16'), 'row dropped': drop(3),
  'two rows swapped': swap('local d.a', 'literal d.b'), 'event name': sub('literal d.b', 'local d.b'), 'result': sub('⟨7,5⟩', '⟨5,7⟩'),
  'grant': sub('Allowed 50', 'Allowed 60'), 'selected balance': sub('left 38, 17', 'left 38, 18'), 'value name': sub('name 2', 'name 3'),
  'invented number': sub('name 1<', 'name 1 at address 77123<'), 'activation': sub('1 calls 2', '1 calls 1')},
 'B-cut-work.ordinary': {'refused as paid': sub('price 1, 0; left 0', 'paid 1, 0; left 0'), 'axis': lambda s: s.replace('work is short', 'x is short').replace('not enough work', 'not enough x'), 'deficit': sub('short by 1', 'short by 4')},
 'D-refusal.ordinary': {'cause': lambda s: s.replace('missing-required', 'needless')},
 'H-unmatched.ordinary': {'failure as result': lambda s: s.replace('UNMATCHED', 'MATCHED').replace('no rule fits', 'rule 0 fits').replace('Failed: no rule of f fits (7)', 'Returned 5')},
 'F-long.ordinary': {'sum of a group': sub('together 3, 0', 'together 4, 0'), 'group dropped': lambda s: re.sub(r'<text[^>]*>6–10\. .*?(?=<text[^>]*>11–15\. )', '', s, flags=re.S)}}
bad = n = 0
for name, faults in P.items():
    s = (svg / f'{name}.hybrid.svg').read_text()
    assert not check(rec / f'{name}.jsonl', svg / f'{name}.hybrid.svg')[0]
    for k, f in faults.items():
        t = f(s); assert t != s, k
        with tempfile.TemporaryDirectory() as d:
            q = Path(d) / 'x.svg'; q.write_text(t); r = check(rec / f'{name}.jsonl', q)[0]
        n += 1; bad += not r; print('caught' if r else 'MISSED', name, k, '|', r[0][:90] if r else '')
print(f'{n} planted, {n - bad} caught')
