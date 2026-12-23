"""Author feasibility programs, not shared with learners. Emit exact written occurrences."""
from pathlib import Path
P=Path(__file__).parent
V=lambda x:('read',x)
L=lambda x:('const',x)
A=lambda x,y:('add',x,y)
S=lambda x,y:('sub',x,y)
Cmp=lambda x,y:('compare',x,y)
G=lambda x,j:('get',x,L(j) if type(j)==int else j)
N=lambda x:('length',x)
T=lambda *x:('tuple',*x)
C=lambda f,*x:('call',f,*x)
B=lambda n,x,y:('let',n,x,y)
Q=lambda x,tag,j,y,n:('choose',x,tag,[(j,None,y)],n)
Eq=lambda a,b,y,n:Q(Cmp(a,b),'order',1,y,n)
Lt=lambda a,b,y,n:Q(Cmp(a,b),'order',0,y,n)
F=lambda p,b:(p.split(),b)
Z=L(0);O=L(1);D=L(2);x=V('x');i=V('i')
def mul():return F('a b',Eq(V('b'),Z,Z,A(V('a'),C('mul',V('a'),S(V('b'),O)))))
def ands(a,b):return Eq(a,O,b,Z)
def lift(e,counter):
 k=e[0]
 if k in ('read','const'):return e
 if k=='choose':return (k,lift(e[1],counter),e[2],[(j,b,lift(t,counter)) for j,b,t in e[3]],None if e[4] is None else lift(e[4],counter))
 if k=='let':return (k,e[1],lift(e[2],counter),lift(e[3],counter))
 if k=='call':return (k,e[1],*[lift(a,counter) for a in e[2:]])
 args=[lift(a,counter) for a in e[1:]];bindings=[]
 def direct(a):
  while a[0]=='let':a=a[3]
  return a[0]=='choose'
 if k in ('add','sub','compare','get','length'):
  for i,a in enumerate(args):
   if direct(a):
    counter[0]+=1;n='fresh'+str(counter[0]);bindings.append((n,a));args[i]=V(n)
 r=(k,*args)
 for n,a in reversed(bindings):r=B(n,a,r)
 return r
def emit(d):
 constants={};lines=['entry main'];buf=[]
 for name,(ps,expr) in d.items():
  nodes=[];counter=0
  def go(e,env):
   nonlocal counter
   k=e[0];n='s'+str(counter);counter+=1
   def g(a):return go(a,env)
   if k=='const':
    c='n'+str(e[1]);constants[c]=e[1];rhs='literal '+c
   elif k=='read':rhs='read '+env[e[1]]
   elif k=='call':rhs='call '+e[1]+'('+','.join(g(a) for a in e[2:])+')'
   elif k in ('add','sub','compare','tuple','get','length'):rhs=k+'('+','.join(g(a) for a in e[1:])+')'
   elif k=='let':rhs='let('+g(e[2])+','+go(e[3],dict(env,**{e[1]:n}))+')'
   elif k=='choose':
    sub=g(e[1]);q=[str(j)+':'+go(t,dict(env,**({b:n+'.b'+str(ix)} if b else {}))) for ix,(j,b,t) in enumerate(e[3])]
    rhs='choose('+','.join([sub,e[2],*q,'else:'+('-' if e[4] is None else g(e[4]))])+')'
   else:raise ValueError(e)
   nodes.append('  '+n+' = '+rhs);return n
  root=go(lift(expr,[0]),{p:p for p in ps});buf += ['def '+name+'('+','.join(ps)+') root '+root,*nodes,'end']
 return '\n'.join(lines+['const '+k+' '+str(v) for k,v in constants.items()]+buf)+'\n'
