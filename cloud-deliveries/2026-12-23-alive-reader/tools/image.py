"""Runs an evaluator image on a start document and takes from its record what count.py says too."""
import json, subprocess
def record(img, doc):
    b = json.dumps(doc, ensure_ascii=False).encode(); p = subprocess.run([img, doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=100)
    return p.returncode, p.stdout, p.stderr
def run(img, doc):
    code, out, err = record(img, doc)
    if code: return {'end': 'exit %d' % code, 'why': err.decode(errors='replace')[:300]}
    rows = [json.loads(l) for l in out.splitlines()]; checks = []; paid = [0, 0]; events = 0
    for r in rows:
        paid = r.get('committed_pair', paid); events = r.get('committed_prefix_after', events)
        for f in r.get('fragments', []):
            if f.get('phase') == 'LiveCheck':
                A = f['values'] + f['calls'] + f['growth']; assert f['affordable'] == (A <= f['limit']) and f['deficit'] == max(0, A - f['limit']), f
                checks.append([r['site'], f['values'], f['calls'], f['growth'], f['affordable']])
    last = rows[-1]; pr = last['projection']; end = 'result' if 'result' in pr else 'failure' if 'failure' in pr else pr['stop'].get('axis', 'planned')
    return {'end': end, 'largest': last.get('largest_alive'), 'checks': checks, 'paid': paid, 'events': events, 'blocks': pr.get('blocks'),
            'roots': [pr['result']] if end == 'result' else pr['failure']['payload']['arguments'] if end == 'failure' else [], 'rows': rows}
def same(doc, img, mine, fault=None):
    from count import blocks
    i = run(img, doc); m = mine
    if i['end'].startswith('exit'): return i, ['exit']
    b, r = blocks([m.result] if m.end == 'result' else m.args if m.end == 'failure' else [])
    pairs = {'end': (m.end, i['end']), 'largest': (m.largest, i['largest']), 'checks': (m.checks, i['checks']), 'paid': ([m.w, m.c], i['paid']),
             'events': (m.events, i['events']), 'blocks': (b, i['blocks'] or []), 'roots': (r, i['roots'])}
    return i, [k for k, (x, y) in pairs.items() if x != y]
