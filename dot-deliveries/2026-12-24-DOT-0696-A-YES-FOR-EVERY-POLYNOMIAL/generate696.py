"""Construct a general monic polynomial E4 verifier and ten independently frozen mathematical starts.
No native execution, no source modifications. A single content-addressed pool per start.
"""
from pathlib import Path
import json,sys,hashlib
W=Path(sys.argv[1]);certs=json.loads(Path(sys.argv[2]).read_text());W.mkdir(exist_ok=True,parents=True)
def v(x):return ('local',x)
def n(x):return ('literal',x)
def c(f,*a):return ('call',f,a)
def p(op,a,b):return ('prim',op,a,b)
def add(a,b):return p('add',a,b)
def sub(a,b):return p('sub',a,b)
def mul(a,b):return p('mul',a,b)
def get(a,i):return ('get',a,i if isinstance(i,tuple) else n(i))
def length(a):return ('length',a)
def pair(*a):return ('tuple',a)
def q(a,b):return get(p('divmod',a,b),0)
def r(a,b):return get(p('divmod',a,b),1)
def iff(a,b,j,y,z=n(0)):return ('case_of',p('compare',a,b),j,y,z)
def eq(a,b,y,z=n(0)):return iff(a,b,1,y,z)
def lt(a,b,y,z=n(0)):return iff(a,b,0,y,z)
def gt(a,b,y,z=n(0)):return iff(a,b,2,y,z)
def le(a,b,y,z=n(0)):return gt(a,b,z,y)
def yes(a,y,z=n(0)):return eq(a,n(1),y,z)
def let(x,a,b):return ('let',x,a,b)
def lets(pairs,last):
 for x,a in reversed(pairs):last=let(x,a,last)
 return last
def allN(names,body):
 for x in reversed(names):body=eq(v(x),v(x),body)
 return body
