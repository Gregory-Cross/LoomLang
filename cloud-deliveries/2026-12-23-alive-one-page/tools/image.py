"""Runs a start document in an evaluator image and reads the checks, the end and the largest amount from its record."""
import json, subprocess
def raw(img, doc, observer='ordinary', timeout=60):
    b = json.dumps(doc, ensure_ascii=False).encode()
    p = subprocess.run([img, doc['batch'] + '/' + doc['start'], observer, 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr
def run(img, doc, observer='ordinary'):
    code, out, err = raw(img, doc, observer)
    if code: return {'end': 'refused', 'why': err.decode().strip()[:200], 'code': code, 'peak': None, 'checks': [], 'paid': None}
    rows = [json.loads(l) for l in out.splitlines()]; checks = []; paid = [0, 0]
    for r in rows:
        paid = r.get('committed_pair', paid)
        for f in r.get('fragments', []):
            if f.get('phase') == 'LiveCheck': checks.append((r['site'], r['visit'], f['values'], f['calls'], f['growth'], f['affordable']))
    pr = rows[-1].get('projection', {}); end = 'result' if 'result' in pr else 'failure' if 'failure' in pr else pr.get('stop', {}).get('axis', 'planned' if 'stop' in pr else str(rows[-1].get('kind')))
    return {'end': end, 'peak': rows[-1].get('largest_alive'), 'checks': checks, 'paid': paid, 'rows': rows}
