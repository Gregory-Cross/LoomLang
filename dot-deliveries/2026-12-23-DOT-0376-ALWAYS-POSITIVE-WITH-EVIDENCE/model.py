"""Exact E3 site model and conservative accepted price bound, independent of factor proposer."""
from checker import *
import time
LOOPS={'vecScan','matScan','symScan','triScan','weightScan','tripleDot','matrixIdentity','nonzero','rowDot','kernel','quadratic','ladder'}
def block(name,path=()):
 assert name not in path,name
 ss=PROGRAM['definitions'][name]['sites'];return len(ss)+sum(block(a[1],path+(name,)) for a in ss.values() if a[0]=='call' and a[1] not in LOOPS)
K={k:block(k) for k in sorted(LOOPS|{'checkForm'})}
def digit(x):
 if type(x)==int:return bits(x)
 if type(x)==tuple:return max((digit(a) for a in x),default=1)
 if isinstance(x,Case):return bits(iz(x) if iz(x)>=0 else -iz(x))
 raise TypeError(x)
def bound(x):
 n,A,mode,c=x;H=4*digit(x)+2*bits(n+1)+12
 E=1+K['checkForm']+(n+1)*K['matScan']+n*(n+1)*K['vecScan']+(1+n*(n+1))*K['symScan']
 if mode==2:E+=(n+1)*(K['vecScan']+K['nonzero']+K['quadratic'])+n*(n+1)*K['rowDot']
 else:
  E+=(n+1)*K['matScan']+(n+1)*(n+1)*K['vecScan']+(1+n*(n+1))*(K['triScan']+K['matrixIdentity'])+(n+1)*K['weightScan']+n*n*(n+1)*K['tripleDot']
  if mode==1:E+=(n+1)*(K['vecScan']+K['nonzero']+K['kernel'])+n*(n+1)*K['rowDot']
 # Every initial ladder call corresponds to a written site in counted non-ladder blocks.
 E*=1+(H+3)*K['ladder'];U=5*H+4+4*bits(4*H+4)
 return dict(H=H,E_bound=E,W_bound=E*U,C_bound=E*(H+1))
def walks(d):
 memo={}
 def count(k):
  if k not in memo:
   a=d['pool'][k];memo[k]=1 if type(a)==int else 1+sum(count(v) for v in a[1]) if a[0]=='tuple' else 1+count(a[4])
  return memo[k]
 return count(d['admissions']['input'])+sum(count(a[1]) for de in d['program']['definitions'].values() for a in de['sites'].values() if a[0]=='literal')
def one(r,cap=10**7):
 x=unpack(r['input']);d=document(x,r['key'],{'W':cap,'C':10**9});base=dict(r,walk_count=walks(d),root_sha256=sha(encode(r['input'])));t=time.monotonic()
 if base['walk_count']>100000:return dict(base,status='ADMISSION_BOUND')
 m=Meter(d,cap)
 try:
  a=m.run();got=a.j if isinstance(a,Case) and a.ch=='form' and a.p==() else None;assert got==r['expected'],(r['key'],got,r['expected'],show(a));q=dict(base,status='MODEL_RETURN',claim=got,result=show(a),W=m.W,C=m.C,E=m.E,rows=m.rows,match=True)
  if got is not None:
   b=bound(x);assert m.W<=b['W_bound'] and m.C<=b['C_bound'] and m.E<=b['E_bound'],(r['key'],b);q['bound']=b
  d['grant']={'W':m.W,'C':m.C};raw=encode(d);q.update(sha256=sha(raw),bytes=len(raw),seconds=round(time.monotonic()-t,6));return q
 except WorkCap as ex:
  W,C,E,row,w,c=ex.args[0];assert W+w>cap;return dict(base,status='MODEL_WORK_CAP',paid_prefix_W=W,paid_prefix_C=C,E=E,next_row=row,next_quote=[w,c],W_lower=W+w,seconds=round(time.monotonic()-t,6))
def main():
 A=json.loads((P/'PANEL.json').read_text());assert len(A)==255;(P/'BLOCKS.json').write_bytes(encode(K));print('blocks',K,flush=True)
 with (P/'PREDICTIONS.jsonl').open('x') as f:
  for i,r in enumerate(A):
   q=one(r);f.write(encode(q).decode());f.flush()
   if i<15 or (i+1)%20==0 or q['status']!='MODEL_RETURN':print(r['key'],q['status'],q.get('W',q.get('W_lower')),q.get('C'),q.get('E'),flush=True)
 print('complete',len(A),flush=True)
if __name__=='__main__':main()