def vs(*names):return map(v,names)
defs=[]
def f(name,args,body):defs.append((name,args.split(),body))
b,e=vs('b','e');f('power','b e',eq(e,n(0),n(1),mul(b,c('power',b,sub(e,n(1))))))
P,d,T,M,z=vs('P','d','T','M','z')
f('digits','P d T M z',eq(d,n(0),eq(P,z,n(1)),lt(r(P,T),M,c('digits',q(P,T),sub(d,n(1)),T,M,z))))
x,y,k,T,a=vs('x','y','k','T','a')
f('max2','x y',lt(x,y,y,x))
f('maxDig','x y k T a',eq(k,n(0),a,c('maxDig',q(x,T),q(y,T),sub(k,n(1)),T,c('max2',a,c('max2',r(x,T),r(y,T))))))
x,y,k,T,M=vs('x','y','k','T','M')
f('subMod','x y k T M',eq(k,n(0),n(0),add(r(sub(add(r(r(x,T),M),M),r(r(y,T),M)),M),mul(T,c('subMod',q(x,T),q(y,T),sub(k,n(1)),T,M)))))
P,k,T,M=vs('P','k','T','M');f('norm','P k T M',c('subMod',P,n(0),k,T,M))
p0,j=vs('p','j');f('prime','p j',gt(mul(j,j),p0,n(1),eq(r(p0,j),n(0),n(0),c('prime',p0,add(j,n(1))))))
code,j,p0,T=vs('code','j','p','T')
f('candidate','code j p T',eq(j,n(0),n(1),add(r(code,p0),mul(T,c('candidate',q(code,p0),sub(j,n(1)),p0,T)))))
F,G,e,d,T,p0=vs('F','G','e','d','T','p')
f('remainder','F G e d T p',lt(e,d,F,lets([('top',r(q(F,c('power',T,e)),T)),('shift',c('power',T,sub(e,d))),('next',c('subMod',F,mul(mul(v('top'),G),v('shift')),add(e,n(1)),T,p0))],c('remainder',v('next'),G,sub(e,n(1)),d,T,p0))))
g,d,j,i,lim,p0,T=vs('g','d','j','i','lim','p','T')
f('trial','g d j i lim p T',gt(mul(n(2),j),d,n(1),eq(i,lim,c('trial',g,d,add(j,n(1)),n(0),mul(lim,p0),p0,T),eq(c('remainder',g,c('candidate',i,j,p0,T),d,j,T,p0),n(0),n(0),c('trial',g,d,j,add(i,n(1)),lim,p0,T)))))
P,d,p0,T=vs('P','d','p','T');f('irreduc','P d p T',c('trial',c('norm',P,add(d,n(1)),T,p0),d,n(1),n(0),p0,p0,T))
fs,i,j,g,p0,T=vs('fs','i','j','g','p','T')
f('distinct','fs i j g p T',eq(i,j,n(1),let('h',get(fs,j),eq(c('norm',get(v('h'),1),add(get(v('h'),0),n(1)),T,p0),g,n(0),c('distinct',fs,i,add(j,n(1)),g,p0,T)))))
fs,i,l,degree,prod,nn,p0,M,T,target=vs('fs','i','l','degree','prod','n','p','M','T','target')
h,d,P,newd=vs('h','d','P','newd')
nextV=c('valid',fs,add(i,n(1)),l,newd,c('norm',mul(prod,P),add(newd,n(1)),T,M),nn,p0,M,T,target)
body=lt(n(0),d,le(newd,nn,yes(c('digits',P,d,T,M,n(1)),yes(c('irreduc',P,d,p0,T),yes(c('distinct',fs,i,n(0),c('norm',P,add(d,n(1)),T,p0),p0,T),nextV)))))
f('valid','fs i l degree prod n p M T target',eq(i,l,eq(degree,nn,eq(prod,target,n(1))),let('h',get(fs,i),eq(length(h),n(2),lets([('d',get(h,0)),('P',get(h,1))],allN(['d','P'],let('newd',add(degree,d),body)))))))
P,k,T,B=vs('P','k','T','B');f('evaluate','P k T B',eq(k,n(0),n(0),add(r(P,T),mul(B,c('evaluate',q(P,T),sub(k,n(1)),T,B)))))
P,k,T,M,B,H=vs('P','k','T','M','B','H');x,tail=vs('x','tail')
centerTail=let('tail',c('center',q(P,T),sub(k,n(1)),T,M,B,H),yes(get(tail,2),le(mul(n(2),x),M,le(x,H,pair(add(x,mul(B,get(tail,0))),mul(B,get(tail,1)),n(1)),pair(n(0),n(0),n(0))),le(sub(M,x),H,pair(mul(B,get(tail,0)),add(sub(M,x),mul(B,get(tail,1))),n(1)),pair(n(0),n(0),n(0)))),pair(n(0),n(0),n(0))))
f('center','P k T M B H',eq(k,n(0),pair(n(0),n(0),n(1)),let('x',r(P,T),centerTail)))
P,d,T,M,H,B,N=vs('P','d','T','M','H','B','N');z= v('z')
f('group','P d T M H B N',eq(d,n(0),n(1),let('z',c('center',P,add(d,n(1)),T,M,B,H),eq(get(z,2),n(0),n(1),gt(get(z,0),get(z,1),eq(r(N,sub(get(z,0),get(z,1))),n(0),n(0),n(1)))))))
fs,i,l,d,P,nn,T,M,H,B,N=vs('fs','i','l','d','P','n','T','M','H','B','N')
h=v('h');dn=add(d,get(h,0))
f('subsets','fs i l d P n T M H B N',gt(mul(n(2),d),nn,n(1),eq(i,l,c('group',P,d,T,M,H,B,N),yes(c('subsets',fs,add(i,n(1)),l,d,P,nn,T,M,H,B,N),let('h',get(fs,i),c('subsets',fs,add(i,n(1)),l,dn,c('norm',mul(P,get(h,1)),add(dn,n(1)),T,M),nn,T,M,H,B,N))))))
u,V,d=vs('u','V','d')
f('heightNat','u V d',eq(d,n(0),V,add(mul(add(u,n(1)),c('heightNat',add(u,n(1)),mul(n(2),V),sub(d,n(1)))),V)))
nn,p0,a,Fp,Fm,fs,M,T,A,H,D,B,Npos,Nneg=vs('n','p','a','Fp','Fm','fs','M','T','A','H','D','B','Npos','Nneg')
last=gt(Npos,Nneg,c('subsets',fs,n(0),length(fs),n(0),n(1),nn,T,M,H,B,sub(Npos,Nneg)))
afterV=lets([('D',mul(A,c('power',add(H,n(1)),nn))),('B',add(add(mul(n(2),D),mul(n(2),H)),n(3))),('Npos',c('evaluate',Fp,add(nn,n(1)),T,B)),('Nneg',c('evaluate',Fm,add(nn,n(1)),T,B))],last)
afterH=gt(M,mul(n(2),H),yes(c('valid',fs,n(0),length(fs),n(0),n(1),nn,p0,M,T,c('subMod',Fp,Fm,add(nn,n(1)),T,M)),afterV))
afterD=lets([('A',c('maxDig',Fp,Fm,add(nn,n(1)),T,n(1))),('H',c('heightNat',add(mul(n(2),A),n(1)),mul(n(2),c('power',add(add(mul(n(2),A),n(1)),nn),nn)),q(nn,n(2))))],afterH)
inner=lets([('M',c('power',p0,a)),('T',add(mul(add(nn,n(1)),mul(M,M)),n(1)))],yes(c('digits',Fp,nn,T,M,n(1)),yes(c('digits',Fm,nn,T,M,n(0)),afterD)))
guards=le(n(2),nn,le(n(2),p0,lt(n(0),a,yes(c('prime',p0,n(2)),lt(n(0),length(fs),inner)))))
x=v('x');fields=['n','p','a','Fp','Fm','fs']
f('main','x',eq(length(x),n(6),lets([(name,get(x,i))for i,name in enumerate(fields)],allN(fields[:5],guards))))
# Resolve independent named and lexical graphs in a single deterministic serialization.
ids={name:i for i,(name,_,_) in enumerate(defs)};constants=set();graph=[];prog={}
for name,args,root in defs:
 sites={}
 def go(e,env,refs):
  k=f's{len(sites)}';sites[k]=None;site=f'⟨"{name}","{k}"⟩';op,*z=e
  def go1(a):return go(a,env,refs)
  if op=='local':j=env.index(z[0]);out=[op,refs[z[0]]];le=f'.loc {site} {j}'
  elif op=='literal':constants.add(z[0]);out=[op,f'n{z[0]}'];le=f'.lit {site} (.nat {z[0]})'
  elif op=='prim':
   a,b=map(go1,z[1:]);out=[op,z[0],[a[0],b[0]]];le=f'.prim {site} .{z[0]} ({a[1]}) ({b[1]})'
  elif op=='get':
   a,b=map(go1,z);out=[op,a[0],b[0]];le=f'.get {site} ({a[1]}) ({b[1]})'
  elif op=='length':
   a=go1(z[0]);out=[op,a[0]];le=f'.len {site} ({a[1]})'
  elif op=='let':
   a=go1(z[1]);b=go(z[2],[z[0]]+env,{**refs,z[0]:f'{name}.{k}'});out=[op,a[0],b[0]];le=f'.letIn {site} ({a[1]}) ({b[1]})'
  elif op=='case_of':
   a=go1(z[0]);b=go(z[2],['_casePayload']+env,refs);c0=go1(z[3]);out=[op,a[0],'order',[[z[1],b[0]]],c0[0]];le=f'.caseOf {site} ({a[1]}) ⟨"order",3⟩ [({z[1]},({b[1]}))] (some ({c0[1]}))'
  elif op=='call':
   a=[go1(x)for x in z[1]];out=[op,z[0],[x[0]for x in a]];le=f'.call {site} {ids[z[0]]} ['+','.join('('+x[1]+')'for x in a)+']'
  elif op=='tuple':
   a=[go1(x)for x in z[0]];out=[op,[x[0]for x in a]];le=f'.tup {site} ['+','.join('('+x[1]+')'for x in a)+']'
  else:raise ValueError(op)
  sites[k]=out;return k,le
 rootid,le=go(root,args,{x:f'{name}.{x}'for x in args});prog[name]={'parameters':args,'root':rootid,'sites':sites};graph.extend([f'def body_{name} : Expr := {le}',f'def def_{name} : Def := ⟨"{name}",{len(args)},.plain body_{name}⟩'])
