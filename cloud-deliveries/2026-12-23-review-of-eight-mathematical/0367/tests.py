"""PROPOSED test inputs: python3 tests.py FOLDER TOOLS OUT.json GUARD_LOG...
A small set of wrong inputs that notices every removal which lets a false claim or no complex through; each removal shown on the reference evaluator."""
from guards import *
import pickle
out=sys.argv[3]; R=[json.loads(l) for f in sys.argv[4:] for l in open(f) if l[0]=='{']
need=[r for r in R if r['best'] and not r['author_notice']]; print('removals that matter and that the author\'s 242 wrong inputs miss:',len(need))
G={(d,s):(no,to) for d,s,no,to in sites()}; A,B=pickle.load(open(os.environ['BANK'],'rb')); size=lambda x:len(e3.show(x)); txt={}
small=sorted((b for b in B if verdict(b[1])!='TRUE'),key=lambda b:size(b[1])); see={}
Ps={(r['d'],r['s']):prog(change(r['d'],r['s'],*G[r['d'],r['s']])) for r in need}
for g,P in Ps.items():
    S=set(); k=0
    for i,b in enumerate(small):
        if any((g[0],g[1],t) in b[2] for t in G[g][0]):
            k+=1
            if accepted(P.run(b[1],3*10**7)): S.add(i)
            if len(S)>=60: break
    see[g]=S; assert S,g
left=set(see); chosen=[]
for g in sorted(see,key=lambda g:min(see[g])):          # smallest input first, then drop what is not needed
    if not any(i in see[g] for i in chosen): chosen.append(min(see[g]))
for i in sorted(chosen,key=lambda i:-size(small[i][1])):
    if all(any(j in see[g] for j in chosen if j!=i) for g in see): chosen.remove(i)
def pk(x): return x if type(x) is int else {'case':[x.c,x.t,pk(x.v)]} if type(x) is Case else [pk(y) for y in x]
rows=[]; O=prog()
for i in sorted(chosen,key=lambda i:size(small[i][1])):
    k,x=small[i][:2]; r=e3.native(doc(x,2*10**7),timeout=500); m=O.run(x); assert not accepted(m) and r[0]=='result' and 'homology' not in r[1] and m[2:]==r[2:],(k,r)
    gs=[f'{d} {s}' for (d,s) in see if i in see[d,s]]; rows.append(dict(key=k,verdict=verdict(x),input=pk(x),expected=None,native=r[1],W=r[2],C=r[3],E=r[4],notices_removal_of=gs)); print(k,verdict(x),'size',size(x),'native',r[1:],'notices',len(gs),gs,flush=True)
json.dump(rows,open(out,'w'),ensure_ascii=False,separators=(',',':')); print('inputs',len(rows),'cover',len({g for r in rows for g in r['notices_removal_of']}),'of',len(need))
n=0
def unshare(defs):       # the reference may want every site written once: copy shared ones
    for d,D in defs.items():
        S=D['sites']; 
        if D.get('rules'): continue
        cnt=[0]; new={}
        def cp(s,env):
            e=S[s]; t=f'v{cnt[0]}'; cnt[0]+=1; f=lambda y,en=env:cp(y,en)
            if e[0]=='local': q=['local',env.get(e[1],e[1])]
            elif e[0]=='literal': q=e
            elif e[0]=='let': q=['let',f(e[1]),cp(e[2],{**env,f'{d}.{s}':f'{d}.{t}'})]
            elif e[0]=='call': q=['call',e[1],[f(y) for y in e[2]]]
            elif e[0]=='tuple': q=['tuple',[f(y) for y in e[1]]]
            elif e[0]=='length': q=['length',f(e[1])]
            elif e[0]=='get': q=['get',f(e[1]),f(e[2])]
            elif e[0]=='case': q=['case',e[1],e[2],f(e[3])]
            elif e[0]=='prim': q=['prim',e[1],[f(y) for y in e[2]]]
            else: q=['case_of',f(e[1]),e[2],[[g,cp(b,{**env,f'{d}.{s}.b{i}':f'{d}.{t}.b{i}'})] for i,(g,b) in enumerate(e[3])],None]
            new[t]=q; return t
        r=cp(D['root'],{}); defs[d]={'parameters':D['parameters'],'root':r,'sites':new}
    return defs
for r in need:                                           # the removals on the reference evaluator
    g=(r['d'],r['s']); D2=change(*g,*G[g]); D2[g[0]]=unshare({g[0]:D2[g[0]]})[g[0]] if not D2[g[0]].get('rules') else D2[g[0]]
    x=small[min(see[g])][1]; q=e3.native(doc(x,2*10**7,program=dict(entry='main',definitions=D2)),timeout=500); ok=q[0]=='result' and q[1].startswith('homology'); n+=ok
    if not ok: print('NATIVE DOES NOT ACCEPT',g,q[:2])
print('changed programs that accept a wrong input on the reference evaluator',n,'of',len(need))
