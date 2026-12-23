"""Independent explicit-room/holder E3 + draft-L interpreter and proposed cross-tail replacement."""
from dataclasses import dataclass
from collections import Counter
import json,hashlib,time,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def enc(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def bits(x):return max(1,x.bit_length())
@dataclass(eq=False)
class Val:
 kind:str;data:object;name:object;cost:int=0
 def children(self):return self.data if self.kind=='tuple' else (self.data[2],) if self.kind=='case' else ()
 def show(self):return self.data if self.kind=='nat' else '⟨'+','.join(str(x.show()) for x in self.data)+'⟩' if self.kind=='tuple' else f'{self.data[0]}.{self.data[1]}({self.data[2].show()})'
 def h(self):return bits(self.data) if self.kind=='nat' else 1
@dataclass
class Held:
 val:Val;producer:object
@dataclass
class Jump:
 target:str;args:tuple;aid:int;incoming:object;grow:int
class End(Exception):
 pass
class Room:
 def __init__(self,size,name,aid,creator,incoming):self.size=size;self.s=[None]*size;self.name=name;self.aid=aid;self.creator=creator;self.incoming=incoming;self.b={};self.params=[];self.max_used=0
 def hold(self,h):
  i=self.s.index(None);self.s[i]=h;self.max_used=max(self.max_used,sum(a is not None for a in self.s));return i
 def take(self,i):
  h=self.s[i];assert h is not None;self.s[i]=None;return h
 def drop(self,i):
  if i is not None:assert self.s[i] is not None;self.s[i]=None
 def bind(self,name,i):assert name not in self.b and self.s[i] is not None;self.b[name]=i
 def release(self,name):
  i=self.b.pop(name,None);self.drop(i)
 def forget(self):
  for n in list(self.b)[::-1]:self.release(n)
  for i in self.params[::-1]:self.drop(i)
  self.params=[]
 def restrict(self,names):
  for n in list(self.b)[::-1]:
   if n not in names:self.release(n)
 def expand(self,t):
  if t>self.size:self.s.extend([None]*(t-self.size));self.size=t
 def shrink(self,t):assert all(x is None for x in self.s[t:]);self.s=self.s[:t];self.size=t
 def move(self,src):
  """Ownership moves src_i→i, with no copied holder; paths then cycles via single spare."""
  assert len(src)==len(set(src));snapshot=[self.s[j] for j in src];assert all(x is not None for x in snapshot);assert sum(x is not None for x in self.s)==len(src)
  pending={a:b for b,a in enumerate(src) if a!=b};moves=swaps=0;spare=None
  while pending:
   leaf=next((a for a,b in pending.items() if self.s[b] is None),None)
   if leaf is not None:
    b=pending.pop(leaf);self.s[b]=self.take(leaf);moves+=1;continue
   # Cycle. Move one source owner into an unused room slot, then rotate path.
   a=next(iter(pending));b=pending.pop(a);spare=self.s.index(None);assert spare not in pending and spare not in pending.values() and spare>=len(src)
   self.s[spare]=self.take(a);pending[spare]=b;moves+=1;swaps+=1
  assert self.s[:len(src)]==snapshot and all(x is None for x in self.s[len(src):]);return moves,swaps

def room_and_reads(doc):
 D=doc['program']['definitions'];rooms={};reads={};rs={}
 def variables(p):return 1 if p[0]=='var' else sum(variables(a) for a in p[3])
 for name,de in D.items():
  sites=de['sites'];rm={};rd={}
  def visit(s):
   if s in rm:return rm[s],rd[s]
   a=sites[s];op=a[0]
   if op=='local':r=1;z={a[1]}
   elif op=='literal':r=1;z=set()
   elif op=='let':
    x,y=map(visit,a[1:]);r=max(x[0],1+y[0]);z=x[1]|y[1]
   elif op=='case_of':
    x=visit(a[1]);branches=[visit(t[1]) for t in a[3]];else_=[] if a[4] is None else [visit(a[4])];r=max([x[0]]+[1+b[0] for b in branches]+[b[0] for b in else_]);z=set.union(x[1],*(b[1] for b in branches+else_))
   else:
    children=a[2] if op in ('call','prim') else a[1] if op=='tuple' else [a[3]] if op=='case' else a[1:]
    v=[visit(c) for c in children];r=max([1]+[i+x[0] for i,x in enumerate(v)]);z=set().union(*(x[1] for x in v))
   rm[s]=r;rd[s]=z;return r,z
  if 'root' in de:r=visit(de['root'])[0]
  else:r=max((sum(variables(p) for p in rule['patterns'])+visit(rule['body'])[0] for rule in de['rules']),default=0)
  rooms[name]=1+len(de['parameters'])+r;reads[name]=rd;rs[name]=rm
 return rooms,reads,rs
class Model:
 def __init__(self,doc,policy='scope',cross='none'):
  self.doc=doc;self.policy=policy;self.cross=cross;self.D=doc['program']['definitions'];self.rooms,self.reads,self.rs=room_and_reads(doc);self.pool={};self.frames=[];self.W=self.C=0;self.E=0;self.next=0;self.formed=0;self.visits=Counter();self.peak=0;self.need=0;self.maxR=0;self.maxV=0;self.trace=[];self.struct=[];self.analysis_visits=Counter();self.jumps=0;self.moves=0;self.cycles=0;self.crossedges=[];self.calls=[];self.room_events=[];self.site_counts=Counter();self.grant=doc['grant'];self.schedule=doc['context']['schedule'];self.terminal=None
  # For source literal identities our comparison uses formed ordinals only; equal document values cost0.
  def seed(k):
   if k in self.pool:return self.pool[k]
   x=doc['pool'][k]
   if type(x)==int:a=Val('nat',x,['canonical','natural-zero'] if x==0 else k)
   elif x[0]=='natural':
    v=sum((b=='1')<<i for i,b in enumerate(x[2]));a=Val('nat',v,['canonical','natural-zero'] if v==0 else k)
   elif x[0]=='tuple':a=Val('tuple',tuple(seed(j) for j in x[1]),k)
   else:a=Val('case',(x[1],x[3],seed(x[4])),k)
   self.pool[k]=a;return a
  for k in doc['pool']:seed(k)
  self.empty=self.pool['empty'];self.none=self.pool['none'];self.scc=self.components()
 def components(self):
  # Actual syntactic tail edges, closure; self-only unchanged for all definitions.
  G={n:set() for n in self.D}
  def walk(n,s):
   a=self.D[n]['sites'][s]
   if a[0]=='call':G[n].add(a[1])
   elif a[0]=='let':walk(n,a[2])
   elif a[0]=='case_of':
    for _,j in a[3]:walk(n,j)
    if a[4] is not None:walk(n,a[4])
  for n,d in self.D.items():
   for s in ([d['root']] if 'root' in d else [r['body'] for r in d['rules']]):walk(n,s)
  cl={n:{n} for n in G}
  for n in G:
   st=[n]
   for a in st:
    for b in G[a]:
     if b not in cl[n]:cl[n].add(b);st.append(b)
  return {n:set(a for a in cl[n] if n in cl[a]) for n in G}
 def live(self):
  seen=set();todo=[h.val for f in self.frames for h in f.s if h is not None];V=0
  while todo:
   a=todo.pop()
   if a in seen:continue
   seen.add(a);V+=a.cost;todo.extend(a.children())
  return V,sum(f.size for f in self.frames)
 def new(self,kind,data,c):self.formed+=1;return Val(kind,data,self.formed,c)
 def stop(self,why,phase,n,s,visit,rec=None):self.terminal=dict(stop=why,phase=phase,site=[n,s,visit]);raise End()
 def marker(self,n,s,v,phase):return type(self.schedule)==dict and self.schedule.get('selection')==[n,s,v] and self.schedule.get('after')==phase
 def event(self,f,n,s,row,w,c,g,formed=None):
  self.visits[n,s]+=1;vi=self.visits[n,s];self.site_counts[row]+=1;V,R=self.live();aid=None if f is None else f.aid;req=[w,c]
  if self.marker(n,s,vi,'before-quote'):self.stop('host','before-quote',n,s,vi)
  if self.W+w>self.grant['W']:self.stop('work','WorkCheck',n,s,vi)
  if self.C+c>self.grant['C']:self.stop('construction','PairCheck',n,s,vi)
  LC=None
  if g:
   total=V+R+g;self.need=max(self.need,total);LC=[V,R,g]
   if total>self.grant['L']:self.stop('live','LiveCheck',n,s,vi)
  if self.marker(n,s,vi,'hold'):self.stop('host','hold',n,s,vi)
  self.W+=w;self.C+=c;self.E+=1
  if g:self.peak=max(self.peak,V+R+g)
  self.maxR=max(self.maxR,R+(g if row in ('top.entry','call.ordinary') else 0));self.maxV=max(self.maxV,V+(c if formed else 0));form=None
  if formed is not None:form=self.new(*formed);formid=form.name
  else:formid=None
  self.trace.append([n,s,vi,aid,w,c,LC,formid]);self.room_events.append((V,R,g))
  if self.marker(n,s,vi,'commit'):self.stop('host','commit',n,s,vi)
  return form,self.E
 def restrict(self,f,names):
  if self.policy=='last':f.restrict(names)
 def bind(self,f,name,i,reads):
  f.bind(name,i)
  if self.policy=='last' and name not in reads:f.release(name)
 def spec(self,f,s):return self.D[f.name]['sites'][s]
 def readset(self,f,s):return self.reads[f.name][s]
 def eval(self,f,s,after,whole):
  a=self.spec(f,s);op=a[0];n=f.name
  if op in ('local','literal'):
   if op=='local':h=f.s[f.b[a[1]]];assert h is not None;v=h.val
   else:v=self.pool[a[1]]
   _,e=self.event(f,n,s,op+'.read',1,0,0);i=f.hold(Held(v,e))
   if op=='local' and self.policy=='last' and a[1] not in after:f.release(a[1])
   return i
  if op=='let':
   name=n+'.'+s;after_i=after|(self.readset(f,a[2])-{name});i=self.eval(f,a[1],after_i,False);assert type(i)==int
   self.struct.append(['let-extension',n,s,f.aid,self.E,None,None]);self.bind(f,name,i,self.readset(f,a[2]));out=self.eval(f,a[2],after,whole)
   if isinstance(out,Jump):return out
   f.release(name);return out
  if op=='case_of':
   self.analysis_visits[n,s]+=1;av=self.analysis_visits[n,s];self.struct.append(['analysis-enter',n,s,f.aid,self.E,av,None]);branches=[b for _,b in a[3]]+([] if a[4] is None else [a[4]]);i=self.eval(f,a[1],after|set().union(*(self.readset(f,b) for b in branches)),False);h=f.s[i];assert h is not None;val=h.val;body=None;bname=None;bhold=None;select=['Q-CaseNone',None]
   if val.kind=='case' and val.data[0]==a[2]:
    for j,(tag,b) in enumerate(a[3]):
     if val.data[1]==tag:body=b;select=['branch',j];bname=n+'.'+s+'.b'+str(j);bhold=f.hold(Held(val.data[2],h.producer));break
    if body is None and a[4] is not None:body=a[4];select=['else',None]
   self.struct.append(['analysis-select',n,s,f.aid,self.E,av,select])
   if body is None:
    result=f.hold(Held(self.none,h.producer));f.drop(i);self.restrict(f,after);return result
   f.drop(i)
   if bname is not None:self.bind(f,bname,bhold,self.readset(f,body))
   self.restrict(f,after|self.readset(f,body));out=self.eval(f,body,after,whole)
   if isinstance(out,Jump):return out
   if bname is not None:f.release(bname)
   return out
  children=a[2] if op in ('call','prim') else a[1] if op=='tuple' else [a[3]] if op=='case' else a[1:];args=[]
  for j,c in enumerate(children):
   rest=after|set().union(*(self.readset(f,v) for v in children[j+1:]));q=self.eval(f,c,rest,False);assert type(q)==int;args.append(q)
  hv=[f.s[j] for j in args];v=[h.val for h in hv]
  if op=='call':
   target=a[1];jump=whole and (target==n or self.cross=='all' or self.cross=='scc' and target in self.scc[n]);t=self.rooms[target];g=max(0,t-f.size) if jump else t
   _,e=self.event(f,n,s,'call.ordinary',1,0,g);self.next+=1;aid=self.next;line=(n,s,f.aid,e);self.calls.append([n,s,target,whole,f.aid,aid,e,[[['formed',h.val.name] if type(h.val.name)==int else h.val.name,h.producer] for h in hv]]);
   if jump:
    if target!=n:self.crossedges.append([n,target]);self.jumps+=1
    return Jump(target,tuple(args),aid,line,g)
   cal=Room(t,target,aid,e,line);self.frames.append(cal);ps=[cal.hold(f.take(j)) for j in args];result=self.invoke(cal,ps);return f.hold(Held(result.val,e))
  formed=None;result=None;c=0
  if op=='tuple':row='tuple.form';w=sum(x.h() for x in v)+len(v)+1;c=len(v)+1;formed=('tuple',tuple(v),c)
  elif op=='case':row='case.form';w=v[0].h()+2;c=2;formed=('case',(a[1],a[2],v[0]),c)
  elif op=='length':
   if v[0].kind!='tuple':row='length.wrong-kind';w=v[0].h()+1;result=self.none
   else:j=len(v[0].data);c=bits(j);w=1+c;row='length.tuple';formed=('nat',j,c)
  elif op=='get':
   x,y=v
   if x.kind!='tuple' or y.kind!='nat':row='get.wrong-kind';w=x.h()+y.h()+1;result=self.none
   elif y.data>=len(x.data):row='get.outside';w=x.h()+y.h()+1;result=self.none
   else:row='get.inside';w=2+y.h();result=x.data[y.data]
  elif op=='prim':
   x,y=v;kind=a[1]
   if x.kind!='nat' or y.kind!='nat':row=kind+'.wrong-kind';w=x.h()+y.h()+1;result=self.none
   else:
    u,t=x.h(),y.h();m=max(u,t);p=bits(2*(u+t+2))
    if kind=='compare':row=kind+('.same-width' if u==t else '.different-width');w=u+t+4+4*p+(2*m if u==t else 0);c=2;formed=('case',('order',0 if x.data<y.data else 1 if x.data==y.data else 2,self.empty),2)
    else:q=x.data+y.data if kind=='add' else max(0,x.data-y.data);c=bits(q);row=kind+'.natural';w=u+t+(m+1 if kind=='add' else u)+4*p+2*(m+1);formed=('nat',q,c)
  else:raise ValueError(op)
  fr,e=self.event(f,n,s,row,w,c,c,formed);result=fr if formed else result;assert result is not None;i=f.hold(Held(result,e));
  for j in args:f.drop(j)
  return i
 def match(self,p,h,out):
  if p[0]=='var':out[p[1]]=h;return True
  x=h.val
  if x.kind!='case' or (x.data[0],x.data[1])!=(p[1],p[2]):return False
  if not p[3]:return x.data[2].kind=='tuple' and x.data[2].data==()
  return self.match(p[3][0],Held(x.data[2],h.producer),out)
 def invoke(self,f,args):
  while True:
   n=f.name;d=self.D[n]
   if 'root' in d:
    root=d['root'];
    for p,i in zip(d['parameters'],args,strict=True):self.bind(f,n+'.'+p,i,self.reads[n][root])
   else:
    f.params=list(args);hs=[f.s[i] for i in args];selected=None
    for j,r in enumerate(d['rules']):
     env={}
     if all(self.match(p,h,env) for p,h in zip(r['patterns'],hs,strict=True)):selected=(j,r,env);break
    if selected is None:
     self.struct.append(['rule-selection',f.incoming[0],f.incoming[1],f.incoming[2],self.E,None,['unmatched',n,f.aid,f.incoming[3],None]]);self.terminal=dict(failure=dict(definition=n,arguments=[h.val.show() for h in hs],incoming=f.incoming));raise End()
    j,r,env=selected;root=r['body'];self.struct.append(['rule-selection',f.incoming[0],f.incoming[1],f.incoming[2],self.E,None,['matched',n,f.aid,f.incoming[3],j]]);
    for p,h in env.items():self.bind(f,n+'.r'+str(j)+'.'+p,f.hold(h),self.reads[n][root])
    if self.policy=='last':
     for i in f.params[::-1]:f.drop(i)
     f.params=[]
   out=self.eval(f,root,set(),True)
   if isinstance(out,Jump):
    # Published call, before old release. Grow only the single top room, fresh logical activation.
    target=out.target;t=self.rooms[target];f.expand(t);snapshot=[f.s[i] for i in out.args];assert all(h is not None for h in snapshot);f.forget();m,cy=f.move(out.args);self.moves+=m;self.cycles+=cy;assert f.s[:len(snapshot)]==snapshot;f.shrink(t);args=tuple(range(len(snapshot)));f.name=target;f.aid=out.aid;f.incoming=out.incoming;self.maxR=max(self.maxR,self.live()[1]);continue
   ans=f.take(out);f.forget();assert all(x is None for x in f.s);assert self.frames[-1] is f;self.frames.pop();return ans
 def run(self):
  try:
   n=self.doc['program']['entry'];v=self.pool[self.doc['admissions'][self.doc['offered'][0]]];_,e=self.event(None,n,'entry','top.entry',1,0,self.rooms[n]);self.next=1;f=Room(self.rooms[n],n,1,e,None);self.frames.append(f);ans=self.invoke(f,[f.hold(Held(v,e))]);self.terminal=dict(result=ans.val.show())
  except End:pass
  assert self.terminal is not None
  return dict(W=self.W,C=self.C,E=self.E,peak=self.peak,need=self.need,maxR=self.maxR,maxV=self.maxV,formed=self.formed,terminal=self.terminal,trace=self.trace,struct=self.struct,room_events=self.room_events,jumps=self.jumps,moves=self.moves,move_cycles=self.cycles,crossedges=self.crossedges,calls=self.calls,rows=dict(self.site_counts))
if __name__=='__main__':
 row=json.loads((P/'DRAW.jsonl').open().readline());d=row['doc']
 for p in ('scope','last'):
  for c in ('none','all'):r=Model(d,p,c).run();print(p,c,{k:v for k,v in r.items() if k not in ('trace','struct','room_events','crossedges','calls')})
