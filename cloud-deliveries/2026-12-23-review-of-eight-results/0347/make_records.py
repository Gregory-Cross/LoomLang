"""Make the reviewer's own start documents and run the reference evaluator on them.
usage: make_records.py EVALUATOR OUT_DIR   (writes OUT_DIR/NAME.start.json and OUT_DIR/NAME.OBSERVER.jsonl)"""
import json, subprocess, sys
from pathlib import Path
EV, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
BOTH = ('ordinary', 'linked-exact')

def start(name, defs, entry, grant, sel, pool=None, profile='a3b-pair', offered='n7', decl=()):
    base = {'e': ['tuple', []], 'none': ['case', 'option', 2, 0, 'e'], 'n5': 5, 'n7': 7}
    base.update(pool or {})
    return {'batch': 'REV0347', 'start': name,
        'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B',
            'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': profile},
            'export': 'b', 'program': 'P-' + name, 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
        'builtin_pool': ['e', 'none'], 'pool': base, 'admissions': {'h': offered}, 'offered': ['h'],
        'grant': grant, 'declarations': [list(d) for d in decl],
        'program': {'entry': entry, 'definitions': defs}, 'selection': sel}

def call_defs(d='d', g='g', p='p', q='q'):
    return {d: {'parameters': [p], 'root': 'r', 'sites': {
                'r': ['call', g, ['t']], 't': ['tuple', ['a', 'b']],
                'a': ['local', f'{d}.{p}'], 'b': ['literal', 'n5']}},
            g: {'parameters': [q], 'root': 'r', 'sites': {
                'r': ['case', 'option', 1, 'q0'], 'q0': ['local', f'{g}.{q}']}}}

T = ['d', 't', 1]
chain = {'c0': ['case', 'option', 2, 1, 'n7']}
for i in range(1, 60): chain[f'c{i}'] = ['case', 'option', 2, 1, f'c{i-1}']
unroll = {'d': {'parameters': ['p'], 'root': 'r', 'sites': {'r': ['call', 'f', ['a']], 'a': ['local', 'd.p']}},
          'f': {'parameters': ['v'], 'rules': [
                    {'patterns': [['con', 'option', 1, [['var', 'x']]]], 'body': 's'},
                    {'patterns': [['var', 'y']], 'body': 'k'}],
                'sites': {'s': ['call', 'f', ['w']], 'w': ['local', 'f.r0.x'], 'k': ['literal', 'n5']}}}
only0 = {'d': unroll['d'], 'f': {'parameters': ['v'], 'rules': [
             {'patterns': [['con', 'option', 0, []]], 'body': 'k'}], 'sites': {'k': ['literal', 'n5']}}}
caseof = {'d': {'parameters': ['p'], 'root': 'r', 'sites': {
    'r': ['case_of', 's', 'option', [[0, 'k'], [1, 'w']], None], 's': ['local', 'd.p'],
    'k': ['literal', 'n7'], 'w': ['literal', 'n5']}}}
D, G = "d<&'>漢字é", 'g_' + 'long' * 19 + '_z'
P = 'p\u202e<b>x'
STARTS = {
 'A-calls-ok': start('A-calls-ok', call_defs(), 'd', {'W': 50, 'C': 20}, T),
 'B-cut-work': start('B-cut-work', call_defs(), 'd', {'W': 12, 'C': 20}, T),
 'C-cut-construction': start('C-cut-construction', call_defs(), 'd', {'W': 50, 'C': 2}, T),
 'D-refusal': start('D-refusal', call_defs(), 'd', {'W': 50}, T),
 'E-zero-paid': start('E-zero-paid', call_defs(), 'd', {'W': 0, 'C': 0}, T),
 'F-long': start('F-long', unroll, 'd', {'W': 200, 'C': 0}, ['f', 'w', 30], chain, offered='c59'),
 'G-odd-names': start('G<&>-漢', call_defs(D, G, P, 'q'), D, {'W': 50, 'C': 20}, [D, 't', 1]),
 'K-direction': start('K-direction', {'e\u202eab\u05d0\u05d1  c': {'parameters': ['p'], 'root': 'r', 'sites': {'r': ['call', 'f', ['a']], 'a': ['local', 'e\u202eab\u05d0\u05d1  c.p']}}, 'f': unroll['f']}, 'e\u202eab\u05d0\u05d1  c', {'W': 9, 'C': 0}, ['f', 'k', 1]),
 'L-long-result': start('L-long-result', {'d': {'parameters': ['p'], 'root': 'r', 'sites': {'r': ['local', 'd.p']}}}, 'd', {'W': 9, 'C': 9}, ['d', 'r', 1], chain, offered='c59'),
 'H-unmatched': start('H-unmatched', only0, 'd', {'W': 10, 'C': 0}, ['d', 'a', 1]),
 'I-wide': start('I-wide', call_defs(), 'd', {'W': 10**40, 'C': 10**40}, T),
 'J-case-analysis': start('J-case-analysis', caseof, 'd', {'W': 5, 'C': 5}, ['d', 'w', 1], {'s5': ['case', 'option', 2, 1, 'n5']}, offered='s5'),
}
for name, doc in STARTS.items():
    raw = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    (OUT / f'{name}.start.json').write_bytes(raw)
    for obs in BOTH:
        r = subprocess.run([EV, 'REV0347/' + doc['start'], obs, 'program', raw.hex()], capture_output=True, timeout=20)
        (OUT / f'{name}.{obs}.jsonl').write_bytes(r.stdout)
        print(f'{name:20} {obs:13} exit {r.returncode} lines {r.stdout.count(10):4} {r.stderr.decode()[:200].strip()}')
