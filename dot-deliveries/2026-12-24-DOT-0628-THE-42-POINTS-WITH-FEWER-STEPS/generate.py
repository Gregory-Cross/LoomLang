"""Exact data-only E4 program and public graph certificates. Base catalogue is separately kernel-checked."""
import json,sys,itertools,hashlib
from pathlib import Path
P=lambda op,a,b:('prim',op,a,b)
C=lambda f,*a:('call',f,*a)
G=lambda a,i:('get',a,i)
L=lambda a:('length',a)
T=lambda v,a,b:('let',v,a,b)
B=lambda a,b,j,x,y:('branch',a,b,j,x,y)
eq=lambda a,b,x,y:B(a,b,1,x,y)
lt=lambda a,b,x,y:B(a,b,0,x,y)
add=lambda a,b:P('add',a,b)
sub=lambda a,b:P('sub',a,b)
mul=lambda a,b:P('mul',a,b)
band=lambda a,b:P('and',a,b)
bor=lambda a,b:P('or',a,b)
xor=lambda a,b:P('xor',a,b)
shr=lambda a,b:P('shr',a,b)
shl=lambda a,b:P('shl',a,b)
div=lambda a,b:P('divmod',a,b)
lit=lambda x:('lit',x)
bit=lambda a,b:band(shr(a,b),1)
low=lambda a:C('low',a)
index=lambda a:C('index',a)
NO=lit('bad');YES=lit('yes')
def lets(xs,b):
 for v,a in reversed(xs):b=T(v,a,b)
 return b
def cas(j,a):return ('case','ramsey',j,a)
def defs():
 d=[('low',['c'],band('c',xor('c',sub('c',1)))),
    ('index',['v'],G(lit('table'),G(div('v',53),1))),
    ('rot',['x','i','p','m'],bor(band(shl('x','i'),'m'),shr('x',sub('p','i')))),
    ('nei',['row','red','m'],eq('red',1,'row',xor('m','row')))]
 # packed edit mask, as encoded nonempty success delta+1, zero malformed
 pack_next=C('pack','E','n','p',add('i',1),bor('A','pair'))
 pack_body=eq('i','n',add('A',1),T('e',G('E','i'),
   eq(L('e'),2,lets([('u',G('e',0)),('v',G('e',1))],
      lt('u','v',lt('v','p',
        lets([('pair',bor(shl(1,add(mul('p','u'),'v')),shl(1,add(mul('p','v'),'u'))))],
          eq(band('A','pair'),0,pack_next,0)),0),0)),0)))
 d.append(('pack',['E','n','p','i','A'],pack_body))
 expected=xor(G('B','i'),band(shr('D',mul('p','i')),'m'))
 d.append(('rows',['B','F','p','m','D','i'],eq('i','p',1,eq(G('F','i'),expected,C('rows','B','F','p','m','D',add('i',1)),0))))
 # base translate destruction, early only after all representation checks
 dead_step=lets([('b',low('C')),('i',index('b'))],C('dead','neg','p','m',sub('C','b'),bor('A',C('rot','neg','i','p','m'))))
 d.append(('dead',['neg','p','m','C','A'],eq('C',0,'A',eq('A','m','A',dead_step))))
 # only red base orbit exists; all edges known checked before use. Base red flips kill that orbit
 kill_skip=C('kill','B','E','n','neg','p','m',add('i',1),'A')
 kill_add=C('kill','B','E','n','neg','p','m',add('i',1),bor('A',band(C('rot','neg','u','p','m'),C('rot','neg','v','p','m'))))
 d.append(('kill',['B','E','n','neg','p','m','i','A'],eq('i','n','A',eq('A','m','A',lets([('e',G('E','i')),('u',G('e',0)),('v',G('e',1))],eq(bit(G('B','u'),'v'),1,kill_add,kill_skip))))))
 # generic tiny remaining-clique exact bitset DFS (k=1/2/3; candidate names strictly increase)
 skip=C('find','F','k','rest','w','red','m')
 include=C('find','F',sub('k',1),'next',bor('w','b'),'red','m')
 body=eq('C',0,0,T('b',low('C'),eq('k',1,add(bor('w','b'),1),
  lets([('rest',sub('C','b')),('i',index('b')),('next',band('rest',C('nei',G('F','i'),'red','m')))],
   eq('next',0,skip,eq('k',2,add(bor(bor('w','b'),low('next')),1),
      T('got',include,eq('got',0,skip,'got'))))))))
 d.append(('find',['F','k','C','w','red','m'],body))
 # every flip adds precisely one colour; both endpoints must be live.
 skip=C('added','E','n','F','k','live','m',add('i',1))
 cand=band(band(band('live',C('nei','ru','red','m')),C('nei','rv','red','m')),xor('m','ends'))
 checked=lets([('ru',G('F','u')),('rv',G('F','v')),('red',bit('ru','v')),('ends',bor(shl(1,'u'),shl(1,'v'))),
               ('found',C('find','F',sub('k',2),cand,'ends','red','m'))],
               eq('found',0,skip,eq('red',1,cas(1,sub('found',1)),cas(2,sub('found',1)))))
 add_body=eq('i','n',YES,lets([('e',G('E','i')),('u',G('e',0)),('v',G('e',1))],
      eq(bit('live','u'),1,eq(bit('live','v'),1,checked,skip),skip)))
 d.append(('added',['E','n','F','k','live','m','i'],add_body))
 after=C('added','E','n','F','k','live','m',0)
 orbit=eq('rep',0,after,
     lets([('killed0',C('dead','neg','p','m',xor('m','live'),0)),('killed',C('kill','B','E','n','neg','p','m',0,'killed0')),('left',xor('m','killed'))],
      eq('left',0,after,cas(1,C('rot','rep',index(low('left')),'p','m')))))
 validrows=eq(C('rows','B','F','p','m',sub('packed',1),0),1,orbit,NO)
 packed=T('packed',C('pack','E','n','p',0,0),eq('packed',0,NO,validrows))
 editcheck=T('n',L('E'),lt('n',add(mul('p','p'),1),packed,NO))
 run=lt('live',add('m',1),eq(L('F'),'p',editcheck,NO),NO)
 d.append(('run',['p','k','B','m','rep','neg','live','F','E'],run))
 choice=NO
 for p,k in [(43,5),(17,4),(5,3)]:
  choice=eq('p',p,C('run',p,k,lit('base'+str(p)),(1<<p)-1,lit('rep'+str(p)),lit('neg'+str(p)),'live','F','E'),choice)
 main=eq(L('x'),4,lets([('p',G('x',0)),('live',G('x',1)),('F',G('x',2)),('E',G('x',3))],choice),NO)
 d.append(('main',['x'],main))
 return d
