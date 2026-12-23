"""Reads the reference evaluator's record stream on standard input; prints counts, last ledger, bytes, longest line."""
import sys, json, collections
K = collections.Counter(); B = L = n = 0; last = None; cost = collections.defaultdict(lambda: [0, 0]); big = '--big' in sys.argv
for l in sys.stdin.buffer:
    n += 1; B += len(l); L = max(L, len(l))
    if not big or l.startswith(b'{"batch"'):
        d = json.loads(l); k = d['kind']
        if k == 'private-event':
            K[d['event']] += 1; last = l; t = d['event_debit']
            if t: cost[d['event']][0] += t[0]; cost[d['event']][1] += t[1]
        else: K[d.get('event') or d.get('structure') or k] += 1
        if k == 'public-projection': p = d['projection']
    elif b'"kind":"private-event"' in l: K['event'] += 1; last = l
    else: K['structure'] += 1
d = json.loads(last)
print('lines', n, 'bytes', B, 'longest', L, 'projection', {x: p[x] for x in p if x in ('result', 'stop', 'failure')} if n else None)
print(dict(K)); print('last event', d['definition'], d['occurrence'], 'committed pair before', d['committed_pair'], 'debit', d['event_debit'], 'prefix', d['committed_prefix_after'])
