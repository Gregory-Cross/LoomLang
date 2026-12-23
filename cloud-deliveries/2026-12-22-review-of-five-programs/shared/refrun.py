"""Run E3 start documents on the reference evaluator and sum what it committed.
usage: refrun.py REF FILE...      as a library: run(ref, document, observer='ordinary') -> dict
Per file: ending, result, W, C, paid events, lines, highest activation number; both observers must agree. Then the grant is
set to exactly (W,C) (must finish), to (W-1,C) and to (W,C-1) (each must stop): the planted faults for the totals."""
import sys, json, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
def run(ref, d, observer='ordinary'):
    raw = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode() if isinstance(d, dict) else d
    if not isinstance(d, dict): d = json.loads(raw)
    p = subprocess.Popen([ref, d['batch'] + '/' + d['start'], observer, 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(raw); p.stdin.close()
    out = dict(W=0, C=0, paid=0, lines=0, kinds=collections.Counter(), events=collections.Counter(), work=collections.Counter(), open=0)
    for l in p.stdout:
        r = json.loads(l); out['lines'] += 1; out['kinds'][r['kind']] += 1
        if r['kind'] == 'private-event':
            w, c = r['event_debit']; out['W'] += w; out['C'] += c
            if r['committed_prefix_after'] > r['committed_prefix_before']: out['paid'] += 1; out['events'][r['event']] += 1; out['work'][r['event']] += w
            assert [out['W'], out['C']] == r['committed_pair'] and out['paid'] == r['committed_prefix_after']
        elif r['kind'] == 'public-projection':
            q = r['projection']; out['result'] = q.get('result'); out['ending'] = 'stop ' + json.dumps(q['stop']) if 'stop' in q else 'failure' if 'failure' in q else 'return' if 'result' in q else str(q)
        else: out.setdefault('other', []).append(l.decode()[:400]) if len(out.get('other', [])) < 1 else None
    err = p.stderr.read().decode().strip(); out['exit'] = p.wait()
    if err: out['error'] = err[:500]
    return out
def full(ref, f):
    d = json.load(open(f)); a, b = run(ref, d), run(ref, d, 'linked-exact'); s = [f.split('/src/')[-1]]
    if 'error' in a: return s[0] + ' REFUSED ' + a['error']
    assert all(a[k] == b[k] for k in ('W', 'C', 'paid', 'lines', 'result', 'ending')), f
    s.append(f"{a['ending']} result={json.dumps(a['result'], ensure_ascii=False)} W={a['W']} C={a['C']} paid={a['paid']} lines={a['lines']} grant={d['grant']}")
    for name, w, c in ('exact', 0, 0), ('W-1', 1, 0), ('C-1', 0, 1):
        e = dict(d, grant=dict(W=a['W'] - w, C=a['C'] - c)); x = run(ref, e); s.append(f"{name}:{x['ending']}")
        assert (x['ending'] == 'return') == (name == 'exact'), (f, name)
    return ' | '.join(s)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(lambda f: full(sys.argv[1], f), sys.argv[2:]): print(x, flush=True)
