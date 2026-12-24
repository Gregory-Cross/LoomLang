"""On-demand Schur original clauses from n and c (c=2 or3); exact RUP source prefix."""
import pathlib,json,sys,copy
Q=pathlib.Path(sys.argv[1]);D=pathlib.Path(__file__).parent;P0=next((Q/'inputs/dot-deliveries').glob('*0660*'));sys.path.insert(0,str(P0));import generate660 as old
V,N,P,C,G,LEN,L,T,B,EQ,LT,A,S,z,o,t,Z,IS1,mark=(getattr(old,x)for x in ['V','N','P','C','G','LEN','L','T','B','EQ','LT','A','S','z','o','t','Z','IS1','mark'])
base=json.loads((P0/'checker.json').read_text());out=copy.deepcopy(base);pool=out['pool'];defs=out['program']['definitions'];
n,c,i,j,k,a,b,r,idx,oc,ds,hs,x,q,p,siz,hints,cur,m,l,mask,u,cl,lft,rgt,col=map(V,['n','c','i','j','k','a','b','r','idx','oc','ds','hs','x','q','p','siz','hints','cur','m','l','mask','u','cl','lft','rgt','col'])
M=lambda a,b:P('mul',a,b);DIV=lambda a,b:P('divmod',a,b);F=lambda a:C('pos664',c,i,a);NF=lambda a:A(F(a),o);pos=lambda i,t:C('pos664',c,S(i,o),t);neg=lambda i,t:A(pos(i,t),o)
new=[]
def f(name,args,body):new.append((name,args,body))
f('pairCount664',['c'],EQ(c,t,o,N(3)))
f('origCount664',['n','c'],A(A(n,M(n,C('pairCount664',c))),M(c,G(DIV(M(n,n),N(4)),0))))
f('pos664',['c','i','col'],M(t,A(M(i,c),col)))
# bounded lexicographic pair lookup: actual a,b one-based; fuel n.
f('pairAt664',['n','a','r','k'],Z(k,T(z,z),L('siz',S(A(n,o),M(t,a)),LT(r,siz,T(a,A(a,r)),C('pairAt664',n,A(a,o),S(r,siz),S(k,o))))))
f('atLeast664',['c','i'],EQ(c,t,T(F(z),F(o)),T(F(z),F(o),F(t))))
# pair order exactly 01,02,12 for c=3; c=2 has only 01.
f('atMost664',['c','i','r'],EQ(r,z,T(NF(z),NF(o)),EQ(r,o,T(NF(z),NF(t)),T(NF(o),NF(t)))))
f('triple664',['n','c','r','col'],L('p',C('pairAt664',n,o,r,n),L('a',G(p,0),L('b',G(p,1),EQ(a,b,T(neg(a,col),neg(A(a,b),col)),T(neg(a,col),neg(b,col),neg(A(a,b),col)))))))
third=L('q',DIV(S(j,M(n,p)),c),C('triple664',n,c,G(q,0),G(q,1)))
second=L('q',DIV(j,p),C('atMost664',c,G(q,0),G(q,1)))
f('origAt664',['n','c','idx'],LT(idx,n,C('atLeast664',c,idx),L('j',S(idx,n),L('p',C('pairCount664',c),LT(j,M(n,p),second,third)))))
f('lookup664',['n','c','oc','ds','idx'],LT(idx,oc,C('origAt664',n,c,idx),G(ds,S(idx,oc))))
# Same RUP unit-rule, prior scan helper unchanged; use generated original lookup.
last=EQ(A(j,o),LEN(hints),o,z)
unit=LT(A(j,o),LEN(hints),C('schurWalk664',n,c,oc,ds,hints,A(j,o),cur,mark(mask,G(u,1))),z)
inspect=L('cl',C('lookup664',n,c,oc,ds,l),L('u',C('scan',cl,LEN(cl),mask,z,z),Z(G(u,0),last,IS1(G(u,0),unit,z))))
f('schurWalk664',['n','c','oc','ds','hints','j','cur','mask'],LT(j,LEN(hints),L('l',G(hints,j),LT(l,cur,inspect,z)),z))
f('schurSteps664',['n','c','oc','ds','hs','i','m'],LT(i,m,L('cl',G(ds,i),IS1(C('schurWalk664',n,c,oc,ds,G(hs,i),z,A(oc,i),C('assume',cl,LEN(cl),z)),C('schurSteps664',n,c,oc,ds,hs,A(i,o),m),z)),o))
verify=LT(z,m,EQ(LEN(hs),m,Z(LEN(G(ds,S(m,o))),IS1(C('validTable',ds,M(n,c),m),L('oc',C('origCount664',n,c),C('schurSteps664',n,c,oc,ds,hs,z,m)),z),z),z),z)
main=L('n',G(x,0),L('c',G(x,1),L('ds',G(x,2),L('hs',G(x,3),L('m',LEN(ds),EQ(c,t,verify,EQ(c,N(3),verify,z)))))))
f('schurMain664',['x'],EQ(LEN(x),N(4),main,z))
def put(v):
 for key,y in pool.items():
  if type(y)==type(v) and y==v:return key
 key='new'+str(len(pool));pool[key]=v;return key
for name,args,body in new:
 sites={};env={a:name+'.'+a for a in args}
 def emit(e,env):
  key='s'+str(len(sites));sites[key]=None;tag=e[0];it=lambda e:emit(e,env)
  if tag=='local':v=['local',env[e[1]]]
  elif tag=='nat':v=['literal',put(e[1])]
  elif tag=='prim':v=['prim',e[1],[it(e[2]),it(e[3])]]
  elif tag=='call':v=['call',e[1],[it(y)for y in e[2]]]
  elif tag=='get':v=['get',it(e[1]),it(e[2])]
  elif tag=='len':v=['length',it(e[1])]
  elif tag=='tuple':v=['tuple',[it(y)for y in e[1]]]
  elif tag=='let':v=['let',it(e[2]),emit(e[3],{**env,e[1]:name+'.'+key})]
  elif tag=='check':v=['case_of',it(P('compare',e[1],e[2])),'order',[[e[3],it(e[4])]],it(e[5])]
  else:raise ValueError(tag)
  sites[key]=v;return key
 defs[name]={'parameters':args,'root':emit(body,env),'sites':sites}
out['program']['entry']='schurMain664';assert all(defs[k]==v for k,v in base['program']['definitions'].items())
def start(name,n,c,initial,derived,arm):
 if arm=='ext':return old.start(name,n*c,initial,derived)
 p=copy.deepcopy(pool);rev={}
 # Build input values in fresh pool suffix; hashable tuple memoization.
 for k,y in p.items():
  if type(y)is int:rev[y]=k
 key=old.put((n,c,tuple(tuple(old.enc(v)for v in cl)for cl,h in derived),tuple(tuple(h)for cl,h in derived)),p,rev)
 doc=old.start(name,1,[],[]);doc.update(copy.deepcopy(out));doc['batch']='schur664';doc['pool']=p;doc['admissions']={'h':key};doc['selection']=['schurMain664','entry',1];return doc
if __name__=='__main__':
 (D/'checker664.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print(len(defs),'defs',sum(len(a['sites'])for a in defs.values()),'sites')
