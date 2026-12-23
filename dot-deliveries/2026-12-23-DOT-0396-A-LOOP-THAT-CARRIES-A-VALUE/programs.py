from pathlib import Path
import json
P=Path(__file__).parent
V=lambda x:['var',x]
L=lambda x:['lit',x]
C=lambda d,*a:['call',d,*a]
G=lambda s,i:['get',s,L(i)] if type(i)==int else ['get',s,i]
A=lambda a,b:['add',a,b]
S=lambda a,b:['sub',a,b]
N=lambda v:['length',v]
T=lambda *a:['tuple',*a]
B=lambda x,a,b:['let',x,a,b]
CMP=lambda a,b:['compare',a,b]
Q=lambda e,ch,j,yes,no:['choose',e,ch,[[j,yes]],no]
Z=lambda a,b,l,e,g:['choose',CMP(a,b),'order',[[0,l],[1,e],[2,g]],None]
F=lambda ps,body:{'params':ps.split(),'body':body}
K=lambda j:['caseLit','order',j]
s=V('s');x=V('x');g=lambda i:G(s,i)
def mul():
 return F('a b',Z(V('b'),L(0),L(0),L(0),A(V('a'),C('mul',V('a'),S(V('b'),L(1))))))
def rem():
 return F('a b',Q(CMP(V('a'),V('b')),'order',0,V('a'),C('rem',S(V('a'),V('b')),V('b'))))
def drive(d,mode,name,test,step,exact):
 if mode=='self':
  d[name]=F('s limit',Q(C(test,s),'order',2,C(name,C(step,s),V('limit')),s))
 elif mode=='count':
  ss=V('carry');body=C(step,ss) if exact else Q(C(test,ss),'order',2,C(step,ss),ss)
  d[name]=F('s limit',['for','i','carry',V('limit'),s,body])
 else:
  ss=V('carry');d[name]=F('s limit',['while','carry',s,C(test,ss),'order',2,C(step,ss)])
def program(task,mode):
 d={}
 if task=='sum':
  seed=T(x,L(0));limit=x;out=1
  d['test']=F('s',CMP(g(0),L(0)));d['step']=F('s',T(S(g(0),L(1)),A(g(1),g(0))))
 elif task=='power':
  seed=T(G(x,1),L(1),G(x,0));limit=G(x,1);out=1
  d['mul']=mul();d['test']=F('s',CMP(g(0),L(0)));d['step']=F('s',T(S(g(0),L(1)),C('mul',g(1),g(2)),g(2)))
 elif task=='euclid':
  seed=T(G(x,0),G(x,1));limit=G(x,1);out=0
  d['rem']=rem();d['test']=F('s',CMP(g(1),L(0)));d['step']=F('s',T(g(1),C('rem',g(0),g(1))))
 elif task=='search':
  seed=T(L(0),G(x,0),G(x,1));limit=N(G(x,0));out=0
  # Compare current index to len, then compare actual value to target; use pooled order tag for Boolean-like result.
  d['test']=F('s',Q(CMP(g(0),N(g(1))),'order',0,Z(G(g(1),g(0)),g(2),K(2),K(1),K(2)),K(1)))
  d['step']=F('s',T(A(g(0),L(1)),g(1),g(2)))
 elif task=='fib':
  seed=T(x,L(0),L(1));limit=x;out=None
  d['test']=F('s',CMP(g(0),L(0)));d['step']=F('s',T(S(g(0),L(1)),g(2),A(g(1),g(2))))
 elif task=='nested':
  seed=T(G(x,0),L(0),G(x,1));limit=G(x,0);out=1
  d['test']=F('s',CMP(g(0),L(0)));d['itest']=F('s',CMP(g(0),L(0)));d['istep']=F('s',T(S(g(0),L(1)),A(g(1),L(1))))
  drive(d,mode,'inner','itest','istep',True)
  # inner call arguments: state constructed (m,acc), bound m, inner result select acc.
  d['step']=F('s',T(S(g(0),L(1)),G(C('inner',T(g(2),g(1)),g(2)),1),g(2)))
 else:raise ValueError(task)
 drive(d,mode,'drive','test','step',task not in ('euclid','search'))
 r=C('drive',V('seed'),V('bound'));done=G(r,out) if out is not None else B('result',r,T(G(V('result'),1),G(V('result'),2)))
 d['main']=F('x',B('seed',seed,B('bound',limit,done)))
 return d
fixtures={'sum':(4,10),'power':([2,4],16),'euclid':([6,4],2),'search':([[8,3,7,3,9],7],2),'fib':(5,[5,8]),'nested':([2,3],6)}
if __name__=='__main__':
 p=P/'programs';p.mkdir(exist_ok=True)
 for t,(a,v) in fixtures.items():
  for m in ('self','count','while'):
   (p/f'{t}-{m}.json').write_text(json.dumps({'task':t,'mode':m,'input':a,'definitions':program(t,m)},separators=(',',':'))+'\n')
