"""compare.py EVALUATOR STARTS.jsonl [OBS,OBS] : own evaluator against the reference, exit and every byte. Counts the outcomes by kind."""
import sys, json, subprocess, collections, multiprocessing as mp, threading
import e4
EV = sys.argv[1]
def sig(a):
    """counts of what the record shows: row or event, and how it ended"""
    c = collections.Counter()
    for l in a.splitlines():
        r = json.loads(l)
        if r['kind'] != 'private-event': c[r.get('transition', r['kind'])] += 1; continue
        if not r['fragments']: c[r['event'] + ' before-quote'] += 1; continue
        q = r['fragments'][0]; row = q.get('e4_price', {}).get('route', r['event'] + (' wrong-kind' if any('wrong-kind' == v.get('route') for v in q.values() if isinstance(v, dict)) else ''))
        if 'header_size' in q: row += ' far'
        t = r['terminal']; s = t.get('stop'); k = 'paid' if not s else s.get('after') or ('certified' if q['requested'] == [None, None] else s['axis'])
        c[row + ' ' + k] += 1
    return c
def one(a):
    raw, obs = a; d = None
    try: d = json.loads(raw); key = d['batch'] + '/' + d['start']
    except Exception: key = 'x/x'
    p = subprocess.run([EV, key, obs, 'program-stdin', str(len(raw))], input=raw, capture_output=True)
    code, out, why = e4.evaluate(raw, obs); mine = out.encode()
    same = (code, mine) == (p.returncode, p.stdout)
    c = sig(out) if code == 0 else collections.Counter({'exit %d' % code: 1})
    return same, key, obs, code, p.returncode, why, p.stderr.decode(errors='replace')[:200], c, None if same else (out, p.stdout.decode())
def init(): sys.setrecursionlimit(20000)
if __name__ == '__main__':
    obs = sys.argv[3].split(',') if len(sys.argv) > 3 else ['ordinary', 'linked-exact']
    jobs = [(l.rstrip(b'\n') if not l.startswith(b'HEX ') else bytes.fromhex(l[4:].decode()), o) for l in open(sys.argv[2], 'rb') for o in obs]
    tot = collections.Counter(); bad = 0
    with mp.Pool(4, init) as P:
        for same, key, o, c1, c2, why, err, c, pair in P.imap(one, jobs, 20):
            tot += c
            if not same:
                bad += 1
                if bad <= 15:
                    print('DIFF', key, o, 'mine', c1, why, '| theirs', c2, err)
                    if c1 == c2 == 0:
                        A, B = pair[0].splitlines(), pair[1].splitlines()
                        i = next((i for i, (x, y) in enumerate(zip(A, B)) if x != y), min(len(A), len(B)))
                        x, y = (A + [''])[i], (B + [''])[i]; j = next((j for j, (u, v) in enumerate(zip(x, y)) if u != v), 0); print('  line', i + 1, len(A), len(B), '\n  M', x[max(0, j - 100):j + 100], '\n  T', y[max(0, j - 100):j + 100])
    print(len(jobs), 'runs,', bad, 'different'); print(', '.join(f'{k}: {v}' for k, v in sorted(tot.items())))
