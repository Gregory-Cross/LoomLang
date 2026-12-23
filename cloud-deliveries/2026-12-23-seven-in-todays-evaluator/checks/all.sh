#!/bin/bash
# all.sh EVALUATOR NAME...: judge.py over gen/NAME.st in four parts at once; prints the sums
E=$1; shift; cd $(dirname $(dirname $(realpath $0)))
for n in "$@"; do for p in 0 1 2 3; do python3 -B ck/judge.py $E blind gen/$n.st $p 4 > logs/j-$n.$p & done; wait; done
python3 -B - "$@" <<'P'
import json,sys,collections
for n in sys.argv[1:]:
    t=collections.Counter(); e=collections.Counter(); v=collections.Counter()
    for p in range(4):
        L=open(f'logs/j-{n}.{p}').read().rstrip().split('\n'); d=json.loads(L[-1])
        for k in('runs','runs with a difference','names followed','divisions that form three'): t[k]+=d[k]
        e.update(d['ends']); v.update(d['events'])
        if len(L)>1 and p==0: print('\n'.join(L[:9])[:1500])
    print(n,dict(t)); print('  ends',dict(e.most_common(12))); print('  arithmetic events',sum(v.values()),dict(v.most_common(60)))
P
