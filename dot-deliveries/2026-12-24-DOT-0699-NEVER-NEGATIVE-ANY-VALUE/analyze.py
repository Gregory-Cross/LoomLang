"""Compare only the 30 previously archived ordinary mathematical runs;
no user-input parser, evaluator launches, or host stress."""
import csv,json,math,sys,statistics
from pathlib import Path
p=Path(sys.argv[1]);o=Path(sys.argv[2])
def bits(x):return max(1,x.bit_length())
def bill(B,L,E):
    q=bits(4*B+4);d=bits(E);u=2**d-1
    SH=3*L+2*d+2*u+4*bits(2*(L+u+2))
    return ((B*B+29*B+24*q+31,3*B+4),
            (B*B+53*B+36*q+74+2*SH,10*B+8),
            (7*B*B+127*B+96*q+99,16*B+6),
            (30*B+16*q+71,5*B+4))
def sums(data):
    P=data['question']['polynomial'];W=data['evidence']['squares'];ps=[P]+[q for w,q in W]
    k=len(W);m=sum(len(p) for p in ps);V=sum(len(e) for p in ps for _,e in p);N=max([len(e) for p in ps for _,e in p]+[0])
    sz=lambda p:sum(abs(c) for c,e in p);top=lambda p:max([d for c,e in p for d in e]+[0])
    A=sz(P);G=[sz(Q) for w,Q in W];w=[abs(w) for w,Q in W];S=A+sum(wi*gi*gi for wi,gi in zip(w,G));K=max([1,S,A]+[g*g for g in G]+w)
    h=1+max([0,(top(P)+1)//2]+[top(Q) for w,Q in W]);t=2*h-1;sig=S.bit_length()
    I=t**N-1;J=max([sum(d*t**i for i,d in enumerate(e)) for p in ps for c,e in p]+[0])
    E=sig*I;E1=sig*J
    b0=bits(max(4,2*h,sig,I,E,m,k,N,V,K));L=bits(max(4,2*h,sig,J,E1,m,k,N,V,K))
    B=b0+2*E;M=L+E1;X=L+2*E1
    old=bill(B,b0,E);tight=(bill(L,L,E1)[0],bill(M,L,E1)[1],bill(X,L,E1)[2],bill(L,L,E1)[3])
    counts=(V+m,m+k+1,k+1,1)
    short=((B*B+53*B+79,3*B+4),(B*B+103*B+170,10*B+8),(7*B*B+223*B+291,16*B+6),(46*B+103,5*B+4))
    bound=lambda rows:[[n*x for x in row] for n,row in zip(counts,rows)]
    total=lambda rows:[sum(row[i] for row in rows) for i in (0,1)]
    a,b,c=map(bound,(old,tight,short))
    assert all(x<=y<=z for r,s,t_ in zip(b,a,c) for x,y,z in zip(r,s,t_))
    return dict(k=k,m=m,V=V,N=N,S=S,K=K,h=h,t=t,sigma=sig,I=I,J=J,E=E,E1=E1,b0=b0,B=B,L=L,M=M,X=X,old=total(a),tight=total(b),short=total(c),oldbody=a,tightbody=b)
models={x['name']:x for x in map(json.loads,(p/'MODEL-PANEL.jsonl').read_text().splitlines())}
archive={x['offer']:x for x in map(json.loads,(p/'NATIVE-PANEL.log').read_text().splitlines()[1:])}
rows=[];names=('place','poly','squares','main')
for f in sorted((p/'panel').glob('*.json')):
    a=archive[f.name];model=models[f.name];q=sums(json.loads(f.read_text())['data']);paid=a['paid']
    assert q['old']==[a['grant']['W'],a['grant']['C']]
    assert all(x<=y for x,y in zip(paid,q['tight']))
    assert model['paid']==paid
    rows.append(dict(name=f.stem,paid=paid,paidbody=[model['by_body'][name] for name in names],**q))
assert len(rows)==30
(o/'COMPARISON.json').write_text(json.dumps(rows,indent=2)+'\n')
with (o/'COMPARISON.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['offer','variables','terms','digits','squares','I','J','B','L','M','X','oldW','oldC','tightW','tightC','shortW','shortC','paidW','paidC'])
    for x in rows:wr.writerow([x['name'],x['N'],x['m'],x['V'],x['k'],x['I'],x['J'],x['B'],x['L'],x['M'],x['X'],*x['old'],*x['tight'],*x['short'],*x['paid']])
stats=dict(count=len(rows),all_old_and_paid_verified=True,bodies=names,body={})
for i,name in enumerate(names):
    stats['body'][name]={k:[sum(r[k][i][j] for r in rows) for j in (0,1)] for k in ('oldbody','tightbody','paidbody')}
for j,n in enumerate(('W','C')):
    old=[r['old'][j]/r['paid'][j] for r in rows];tight=[r['tight'][j]/r['paid'][j] for r in rows];red=[r['tight'][j]/r['old'][j] for r in rows]
    stats[n]=dict(old_paid_ratio=[min(old),statistics.median(old),max(old)],tight_paid_ratio=[min(tight),statistics.median(tight),max(tight)],tight_over_old=[min(red),statistics.median(red),max(red)],total_old=sum(r['old'][j] for r in rows),total_tight=sum(r['tight'][j] for r in rows),total_paid=sum(r['paid'][j] for r in rows),strict_reduction=sum(r['tight'][j]<r['old'][j] for r in rows))
(o/'COMPARISON-SUMMARY.json').write_text(json.dumps(stats,indent=2)+'\n')
# Ordinary exact symbolic family: k copies of (x_N+1)^2.
def family(N,k):
    exp=lambda d:[0]*(N-1)+[d]
    data={'question':{'polynomial':[[k,exp(2)],[2*k,exp(1)],[k,exp(0)]]},'evidence':{'squares':[[1,[[1,exp(1)],[1,exp(0)]]] for _ in range(k)]}}
    return sums(data)
with (o/'GROWTH.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['variables','squares','terms','digits','I','J','B','L','M','X','oldW','oldC','tightW','tightC','shortW','shortC'])
    for n,k in [(n,2) for n in range(1,9)]+[(3,k) for k in (1,2,4,8,16,32,64)]:
        x=family(n,k);wr.writerow([n,k,x['m'],x['V'],x['I'],x['J'],x['B'],x['L'],x['M'],x['X'],*x['old'],*x['tight'],*x['short']])
print(json.dumps(stats,indent=2))
