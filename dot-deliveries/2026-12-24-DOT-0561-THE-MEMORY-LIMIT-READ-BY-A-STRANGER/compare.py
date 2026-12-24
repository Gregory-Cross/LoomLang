"""Independently frozen count.py; adapter after reveal. 3k generated expression starts."""
import sys,random,json,hashlib,copy
from pathlib import Path
from count import Count,Frame,Refused,Jump,nat,tup,case
class Model(Count):
 def call(self,name,vals):
    f=Frame();self.frames.append(f)
    while True:
      f.slots.clear(); names,body=self.defs[name];env={n:f.put(v) for n,v in zip(names,vals)}
      if name=='loop':
        if vals[0].kind=='case' and vals[0].data[2]==1:
            env['v']=f.put(vals[0].data[3]);env['w']=f.put(vals[1])
        else:
            self.frames.pop();return vals[1]
      try:
        k=self.eval(body,env,name,True);result=f.slots[k];self.frames.pop();return result
      except Jump as e:vals=e.vals
class Translate:
 def __init__(self):
    self.pool={'unit':['tuple',[]],'none':['case','option',2,0,'unit']};self.defs={}
 def val(self,v):
    if v.kind=='nat':rec=v.data
    elif v.kind=='tuple':rec=['tuple',[self.val(x) for x in v.data]]
    else:rec=['case',*v.data[:3],self.val(v.data[3])]
    k='p'+str(len(self.pool));self.pool[k]=rec;return k
 def definition(self,name,params,body):
    sites={};env={n:name+'.'+n for n in params}
    def make(e,env):
      s='s'+str(len(sites));sites[s]=None;op=e[0]
      if op=='v':row=['local',env[e[1]]]
      elif op=='n':row=['literal',self.val(nat(e[1]))]
      elif op=='let':row=['let',make(e[2],env),make(e[3],{**env,e[1]:name+'.'+s})]
      elif op=='ifcase':row=['case_of',make(e[1],env),'option',[[1,make(e[3],{**env,e[2]:name+'.'+s+'.b0'})]],make(e[4],env)]
      elif op=='call':row=['call',e[1],[make(x,env) for x in e[2:]]]
      elif op=='tuple':row=['tuple',[make(x,env) for x in e[1:]]]
      elif op=='some':row=['case','option',1,make(e[1],env)]
      elif op=='get':row=['get',make(e[1],env),make(e[2],env)]
      elif op=='len':row=['length',make(e[1],env)]
      elif op in ('add','div'):row=['prim',{'add':'add','div':'divmod'}[op],[make(x,env) for x in e[1:]]]
      else:raise ValueError(op)
      sites[s]=row;return s
    if name=='loop':
      a=make(body,{'v':'loop.r0.v','w':'loop.r0.w'});b=make(('v','z'),{'z':'loop.r1.z'})
      self.defs[name]={'parameters':['a','b'],'rules':[{'patterns':[['con','option',1,[['var','v']]],['var','w']],'body':a},{'patterns':[['var','a'],['var','z']],'body':b}],'sites':sites}
    else:self.defs[name]={'parameters':params,'root':make(body,env),'sites':sites}
 def document(self,defs,v,L):
    p=self.val(v)
    for n,(params,body) in defs.items():self.definition(n,params,body)
    return {'grant':{'W':10**12,'C':10**12,'L':L},'declarations':{},'pool':self.pool,'program':{'definitions':self.defs,'entry':'main'},'admissions':{'input':p},'offered':['input'],'context':{'schedule':'none'}}
def draw(i):
 r=random.Random(561000+i);x=('v','x');z=('v','z');n=r.randrange(1,100000);inp=nat(n);u=('tuple',x);k=r.randrange(1,17);kind=i%6
 defs={'i':(['y'],('tuple',('v','y'))),'g':(['y'],('add',('v','y'),('n',r.randrange(1,10))))}
 if kind==0:
    body=('let','t',('tuple',x,x),('tuple',('v','t'),('v','t')))
    for j in range(k):body=('let','t'+str(j),body,('tuple',('v','t'+str(j)),('v','t'+str(j))))
 elif kind==1:
    body=x
    for j in range(k):body=('get',('tuple',body,u),('n',r.randrange(2)))
 elif kind==2:
    body=('call','g',x)
    for j in range(k):body=('let','ignored'+str(j),u,body)
 elif kind==3:
    body=('tuple',('call','g',x),('call','g',x),('call','i',x))
    for j in range(k):body=('let','unused'+str(j),('tuple',x),body)
 elif kind==4:
    body=('ifcase',('some',x),'a',('tuple',('v','a'),('v','a')),('n',0))
    for j in range(k):body=('let','branch'+str(j),('some',x),body)
 else:
    for j in range(k*3 if i%12==5 else k):inp=case('option',2,1,inp)
    defs['loop']=(['$a','$b'],('call','loop',('v','v'),('tuple',('v','v' if i%2 else 'w'))))
    # Seed loop payload with unformed value. Main's arguments now two owners.
    body=('call','loop',x,x)
 defs['main']=(['x'],body);return defs,inp
def public_result(v):
 if v is None:return None
 if v.kind=='nat':return ('nat',v.data)
 # SHA structural content, memoized to avoid expanding shared DAG
 memo={}
 def go(v):
    if v not in memo:
      x=[v.kind,v.data if v.kind=='nat' else [go(x) for x in v.children]]
      if v.kind=='case':x.append(v.data[:3])
      memo[v]=hashlib.sha256(json.dumps(x).encode()).hexdigest()
    return memo[v]
 return go(v)
def main():
 sys.path.insert(0,sys.argv[1]);from alive import Run
 hist={};diff=[]
 for i in range(3000):
    defs,v=draw(i);m=Model(defs);m.start([v]);peak=m.peak
    L=[10**9,peak,max(0,peak-1),random.Random(i).randrange(peak+1)][i%4]
    m=Model(defs,L);end=m.start([v]);doc=Translate().document(defs,v,L)
    a=Run(doc).run()
    obs=[(e['values'],e['calls'],e['growth'],e['check']['affordable']) for e in a.events if e['check'] is not None]
    equal=m.checks==obs and m.peak==a.largest and (end is None)==('stop' in a.end)
    h=hist.setdefault(str(i%6),[0,0,0]);h[0]+=1;h[1]+=len(obs);h[2]+=equal
    if not equal and len(diff)<20:diff.append({'i':i,'L':L,'model':m.checks,'author':obs,'peak':[m.peak,a.largest]})
 print(json.dumps({'cohorts':hist,'differences':diff},indent=2))
if __name__=='__main__':main()
