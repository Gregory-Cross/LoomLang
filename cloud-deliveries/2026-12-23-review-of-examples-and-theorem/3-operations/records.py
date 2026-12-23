"""Whole records: patched evaluator against a peer e4.mjs, on the selected rows with at most 1500 events.
Both trees are walked together. Allowed: members interned / alias_of_staged_child only on the patched side; a name ["formed",k] of the
peer against another name of the patched side, if the map from peer names to patched names stays a function over the whole run.
usage: records.py PATCHED_EXE PEER.mjs"""
import sys, json, hashlib, subprocess, collections
import starts as S
exe, peer = sys.argv[1:3]
class Diff(Exception): pass
def walk(p, q, m, path):
    if isinstance(q, list) and len(q) == 2 and q[0] == 'formed':
        k = tuple(q); v = json.dumps(p)
        if m.setdefault(k, v) != v: raise Diff('name map broken at ' + path)
        m['renamed'] = m.get('renamed', 0) + (p != q); return
    if isinstance(p, dict) and isinstance(q, dict):
        p = {k: v for k, v in p.items() if k not in ('interned', 'alias_of_staged_child')}
        if p.keys() != q.keys(): raise Diff(path + ' members ' + str(set(p) ^ set(q)))
        for k in p: walk(p[k], q[k], m, path + '.' + k)
    elif isinstance(p, list) and isinstance(q, list):
        if len(p) != len(q): raise Diff(path + ' length')
        for a, b in zip(p, q): walk(a, b, m, path + '[]')
    elif type(p) is not type(q) or p != q: raise Diff(path)
b = S.bank(); c = collections.Counter(); where = collections.Counter()
for r in S.rows(S.D23, 'PATCHED-RUNS-*.jsonl'):
    if hashlib.sha256(r['key'].encode()).digest()[0] % 10 != 3 or r['outcome'] != 'return': continue
    if r['events'] > 1500: c['left out, more than 1500 events'] += 1; continue
    d = S.document(r['kind'], r['key'], b); o = r['observer']; j = json.loads(d)
    A = subprocess.run([exe, j['batch'] + '/' + j['start'], o, 'program-stdin', str(len(d))], input=d, capture_output=True).stdout.splitlines()
    B = subprocess.run(['node', '--max-old-space-size=1500', peer, o], input=d, capture_output=True, timeout=60).stdout.splitlines()
    m = {}
    try:
        if len(A) != len(B): raise Diff('number of lines')
        for x, y in zip(A, B): walk(json.loads(x), json.loads(y), m, '')
        c['equal up to names'] += 1; c['of these with a name that differs'] += bool(m.get('renamed'))
    except Diff as e: c['different'] += 1; where[str(e)] += 1
print(dict(c)); print(dict(where))
