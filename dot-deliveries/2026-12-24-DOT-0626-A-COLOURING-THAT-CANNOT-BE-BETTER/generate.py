"""Constructor helpers adapted from bound card 0605, checker bodies new."""
import json,pathlib,copy,sys
v=lambda n:('v',n);n=lambda k:('n',k)
prim=lambda o,a,b:('p',o,a,b)
call=lambda f,*a:('c',f,*a)
get=lambda a,b:('g',a,b)
length=lambda a:('length',a)
Let=lambda s,a,b:('let',s,a,b)
case=lambda a,alts,fallback:('case',a,alts,fallback)
cmp=lambda a,b:prim('compare',a,b)
eq=lambda a,b:call('eqResult',cmp(a,b))
lt=lambda a,b:call('ltResult',cmp(a,b))
nat=lambda a:eq(a,a)
add=lambda a,b:prim('add',a,b)
sub=lambda a,b:prim('sub',a,b)
band=lambda a,b:prim('and',a,b)
bor=lambda a,b:prim('or',a,b)
bxor=lambda a,b:prim('xor',a,b)
shr=lambda a,b:prim('shr',a,b)
shl=lambda a,b:prim('shl',a,b)
bit=lambda a,b:call('bit',a,b)
ifbit=lambda a,b,c:case(cmp(a,n(1)),[(1,b)],c)
guard=lambda a,b:ifbit(a,b,n(0))
def guards(xs,b):
 for x in xs[::-1]:b=guard(x,b)
 return b
def bitsand(*xs):
 assert xs
 z=xs[0]
 for x in xs[1:]:z=band(z,x)
 return z
def bind(bindings,b):
 for name,val in bindings[::-1]:b=Let(name,val,b)
 return b
def make():
 defs={}
 def define(name,params,expr):
  sites={}
  def emit(e,env):
   s='s'+str(len(sites));sites[s]=None;op=e[0]
   if op=='v':out=['local',name+'.'+env[e[1]]]
   elif op=='n':out=['literal','n'+str(e[1])]
   elif op=='p':out=['prim',e[1],[emit(e[2],env),emit(e[3],env)]]
   elif op=='c':out=['call',e[1],[emit(a,env)for a in e[2:]]]
   elif op=='g':out=['get',emit(e[1],env),emit(e[2],env)]
   elif op=='length':out=['length',emit(e[1],env)]
   elif op=='let':out=['let',emit(e[2],env),emit(e[3],env|{e[1]:s})]
   elif op=='case':out=['case_of',emit(e[1],env),'order',[[j,emit(b,env)]for j,b in e[2]],None if e[3] is None else emit(e[3],env)]
   else:raise ValueError(e)
   sites[s]=out;return s
  root=emit(expr,{p:p for p in params});defs[name]={'parameters':params,'root':root,'sites':sites}
 def flag(name,tag):
  defs[name]={'parameters':['x'],'rules':[{'patterns':[['con','order',tag,[]]],'body':'yes'},{'patterns':[['var','other']],'body':'no'}],'sites':{'yes':['literal','n1'],'no':['literal','n0']}}
 flag('eqResult',1);flag('ltResult',0)
 return defs,define

def build(packed):
 defs,define=make()
 def check(expr,then,else_):return ifbit(expr,then,else_)
 def run(name,*args):return call(name,*args)
 def result(expr,then):return Let('result',expr,check(eq(v('result'),n(1)),then,v('result')))
 def require(xs,then,error):
  for c in reversed(xs):then=check(c,then,n(error))
  return then
 def down(i,body,base=n(1)):return case(cmp(v(i),n(0)),[(1,base)],Let('i',sub(v(i),n(1)),body))
 N,K,G,C,Q,R,I,J,X,A,B=map(v,['N','K','G','C','Q','R','I','J','X','A','B'])
 row=get(G,I)
 define('edge',['G','I','J'],band(shr(row,J),n(1)) if packed else get(row,J))
 edge=lambda a,b:call('edge',G,a,b)
 # row shapes and digit validity
 if not packed:
  define('cells',['R','J'],down('J',require([nat(get(R,v('i')))],require([lt(get(R,v('i')),n(2))],run('cells',R,v('i')),3),2)))
 rowtest=require([nat(row)],require([eq(shr(row,N),n(0))],n(1),3),2) if packed else require([eq(length(row),N)],run('cells',row,N),2)
 define('rows',['G','N','I'],down('I',Let('I',v('i'),result(rowtest,run('rows',G,N,I)))))
 # all edge pairs; diagonal separately, symmetry for j<i
 define('sym',['G','I','J'],down('J',Let('J',v('i'),require([eq(edge(I,J),edge(J,I))],run('sym',G,I,J),3))))
 define('graph',['G','I'],down('I',Let('I',v('i'),require([eq(edge(I,I),n(0))],result(run('sym',G,I,I),run('graph',G,I)),3))))
 define('colours',['C','K','I'],down('I',Let('X',get(C,v('i')),require([nat(X)],require([lt(X,K)],run('colours',C,K,v('i')),4),2))))
 define('edges',['G','C','I','J'],down('J',Let('J',v('i'),check(eq(edge(I,J),n(0)),run('edges',G,C,I,J),require([eq(eq(get(C,I),get(C,J)),n(0))],run('edges',G,C,I,J),4)))))
 define('colourGraph',['G','C','I'],down('I',Let('I',v('i'),result(run('edges',G,C,I,I),run('colourGraph',G,C,I)))))
 # clique membership and strict order by descending pair scan, with no prior index at top
 define('cliqueMembers',['Q','N','I'],down('I',Let('X',get(Q,v('i')),require([nat(X)],require([lt(X,N)],run('cliqueMembers',Q,N,v('i')),5),2))))
 define('cliquePairs',['G','Q','I','J'],down('J',Let('J',v('i'),Let('A',get(Q,J),Let('B',get(Q,I),require([lt(A,B),eq(edge(A,B),n(1))],run('cliquePairs',G,Q,I,J),5))))))
 define('cliqueGraph',['G','Q','I'],down('I',Let('I',v('i'),result(run('cliquePairs',G,Q,I,I),run('cliqueGraph',G,Q,I)))))
 tail=run('cliqueGraph',G,Q,K)
 for f in [run('cliqueMembers',Q,N,K),run('colourGraph',G,C,N),run('colours',C,K,N),run('graph',G,N),run('rows',G,N,N)]:tail=result(f,tail)
 body=bind([(name,get(v('X'),n(j))) for j,name in enumerate(['N','K','G','C','Q'])],require([nat(N),nat(K),eq(length(G),N),eq(length(C),N),eq(length(Q),K)],require([eq(lt(N,K),n(0))],tail,2),2))
 define('main',['X'],require([eq(length(v('X')),n(5))],body,2))
 return {'declarations':[],'builtin_pool':[],'pool':{'n'+str(i):i for i in range(8)},'program':{'entry':'main','definitions':defs}}
if __name__=='__main__':
 d=pathlib.Path(sys.argv[1])
 for label,packed in [('packed',True),('plain',False)]:
  doc=build(packed);(d/(label+'.json')).write_text(json.dumps(doc,separators=(',',':'))+'\n')
  print(label,sum(len(x['sites']) for x in doc['program']['definitions'].values()))
