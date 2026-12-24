import json,sys,collections
mine={(r['name'],r['observer']):r for r in map(json.loads,open(sys.argv[1]))}
c=collections.Counter(); ends=collections.Counter()
for l in open(sys.argv[2]):
    r=json.loads(l)
    for o in('ordinary','linked-exact'):
        a=r[o]['answer']; m=dict(mine[r['name'],o]); p=m.pop('paid'); m['paid']=[p['work'],p['construction']]
        end=m.pop('end')
        for k in('name','observer'):m.pop(k)
        ok=m=={k:v for k,v in a.items() if k!='end'}; c[ok]+=1; ends[end]+=1
        if not ok:print(r['name'],o,str(m)[:300],str(a)[:300])
print(c,ends)
