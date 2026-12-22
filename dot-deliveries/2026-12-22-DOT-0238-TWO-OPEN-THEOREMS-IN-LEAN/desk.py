from itertools import product
from collections import Counter
from dataclasses import dataclass,replace
from pathlib import Path
import json
Z=(0,0)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(max(0,x-y) for x,y in zip(a,b))
def le(a,b):return all(x<=y for x,y in zip(a,b))
def bits(n):return max(1,n.bit_length())
A=('pool','one');B=('pool','three');E=('builtin-empty',);N=('builtin-none',);T=('pool','tuple')
@dataclass(frozen=True)
class P:
 name:str; root:tuple; input:tuple=A; helper:tuple|None=None; mark:str|None=None; ground:bool=False
def L(s,v=A):return ('lit',s,v)
def V(s,v='p'):return ('local',s,v)
def X(k,s,*cs):return (k,s,*cs)
def panel():
 ps=[P('local',V('r')),P('literal',L('r',B)),P('empty',X('tuple','r')),P('one-field',X('tuple','r',V('a'))),P('two-fields',X('tuple','r',L('a'),L('b',B))),P('equal-fields',X('tuple','r',L('a'),L('b'))),P('let',('let','r','x',V('a'),V('b','x'))),P('get-in',X('get','r',V('a'),L('b')),T),P('get-kind',X('get','r',V('a'),L('b'))),P('length-tuple',X('length','r',V('a')),T),P('length-kind',X('length','r',V('a'))),P('add-equal',X('add','r',L('a'),L('a'))),P('add-different',X('add','r',L('a'),L('b',B))),P('sub-zero',X('sub','r',V('a'),V('a'))),P('sub-width',X('sub','r',L('a',B),L('b'))),P('call',X('call','r',V('a')),helper=V('h')),P('recurring',X('call','r',V('a')),helper=X('call','h',V('b')))]
 return ps+[replace(p,name=p.name+'-'+h,mark=h) for p in ps if p.name in ('empty','add-equal','call') for h in ('beforeQuote','hold','commit')]+[replace(ps[0],name='pre-entry',ground=True)]
