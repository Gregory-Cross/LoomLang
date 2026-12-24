"""Append mixed-inequality verification to exact 0651 graph. No solver in checker."""
import json,pathlib,sys,copy
Q=pathlib.Path(sys.argv[1]);D=pathlib.Path(__file__).parent;P=next((Q/'inputs/dot-deliveries').glob('*0651*'))
base=json.loads((P/'checker-I.json').read_text());out=copy.deepcopy(base);pool=out['pool'];defs=out['program']['definitions']
V=lambda s:('local',s);N=lambda n:('literal',n);C=lambda f,*a:('call',f,a);P_=lambda f,a,b:('prim',f,a,b);G=lambda a,i:('get',a,N(i)if type(i)is int else i);LEN=lambda a:('length',a);L=lambda n,a,b:('let',n,a,b);CH=lambda x,arms,els:('choose',x,arms,els);CMP=lambda a,b:P_('compare',a,b);SC=lambda a,b:C('compare',a,b)
B=lambda a,b,j,y,z:CH(CMP(a,b),[(j,y)],z);EQ=lambda a,b,y,z:B(a,b,1,y,z);GT=lambda a,b,y,z:B(a,b,2,y,z);S1=lambda a:P_('sub',a,N(1));Z=lambda a,y,z:EQ(a,N(0),y,z);IS1=lambda a,y,z:EQ(a,N(1),y,z);z,o,t=N(0),N(1),N(2);SZ=C('fromNat',z)
# source extension, old 29 definitions and their literals untouched
n,m,i,j,BM,rels,w,d,Dn,tag,x,row,rel,r,f,cmp=map(V,['n','m','i','j','B','rels','w','d','D','tag','x','row','rel','r','f','cmp'])
new=[]
def add(name,args,body):new.append((name,args,body))
add('relOK',['rels','i'],Z(i,o,L('j',S1(i),B(G(rels,j),t,2,z,C('relOK',rels,j)))))
# compare result order code: 0<,1=,2>. Relation 0<=,1<,2=.
add('relPass',['rel','a','b'],L('cmp',SC(V('a'),V('b')),CH(cmp,[(0,EQ(rel,t,z,o)),(1,EQ(rel,o,z,o))],z)))
add('mixedRows',['B','rels','w','n','d','i'],Z(i,o,L('j',S1(i),L('row',G(BM,j),IS1(C('relPass',G(rels,j),C('rowDot',row,w,n,SZ),C('multiply',G(row,n),C('fromNat',d))),C('mixedRows',BM,rels,w,n,d,j),z)))))
# result of a single weight: 0 invalid,1 valid ordinary,2 valid positive strict
add('oneWeight',['rel','x'],EQ(rel,t,o,CH(SC(x,SZ),[(0,z),(1,o),(2,EQ(rel,o,t,o))],z)))
# combine flags: invalid wins, otherwise max(1,2). recursion over checked length.
add('weightFlags',['rels','w','i'],Z(i,o,L('j',S1(i),L('r',C('oneWeight',G(rels,j),G(w,j)),Z(r,z,L('f',C('weightFlags',rels,w,j),Z(f,z,EQ(r,t,t,f))))))))
# contradiction at RHS: negative always, zero iff strict flag 2, positive never.
add('contradicts',['v','f'],CH(SC(V('v'),SZ),[(0,t),(1,EQ(f,t,t,z))],z))
# no evidence: weights validated before cancellation and right-side sign
add('mixedNo',['B','rels','w','n','m'],L('f',C('weightFlags',rels,w,m),Z(f,z,IS1(C('noCols',BM,w,m,n),C('contradicts',C('colDot',BM,w,n,m,SZ),f),z))))
yes=EQ(LEN(w),n,IS1(C('vecOK',w,n),C('mixedRows',BM,rels,w,n,d,m),z),z)
no=EQ(LEN(w),m,IS1(C('vecOK',w,m),C('mixedNo',BM,rels,w,n,m),z),z)
check=IS1(C('rowsOK',BM,n,m),EQ(LEN(rels),m,IS1(C('relOK',rels,m),EQ(tag,o,yes,EQ(tag,t,no,z)),z),z),z)
main=L('n',G(x,0),L('B',G(x,1),L('D',G(x,2),L('rels',G(x,3),L('tag',G(x,4),L('w',G(x,5),L('d',G(x,6),L('m',LEN(BM),GT(Dn,z,GT(d,z,check,z),z)))))))))
add('ineqMain',['x'],EQ(LEN(x),N(7),main,z))
def atom(v):
 for k,x in pool.items():
  if type(x)==type(v) and x==v:return k
 k='ineq'+str(len(pool));assert k not in pool;pool[k]=v;return k
for name,args,body in new:
 sites={};env={a:name+'.'+a for a in args}
 def emit(e,env):
  k='s'+str(len(sites));sites[k]=None;tag=e[0]
  if tag=='local':row=['local',env[e[1]]]
  elif tag=='literal':row=['literal',atom(e[1])]
  elif tag=='call':row=['call',e[1],[emit(a,env) for a in e[2]]]
  elif tag=='prim':row=['prim',e[1],[emit(e[2],env),emit(e[3],env)]]
  elif tag=='get':row=['get',emit(e[1],env),emit(e[2],env)]
  elif tag=='length':row=['length',emit(e[1],env)]
  elif tag=='let':row=['let',emit(e[2],env),emit(e[3],{**env,e[1]:name+'.'+k})]
  elif tag=='choose':row=['case_of',emit(e[1],env),'order',[[a,emit(b,env)]for a,b in e[2]],emit(e[3],env)]
  else:raise ValueError(tag)
  sites[k]=row;return k
 assert name not in defs;defs[name]={'parameters':args,'root':emit(body,env),'sites':sites}
out['program']['entry']='ineqMain';assert all(defs[k]==v for k,v in base['program']['definitions'].items());assert all(pool[k]==v for k,v in base['pool'].items())
def start(name,n,B,Dn,rels,tag,w,d):
 doc=json.loads((P/'CheckerStart651.json').read_text());doc.update(copy.deepcopy(out));doc['start']=name;doc['batch']='ineq657';doc['selection']=['ineqMain','entry',1];p=doc['pool']
 def put(v):
  for k,x in p.items():
   if type(x)==type(v) and x==v:return k
  k='input'+str(len(p));assert k not in p;p[k]=v;return k
 def sign(v):return put(['case','signed',2,int(v<0),put(abs(v))])
 def tup(xs):return put(['tuple',xs])
 k=tup([put(n),tup([tup([sign(v)for v in r])for r in B]),put(Dn),tup([put(r)for r in rels]),put(tag),tup([sign(v)for v in w]),put(d)])
 doc['admissions']={'input':k};return doc
if __name__=='__main__':
 (D/'checker.json').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False)+'\n');print(len(defs),'defs',sum(len(x['sites'])for x in defs.values()))