P={'entry':'main','definitions':prog}
pool={f'n{x}':x for x in sorted(constants)}
doc={'program':P,'declarations':[],'builtin_pool':[],'pool':pool}
(W/'program.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
(W/'PolyGraph682.lean').write_text('import Shelf4.Meaning\nnamespace LoomE4.Poly692Candidate\nset_option maxRecDepth 100000\n'+'\n'.join(graph)+'\ndef program : Program := ⟨[],['+','.join('def_'+name for name,_,_ in defs)+f'],{ids["main"]}⟩\nend LoomE4.Poly692Candidate\n')
def pack(cs,T):return sum(x*T**i for i,x in enumerate(cs))
(W/'starts').mkdir(exist_ok=True);plan=[]
for c0 in certs:
 f0=c0['f'];nn=len(f0)-1;M=c0['M'];T0=(nn+1)*M*M+1
 data=[nn,c0['p'],c0['a'],pack([max(x,0)for x in f0],T0),pack([max(-x,0)for x in f0],T0),[(len(h)-1,pack(h,T0))for h in c0['lifts']]]
 pp=dict(pool);seen={('n',value):label for label,value in pp.items()}
 def intern(x):
  if isinstance(x,int):key=('n',x);entry=x
  else:
   children=tuple(intern(y)for y in x);key=('t',children);entry=['tuple',list(children)]
  if key not in seen:label=f'v{len(pp)}';pp[label]=entry;seen[key]=label
  return seen[key]
 root=intern(data);name=c0['name']
 start={'batch':'poly696','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pp,'admissions':{'h':root},'offered':['h'],'builtin_pool':[],'grant':{'W':100000000,'C':10000000},'declarations':[],'program':P,'selection':['main','entry',1]}
 raw=(json.dumps(start,separators=(',',':'))+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw)
 plan.append(dict(name=name,group='lift',expected='1',f=f0,p=c0['p'],a=c0['a'],M=M,T=T0,packed_arguments=data,start_sha=hashlib.sha256(raw).hexdigest()))
(W/'PLAN.json').write_text(json.dumps(plan,indent=2)+'\n')
print(len(defs),sum(len(d['sites'])for d in prog.values()),'defs/sites',ids)