class End(Exception):pass
def run(p,g):
 keys={A:('nat',1),B:('nat',3),E:('tuple',()),N:('choice','option',0,E),T:('tuple',(A,A))};rem=g;spent=Z;pay=0;nn=1;act=2;rows=[];vis={};assigned=set();sample=None
 def Q(d,a,s,k,xs,q,eff,pend,sized=None,assign=False):
  nonlocal rem,spent,pay,nn,sample
  assert len(rows)<1000
  ref=d,s;v=vis.get(ref,0)+1;vis[ref]=v;loc=d,s,v,a;mark=p.mark if loc[:3]==('d','r',1) else None
  row=dict(kind='event',locus=loc,op=k,operands=tuple(xs),pre=rem,post=rem,request=None,deficit=None,hold=(),release=(),debit=Z,cumulative=spent,pending=pend,assignments=(),evidence=None,measured=None,hit=None,name=None,effect=None,ordinal=None,stop=None,phase=())
  def stop(reason,out=Z):
   row['stop']=(reason,loc,pay,spent,out);rows.append(row);raise End(reason)
  if mark=='beforeQuote':stop('host.beforeQuote')
  if assign:
   ns=tuple(o for n,o in xs);assert len(set(ns))==len(ns) and all(0<o<=pay and o not in assigned for o in ns);assigned.update(ns);row['assignments']=ns
  w,c=q;row['phase']=('Quote','Check')
  if sized:
   lo,hi,shape=sized
   if w>rem[0]:
    dl=max(0,lo-rem[1]);dh=max(0,hi-rem[1]);row.update(request=(w,lo if lo==hi else None),deficit=(w-rem[0],dl if dl==dh else None),evidence=(lo,hi,shape,dl,dh,rem[1]));stop('work')
   row.update(hold=((w,0),),measured=c,phase=row['phase']+('WorkHold','Size','ConstructionCheck'))
   if c>rem[1]:row.update(request=q,deficit=(0,c-rem[1]),release=((w,0),),phase=row['phase']+('Release',));stop('construction')
  else:
   row.update(request=q,deficit=sub(q,rem))
   if w>rem[0]:stop('work')
   if c>rem[1]:stop('construction')
  assert le(q,rem) and w>0
  row.update(request=q,deficit=Z,hold=row['hold']+(q,),phase=row['phase']+('FullHold',))
  if mark=='hold':row.update(release=(q,),phase=row['phase']+('HostStop','Release'));stop('host.hold',q)
  tag,val=eff;name=None
  if tag=='select':name=val
  elif tag=='form':
   name=next((n for n,x in keys.items() if x==val),None);row['hit']=name is not None
   if name is None:name=('formed',nn);nn+=1;keys[name]=val
  rem=sub(rem,q);spent=add(spent,q);pay+=1
  row.update(post=rem,debit=q,cumulative=spent,effect=eff,name=name,ordinal=pay,phase=row['phase']+('Stage','Commit'))
  if loc[:3]==('d','r',1):sample=(q,rem)
  if mark=='commit':stop('host.commit')
  rows.append(row);return name,pay
 def ev(t,d,a,env,pend):
  nonlocal act
  k,s,*cs=t
  if k in ('lit','local'):
   n=cs[0] if k=='lit' else env[cs[0]];return Q(d,a,s,k,(),(1,0),('select',n),pend)
  if k=='let':
   v=ev(cs[1],d,a,env,pend+((d,s,a,'init'),));rows.append(dict(kind='let',ref=(d,s),activation=a,binder=cs[0],obtained=v,available=rem));return ev(cs[2],d,a,{**env,cs[0]:v[0]},pend+((d,s,a,'body',v),))
  xs=[]
  for c in cs:xs.append(ev(c,d,a,env,pend+((d,s,a,len(xs),tuple(xs)),)))
  ns=tuple(n for n,o in xs);ks=tuple(keys[n] for n in ns);hs=tuple(bits(x[1]) if x[0]=='nat' else 1 for x in ks)
  if k=='call':
   _,o=Q(d,a,s,k,xs,(1,0),('bind',(('p',ns[0]),)),pend,assign=True);aa=act;act+=1;v=ev(p.helper,'f',aa,{'p':ns[0]},pend+((d,s,a,'callee',o,aa),));return v[0],o
  if k=='tuple':return Q(d,a,s,k,xs,(sum(hs)+len(xs)+1,len(xs)+1),('form',('tuple',ns)),pend)
  if k=='get':
   n=N
   if ks[0][0]=='tuple' and ks[1][0]=='nat' and ks[1][1]<len(ks[0][1]):n=ks[0][1][ks[1][1]]
   return Q(d,a,s,k,xs,(sum(hs)+1,0),('select',n),pend)
  if k=='length':
   if ks[0][0]=='tuple':n=len(ks[0][1]);return Q(d,a,s,k,xs,(1+bits(n),bits(n)),('form',('nat',n)),pend)
   return Q(d,a,s,k+'.wrong-kind',xs,(hs[0]+1,0),('select',N),pend)
  if any(x[0]!='nat' for x in ks):return Q(d,a,s,k+'.wrong-kind',xs,(sum(hs)+1,0),('select',N),pend)
  x,y=(z[1] for z in ks);aa,bb=hs;m=max(hs)
  if k=='add':
   z=x+y;w=aa+bb+3*(m+1)+4*bits(2*(aa+bb+2));width=(aa+1,aa+1,'points') if aa==bb and aa>=2 else (m,m+1,'points')
  else:
   assert k=='sub';z=max(0,x-y);w=2*aa+bb+4*bits(2*(aa+bb+2))+2*(m+1)
   width=(1,1,'points') if aa<bb else (1,max(1,aa-1),'interval') if aa==bb else (1,aa,'interval') if aa==bb+1 else (aa-1,aa,'points')
  return Q(d,a,s,k,xs,(w,bits(z)),('form',('nat',z)),pend,sized=width)
 value=None;ending='pre-entry'
 if not p.ground:
  try:Q('d',1,'entry','entry',((p.input,None),),(1,0),('bind',(('p',p.input),)),());value=ev(p.root,'d',1,{'p':p.input},());ending='returned'
  except End as e:ending=e.args[0]
 total=Z;ords=[]
 for r in rows:
  if r['kind']=='event':
   total=add(total,r['debit']);assert total==r['cumulative']
   if r['ordinal'] is not None:ords.append(r['ordinal'])
 assert total==spent and add(rem,spent)==g and ords==list(range(1,pay+1))
 if sample:
  sel=[r for r in rows if r['kind']=='event' and r['ordinal'] is not None and r['locus'][:3]==('d','r',1)];assert len(sel)==1 and sample==(sel[0]['debit'],sel[0]['post'])
 return dict(g=g,ending=ending,rows=rows,value=value,spent=spent,rem=rem,sample=sample,keys=keys,vis=vis,assigned=assigned,nn=nn,act=act,pay=pay)
