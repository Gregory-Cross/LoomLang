import sys, json, collections
c = collections.Counter(); rows = collections.Counter(); ends = collections.Counter(); first = {}; n = 0
for l in open(sys.argv[1]):
    x = json.loads(l); n += 1; ends[x['k'], x['end']] += 1; rows.update(x['rows'])
    for f in ('blind-event', 'blind-reach', 'reader', 'model', 'old', 'image'):
        if f in x: c[f, str(x[f])] += 1; first.setdefault((f, str(x[f])), (x['i'], x['k']))
print(n, 'runs'); print('ends (k 0 ample, 1 L=peak, 2 L=peak-1, 3 drawn grants):', dict(sorted((str(k), v) for k, v in ends.items()))); print('events', dict(rows))
for k, v in sorted(c.items()): print(k, v, 'first', first[k])
