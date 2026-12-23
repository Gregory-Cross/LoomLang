"""Exact E3 full-success prices and conservative static event ceilings."""
from checker import *
import sys,json,hashlib
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
LOOPS={'vecScan','matrixScan','weight','zeroRows','colParity','wordScan','pow2','plainWord','pairLoop','blocks','dot','orthRow','orth','residue','resRows','subsetLoop','sequence','pivot','sameSuccessor','subsetParity','syndrome','setScan','sortScan'}
def block(name,chain=()):
 assert name not in chain,name
 sites=PROGRAM['definitions'][name]['sites']
 return len(sites)+sum(block(s[1],chain+(name,)) for s in sites.values() if s[0]=='call' and s[1] not in LOOPS)
K={k:block(k) for k in sorted(LOOPS|{'check'})}
def digit(x):
 if type(x)==int:return bits(x)
 if type(x)==tuple:return max((digit(v) for v in x),default=1)
 if type(x)==Case:return digit(x.p)
 raise TypeError(x)
def bound(obj):
 n,G,d,mode,w,ev=obj;m=len(G);r=t=S=N=0
 E=1+K['check']+(m+1)*K['matrixScan']+m*(n+1)*K['vecScan']
 if mode==3:E+=(m+1)*K['zeroRows']+m*(n+1)*K['weight']
 else:
  E+=(m+n+2)*K['vecScan']+(n+1)*K['wordScan']+n*(m+1)*K['colParity']
  if mode==0:
   N=1<<m;E+=(m+1)*K['pow2']+(n+1)*(K['vecScan']+K['weight'])+(m+1)*K['blocks']+(N-1+m)*K['pairLoop']+(N-1)*(n+1)*K['plainWord']
  elif mode==2:
   H,q,t,sets,R=ev;r=len(H);S=len(sets)
   E+=(r+1)*K['matrixScan']+r*(n+1)*K['vecScan']
   E+=(m+1)*K['orth']+m*(r+1)*K['orthRow']+m*r*(n+1)*K['dot']
   if q!=1:E+=(m+1)*K['resRows']+m*(n+1)*K['residue']
   if q==4:E+=(m+1)*K['orth']+m*(m+1)*K['orthRow']+m*m*(n+1)*K['dot']
   E+=(S+1)*K['setScan']+S*(t+1)*K['subsetLoop']+S*(r+1)*K['syndrome']+S*r*(t+1)*K['subsetParity']+(S-1)*(t+1)*K['pivot']+(S+1)*(t+1)*K['sequence']+S*(t+1)*K['sameSuccessor']+(S+1)*K['sortScan']
 B=max(digit(obj),bits(n+m+r+S+N+10),r+1)+2
 U=5*B+4+4*bits(4*B+4);return dict(B=B,E_bound=E,W_bound=E*U,C_bound=E*(B+1))
def model_one(r,cap=10**7):
 x=unpack(r['input']);base=dict(r);base['root_sha256']=sha(encode(r['input']))
 doc=document(x,r['key'],{'W':cap,'C':10**9});m=Meter(doc,cap)
 try:
  val=m.run();claim=val.j if isinstance(val,Case) and val.ch=='code' and val.p==() else None
  q=dict(base,status='MODEL_RETURN',out=show(val),claim=claim,match=claim==r['expected'],W=m.W,C=m.C,E=m.E,rows=dict(sorted(m.rows.items())))
  if claim is not None:
   b=bound(x);assert m.W<=b['W_bound'] and m.C<=b['C_bound'] and m.E<=b['E_bound'],(r['key'],b,q);q['bound']=b
  doc['grant']={'W':m.W,'C':m.C};raw=encode(doc);q.update(sha256=sha(raw),bytes=len(raw));return q
 except WorkCap as ex:
  W,C,E,row,w,c=ex.args[0];assert W+w>cap
  return dict(base,status='MODEL_WORK_CAP',paid_prefix_W=W,paid_prefix_C=C,E=E,next_row=row,next_quote=[w,c],W_lower=W+w)
def main():
 rows=json.loads((P/'PANEL.json').read_text());assert len(rows)==251
 (P/'BLOCKS.json').write_bytes(encode(K));print('blocks',K,flush=True)
 with (P/'PREDICTIONS.jsonl').open('x') as f:
  for i,r in enumerate(rows):
   v=model_one(r);assert v['status']!='MODEL_RETURN' or v['match'],v
   f.write(compact(v)+'\n');f.flush()
   if v['status']!='MODEL_RETURN' or (i+1)%25==0:print(r['key'],v['status'],v.get('W',v.get('W_lower')),i+1,flush=True)
 print('model complete',len(rows),flush=True)
if __name__=='__main__':main()
