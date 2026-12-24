"""Runs a program on starts.jsonl and holds each byte against hand.py.
python3 -B tools/against.py "EVALUATOR {key} {observer} program-stdin {bytes}" [NAME-PART]"""
import json, os, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand, starts
def one(job):
    d, o = job; b = starts.line(d).encode()
    c = [x.format(key='two/' + d['start'], observer=o, bytes=len(b)) for x in shlex.split(sys.argv[1])]
    p = subprocess.run(c, input=b, capture_output=True); w = hand.record(d, o)
    return d['start'], o, p.returncode == 0 and p.stdout == w.encode(), p, w
if __name__ == '__main__':
    part = sys.argv[2] if len(sys.argv) > 2 else ''
    jobs = [(d, o) for d in starts.everything() if part in d['start'] for o in ('ordinary', 'linked-exact')]
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for n, o, ok, p, w in ex.map(one, jobs):
            if ok: continue
            bad += 1
            if bad > 12: continue
            print('DIFFERENT', n, o, 'exit', p.returncode, p.stderr.decode()[:200])
            for i, (x, y) in enumerate(zip(p.stdout.decode().splitlines(), w.splitlines()), 1):
                if x != y:
                    x, y = json.loads(x), json.loads(y); print('  line', i, *('%s: program %s, by hand %s' % (k, json.dumps(x.get(k))[:300], json.dumps(y.get(k))[:300]) for k in sorted({*x, *y}) if x.get(k) != y.get(k)), sep='\n    '); break
    print(len(jobs), 'runs,', bad, 'different')
    sys.exit(bool(bad))
