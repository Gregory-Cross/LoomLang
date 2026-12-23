"""One run of the reference evaluator reduced to (status, (W,C,N), result width)."""
import json, subprocess
def native(ref, doc, observer='ordinary', timeout=30):
    b = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    p = subprocess.run([ref, doc['batch']+'/'+doc['start'], observer, 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=timeout)
    if p.returncode: return 'exit-%d' % p.returncode, (0, 0, 0), p.stderr.decode()[:300]
    L = p.stdout.splitlines(); price = (0, 0, 0); w = None
    last = json.loads(L[-1])
    if last['kind'] == 'pre-entry': return 'pre-entry', price, last['report']['cause']
    for l in reversed(L):
        if b'"kind":"private-event"' in l: e = json.loads(l); price = (*e['committed_pair'], e['committed_prefix_after']); break
    q = last['projection']
    if 'result' in q: st = 'return'; w = q['result']; w = max(1, w.bit_length()) if type(w) is int else 1
    elif 'failure' in q: st = 'unmatched'
    else: st = q['stop'].get('axis') or 'external'
    return st, price, w
