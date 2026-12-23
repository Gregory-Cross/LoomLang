"""General resolved E3 checker generator; bound 0332 library functions only."""
import copy,pathlib,sys
q=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'q0354')
p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'));sys.path.insert(0,str(p))
import library as lib
ib=lib.ib;V,L,C,T,K,A,S,G,B,Q,M,P,N,eq,gt,lt=(getattr(ib,k) for k in ('V','L','C','T','K','A','S','G','B','Q','M','P','N','eq','gt','lt'))
Z=L(0);I=L(1);E=L('empty')
def get(x,i):return ('get',x,i)
def length(x):return ('length',x)
def case(x,ch,*arms):return ('caseof',x,ch,list(arms))
defs=copy.deepcopy(ib.defs);rules=copy.deepcopy(ib.rules)
defs['nmul']=lib.optimized_nmul()
lib.guard_definitions(defs,rules)
def F(n,ps,x):defs[n]=(ps.split(),x)
def v(*names):return list(map(V,names))
def yes(x,tail):return eq(x,I,tail,Z)
def allof(xs):
 out=I
 for x in reversed(xs):out=yes(x,out)
 return out
def iz(x):return C('z_order_eq',C('cmp',x,P(Z)))
def equals(x,y):return C('z_order_eq',C('cmp',x,y))
def nonneg(x):return case(x,'zrow',(0,'a',I),(1,'a',Z))
x,n,i=v('x','n','i')
F('vecscan','x n i',eq(i,n,I,yes(C('z_isint',get(x,i)),C('vecscan',x,n,A(i,I)))))
F('vecok','x n',yes(C('z_order_eq',('prim','compare',length(x),n)),C('vecscan',x,n,Z)))
m=v('m')[0]
F('rowscan','x m n i',eq(i,m,I,yes(C('vecok',get(x,i),n),C('rowscan',x,m,n,A(i,I)))))
F('matok','x m n',yes(C('z_order_eq',('prim','compare',length(x),m)),C('rowscan',x,m,n,Z)))
a,b,k,j,h,acc=v('a','b','k','j','h','acc')
F('dot','a b k j h acc',eq(h,k,acc,C('dot',a,b,k,j,A(h,I),C('add',acc,C('mul',get(a,h),get(get(b,h),j))))))
a,b,c,m,k,n,i,j=v('a','b','c','m','k','n','i','j')
F('product','a b c m k n i j',eq(i,m,I,eq(j,n,C('product',a,b,c,m,k,n,A(i,I),Z),yes(equals(C('dot',get(a,i),b,k,j,Z,P(Z)),get(get(c,i),j)),C('product',a,b,c,m,k,n,i,A(j,I))))))
a,b,n,i,j=v('a','b','n','i','j')
F('inverse','a b n i j',eq(i,n,I,eq(j,n,C('inverse',a,b,n,A(i,I),Z),yes(equals(C('dot',get(a,i),b,n,j,Z,P(Z)),eq(i,j,P(I),P(Z))),C('inverse',a,b,n,i,A(j,I))))))
d,m,n,i,j=v('d','m','n','i','j')
F('diagonal','d m n i j',eq(i,m,I,eq(j,n,C('diagonal',d,m,n,A(i,I),Z),yes(eq(i,j,nonneg(get(get(d,i),j)),iz(get(get(d,i),j))),C('diagonal',d,m,n,i,A(j,I))))))
d,qv,t,i=v('d','q','t','i')
F('divisions','d q t i',eq(i,t,I,yes(allof([nonneg(get(qv,i)),equals(C('mul',get(get(d,i),i),get(qv,i)),get(get(d,A(i,I)),A(i,I)))]),C('divisions',d,qv,t,A(i,I)))))
def minnat(m,n):return lt(m,n,m,n)
inp=V('input');m,n,a,d,u,ui,vv,vi,b,qv,t=v('m','n','a','d','u','ui','v','vi','b','q','t')
body=allof([C('product',u,a,b,m,m,n,Z,Z),C('product',b,vv,d,m,n,n,Z,Z),C('inverse',u,ui,m,Z,Z),C('inverse',vv,vi,n,Z,Z),C('diagonal',d,m,n,Z,Z),C('divisions',d,qv,t,Z)])
body=yes(allof([C('matok',a,m,n),C('matok',d,m,n),C('matok',b,m,n),C('matok',u,m,m),C('matok',ui,m,m),C('matok',vv,n,n),C('matok',vi,n,n),C('vecok',qv,t)]),body)
body=B('t',S(minnat(m,n),I),body)
body=yes(allof([C('z_isnat',m),C('z_isnat',n)]),body)
for idx,name in reversed(list(enumerate(('m','n','a','d','u','ui','v','vi','b','q')))):body=B(name,G(inp,idx),body)
F('main','input',yes(eq(length(inp),L(10),I,Z),body))
# Unsatisfiability: y*A = g*q, y*b=g*t+r, g>r>0; check signed types.
a,b,y,g,qv,t,r,m,n,j,h,acc=v('a','b','y','g','q','t','r','m','n','j','h','acc')
F('rowdot','a y m j h acc',eq(h,m,acc,C('rowdot',a,y,m,j,A(h,I),C('add',acc,C('mul',get(y,h),get(get(a,h),j))))))
F('vecdot','a b m h acc',eq(h,m,acc,C('vecdot',a,b,m,A(h,I),C('add',acc,C('mul',get(a,h),get(b,h))))))
F('congruences','a y g q m n j',eq(j,n,I,yes(equals(C('rowdot',a,y,m,j,Z,P(Z)),C('mul',g,get(qv,j))),C('congruences',a,y,g,qv,m,n,A(j,I)))))
def positive(x):return case(C('cmp',x,P(Z)),'order',(2,None,I),(0,None,Z),(1,None,Z))
def less(x,y):return case(C('cmp',x,y),'order',(0,None,I),(1,None,Z),(2,None,Z))
ob=allof([positive(g),positive(r),less(r,g),C('congruences',a,y,g,qv,m,n,Z),equals(C('vecdot',y,b,m,Z,P(Z)),C('add',C('mul',g,t),r))])
ob=yes(allof([C('matok',a,m,n),C('vecok',b,m),C('vecok',y,m),C('vecok',qv,n),*[C('z_isint',z) for z in (g,t,r)]]),ob)
ob=yes(allof([C('z_isnat',m),C('z_isnat',n)]),ob)
for idx,name in reversed(list(enumerate(('m','n','a','b','y','g','q','t','r')))):ob=B(name,G(inp,idx),ob)
F('obmain','input',yes(eq(length(inp),L(9),I,Z),ob))
F('bridge','x',V('x'))
def graph(kind):
 dd=copy.deepcopy(defs);rr=copy.deepcopy(rules)
 def guarded(x):
  while isinstance(x,tuple) and x[0]=='let':x=x[3]
  return isinstance(x,tuple) and x[0]=='caseof'
 def transform(x):
  if isinstance(x,tuple):
   y=tuple(transform(z) for z in x)
   if y and y[0] in ('prim','get','length'):
    first=2 if y[0]=='prim' else 1
    y=y[:first]+tuple(C('bridge',z) if guarded(z) else z for z in y[first:])
   return y
  if isinstance(x,list):return [transform(z) for z in x]
  return x
 dd={k:(ps,transform(b)) for k,(ps,b) in dd.items()}
 rr={k:(ps,[(pat,transform(b),vs) for pat,b,vs in bodies]) for k,(ps,bodies) in rr.items()}
 if kind=='ob':dd['main']=dd['obmain']
 # remove dead definitions, traverse expression trees
 needed=set()
 def visit(k):
  if k in needed:return
  needed.add(k)
  if k in rr:
   for _,b,_ in rr[k][1]:walk(b)
  else:walk(dd[k][1])
 def walk(x):
  if isinstance(x,tuple):
   if x and x[0]=='call':visit(x[1])
   for a in x:walk(a)
  elif isinstance(x,list):
   for a in x:walk(a)
 visit('main')
 # compile_graph limited initial labels; add 9,10 explicitly by custom extension via rewritten literal mapping
 # lib uses seven names; rewrite length 9/10 as add expressions of existing literals.
 def fix(x):
  if isinstance(x,tuple):
   if x==L(7):return A(L(3),L(4))
   if x==L(8):return A(L(4),L(4))
   if x==L(9):return A(L(4),L(5))
   if x==L(10):return A(L(5),L(5))
   return tuple(fix(z) for z in x)
  if isinstance(x,list):return [fix(z) for z in x]
  return x
 dd={k:(ps,fix(b)) for k,(ps,b) in dd.items() if k in needed and k not in rr}
 rr={k:v for k,v in rr.items() if k in needed}
 return lib.compile_graph(dd,rr,[['zrow',2]],list(range(7)))
def mat(A):return tuple(tuple(map(ib.z,row)) for row in A)
def inp(c):return (c['m'],c['n'],*(mat(c[k]) for k in ('A','D','U','Ui','V','Vi','B')),tuple(map(ib.z,c['q'])))
def obinp(c):return c['m'],c['n'],mat(c['A']),tuple(map(ib.z,c['b'])),tuple(map(ib.z,c['y'])),ib.z(c['g']),tuple(map(ib.z,c['q'])),ib.z(c['t']),ib.z(c['r'])
def model(doc,payload):
 meter=lib.Meter(doc);meter.cap=350000;meter.pay('entry',1,0)
 out=meter.call('main',[payload]);return out,meter
