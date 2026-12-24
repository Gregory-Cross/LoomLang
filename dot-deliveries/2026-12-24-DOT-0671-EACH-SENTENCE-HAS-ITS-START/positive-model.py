"""Paper arithmetic model of small, fully funded positive mathematical starts.
No refusal, fault, wide-operand, or alternate tariff model.
"""
import json,hashlib,sys
from pathlib import Path
def bits(x):assert type(x)is int and x>=0;return max(1,x.bit_length())
PANEL=[('mul',3,5),('mul',7,6),('divmod',13,3),('divmod',25,4),('shl',5,2),('shl',9,1),('shr',13,1),('shr',21,2),('and',6,3),('and',10,5),('or',6,3),('or',10,5),('xor',6,3),('xor',10,5)]
def forecast(op,x,y):
 assert 1<=x<=31 and 1<=y<=7
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='mul':
  v=x*y;R=a+b;T=R+8*p;gamma=a*b+2*R;c=bits(v)
 elif op=='divmod':
  assert a>=b
  q,r=divmod(x,y);v=f'⟨{q},{r}⟩';B=b+1;K=max(1,a-b+1);R=a+4;T=B+K+8*p;gamma=B+K*(B+1)+b+R;c=3+bits(q)+bits(r)
 elif op=='shl':
  v=x<<y;R=a+2**b-1;p=bits(2*(R+2));T=4*p;gamma=b+R;c=bits(v)
 elif op=='shr':
  assert b<=bits(a)
  v=x>>y;lower=0 if b==1 else 2**(b-1);R=max(1,a-lower);p=bits(2*(a+2));T=4*p;gamma=b+R;c=bits(v)
 else:
  v={'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y}[op]()
  R=min(a,b) if op=='and' else m;T=4*p;gamma=R+1;c=bits(v)
 # entry plus two paid reads; each has work 1, construction 0.
 return v,[3+a+b+R+T+gamma,c]
def raw(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def document(name,op,x,y):
 t={'x':x};yl='x' if x==y else 'y'
 if yl=='y':t['y']=y
 return {'batch':'math671','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'positive-math','schedule':'no-external-interruption','scope':'serial-root'},'pool':t,'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':10000,'C':10000},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'n','sites':{'n':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',yl]}}}},'selection':['d','entry',1]}
if __name__=='__main__':
 T=Path(sys.argv[1]);T.mkdir(parents=True,exist_ok=True);out=[]
 for i,(op,x,y) in enumerate(PANEL,1):
  name=f'positive-{i:02d}';v,paid=forecast(op,x,y);d=document(name,op,x,y);b=raw(d)
  (T/(name+'.json')).write_bytes(b)
  out.append({'name':name,'mathematical_operation':op,'x':x,'y':y,'expected':v,'paid':paid,'start_sha256':hashlib.sha256(b).hexdigest()})
 assert out[2]['expected']=='⟨4,1⟩' and out[2]['paid']==[88,7] # independent check against published E4-i
 (T/'FORECAST.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
