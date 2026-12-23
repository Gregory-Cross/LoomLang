"""False or broken copies of the reviewer's records: does a draw.py refuse them?
usage: hostile.py DRAW.PY REC_DIR   Each line: REFUSED or DRAWN, base record, planted fault, message.
A control line first shows that the unchanged record is drawn (else a refusal says nothing)."""
import copy, json, subprocess, sys, tempfile, os
from pathlib import Path
draw, rec = sys.argv[1], Path(sys.argv[2])
def pack(rs): return ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in rs).encode()
def ed(f):
    def g(rs, raw):
        rs = copy.deepcopy(rs); f(rs); return pack(rs)
    return g
def last(rs): return [r for r in rs if r['kind'] == 'private-event'][-1]
def S(i, k, v): return ed(lambda rs: rs[i].__setitem__(k, v))
def everywhere(old, new): return lambda rs, raw: raw.replace(old, new)
def shift(rs):  # raise all balances by one, except the grant
    for r in rs[:-1]:
        for k in ('initial', 'balances_before', 'settled', 'available'):
            if k in r: r[k] = [r[k][0] + 1, r[k][1]]
FAULTS = {
 # damage
 'cut in mid-line': lambda rs, raw: raw[:len(raw) * 2 // 3],
 'final LF missing': lambda rs, raw: raw[:-1],
 'last line missing': lambda rs, raw: pack(rs[:-1]),
 'middle event missing': ed(lambda rs: rs.pop(1)),
 'first event missing': ed(lambda rs: rs.pop(0)),
 'empty file': lambda rs, raw: b'',
 'wrong JSON': lambda rs, raw: raw.replace(b'":', b'"', 1),
 'duplicate member': lambda rs, raw: raw.replace(b'"kind":', b'"kind":"private-event","kind":', 1),
 'NaN': lambda rs, raw: raw.replace(b'"visit":1', b'"visit":NaN', 1),
 'two runs joined': lambda rs, raw: raw + raw,
 'invalid UTF-8': lambda rs, raw: raw.replace(b'REV0347', b'REV\xff347'),
 # reordered
 'events 2 and 3 swapped': ed(lambda rs: rs.__setitem__(slice(1, 3), [rs[2], rs[1]])),
 # tampered
 'settled changed': S(1, 'settled', [1, 0]),
 'balances_before changed': S(1, 'balances_before', [9, 9]),
 'float balance': S(1, 'settled', [48.0, 2.0]),
 'negative balance': S(0, 'initial', [-1, 0]),
 'true as a balance': S(0, 'initial', [True, 0]),
 'all balances raised, grant kept': ed(shift),
 'requested price changed, debit kept': S(1, 'requested', [7, 7]),
 'site changed, paid_event kept': S(1, 'site', 'd.LIE'),
 'visit changed, paid_event kept': S(1, 'visit', 99),
 'event name unknown': S(1, 'event', 'free-lunch'),
 'profile says another edition': everywhere(b'"profile":"a3b-pair"', b'"profile":"b4-pair"'),
 'edition of the projection result dropped': ed(lambda rs: [rs[-1]['projection'].pop(k, 0) for k in ('result', 'stop', 'failure')]),
}
STOP = {
 'deficits of the stop changed': ed(lambda rs: last(rs).__setitem__('deficits', [5, 5])),
 'requested price of the stop changed': ed(lambda rs: last(rs).__setitem__('requested', [1, 1])),
 'axis changed in both places': everywhere(b'"axis":"construction"', b'"axis":"work"'),
 'stop turned into a result': ed(lambda rs: (rs[-1]['projection'].pop('stop'), rs[-1]['projection'].__setitem__('result', '5'))),
 'result added beside the stop': ed(lambda rs: rs[-1]['projection'].__setitem__('result', '5')),
}
FAIL = {
 'unmatched rule selection removed': ed(lambda rs: rs.pop(-2)),
 'failure turned into a result': ed(lambda rs: (rs[-1]['projection'].pop('failure'), rs[-1]['projection'].__setitem__('result', '5'))),
}
LONG = {
 'one matched rule selection removed': ed(lambda rs: rs.pop(3)),
 'result turned into a failure': ed(lambda rs: (rs[-1]['projection'].pop('result'), rs[-1]['projection'].__setitem__('failure', {'held': [], 'payload': {'definition': 'f', 'arguments': [5]}}))),
}
SAMPLE = {
 'selected debit changed': ed(lambda rs: rs[-1]['projection'].__setitem__('selected_debit', [3, 3])),
 'available changed': ed(lambda rs: rs[-1]['projection'].__setitem__('available', [3, 3])),
 'selection context removed': ed(lambda rs: [r.get('start_context', {}).pop('selection', 0) for r in rs]),
}
PLAN = [('C-cut-construction.ordinary', {**FAULTS, **STOP}), ('H-unmatched.ordinary', FAIL),
        ('F-long.ordinary', LONG), ('J-case-analysis.linked-exact', SAMPLE)]
drawn = refused = same = 0
for base, faults in PLAN:
    raw = (rec / f'{base}.jsonl').read_bytes(); rs = [json.loads(x) for x in raw.splitlines()]
    for name, f in {'(control: unchanged)': lambda rs, raw: raw, **faults}.items():
        bad = f(rs, raw)
        if name[0] != '(' and bad == raw: print('NOT PLANTED', base, name); same += 1; continue
        with tempfile.NamedTemporaryFile(delete=False) as t: t.write(bad)
        r = subprocess.run([sys.executable, '-I', draw, t.name, '--edition', 'E3', '--provenance', 'external-unverified'], capture_output=True, timeout=60)
        os.unlink(t.name)
        out = r.stdout.decode(); isdrawn = '<svg' in out
        if name[0] != '(':
            drawn += isdrawn; refused += not isdrawn
        msg = '' if isdrawn else (out + r.stderr.decode()).strip().splitlines()[-1][:110]
        print('DRAWN  ' if isdrawn else 'REFUSED', f'exit {r.returncode}', base, '|', name, '|', msg)
print(f'planted {drawn + refused}: refused {refused}, drawn {drawn}, not planted {same}')
