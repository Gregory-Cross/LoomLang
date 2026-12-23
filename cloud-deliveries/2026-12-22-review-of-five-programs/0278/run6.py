"""burnside at n=6 on the reference evaluator with the grant set to exactly the own meter's price; only the last lines are read.
usage: run6.py       (about five minutes)"""
import sys, time, collections; sys.path[:0] = ['.']; from common import *
x = valid('burnside', 6); m = next(meter(W + '/burnside', [x], list(doc('burnside')['program']['definitions'])))
d = with_input('burnside', x); d['grant'] = {'W': m['W'], 'C': m['C']}; raw = json.dumps(d, separators=(',', ':')).encode(); t = time.time()
p = subprocess.Popen([REF, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p.stdin.write(raw); p.stdin.close(); last = collections.deque(maxlen=40); n = size = 0
for l in p.stdout: n += 1; size += len(l); last.append(l)
code = p.wait(); ev = pr = None
for l in last:
    r = json.loads(l)
    if r['kind'] == 'private-event': ev = r['committed_pair'], r['committed_prefix_after']
    if r['kind'] == 'public-projection': pr = {k: v for k, v in r['projection'].items() if k in ('result', 'stop', 'failure')}
print('own meter', m['result'], m['W'], m['C'], m['paid'], '| evaluator exit', code, p.stderr.read().decode()[:200], 'projection', json.dumps(pr), 'committed pair and paid', ev, '| lines', n, 'bytes', size, '| document', len(raw), 'bytes | %.0fs' % (time.time() - t))
