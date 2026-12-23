"""choose.py S SETFOLDER : writes starts.jsonl and SET.tsv from the candidates, their keys and (if there) the faults that they catch"""
import json,sys,os; S,OUT=sys.argv[1:3]; T='/home/user/LoomLang/cloud-deliveries/2026-12-23-set-for-seven/tools'; sys.path[:0]=[S+'/w',T]
from collections import defaultdict,Counter
from cover import cover
from sentences import sentence
P=[json.loads(l) for l in open(S+'/w/all.jsonl')]; K=[set(q or ()) for q in json.load(open(S+'/w/keysall.json'))]
name=lambda i: json.loads(P[i][1])['start']
def dump(o): return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))
F=[set() for _ in P]                      # faults caught, as keys "fault:..."
if os.path.exists(S+'/w/kills.json'):
    from kills import sig
    by=defaultdict(list)
    for i,(_,d) in enumerate(P): by[sig(json.loads(d))].append(i)
    for f,ks in json.load(open(S+'/w/kills.json')).items():
        for k in ks:
            for i in by.get(k,()): F[i].add('fault:'+f)
A=[a|b for a,b in zip(K,F)]
best={}
for i in range(len(P)):
    if not A[i] or 'limit-shl' in P[i][1]: continue
    s=frozenset(A[i])
    if s not in best or len(P[i][1])<len(P[best[s]][1]): best[s]=i
order=sorted(best.values(),key=lambda i:-len(A[i])); keep=[]
for i in order:
    if not any(A[i]<=A[j] for j in keep): keep.append(i)
small,lb,st=cover({i:A[i] for i in keep},{i:len(P[i][1])/1e8 for i in keep},55); print('small',len(small),'bound',lb,'status',st)
# the large set: for every key two documents that are about little else, and for every fault two that catch it
have=set(small); reason={}
everykey=sorted({k for a in A for k in a}); single=[i for i in sorted(best.values(),key=lambda i:(len(P[i][1]))) if not name(i).startswith(('all-','kinds-','old-three','formed-zeros'))]
holders=defaultdict(list)
for i in single:
    for k in A[i]: holders[k].append(i)
rare=Counter(k for a in A for k in a)
chosen=[]
for k in sorted(everykey,key=lambda k:len(holders[k])):
    n=sum(k in A[i] for i in chosen)
    for i in sorted(holders[k],key=lambda i:(len(K[i]),len(P[i][1]))):
        if n>=2: break
        if i not in chosen: chosen.append(i); reason[i]=k; n+=1
for i in small:
    if i not in reason: reason[i]=min(A[i],key=lambda k:(rare[k],k))
all_=sorted(set(chosen)|have,key=lambda i:(i not in have,P[i][0]!='MINE',i)); print('large',len(all_),Counter(P[i][0] for i in all_))
# one name for each document
used=Counter(); rows=[]; docs=[]
TAG={'0429':'c','S7':'e','WIDE':'w','HAND':'h','TWELVE':'p','KEPT':'k','MIN14':'c','SET15':'c','0430':'r','MINE':'m','OCF':'f','CF':'g'}
FROM={'0429':'dot/0429','S7':'seven-in-todays-evaluator','WIDE':'review-of-seven, wide','HAND':'review-of-seven, hand','TWELVE':'page-and-design','KEPT':'review-of-compiled-seven','MIN14':'dot/0443','SET15':'dot/0443','0430':'dot/0430','MINE':'this delivery','OCF':'this delivery, for a changed evaluator','CF':'this delivery, for a changed program'}
for i in all_:
    n=name(i)
    if used[n] or any(name(j)==n and j!=i for j in all_): n=TAG[P[i][0]]+'-'+n
    assert not used[n],n; used[n]+=1
    j=json.loads(P[i][1]); j['batch']='E4S'; j['start']=n; docs.append(dump(j))
    k=reason[i]; k=min((q for q in K[i]),key=lambda q:(rare[q],q)) if k.startswith('fault:') else k
    pl,q=sentence(k); rows.append([n,'small' if i in have else 'large',FROM[P[i][0]],k,pl,q.replace('\t',' '),str(len(K[i]))])
os.makedirs(OUT,exist_ok=True)
open(OUT+'/starts.jsonl','w').write(''.join(d+'\n' for d in docs)); open(OUT+'/SET.tsv','w').write('name\tset\tfrom\tkey\tplace\tsentence\tkeys shown\n'+''.join('\t'.join(r)+'\n' for r in rows))
json.dump({'small':small,'large':all_},open(S+'/w/chosen.json','w'))
print('faults not caught by small',len({f for a in F for f in a}-{f for i in small for f in F[i]}),'large',len({f for a in F for f in a}-{f for i in all_ for f in F[i]}))
print('keys',len({k for i in all_ for k in K[i]}))
