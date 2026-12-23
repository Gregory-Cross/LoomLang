"""Exact arithmetic price recurrence for fixed Pell families; no native simulation."""
from checker import *
from panel import make,solve,period,check_pred,sha
import json,csv,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def plus(*ps):return tuple(sum(x[i] for x in ps) for i in range(3))
def R(k=1):return (k,0,k)
def widths(x,y):
 a,b=bits(x),bits(y);return a,b,max(a,b),bits(2*(a+b+2))
def AP(x,y):
 a,b,m,p=widths(x,y);return a+b+3*(m+1)+4*p,bits(x+y),1
def SP(x,y):
 a,b,m,p=widths(x,y);return a+b+a+4*p+2*(m+1),bits(max(x-y,0)),1
def KP(x,y):
 a,b,m,p=widths(x,y);return a+b+4+4*p+(2*m if a==b else 0),2,1
def TP(x,y):return bits(x)+bits(y)+3,3,1
def ladder(n,w):
 # Base step first (s>n); descending reconstruction exactly matches 0332.
 j=bits(n);s=1<<j;weight=w<<j
 total=plus(R(2),KP(s,n),R(2),TP(0,n))
 for j in range(j-1,-1,-1):
  s=1<<j;weight=w<<j
  Q,r=divmod(n,2*s);z=2*weight*Q
  c=plus(R(2),KP(s,n),R(13),AP(s,s),AP(weight,weight),KP(s,r))
  tail=R() if s>r else plus(R(8),AP(z,weight),SP(r,s),TP(z+weight,r-s))
  oldE=total[2];q=plus(total,c,tail);total=(q[0],q[1],oldE+(18 if s>r else 26))
 return total
def mulprice(a,b):
 c=plus(R(2),KP(a,0))
 if a==0:return plus(c,R())
 c=plus(c,R(2),KP(b,0))
 if b==0:return plus(c,R())
 child=ladder(min(a,b),max(a,b));z=plus(c,R(2),KP(a,b),R(8),child)
 return (z[0],z[1],15+child[2])
class Fast(Meter):
 def call(self,d,xs):
  if d=='mul':
   a,b=xs;assert type(a)==type(b)==int
   w,c,e=mulprice(a,b);self.W+=w;self.C+=c;self.E+=e;return a*b
  return super().call(d,xs)
def fast(doc,d,k,cohort):
 v=make(d,0);m=Fast(doc);got=show(m.run(v));assert got=='pell.0(⟨⟩)'
 x,y=v[1:3]
 return dict(d=d,k=k,cohort=cohort,L=len(v[-1]),digits=len(str(x)),x_bits=bits(x),y_bits=bits(y),W=m.W,C=m.C,E=m.E,within10M=m.W<=10000000)
def main():
 sys.setrecursionlimit(50000);sys.set_int_max_str_digits(0)
 doc=compile_program()
 for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines()):
  m=Fast(doc);got=show(m.run(unpack(r['input'])))
  assert (got,m.W,m.C,m.E)==(r['out'],r['W'],r['C'],r['E']),(r['key'],got,m.W,m.C,m.E)
 print('828 accelerated vs full exact checked',flush=True)
 # Test ceiling and source 59 rows against all small positives
 t={int(r['d']):r for r in csv.DictReader((P/'TABLE.csv').open())}
 src=list(csv.DictReader((P/'SOURCES-TABLE.csv').open()))
 assert len(src)==59 and all((r['x'],r['y'])==(t[int(r['d'])]['x'],t[int(r['d'])]['y']) for r in src)
 print('59 source rows all match',flush=True)
 def ceil(v):
  d,x,y,mode,a0,per=v;L=len(per)
  b=max([bits(d),bits(a0),bits(L+1)]+[bits(z) for t in per for z in t])
  B=max(b,bits(x),bits(y),*(bits(z) for z in solve(d)[0]))
  H=2*B+4;U=lambda t:103+79*(t+2)
  E=594+680*L+(2+7*L)*U(b)+4*U(B)
  return E*(5*H+4+4*bits(4*H+4)),E*(H+1),E
 with (P/'BOUND-CHECKS.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['key','W','C','E','W_bound','C_bound','E_bound'])
  for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines()):
   if r['cohort'] not in ('positive','negative','none'):continue
   u=ceil(unpack(r['input']));assert all(a<=b for a,b in zip([r['W'],r['C'],r['E']],u))
   w.writerow([r['key'],r['W'],r['C'],r['E'],*u])
 print('all 372 accepted bounds hold',flush=True)
 allrows=[];front=[]
 for sign in (1,-1):
  family='power-plus' if sign==1 else 'power-minus';rows=[]
  for k in range(1,1025):
   d=(1<<(2*k))+sign;z=fast(doc,d,k,family);rows.append(z)
   if k%128==0:print(family,k,z['W'],flush=True)
  allrows.extend(rows)
  fits=[r for r in rows if r['within10M']]
  z=max(fits,key=lambda r:r['k']);next=rows[z['k']] if z['k']<len(rows) else None
  print('FRONTIER',family,'k',z['k'],'W',z['W'],'C',z['C'],'E',z['E'],'next',None if next is None else (next['k'],next['W']),flush=True)
  for r in (z,next):
   if r is None:continue
   d=r['d'];v=make(d,0);key=f"scale-{family}-{r['k']}"
   p=check_pred(dict(key=key,input=pack(v),expected='pell.0(⟨⟩)',cohort=family),doc,10000000)
   if r['within10M']:
    assert p['status']=='MODEL_RETURN' and (p['W'],p['C'],p['E'])==(r['W'],r['C'],r['E'])
   else:assert p['status']=='MODEL_WORK_CAP'
   front.append(p)
 # record-like d screen
 small=[(d,len(period(d)[1]),bits(solve(d)[0][0])) for d in range(2,1001) if solve(d)[0] is not None]
 selected=set(x[0] for x in sorted(small,key=lambda t:(t[1],t[0]),reverse=True)[:8]+sorted(small,key=lambda t:(t[2],t[0]),reverse=True)[:8])|{109,181,313,421,541,661,991,994}
 for d in sorted(selected):
  r=fast(doc,d,0,'record-screen');allrows.append(r)
  key=f'scale-record-{d}';p=check_pred(dict(key=key,input=pack(make(d,0)),expected='pell.0(⟨⟩)',cohort='record-screen'),doc,10000000)
  if r['within10M']:assert (p['W'],p['C'],p['E'])==(r['W'],r['C'],r['E'])
  else:assert p['status']=='MODEL_WORK_CAP'
  front.append(p)
 print('record-screen',len(selected), 'max W',max((r['W'],r['d']) for r in allrows if r['cohort']=='record-screen'),flush=True)
 with (P/'SCALE-ALL.jsonl').open('w') as f:
  for r in allrows:f.write(json.dumps(r,separators=(',',':'))+'\n')
 with (P/'SCALE-FRONTIER.jsonl').open('w') as f:
  for r in front:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
 print('complete',len(allrows),len(front),flush=True)
if __name__=='__main__':main()
