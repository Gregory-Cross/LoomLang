"""Frozen generator for exact packed E4 and independent strong plain E3 rival."""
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

def packed():
 defs,define=make()
 define('bit',['x','i'],band(shr(v('x'),v('i')),n(1)))
 l,r,G,M,A,B,k,used,x,i,row,m,left=map(v,['l','r','G','M','A','B','k','used','x','i','row','m','left'])
 loop=lambda u:call('loop',r,G,M,A,B,i,u)
 matched=guards([bit(row,m),eq(bit(used,m),n(0)),eq(bxor(left,bit(B,m)),n(1))],loop(bor(used,shl(n(1),m))))
 unmatched=guard(eq(left,n(0)),loop(used))
 step=bind([('i',sub(k,n(1))),('row',get(G,i)),('m',get(M,i)),('left',bit(A,i))],
    guards([eq(shr(row,r),n(0)),bor(left,eq(band(row,B),row)),nat(m)],case(cmp(m,r),[(0,matched),(1,unmatched)],n(0))))
 define('loop',['r','G','M','A','B','k','used'],case(cmp(k,n(0)),[(1,eq(band(B,used),B))],step))
 body=bind([(s,get(x,n(j)))for j,s in enumerate(('l','r','G','M','A','B'))],
    guards([eq(length(G),l),eq(length(M),l),nat(r),eq(shr(A,l),n(0)),eq(shr(B,r),n(0))],call('loop',r,G,M,A,B,l,n(0))))
 define('main',['x'],guard(eq(length(x),n(6)),body))
 return doc(defs)
def plain():
 defs,define=make()
 x,l,r,N,M,R,U,V,k,i,row,m,u,p,j,z,found,prev=map(v,['x','l','r','N','M','R','U','V','k','i','row','m','u','p','j','z','found','prev'])
 # descending neighbour list, prior larger vertex (r sentinel initially)
 nextfound=ifbit(eq(z,m),n(1),found)
 coverok=ifbit(eq(u,n(1)),n(1),eq(get(V,z),n(1)))
 rowstep=bind([('j',sub(k,n(1))),('z',get(row,j))],guards([lt(z,prev)],Let('covered',coverok,guard(v('covered'),Let('found2',nextfound,call('rowLoop',row,j,z,m,u,V,v('found2')))))))
 # initial found=1 iff m=r; must find m for matched case
 define('rowLoop',['row','k','prev','m','u','V','found'],case(cmp(k,n(0)),[(1,found)],rowstep))
 leftnext=call('leftLoop',r,N,M,R,U,V,i)
 leftmatched=guards([eq(get(R,m),i),eq(get(V,m),sub(n(1),u)),call('rowLoop',row,length(row),r,m,u,V,n(0))],leftnext)
 leftnone=guards([eq(u,n(0)),call('rowLoop',row,length(row),r,m,u,V,n(1))],leftnext)
 leftstep=bind([('i',sub(k,n(1))),('row',get(N,i)),('m',get(M,i)),('u',get(U,i))],
    guards([lt(u,n(2)),nat(length(row)),nat(m)],case(cmp(m,r),[(0,leftmatched),(1,leftnone)],n(0))))
 define('leftLoop',['r','N','M','R','U','V','k'],case(cmp(k,n(0)),[(1,n(1))],leftstep))
 rightnext=call('rightLoop',l,M,R,V,i)
 rightstep=bind([('i',sub(k,n(1))),('p',get(R,i)),('u',get(V,i))],
    guards([lt(u,n(2)),nat(p)],case(cmp(p,l),[(0,guard(eq(get(M,p),i),rightnext)),(1,guard(eq(u,n(0)),rightnext))],n(0))))
 define('rightLoop',['l','M','R','V','k'],case(cmp(k,n(0)),[(1,n(1))],rightstep))
 body=bind([(s,get(x,n(j)))for j,s in enumerate(('l','r','N','M','R','U','V'))],
    guards([eq(length(N),l),eq(length(M),l),eq(length(U),l),eq(length(R),r),eq(length(V),r),
      call('leftLoop',r,N,M,R,U,V,l)],call('rightLoop',l,M,R,V,r)))
 define('main',['x'],guard(eq(length(x),n(7)),body))
 return doc(defs)
def doc(defs):return {'declarations':[],'builtin_pool':[],'pool':{'n'+str(i):i for i in range(8)},'program':{'entry':'main','definitions':defs}}
if __name__=='__main__':
 d=pathlib.Path(sys.argv[1]);d.mkdir(exist_ok=True,parents=True)
 for name,f in [('packed',packed),('plain',plain)]:
  obj=f();(d/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')
  print(name,[(k,len(v['sites']))for k,v in obj['program']['definitions'].items()])
