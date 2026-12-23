"""reads the logs of guards.py: python3 guards_table.py FOLDER LOG...   one line per guard"""
import json,os,sys
from collections import Counter
D=json.load(open(os.path.join(sys.argv[1],'restored','PROGRAM.json')))['definitions']
R=[json.loads(l) for f in sys.argv[2:] for l in open(f) if l[0]=='{']
SC='vecscan rowscan product inverse diagonal divisions edgescan triscan fshape forestscan ntscan bscan schur equalmat diagclaim reduce'.split()
INNER={'product':('s4','s86'),'inverse':('s4','s87'),'diagonal':('s4','s105'),'bscan':('h4','h85'),'schur':('h6','h131'),'equalmat':None}
def below(d,s,out):
    if s in out: return
    out.add(s); e=D[d]['sites'][s]
    for y in e[1:]:
        for q in (y if type(y) is list else [y]):
            for w in (q if type(q) is list else [q]):
                if type(w) is str and w in D[d]['sites']: below(d,w,out)
dead=set()
for d in SC:
    S=D[d]['sites']; root=D[d]['root']; out=set(); below(d,S[root][3][2][1],out)
    for t,b in S[root][3]:       # the inner loop counter j
        e=S[b]
        if e[0]=='case_of' and d in INNER and S[e[1]][0]=='prim': below(d,e[3][2][1],out)
    dead|={(d,s) for s in out}
def cls(r):
    o=r['own']; k='dead: a loop counter above its limit' if (r['d'],r['s']) in dead else 'not reached' if not r['author_reach'] and not r['own_reach'] else None
    if k: return k
    u=next((q for q in ('FALSE','MALFORMED','NONNORMAL') if o.get(q)),'TRUE only' if o else 'nothing')
    return ('NOTICED by the author | ' if r['author_notice'] else 'LOST | ')+u
C=Counter(map(cls,R)); print(len(R),'guards'); [print(f'{v:4} {k}') for k,v in sorted(C.items())]
assert not any(r['own_reach'] or r['author_reach'] for r in R if (r['d'],r['s']) in dead)
for r in sorted(R,key=lambda r:(cls(r),r['d'],int(''.join(c for c in r['s'] if c.isdigit())))):
    if not cls(r).startswith('dead'): print(cls(r),'|',r['d'],r['s'],'| author reach',r['author_reach'],'notice',r['author_notice'],'| own reach',r['own_reach'],r['own'],'|',(r['best'][0]+' '+(r['best'][2] if len(r['best'][2])<700 else '(long)')) if r['best'] else '')
