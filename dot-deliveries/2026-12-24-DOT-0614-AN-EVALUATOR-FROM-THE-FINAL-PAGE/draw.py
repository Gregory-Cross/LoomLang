"""Frozen benign structural generator. No evaluator import; derive prices from pages."""
import json,random,sys,hashlib
from pathlib import Path
R=random.Random(61420261224)
bits=lambda a:max(1,a.bit_length())
ops=['add','sub','compare','mul','divmod','shl','shr','and','or','xor']
def rate(op,x,y,kind):
 a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
 if kind: return (1 if kind in [1,3] else a)+(1 if kind in [2,3] else b)+1,0,None
 if op=='add': return a+b+3*(m+1)+4*p,bits(x+y),x+y
 if op=='sub': return 2*a+b+4*p+2*(m+1),bits(max(0,x-y)),max(0,x-y)
 if op=='compare': return a+b+4+4*p+(2*m if a==b else 0),2,None
 if op=='mul': return a+b+4*(a+b)+8*p+a*b,bits(x*y),x*y
 if op=='divmod':
  if not y:return a+b+4,3,None
  if a<b:return a+b+2*(a+4)+8*p,a+4,None
  B,K=b+1,max(1,a-b+1);q,r=divmod(x,y);return a+b+(a+4)+B+K+8*p+B+K*(B+1)+b+(a+4),3+bits(q)+bits(r),None
 if op=='shl':
  if not x:return a+b+2+4*bits(6),1,0
  res=x<<y; rr=a+2**b-1;return a+2*b+2*rr+4*bits(2*(rr+2)),bits(res),res
 if op=='shr':
  l=0 if b==1 else 2**(b-1); near=b<=bits(a);rr=max(1,a-l) if near else 1
  return a+b+rr+4*bits(2*(a+2))+(b+rr if near else 1),bits(x>>y),x>>y
 res={'and':x&y,'or':x|y,'xor':x^y}[op];rr=min(a,b) if op=='and' else m
 return a+b+2*rr+4*p+1,bits(res),res
def mk(i):
 op=ops[i%10]; j=i//10; shape=j%4; mode=(j//4)%8; kind=0 if j%11 else 1+(j//11)%3
 x=R.randrange(0,1<<R.randrange(1,15)); y=R.randrange(0,1<<R.randrange(1,7))
 if j%13==0:x=0
 if j%17==0:y=0
 if j%19==0:y=x
 if op=='shl': y%=65
 pool={'x':x};xl='x';yl='x' if y==x else 'y'
 if y!=x:pool['y']=y
 if kind:
  pool['e']=['tuple',[]];pool['t']=['case','truth',2,1,'e']
  if kind in (1,3):xl='e'
  if kind in (2,3):yl='t'
 # call d->f ruled; f body either op, tuple(op, local), call g, or call g containing tuple.
 d={'parameters':['p'],'root':'go','sites':{'go':['call','f',['x','y']],'x':['literal',xl],'y':['literal',yl]}}
 tail=shape>=2; wrapped=shape%2==1
 f={'parameters':['p','q'],'rules':[{'patterns':[['var','a'],['var','b']],'body':'go' if tail else ('out' if wrapped else 'op')}],'sites':{}}
 defs={'d':d,'f':f}
 if tail:
  f['sites']={'go':['call','g',['x','y']],'x':['local','f.r0.a'],'y':['local','f.r0.b']}
  g={'parameters':['a','b'],'sites':{},'root':'out' if wrapped else 'op'};defs['g']=g; owner='g';sites=g['sites']; a='g.a'; b='g.b'
 else:owner='f';sites=f['sites']; a='f.r0.a';b='f.r0.b'
 sites.update({'op':['prim',op,['l','r']],'l':['local',a],'r':['local',b]})
 if wrapped:sites.update({'out':['tuple',['op','more']],'more':['local',a]})
 w,c,val=rate(op,x,y,kind); prefix=9 if tail else 6
 W=prefix+w+1000;C=c+1000; schedule='no-external-interruption'
 if mode==1: W=prefix+w-1
 if mode==2: C=max(0,c-1)
 if mode==3: W=prefix+w-1;C=max(0,c-1)
 if mode in (4,5,6):schedule={'selection':[owner,'op',1],'after':['before-quote','hold','commit'][mode-4],'cause':'draw614'}
 if mode==7: W=prefix; C=0
 doc={'batch':'dot614','start':f'p{i:04}', 'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':schedule,'scope':'serial-root'},'pool':pool,'admissions':{'h':xl},'offered':['h'],'builtin_pool':[],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':defs},'selection':[owner,'op',1]}
 return doc
if __name__=='__main__':
 dst=Path(sys.argv[1])
 with dst.open('wb') as f:
  for i in range(2000):f.write(json.dumps(mk(i),ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 print(hashlib.sha256(dst.read_bytes()).hexdigest(),dst.stat().st_size)
