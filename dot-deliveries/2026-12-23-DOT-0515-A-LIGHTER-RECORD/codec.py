"""Experimental reversible E3 byte transport, not an edition or semantic checker."""
import sys,json,base64,hashlib,resource,argparse
sys.set_int_max_str_digits(0)
MAX=16*1024*1024
MAX_WIRE=32*1024*1024
M=object()
def obj(p):
 d={}
 for k,v in p:
  if k in d:raise ValueError('duplicate key')
  d[k]=v
 return d
def load(b):
 return json.loads(b.decode('utf8'),object_pairs_hook=obj,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('constant')))
def wire(x):
 return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf8')
def canon(raw):
 try:
  a=load(raw)
  return a if isinstance(a,dict) and wire(a)==raw else None
 except (ValueError,UnicodeError,RecursionError,OverflowError):return None
def at(r,k):return r.get(k,M) if isinstance(r,dict) else M
def pair(x):return isinstance(x,list) and len(x)==2 and all(type(y)==int and y>=0 for y in x)
def minus(a,b):return [x-y for x,y in zip(a,b)] if pair(a) and pair(b) else M
def plus(a,b):return [x+y for x,y in zip(a,b)] if pair(a) and pair(b) else M
def eq(a,b):
 # JSON type equality; bool and integer never silently interchangeable.
 if a is M or b is M:return False
 try:return wire(a)==wire(b)
 except (ValueError,UnicodeError,RecursionError):return False
def fragment(r,phase):
 fs=at(r,'fragments')
 if not isinstance(fs,list):return M
 vs=[x for x in fs if at(x,'phase')==phase]
 return vs[0] if len(vs)==1 else M
def paid(r):return isinstance(at(r,'terminal'),dict) and 'commit' in r['terminal']
def event(r):return at(r,'kind')=='private-event'
def site(r):
 d,o=at(r,'definition'),at(r,'occurrence')
 return d+'.'+o if isinstance(d,str) and isinstance(o,str) else M
def commit(r):return at(fragment(r,'Commit'),'paid_event')
def deficit(r):
 a,b=at(r,'requested'),at(r,'balances_before')
 return [max(0,x-y) for x,y in zip(a,b)] if pair(a) and pair(b) else M
def prefix(r,old):
 x=at(r,'committed_prefix_before')
 return x+int(paid(r)) if type(x)==int and x>=0 and isinstance(at(r,'terminal'),dict) else M
def latest(r,old):
 return at(r,'event_debit') if paid(r) else at(old,'latest_debit')
def initial(r,old):return at(old,'initial')
# Stable bit numbers. Decode strictly in listed order (previous-derived fields first where needed).
D1=[(k,lambda r,old,ctx,k=k:at(ctx,k)) for k in ('batch','start','observer','start_context')]
D3=[
 ('initial',lambda r,o,c:at(o,'initial')),
 ('balances_before',lambda r,o,c:at(o,'settled')),
 ('committed_prefix_before',lambda r,o,c:at(o,'committed_prefix_after')),
 ('committed_pair',lambda r,o,c:plus(at(o,'committed_pair'),at(r,'event_debit'))),
 ('latest_debit',lambda r,o,c:latest(r,o)),
]
D2=[
 ('site',lambda r,o,c:site(r)),
 ('requested',lambda r,o,c:at(r,'event_debit') if paid(r) else M),
 ('attempted_debit',lambda r,o,c:at(r,'event_debit') if paid(r) else None if isinstance(at(r,'terminal'),dict) else M),
 ('debit_attempted',lambda r,o,c:paid(r) if isinstance(at(r,'terminal'),dict) else M),
 ('outstanding',lambda r,o,c:[0,0]),
 ('held_account',lambda r,o,c:[]),('request_prefix',lambda r,o,c:[]),('trail_prefix',lambda r,o,c:[]),
 ('holds_consumed',lambda r,o,c:[at(r,'event_debit')] if paid(r) and pair(at(r,'event_debit')) else [] if not paid(r) and isinstance(at(r,'terminal'),dict) else M),
 ('settled',lambda r,o,c:minus(at(r,'balances_before'),at(r,'event_debit'))),
 ('committed_prefix_after',lambda r,o,c:prefix(r,o)),
 ('deficits',lambda r,o,c:deficit(r)),
]
# D2 fields restricted to events except site. Deduction of constants is only
# an equality-preserving encoding decision, never proof of a valid event.
RULES=D1+D3+D2
class Codec:
 def __init__(self,design):
  if design not in (1,2,3):raise ValueError('design')
  self.design=design;self.ctx={};self.prev={};self.omitted=[0]*len(RULES);self.raw=0
 def active(self,i,r):
  if i<len(D1):return True
  if i<len(D1)+len(D3):return self.design==3 and event(r)
  return self.design>=2 and (event(r) or RULES[i][0]=='site')
 def update(self,r):
  self.ctx={k:r[k] for k in ('batch','start','observer','start_context') if k in r}
  if event(r):self.prev={k:r[k] for k in ('initial','settled','committed_prefix_after','committed_pair','latest_debit') if k in r}
 def reset(self):self.ctx={};self.prev={}
 def encode(self,raw):
  if len(raw)>MAX:raise ValueError('original line limit')
  r=canon(raw)
  if r is None:
   self.raw+=1;self.reset();return wire([None,base64.b64encode(raw).decode('ascii')])
  light=dict(r);mask=0
  for i,(k,fn) in enumerate(RULES):
   if self.active(i,r) and k in r and eq(r[k],fn(r,self.prev,self.ctx)):
    del light[k];mask|=1<<i;self.omitted[i]+=1
  self.update(r)
  return wire([mask,light])
 def decode(self,b):
  if len(b)>MAX_WIRE:raise ValueError('light line limit')
  a=load(b)
  if wire(a)!=b:raise ValueError('noncanonical light envelope')
  if not isinstance(a,list) or len(a)!=2:raise ValueError('light envelope')
  mask,r=a
  if mask is None:
   if not isinstance(r,str):raise ValueError('raw envelope')
   raw=base64.b64decode(r,validate=True);self.reset();self.raw+=1
   if len(raw)>MAX:raise ValueError('original line limit')
   if b'\n' in raw[:-1]:raise ValueError('raw envelope contains multiple lines')
   return raw
  if type(mask)!=int or not 0<=mask<1<<len(RULES) or not isinstance(r,dict):raise ValueError('mask')
  for i,(k,fn) in enumerate(RULES):
   if mask>>i&1:
    if not self.active(i,r) or k in r:raise ValueError('bad omitted member')
    v=fn(r,self.prev,self.ctx)
    if v is M:raise ValueError('unavailable prediction')
    r[k]=v;self.omitted[i]+=1
  self.update(r)
  raw=wire(r)
  if len(raw)>MAX:raise ValueError('original line limit')
  return raw
def main(mode):
 p=argparse.ArgumentParser();p.add_argument('design',type=int,choices=(1,2,3));a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
 c=Codec(a.design);cap=MAX if mode=='encode' else MAX_WIRE
 while b:=sys.stdin.buffer.readline(cap+1):
  sys.stdout.buffer.write(c.encode(b) if mode=='encode' else c.decode(b))
