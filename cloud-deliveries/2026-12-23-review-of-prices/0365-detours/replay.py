"""usage: replay.py WORK SRC365 [--plant]. All 40 starts, own evaluator, every site against the ledger; then all products."""
import sys,json,csv,glob,collections as C
import ev
from ev import *
from panel import load
W,X=sys.argv[1:3];sys.setrecursionlimit(20000)
if '--plant' in sys.argv:
    p0=ev.price;ev.price=lambda o,x,y:(lambda r:(r[0],r[1]+(o=='sub'),*r[2:]))(p0(o,x,y))
exp=C.defaultdict(dict)
for r in csv.DictReader(open(W+'/SITES.tsv'),delimiter='\t'):exp[r['card'],r['key']][r['definition'],r['site'],r['row']]=[int(r[k])for k in'WCE']
D=glob.glob(W+'/../src/0365*/dot-deliveries/2026*')[0]
pr={(r['card'],r['key']):r for r in map(json.loads,open(D+'/PROGRAMS.jsonl'))}
rc={(r['card'],r['key']):r for r in map(json.loads,open(D+'/REWRITE-CASES.jsonl'))}
st=json.load(open(D+'/STATIC.json'));S,_=load(X);good=0;rows=[];gs=set()
for n,k,f,g,pool,x,dec in S:
    tgt='mul' if n=='0353' else 'nmul'
    assert sha(g)==pr[n,k]['graph_sha'];gs.add(sha(g));q=[z for f_ in g['definitions'].values()for z in f_['sites'].values()];u=st[sha(g)]
    assert dict(C.Counter(z[0]for z in q))==u['ops']and len(q)==u['sites']and sum(z[0]=='call'and z[1]==d for d,f_ in g['definitions'].items()for z in f_['sites'].values())==u['self_call_sites']
    v,t,acc,_=run(g,pool,x,tgt)
    a={q:z for q,z in acc.items()if q[1]!='entry'};b={q:z for q,z in exp[n,k].items()if q[1]!='entry'}
    ok=a==b and t==pr[n,k]['price'];good+=ok
    q=run.seen;rem=[sum(z[4][i]for z in q)for i in range(3)];ad=[sum(price('mul',*z[2])[1]for z in q),sum(price('mul',*z[2])[2]for z in q),len(q)]
    pk=len(q)==rc[n,k]['multiplications'] and(rem,ad)==(rc[n,k]['removed'],rc[n,k]['added'])and all(z[3]==z[2][0]*z[2][1]for z in q)
    print(n,k,v,t,'all',len(b),'site rows equal'if ok else'DIFFERENT','; products',len(q),'equal'if pk else'DIFFERENT')
    c=C.Counter((*z[2],*z[4])for z in q);rows+=[(n,k,*z,m)for z,m in sorted(c.items())]
print('graphs equal to the public programs',len(gs),'; starts equal at every site',good,'of',len(S))
if '--plant' not in sys.argv:
    open(W+'/products.tsv','w').write('card\tkey\tx\ty\tW\tC\tE\ttimes\n'+''.join('\t'.join(map(str,r))+'\n'for r in rows))
