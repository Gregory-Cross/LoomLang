"""usage: reasons.py DELIVERY JUDGED.jsonl... Sorts the damaged programs without any difference by the reason why there can be none.
U  the healthy program never comes to the site (sites listed with the reason in REVIEW.md)
G  the fault lies in the condition of a redundant guard, or removes it; it can only matter if it refuses a right certificate
N  the word false of a condition becomes another value that is not truth.1; both mean no
rest: listed one by one"""
import json,sys,collections
from interp import *;from quick import *;import faults,corpus,quick
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));D=p['definitions']
J=[json.loads(l) for f in sys.argv[2:] for l in open(f)]
# reached sites: a walk that notes every site it visits
hit=set()
def walk(x):
    def ev(d,s,env):
        while True:
            hit.add((d,s));n=D[d]['sites'][s];k=n[0]
            if k=='local': return env[n[1]]
            if k=='literal': return CONST[n[1]]
            if k=='let': env={**env,d+'.'+s:ev(d,n[1],env)};s=n[2];continue
            if k=='call':
                a=[ev(d,c,env) for c in n[2]];d=n[1];env={d+'.'+q:v for q,v in zip(D[d]['parameters'],a)};s=D[d]['root'];continue
            if k=='case_of':
                v=ev(d,n[1],env)
                if not(type(v) is K and v.ch==n[2]): return NONE
                j=[i for i,q in enumerate(n[3]) if q[0]==v.t][0];env={**env,f'{d}.{s}.b{j}':v.v};s=n[3][j][1];continue
            if k=='tuple': return tuple([ev(d,c,env) for c in n[1]])
            if k=='length': return length(ev(d,n[1],env))
            if k=='get': return get(ev(d,n[1],env),ev(d,n[2],env))
            y,z=[ev(d,c,env) for c in n[2]];return OPS[n[1]](y,z)
    return ev(p['entry'],D[p['entry']]['root'],{p['entry']+'.input':x})
q=Quick(p);C=corpus.corpus()
for x,e in C:
    if e!='refused' or len(json.dumps(corpus.js(x)))<400: walk(x)
RED={('prime',s) for s in('s0','s9','s37','s64','s73','s82','s94','s103')}|{('rows',s) for s in('s34','s43','s52','s70','s79','s88','s97','s106','s149')}|{('check',s) for s in('s35','s62','s71','s80','s89','s98','s107')}
par={d:{c:(s,i) for s,n in D[d]['sites'].items() for i,c in enumerate(faults.kids(n))} for d in D}
def guard(d,s):
    if (d,s) in RED: return d,s
    while s in par[d]:
        q,i=par[d][s]
        if (d,q) in RED and i==0: return d,q
        if i and D[d]['sites'][q][0]=='case_of' and D[d]['sites'][q][2]!='order': return None
        s=q
c=collections.Counter();rest=[];sites=collections.defaultdict(int);g=collections.Counter();gl=collections.defaultdict(list);N=[]
for d,s,k,t,z,_,_ in J:
    if z!='none': continue
    n=D[d]['sites'][s];G=guard(d,s)
    if (d,s) not in hit: c['U']+=1;sites[d,s]+=1
    elif G: c['G']+=1;g[G]+=1;gl[G].append((s,k,t))
    elif n==['literal','false']: c['N']+=1;N.append((d,s,k,t)) if t.endswith(':= true') or k!='const' and k!='shift' else 0
    else: c['rest']+=1;rest.append((d,s,k,t))
print(dict(c));print('G',dict(g));print('U',{f'{d}.{s}':n for (d,s),n in sites.items()})
print('N with another form:',N)
for G,L in gl.items():
    print('GUARD',*G,faults.show(D[G[0]]['sites'],G[1]),':',' ; '.join(sorted({t.split(' := ')[-1]+'<-'+t.split(' := ')[0] if k=='local' else t for s,k,t in L if k=='local' or k=='const' and D[G[0]]['sites'][s][0]!='literal' or k=='const' and D[G[0]]['sites'][s][1] in('zero','one','two')})))
for r in rest: print(*r)
print('reached',len(hit),'of',sum(len(D[d]['sites']) for d in D if d!='power_demo'),'sites; unreached:')
for d in D:
    if d=='power_demo': continue
    for s in D[d]['sites']:
        if (d,s) not in hit: q=par[d][s];print(f'{d}.{s}',D[d]['sites'][s],'child',q[1],'of',q[0],faults.show(D[d]['sites'],q[0])[:80])
