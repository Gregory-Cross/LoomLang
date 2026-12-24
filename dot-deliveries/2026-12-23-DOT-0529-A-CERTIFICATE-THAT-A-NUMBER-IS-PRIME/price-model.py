"""Exact division component from the mathematical trace, not full evaluator price."""
import json,collections
from pathlib import Path
base=Path(__file__).parent
def bits(x):return max(1,x.bit_length())
def invoice(x,y):
    a,b=bits(x),bits(y);p=bits(2*(a+b+2));R=a+4
    assert y>0
    if a<b:return a+b+R+8*p+R,R
    B=b+1;K=a-b+1
    return a+b+R+B+8*p+2*B+2*K*(3*B+1)+2*b+3,3+bits(x//y)+bits(x%y)
def predict(data):
    n,nodes=data;events=[]
    def div(x,y):
        events.append(invoice(x,y));return divmod(x,y)
    def power(g,e,n):
        a=1
        while e:
            if e&1:a=div(a*g,n)[1]
            e//=2
            if e:g=div(g*g,n)[1]
        return a
    formula=0
    def D(e):return e.bit_count()+e.bit_length()-1 if e else 0
    for ni,g,rows in nodes:
        if ni==2:continue
        assert power(g,ni-1,ni)==1;formula+=D(ni-1);r=ni-1
        for ix,k in rows:
            q=nodes[ix][0];t,rem=div(ni-1,q);assert rem==0
            assert power(g,t,ni)!=1;formula+=1+D(t)+k
            for _ in range(k):
                r,rem=div(r,q);assert rem==0 and r>0
        assert r==1
    assert formula==len(events)
    return len(events),sum(a for a,b in events),sum(b for a,b in events)
rows={}
for l in (base/'CORPUS.jsonl').open():
    x=json.loads(l)
    if x['kind'] not in ('prime','large'):continue
    n=x['data'][0];d,w,c=predict(x['data']);rows[x['key']]=(n,n.bit_length(),d,w,c)
with (base/'DIVISION-PREDICTED.tsv').open('w') as f:
    print('key\tn\twidth\tcount\twork\tconstruction',file=f)
    for key,row in rows.items():print(key,*row,sep='\t',file=f)
group=collections.defaultdict(list)
for n,b,d,w,c in rows.values():group[b].append((d,w,c))
with (base/'DIVISION-WIDTH.tsv').open('w') as f:
    print('width\tcases\tcount_min\tcount_max\twork_min\twork_max\tconstruction_min\tconstruction_max',file=f)
    for b,zz in sorted(group.items()):
        print(b,len(zz),*(y for i in range(3) for y in (min(v[i] for v in zz),max(v[i] for v in zz))),sep='\t',file=f)
