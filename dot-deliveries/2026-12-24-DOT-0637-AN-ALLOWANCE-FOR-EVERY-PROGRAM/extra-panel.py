"""Five fixed benign sizes each for binary plain distance and packed colouring."""
import pathlib,json,sys
D=pathlib.Path(__file__).parent
sys.path.insert(0,str(D/'binary-helper'))
from bound import allowance
from formulas import colouring
P=pathlib.Path(sys.argv[1]);old=next((P/'dot-deliveries').glob('*0631*'))
rows=[]
for m,n in [(1,3),(2,3),(3,3),(4,4),(5,5)]:
 if m==1:G=[[1,1,1]];d=3
 else:G=[[int(i==j)for j in range(n)]for i in range(m)];d=1
 W=[[sum(G[i][j]for i in range(m)if s>>i&1)%2 for j in range(n)]for s in range(1<<m)]
 co=[1]+[0]*(m-1);data=dict(question=dict(n=n,G=G,d=d,claim='plain'),evidence=dict(witness=[co,W[1]],lower=W))
 rows.append(dict(number='13',n=n,m=m,data=data,grant=allowance(n,m,d),expected='code.0(⟨⟩)'))
oldrows=json.load(open(old/'native/PLAN.json'))
for n in [0,3,5,8,12]:
 r=next(x for x in oldrows if x['name']==f'panel-packed-size-{n}')
 x=r['data'];rows.append(dict(number='20',n=n,data=x,grant=colouring(x[0],x[1]),expected=1))
print(json.dumps(rows,separators=(',',':')))