def pilot(t):
 d={};a=V('a');b=V('b');n=V('n');r=V('r');p=V('p');q=V('q');k=V('k')
 if t==1:
  d['mul']=mul();row=V('row')
  d['scan']=F('a b g rows i',Lt(i,N(V('rows')),B('row',G(V('rows'),i),
   Eq(G(row,0),a,Eq(G(row,1),b,Lt(Z,b,Lt(G(row,3),b,Eq(a,A(C('mul',G(row,2),b),G(row,3)),C('scan',b,G(row,3),V('g'),V('rows'),A(i,O)),Z),Z),Z),Z),Z)),
   Eq(b,Z,Eq(a,V('g'),O,Z),Z)))
  d['main']=F('x',C('scan',G(x,0),G(x,1),G(x,2),G(x,3),Z))
 elif t==2:
  d['find']=F('tree k',Eq(N(V('tree')),Z,Z,('choose',Cmp(k,G(V('tree'),0)),'order',[(0,None,C('find',G(V('tree'),1),k)),(1,None,O),(2,None,C('find',G(V('tree'),2),k))],None)))
  d['main']=F('x',C('find',G(x,0),G(x,1)))
 elif t==3:
  d['even']=F('n',Eq(n,Z,O,C('odd',S(n,O))))
  d['odd']=F('n',Eq(n,Z,Z,C('even',S(n,O))))
  d['main']=F('x',C('even',x))
 elif t==4:
  t0=V('tree');l=V('left');r=V('right');u=V('u')
  # return height and validity, with explicit bounding keys via lower/upper checks traversing each descendant
  d['below']=F('tree k',Eq(N(t0),Z,O,ands(Lt(G(t0,0),k,O,Z),ands(C('below',G(t0,1),k),C('below',G(t0,2),k)))))
  d['above']=F('tree k',Eq(N(t0),Z,O,ands(Lt(k,G(t0,0),O,Z),ands(C('above',G(t0,1),k),C('above',G(t0,2),k)))))
  d['height']=F('tree',Eq(N(t0),Z,Z,B('left',C('height',G(t0,1)),B('right',C('height',G(t0,2)),A(O,C('max',l,r))))))
  d['max']=F('a b',Lt(a,b,b,a))
  d['check']=F('tree',Eq(N(t0),Z,O,B('left',G(t0,1),B('right',G(t0,2),B('key',G(t0,0),B('u',C('height',l),B('v',C('height',r),ands(Lt(S(u,V('v')),D,O,Z),ands(Lt(S(V('v'),u),D,O,Z),ands(C('below',l,V('key')),ands(C('above',r,V('key')),ands(C('check',l),C('check',r)))))))))))))
  d['main']=F('x',C('check',x))
 elif t==5:
  d['scan']=F('a b i n',Lt(i,n,Eq(G(a,i),G(b,i),C('scan',a,b,A(i,O),n),i),n));d['main']=F('x',C('scan',G(x,0),G(x,1),Z,N(G(x,0))))
 elif t==6:
  d['rem']=F('a b',Lt(a,b,a,C('rem',S(a,b),b)))
  d['prime']=F('n k',Lt(k,n,Eq(C('rem',n,k),Z,Z,C('prime',n,A(k,O))),O))
  d['scan']=F('i n',Lt(i,n,Eq(C('prime',i,D),O,T(i,C('scan',A(i,O),n)),C('scan',A(i,O),n)),T()))
  d['main']=F('x',C('scan',D,x))
 elif t==7:
  d['scan']=F('x i n a b',Lt(i,n,('choose',G(x,i),'option',[(0,None,C('scan',x,A(i,O),n,a,A(b,O))),(1,'val',C('scan',x,A(i,O),n,A(a,V('val')),b))],None),T(a,b)))
  d['main']=F('x',C('scan',x,Z,N(x),Z,Z))
 elif t==8:
  d['scan']=F('p q i n',Lt(i,n,B('pi',G(p,i),B('qi',G(q,i),Lt(V('pi'),n,Lt(V('qi'),n,Eq(G(q,V('pi')),i,Eq(G(p,V('qi')),i,C('scan',p,q,A(i,O),n),Z),Z),Z),Z))),O))
  d['main']=F('x',B('p',G(x,0),B('q',G(x,1),Eq(N(p),N(q),C('scan',p,q,Z,N(p)),Z))))
 elif t==9:
  d['col']=F('x i j n',Lt(i,n,T(G(G(x,i),V('j')),C('col',x,A(i,O),V('j'),n)),T()))
  d['cols']=F('x j m n',Lt(V('j'),V('m'),T(C('col',x,Z,V('j'),n),C('cols',x,A(V('j'),O),V('m'),n)),T()))
  d['main']=F('x',Eq(N(x),Z,T(),C('cols',x,Z,N(G(x,0)),N(x))))
 elif t==10:
  d['mul']=mul()
  # coefficient sum over j where j<=k and k-j < length(b)
  d['prod']=F('a b k i',Lt(i,N(a),Lt(k,i,Z,A(Lt(S(k,i),N(b),C('mul',G(a,i),G(b,S(k,i))),Z),C('prod',a,b,k,A(i,O)))),Z))
  # cannot direct choose operand, use separate helper for one term
  d['term']=F('a b k i',Lt(S(k,i),N(b),C('mul',G(a,i),G(b,S(k,i))),Z))
  d['prod']=F('a b k i',Lt(i,N(a),Lt(k,i,Z,A(C('term',a,b,k,i),C('prod',a,b,k,A(i,O)))),Z))
  d['scan']=F('a b i n',Lt(i,n,T(C('prod',a,b,i,Z),C('scan',a,b,A(i,O),n)),T()))
  d['main']=F('x',B('a',G(x,0),B('b',G(x,1),Eq(N(a),Z,T(),Eq(N(b),Z,T(),C('scan',a,b,Z,S(A(N(a),N(b)),O)))))))
 elif t==11:
  E=V('edges');P0=V('path');j=V('j')
  d['edge']=F('edges a b i',Lt(i,N(E),B('e',G(E,i),Eq(G(V('e'),0),a,Eq(G(V('e'),1),b,O,C('edge',E,a,b,A(i,O))),C('edge',E,a,b,A(i,O)))),Z))
  d['unique']=F('path k j',Lt(j,N(P0),Eq(G(P0,j),k,Z,C('unique',P0,k,A(j,O))),O))
  d['scan']=F('edges path i',Lt(i,N(P0),ands(C('unique',P0,G(P0,i),A(i,O)),Lt(A(i,O),N(P0),ands(C('edge',E,G(P0,i),G(P0,A(i,O)),Z),C('scan',E,P0,A(i,O))),O)),O))
  d['main']=F('x',B('path',G(x,3),Eq(N(P0),Z,Z,Eq(G(P0,0),G(x,1),Eq(G(P0,S(N(P0),O)),G(x,2),C('scan',G(x,0),P0,Z),Z),Z))))
 elif t==12:d['main']=F('x',B('saved',A(x,O),T(V('saved'),V('saved'))))
 return d
if __name__=='__main__':
 out=P/'pilot';out.mkdir(exist_ok=True)
 for task in range(1,13):(out/f'{task:02d}.loom').write_text(emit(pilot(task)))
