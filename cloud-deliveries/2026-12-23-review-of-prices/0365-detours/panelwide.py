"""usage: panelwide.py WORK SRC365. Items 2 to 5 of ADDITIONS.md over all 40 starts."""
import sys,csv,glob,copy,collections as C
from ev import *
from panel import load
from refrun import ref
W,X=sys.argv[1:3];S,_=load(X);D0=glob.glob(W+'/../src/0365*/dot-deliveries/2026*')[0]
cat={}
for r in csv.DictReader(open(D0+'/DEFINITION-COST.tsv'),delimiter='\t'):cat.setdefault(r['definition'],set()).add(r['category'])
kind=lambda d:next(iter(cat[d]))if len(cat.get(d,()))==1 else'residual'
ARM={'eq':('false','true','false'),'lt':('true','false','false'),'le':('true','true','false')}
def inline(g):
    g=copy.deepcopy(g)
    for d,f in g['definitions'].items():
        Z=f['sites']
        for s,n in list(Z.items()):
            if n[0]=='call'and n[1]in ARM and d not in ARM:
                q=[f'{s}_{i}'for i in range(4)];Z[q[0]]=['prim','compare',n[2]]
                for i,a in zip(q[1:],ARM[n[1]]):Z[i]=['literal',a]
                Z[s]=['case_of',q[0],'order',[[j,i]for j,i in enumerate(q[1:])],None]
    return g
T=C.defaultdict(C.Counter);agree=runs=0;sites=C.Counter();sp=set()
for n,k,f,g,pool,x,dec in S:
    v,t,acc,log=run(g,pool,x);D=g['definitions'];c=T[n];c['W']+=t[0]
    if n in('0346','0348','0359'):
        h=inline(g);v2,t2,_,_=run(h,pool,x);assert repr(v)==repr(v2)and t[1]==t2[1];c['in place']+=t[0]-t2[0]
        if n not in sp:sp.add(n);sites['old']+=sum(len(q['sites'])for q in D.values());sites['new']+=sum(len(q['sites'])for q in h['definitions'].values())
        z,*_=ref(h,x,pool,dec,k);runs+=1;agree+=[sum(q[i]for q in z.values())for i in range(3)]==t2
        cur=None
        for d,s,w,_ in log:
            z=D[d]['sites'].get(s)
            if z and z[0]=='call'and z[1]in ARM:cur=d
            if d in ARM:c['compare for shape'if kind(cur)=='shape validations'else'compare for others']+=w
    for (d,s,r),z in acc.items():
        if s=='entry':continue
        q=D[d]['sites'][s]
        if r=='get.inside'and kind(d)=='residual':c['get field'if D[d]['sites'][q[2]][0]=='literal'else'get table']+=z[0]
        if q[0]=='call'and q[1]==d:
            ps=D[d]['parameters'];same=sum(D[d]['sites'][a]==['local',f'{d}.{p}']for p,a in zip(ps,q[2]))
            tail=False;todo=[D[d].get('root')]if'root'in D[d]else[u['body']for u in D[d]['rules']]
            while todo:
                y=todo.pop();tail|=y==s;w=D[d]['sites'][y]
                todo+=[w[2]]if w[0]=='let'else[a for _,a in w[3]]+([w[4]]if w[4]else[])if w[0]=='case_of'else[]
            if tail:c['loop calls']+=z[0];c['loop unchanged']+=z[0]*same
tot=C.Counter()
for n,c in T.items():tot+=c;print(n,dict(c))
print('all',dict(tot));w=tot['W']
print('eq/lt/le in place: saves',tot['in place'],f'W = {100*tot["in place"]/w:.1f}%; sites',dict(sites),f'; reference evaluator agrees on {agree} of {runs}')
print('loops: calls and unchanged parameters',tot['loop calls']+tot['loop unchanged'],f'W = {100*(tot["loop calls"]+tot["loop unchanged"])/w:.1f}%')
