"""Page-only E3 subset model. NOT a wire record generator or full evaluator.
No admission/grounds, rules, analysis, invalid syntax, or resource-limit predictions.
"""
import json,sys
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
NONE=('case','option',0,('tuple',()))
def text(x):
 if type(x)==int:return x
 if x[0]=='tuple':return '⟨'+','.join(str(text(v)) for v in x[1])+'⟩'
 return f'{x[1]}.{x[2]}({text(x[3])})'
class Stop(Exception):
 def __init__(self,value):self.value=value
class Unsupported(Exception):pass
class Eval:
 def __init__(self,d,fault=0):
  self.d=d;self.fault=fault;self.bal=[d['grant']['W'],d['grant']['C']];self.total=[0,0];self.n=0;self.act=1;self.formed=0;self.event=[];self.selected=None;self.visits={};self.pool={};self.schedule=d['context']['schedule']
  for k in d['pool']:self.pooled(k,set())
 def pooled(self,k,active):
  if k in self.pool:return self.pool[k]
  if k in active:raise Unsupported('cycle')
  x=self.d['pool'][k]
  if type(x)==int:v=x
  elif x[0]=='natural':v=int(x[2][::-1],2)
  elif x[0]=='tuple':v=('tuple',tuple(self.pooled(z,active|{k}) for z in x[1]))
  elif x[0]=='case':v=('case',x[1],x[3],self.pooled(x[4],active|{k}))
  else:raise Unsupported('pool form')
  self.pool[k]=v;return v
 def pay(self,d,o,act,q,forming=False):
  key=(d,o);v=self.visits.get(key,0)+1;self.visits[key]=v
  s=self.schedule;marker=isinstance(s,dict) and s['selection']==[d,o,v]
  if marker and s['after']=='before-quote':raise Stop({'cause':s['cause']})
  if q[0]>self.bal[0]:raise Stop({'axis':'work'})
  if q[1]>self.bal[1]:raise Stop({'axis':'construction'})
  if marker and s['after']=='hold' and self.fault!=10:raise Stop({'cause':s['cause']})
  self.bal=[self.bal[k]-q[k] for k in (0,1)];self.total=[self.total[k]+q[k] for k in (0,1)];self.n+=1
  if forming:
   self.formed+=1
   nm=self.formed
   if self.fault==5 and nm>=1000:nm%=1000
   if self.fault==6 and nm>=100000:nm%=100000
  else:nm=None
  self.event.append([d,o,v,act,list(q),nm])
  if self.d['selection']==[d,o,v]:self.selected=(list(q),list(self.bal))
  if marker and s['after'] in ('commit','hold'):raise Stop({'cause':s['cause']})
 def ev(self,d,o,env,act,depth=0):
  z=self.d['program']['definitions'][d]['sites'][o];tag=z[0]
  if tag=='local':
   value=env[z[1]]
   if self.fault==11 and depth>10:value=0
   self.pay(d,o,act,(1,0));return value
  if tag=='literal':self.pay(d,o,act,(1,0));return self.pool[z[1]]
  if tag=='let':
   value=self.ev(d,z[1],env,act,depth+1);return self.ev(d,z[2],env|{d+'.'+o:value},act,depth+1)
  if tag=='get':
   t=self.ev(d,z[1],env,act,depth);i=self.ev(d,z[2],env,act,depth)
   self.pay(d,o,act,(h(t)+h(i)+1,0))
   if type(t)==int or t[0]!='tuple' or type(i)!=int:return NONE
   slots=t[1];n=len(slots)
   if self.fault==2:i%=256
   if self.fault==3:i%=65536
   if self.fault==4 and n>16:n=16
   if i>=n:return NONE
   if self.fault==1 and n>6 and i>0:i-=1
   if self.fault==7 and n>32 and i>=n//2:i=n//2-1
   return slots[i]
  if tag=='length':
   t=self.ev(d,z[1],env,act,depth)
   if type(t)==int or t[0]!='tuple':self.pay(d,o,act,(h(t)+1,0));return NONE
   n=len(t[1]);self.pay(d,o,act,(1+bits(n),bits(n)),True);return n
  if tag=='tuple':
   xs=tuple(self.ev(d,k,env,act,depth) for k in z[1]);q=(sum(map(h,xs))+len(xs)+1,len(xs)+1);self.pay(d,o,act,q,True)
   return ('tuple',xs)
  if tag=='case':
   x=self.ev(d,z[3],env,act,depth);self.pay(d,o,act,(h(x)+2,2),True);return ('case',z[1],z[2],x)
  if tag=='call':
   xs=[self.ev(d,k,env,act,depth) for k in z[2]];target=z[1];defn=self.d['program']['definitions'][target]
   if 'root' not in defn:raise Unsupported('rules')
   self.pay(d,o,act,(1,0));self.act+=1
   newact=self.act%1000 if self.fault==12 and self.act>1000 else self.act
   return self.ev(target,defn['root'],{target+'.'+p:x for p,x in zip(defn['parameters'],xs)},newact,0)
  if tag=='prim':
   x,y=(self.ev(d,k,env,act,depth) for k in z[2]);op=z[1]
   if type(x)!=int or type(y)!=int:self.pay(d,o,act,(h(x)+h(y)+1,0));return NONE
   a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
   if op=='compare':
    q=(a+b+4+4*p+(2*m if a==b else 0),2);v=0 if x<y else 1 if x==y else 2
    if self.fault==8 and a==b and a>6 and (x>>1)==(y>>1):v=1
    self.pay(d,o,act,q,True);return ('case','order',v,('tuple',()))
   if op=='add':
    r=x+y;q=(a+b+3*(m+1)+4*p,bits(r))
    if self.fault==9 and m>66:r%=1<<m
   elif op=='sub':r=max(0,x-y);q=(a+b+a+4*p+2*(m+1),bits(r))
   else:raise Unsupported('primitive')
   self.pay(d,o,act,q,True);return r
  raise Unsupported(tag)
 def run(self):
  d=self.d;entry=d['program']['entry'];de=d['program']['definitions'][entry]
  self.pay(entry,'entry',None,(1,0))
  try:v=self.ev(entry,de['root'],{entry+'.'+de['parameters'][0]:self.pool[d['admissions'][d['offered'][0]]] },1);out={'result':text(v)}
  except Stop as e:out={'stop':e.value}
  selected=self.selected or ([0,0],self.bal)
  return out|{'total':self.total,'selected_debit':selected[0],'available':selected[1],'formed':self.formed,'events':self.event}