def redrow(p,dist,i):
 return sum(1<<j for j in range(p) if min((i-j)%p,(j-i)%p) in dist)
def rows(p,dist):return [redrow(p,dist,i) for i in range(p)]
def rotate(x,t,p): return ((x<<t)|(x>>(p-t)))&((1<<p)-1)
def anchors(rs,k,red):
 p=len(rs);C=[j for j in range(1,p) if bool(rs[0]>>j&1)==red]
 return [[0,*v] for v in itertools.combinations(C,k-1) if all(bool(rs[i]>>j&1)==red for i,j in itertools.combinations(v,2))]
dist={5:{1},17:{min(i*i%17,(-i*i)%17) for i in range(1,17)},43:{1,2,7,10,12,13,14,16,18,20,21}}
K={5:3,17:4,43:5}
def catalogue():
 out={}
 for p,k in K.items():
  rr=rows(p,dist[p]);r,b=anchors(rr,k,True),anchors(rr,k,False)
  if p==43:
   assert len(r)==5 and not b
   rep=sum(1<<i for i in r[0]);neg=sum(1<<((-i)%p) for i in r[0]);assert {sum(1<<i for i in x) for x in r}=={rotate(rep,(-i)%p,p) for i in r[0]}
  else:assert r==b==[];rep=neg=0
  out[p]={'k':k,'rows':rr,'red_anchors':r,'blue_anchors':b,'rep':rep,'neg':neg}
 return out
def graph(cat):
 pool={};labels={};aliases={}
 def val(v):
  key=('N',v) if type(v) is int else ('T',tuple(v))
  if key in labels:return labels[key]
  raw=v if type(v) is int else ['tuple',[val(x) for x in v]];n='n'+str(len(pool));pool[n]=raw;labels[key]=n;return n
 for p,x in cat.items():
  aliases['base'+str(p)]=val(x['rows']);aliases['rep'+str(p)]=val(x['rep']);aliases['neg'+str(p)]=val(x['neg'])
 table=[0]*53
 for i in range(52):table[(2**i)%53]=i
 aliases['table']=val(table)
 e=val([]);pool['bad']=['case','truth',2,0,e];pool['yes']=['case','ramsey',3,0,e];aliases.update(bad='bad',yes='yes')
 result={}
 for name,args,body in defs():
  sites={}
  def go(x,env):
   s='s'+str(len(sites));sites[s]=None;q=lambda y:go(y,env)
   if type(x) is int:a=['literal',val(x)]
   elif isinstance(x,str):a=['local',env[x]]
   elif x[0]=='lit':a=['literal',aliases[x[1]]]
   elif x[0]=='prim':a=['prim',x[1],[q(x[2]),q(x[3])]]
   elif x[0]=='call':a=['call',x[1],[q(y) for y in x[2:]]]
   elif x[0]=='get':a=['get',q(x[1]),q(x[2])]
   elif x[0]=='length':a=['length',q(x[1])]
   elif x[0]=='let':a=['let',q(x[2]),go(x[3],{**env,x[1]:name+'.'+s})]
   elif x[0]=='branch':a=['case_of',q(P('compare',x[1],x[2])),'order',[[x[3],q(x[4])]],q(x[5])]
   elif x[0]=='case':a=['case',x[1],x[2],q(x[3])]
   else:raise ValueError(x)
   sites[s]=a;return s
  root=go(body,{a:name+'.'+a for a in args});result[name]={'parameters':args,'root':root,'sites':sites}
 return {'declarations':[['ramsey',3]],'builtin_pool':[],'pool':pool,'program':{'entry':'main','definitions':result}}
def main():
 out=Path(sys.argv[1]);out.mkdir();cat=catalogue();(out/'CATALOGUE.json').write_text(json.dumps(cat,indent=2)+'\n')
 prog=graph(cat);(out/'program.json').write_text(json.dumps(prog,separators=(',',':'))+'\n')
 print('base catalogue',[(p,len(x['red_anchors']),len(x['blue_anchors']),x['rep'],x['neg']) for p,x in cat.items()],'defs',len(prog['program']['definitions']),'sites',sum(len(d['sites']) for d in prog['program']['definitions'].values()))
if __name__=='__main__':main()