def shift(a,b,g,h):return add(a,h)==add(b,g)
def compare(a,b):
 rs=a['rows'][:-1] if a['ending'] in ('work','construction') else a['rows'];assert len(rs)<=len(b['rows'])
 for r,t in zip(rs,b['rows']):
  fields=('available',) if r['kind']=='let' else ('pre','post');assert {k:v for k,v in r.items() if k not in fields}=={k:v for k,v in t.items() if k not in fields};assert all(shift(r[f],t[f],a['g'],b['g']) for f in fields)
 if a['sample'] is not None:assert b['sample'] is not None and a['sample'][0]==b['sample'][0] and shift(a['sample'][1],b['sample'][1],a['g'],b['g'])
 if a['ending'] not in ('work','construction'):
  assert len(rs)==len(b['rows'])
  for f in ('ending','value','spent','keys','vis','assigned','nn','act','pay'):assert a[f]==b[f],f
  assert shift(a['rem'],b['rem'],a['g'],b['g']);sa=a['sample'] or (Z,a['rem']);sb=b['sample'] or (Z,b['rem']);assert sa[0]==sb[0] and shift(sa[1],sb[1],a['g'],b['g'])
def main():
 gs=list(product(range(41),range(5)));allc=Counter();by=[]
 for p in panel():
  rr={g:run(p,g) for g in gs};ends=Counter(r['ending'] for r in rr.values());allc.update(ends);allc['runs']+=len(rr);c=Counter()
  for g,a in rr.items():
   for h,b in rr.items():
    if le(g,h):compare(a,b);c['ordered']+=1
    if a['ending']=='returned' and le(a['spent'],h):compare(a,b);c['sufficient']+=1;c['sufficient_nonmonotone']+=not le(g,h)
  allc.update(c);by.append(dict(name=p.name,ends=dict(ends),counts=dict(c)))
 pp={p.name:p for p in panel()}
 a,b=run(pp['local'],(2,0)),run(pp['local'],(3,0));assert a['rows']!=b['rows'];compare(a,b)
 a,b=run(pp['local'],(0,0)),run(pp['local'],(1,0));assert a['rows'][0]['ordinal'] is None and b['rows'][0]['ordinal']==1;compare(a,b)
 a,b=run(pp['empty'],(1,1)),run(pp['empty'],(2,0));assert a['ending']=='work' and b['ending']=='construction'
 a,b=run(pp['add-different'],(3,0)),run(pp['add-different'],(3,4));assert a['rows'][-1]['evidence']!=b['rows'][-1]['evidence'];compare(a,b)
 a,b=run(pp['add-equal'],(3,0)),run(pp['add-equal'],(27,0));assert a['ending']=='work' and b['ending']=='construction';compare(a,b)
 a,b=run(pp['empty-commit'],(2,1)),run(pp['empty-commit'],(4,4));assert a['rows'][-1]['stop'] and a['rows'][-1]['ordinal']==2 and a['rows'][-1]['debit']==(1,1);compare(a,b)
 out=dict(counts=dict(allc),by_program=by,controls='six separating hand controls passed',scope='normalized desk model only');Path('COUNTS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(allc),sort_keys=True));print(out['controls'])
if __name__=='__main__':main()
