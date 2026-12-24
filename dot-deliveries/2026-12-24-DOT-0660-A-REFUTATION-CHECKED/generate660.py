"""Mathematical RUP checker, ordinary E4 graph, no proof search."""
import json,pathlib
D=pathlib.Path(__file__).parent
V=lambda s:('local',s);N=lambda n:('nat',n);P=lambda op,a,b:('prim',op,a,b);C=lambda f,*a:('call',f,a);G=lambda a,i:('get',a,N(i)if type(i)is int else i);LEN=lambda a:('len',a);L=lambda n,a,b:('let',n,a,b);T=lambda *a:('tuple',a);B=lambda a,b,j,y,z:('check',a,b,j,y,z);EQ=lambda a,b,y,z:B(a,b,1,y,z);LT=lambda a,b,y,z:B(a,b,0,y,z);A=lambda a,b:P('add',a,b);S=lambda a,b:P('sub',a,b);z,o,t=N(0),N(1),N(2);Z=lambda a,y,n:EQ(a,z,y,n);IS1=lambda a,y,n:EQ(a,o,y,n);bit=lambda l:P('shl',o,l);opp=lambda l:P('xor',l,o);mark=lambda mask,l:P('or',mask,bit(l));known=lambda mask,l:P('and',mask,bit(l))
n,i,j,m,Cs,c,mask,l,k,u,hints,cur,hs,init,x,flag=map(V,['n','i','j','m','Cs','c','mask','l','k','u','hints','cur','hs','init','x','flag'])
Dfs=[]
def f(name,args,body):Dfs.append((name,args,body))
# typed literal bounds over all clauses
f('validClause',['c','n','i'],Z(i,o,L('j',S(i,o),LT(G(c,j),A(n,n),C('validClause',c,n,j),z))))
f('validTable',['Cs','n','i'],Z(i,o,L('j',S(i,o),L('c',G(Cs,j),IS1(C('validClause',c,n,LEN(c)),C('validTable',Cs,n,j),z)))))
# negation mask marks complements of target literals
f('assume',['c','i','mask'],Z(i,mask,L('j',S(i,o),C('assume',c,j,mark(mask,opp(G(c,j)))))))
# scan from high index down, status0 conflict/1 unit/2 invalid. Once true/open>1 refuse.
rec=lambda newk,newu:C('scan',c,j,mask,newk,newu)
f('scan',['c','i','mask','k','u'],Z(i,T(k,u),L('j',S(i,o),L('l',G(c,j),Z(known(mask,l),Z(known(mask,opp(l)),Z(k,rec(o,l),T(t,z)),rec(k,u)),T(t,z))))))
# ordered hint recursion. last hint must conflict, no trailing/missing hints.
last=EQ(A(j,o),LEN(hints),o,z)
unit=LT(A(j,o),LEN(hints),C('hintWalk',Cs,hints,A(j,o),cur,mark(mask,G(u,1))),z)
inspect=L('u',C('scan',G(Cs,l),LEN(G(Cs,l)),mask,z,z),Z(G(u,0),last,IS1(G(u,0),unit,z)))
f('hintWalk',['Cs','hints','j','cur','mask'],LT(j,LEN(hints),L('l',G(hints,j),LT(l,cur,inspect,z)),z))
# each derivation uses only previous clauses. Number lookup is direct tuple get.
f('steps',['Cs','hs','init','cur','m'],LT(cur,m,L('c',G(Cs,cur),IS1(C('hintWalk',Cs,G(hs,S(cur,init)),z,cur,C('assume',c,LEN(c),z)),C('steps',Cs,hs,init,A(cur,o),m),z)),o))
# input n,initialCount,allClauses,hints; nonempty derived segment, last empty.
body=LT(init,m,EQ(LEN(hs),S(m,init),Z(LEN(G(Cs,S(m,o))),IS1(C('validTable',Cs,n,m),C('steps',Cs,hs,init,init,m),z),z),z),z)
main=L('n',G(x,0),L('init',G(x,1),L('Cs',G(x,2),L('hs',G(x,3),L('m',LEN(Cs),body)))))
f('main',['x'],EQ(LEN(x),N(4),main,z))
pool={};reverse={};defs={}
def put(v,pool=pool,reverse=reverse):
 if type(v)is list:v=tuple(v)
 if v in reverse:return reverse[v]
 key='p'+str(len(reverse));reverse[v]=key
 pool[key]=['tuple',[put(y,pool,reverse)for y in v]] if type(v)is tuple else v
 return key
for name,args,body in Dfs:
 sites={};env={a:name+'.'+a for a in args}
 def go(e,env):
  key='s'+str(len(sites));sites[key]=None;k=e[0];it=lambda e:go(e,env)
  if k=='local':a=['local',env[e[1]]]
  elif k=='nat':a=['literal',put(e[1])]
  elif k=='prim':a=['prim',e[1],[it(e[2]),it(e[3])]]
  elif k=='call':a=['call',e[1],[it(x)for x in e[2]]]
  elif k=='get':a=['get',it(e[1]),it(e[2])]
  elif k=='len':a=['length',it(e[1])]
  elif k=='tuple':a=['tuple',[it(x)for x in e[1]]]
  elif k=='let':a=['let',it(e[2]),go(e[3],{**env,e[1]:name+'.'+key})]
  elif k=='check':a=['case_of',it(P('compare',e[1],e[2])),'order',[[e[3],it(e[4])]],it(e[5])]
  else:raise ValueError(k)
  sites[key]=a;return key
 defs[name]={'parameters':args,'root':go(body,env),'sites':sites}
program={'entry':'main','definitions':defs}
checker={'program':program,'pool':pool,'declarations':[],'builtin_pool':[]}
def enc(l):assert l!=0;return 2*(abs(l)-1)+int(l<0)
def start(name,n,initial,derived):
 table=tuple(tuple(enc(l)for l in c)for c in initial+[x[0]for x in derived]);hints=tuple(tuple(x[1])for x in derived);p=dict(pool);r=dict(reverse);root=put((n,len(initial),table,hints),p,r)
 return {'batch':'rup660','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':p,'admissions':{'h':root},'offered':['h'],'builtin_pool':[],'grant':{'W':10**8,'C':10**7},'declarations':[],'program':program,'selection':['main','entry',1]}
if __name__=='__main__':
 (D/'checker.json').write_text(json.dumps(checker,separators=(',',':'),ensure_ascii=False)+'\n');print(len(defs),sum(len(x['sites'])for x in defs.values()),'sites')
