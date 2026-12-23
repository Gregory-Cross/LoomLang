from pathlib import Path
import json,csv,collections,hashlib
P=Path(__file__).parent;Q=P.parent;D=next((Q/'inputs/dot-deliveries').glob('*0302*'))/'evaluator'
r=json.loads((D/'SUITES-SUMMARY.json').read_bytes())['suites'];t=list(csv.DictReader((D/'SUITE-RUNS.tsv').open(),delimiter='\t'));n=collections.Counter(x['suite'] for x in t)
assert len(r)==13 and len(t)==904 and sum(x['runs'] for x in r)==904 and all(x['runs']==n[x['suite']] for x in r)
print('older suite rows',len(r),'purchases',len(t),'older aggregate bytes',sum(int(x['bytes']) for x in t),'matching aggregate hash reports',sum(x['raw_identity_matches'] for x in r))
# Pure independent arithmetic check of certificate, not runtime price.
A=((1,2,3),(4,5,6),(7,8,9));b=(1,1,2);y=(1,-2,1);bad=(1,-2,2)
def weighted(y):return [sum(y[i]*A[i][j] for i in range(3)) for j in range(3)],sum(y[i]*b[i] for i in range(3))
print('certificate',weighted(y),'bad',weighted(bad));assert weighted(y)==([0,0,0],1) and weighted(bad)==([7,8,9],3)
def bits(n):return max(1,n.bit_length())
def tariff(x,y,op):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='add':return(a+b+3*(m+1)+4*p,bits(x+y))
 if op=='sub':return(2*a+b+2*(m+1)+4*p,bits(max(0,x-y)))
 return(a+b+4+4*p+(2*m if a==b else 0),2)
for x,y,k in [(5,2,'add'),(12,2,'add'),(5,2,'sub'),(5,6,'compare')]:print(x,k,y,tariff(x,y,k))
print('first exact source bytes',len((P/'pages/docs/start/first.json').read_bytes()))
