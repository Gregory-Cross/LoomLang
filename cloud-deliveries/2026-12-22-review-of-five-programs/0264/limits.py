"""Which limits bite: admission walk by size, evaluator speed with the cap raised. usage: limits.py REF METER DELIVERY SCRATCH"""
import sys, subprocess, json, random, itertools, time
sys.argv = sys.argv[:5]
import evaluator_check as ec
def direct(d):
    raw = json.dumps(d, separators=(',', ':')).encode(); t = time.time()
    p = subprocess.Popen([ec.ref, d['batch']+'/'+d['start'], 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(raw); p.stdin.close(); n = b = 0; last = b''
    for l in p.stdout: n += 1; b += len(l); last = l
    e = p.stderr.read().decode()[:230]; return len(raw), n, b, time.time()-t, p.wait(), (json.loads(last)['projection'].get('result') if last else None), e
rnd = random.Random(5)
print('Admission by size (cap left at 17, so the run ends after the Compare with 0):')
for arm in ('raw', 'colour'):
    for n in (100, 250, 312, 313, 314, 315, 316, 317, 320):
        A = ec.rows(n, [e for e in itertools.combinations(range(n), 2) if rnd.random() < .5]); s, l, b, t, x, r, e = direct(ec.start(arm, A)); print(f' {arm} n={n} bytes={s} exit={x} lines={l} result={r} {e}', flush=True)
print('Runs with the cap raised to 1000, G(n,1/2):')
for n in (20, 25, 40):
    A = ec.rows(n, [e for e in itertools.combinations(range(n), 2) if rnd.random() < .5])
    for arm in ('raw', 'colour'):
        s, l, b, t, x, r, e = direct(ec.start(arm, A, 1000)); m = ec.met(arm, A, 1000); print(f' {arm} n={n} exit={x} result={r} (meter {m["ans"]}) lines={l} paid by meter={m["paid"]} output={b/1e6:.0f} MB {t:.1f} s = {m["paid"]/t:.0f} paid events a second {e}', flush=True)
