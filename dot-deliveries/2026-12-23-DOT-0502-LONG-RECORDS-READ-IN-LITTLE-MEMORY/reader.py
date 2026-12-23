"""Partial E3 ledger diagnostic. No execution proof; a pass means listed tests only."""
import sys,json,hashlib,collections,time,resource,argparse
sys.set_int_max_str_digits(0)
MAX_LINE=16*1024*1024
class Refuse(Exception):pass
def require(x,c):
 if not x:raise Refuse(c)
def obj(p):
 d={}
 for k,v in p:
  require(k!='interned','forbidden-member')
  require(k not in d,'duplicate-member')
  d[k]=v
 return d
def natural(x):return type(x) is int and x>=0
def pair(x):return isinstance(x,list) and len(x)==2 and type(x[0]) is int and type(x[1]) is int and x[0]>=0 and x[1]>=0
def add(a,b):return [a[0]+b[0],a[1]+b[1]]
def sub(a,b):return [a[0]-b[0],a[1]-b[1]]
def strict(raw):
 require(len(raw)<=MAX_LINE,'line-limit')
 require(raw.endswith(b'\n'),'missing-LF')
 return json.loads(raw,object_pairs_hook=obj,parse_float=lambda x: (_ for _ in ()).throw(Refuse('noninteger')),parse_constant=lambda x: (_ for _ in ()).throw(Refuse('noninteger')))
def contains_forbidden(x):
 stack=[x]
 while stack:
  v=stack.pop()
  if isinstance(v,dict):
   if 'interned' in v:return True
   stack.extend(v.values())
  elif isinstance(v,list):stack.extend(v)
 return False
class Reader:
 def __init__(self):
  self.identity=None; self.context=None; self.balance=None; self.prefix=0; self.total=[0,0]; self.latest=[0,0];self.finished=False; self.stopped=False;self.subjects=[];self.events=0;self.lines=0;self.bytes=0;self.count=collections.Counter();self.peak_subjects=0
 def feed(self,r,decoded=False):
  require(isinstance(r,dict),'row-object')
  require(not self.finished,'after-projection')
  if not decoded:require(not contains_forbidden(r),'forbidden-member')
  identity=tuple(r[k] for k in ('batch','start','observer'))
  require(all(type(x) is str for x in identity),'run-id-kind')
  if self.identity is None:self.identity=identity
  require(self.identity==identity,'run-id')
  kind=r['kind']
  if 'start_context' in r:
   if self.context is None:self.context=r['start_context']
   require(r['start_context']==self.context,'start-context')
  if kind=='pre-entry':
   require(self.lines==1 and isinstance(r.get('report'),dict),'pre-entry-shape');self.finished=True;self.count['pre-entry-shape']+=1;return
  if kind=='public-projection':
   require(not self.subjects or 'failure' in r.get('projection',{}),'open-analysis')
   self.finished=True;self.count['projection']+=1;return
  if kind=='private-structure':
   require(r['available']==self.balance and r['committed_prefix']==self.prefix,'structure-ledger')
   tr=r['transition']
   if tr in ('analysis-enter','analysis-select','analysis-subject-cut'):
    key=tuple(r[k] for k in ('definition','occurrence','activation','visit','subject_prefix_before'))
    if tr=='analysis-enter':self.subjects.append(key);self.peak_subjects=max(len(self.subjects),self.peak_subjects)
    else:
     require(self.subjects and self.subjects[-1]==key,'analysis-stack')
     self.subjects.pop()
   self.count['structure']+=1;return
  require(kind=='private-event','row-kind')
  self.events+=1
  require(not self.stopped,'event-after-stop')
  for k in ('initial','balances_before','event_debit','latest_debit','settled','committed_pair','outstanding'):
   require(pair(r[k]),'pair-kind')
  if self.balance is None:self.balance=r['initial']; self.initial=r['initial']
  require(r['initial']==self.initial and r['balances_before']==self.balance,'balance-chain')
  require(r['committed_prefix_before']==self.prefix,'prefix-before')
  terminal=r['terminal']; paid='commit' in terminal
  require(type(r['debit_attempted']) is bool and r['debit_attempted']==paid,'attempted-flag')
  debit=r['event_debit']
  require(r['attempted_debit']==(debit if paid else None),'attempted-debit')
  if paid:
   require(debit[0]>0,'zero-work-commit')
   self.prefix+=1;self.total=add(self.total,debit);self.latest=debit
   require(r['requested']==debit,'paid-request')
  else:
   require(debit==[0,0],'refused-debit')
  require(r['committed_prefix_after']==self.prefix,'prefix-after')
  require(r['committed_pair']==self.total and r['latest_debit']==self.latest,'committed-ledger')
  self.balance=sub(self.balance,debit)
  require(r['settled']==self.balance and pair(self.balance),'settled-ledger')
  require(r['outstanding']==[0,0],'outstanding')
  require(r['held_account']==r['request_prefix']==r['trail_prefix']==[],'empty-lists')
  require(r['holds_consumed']==([debit] if paid else []),'consumed-hold')
  fs=r['fragments']; require(isinstance(fs,list),'fragments')
  phases=[x['phase'] for x in fs]
  require(phases.count('Commit')==int(paid),'commit-fragment-count')
  if paid:
   c=fs[phases.index('Commit')]
   require(c['debit']==debit and c['paid_event']==terminal['commit'],'commit-copy')
   require(phases.count('FullHold')==1 and fs[phases.index('FullHold')]['pair']==debit,'full-hold')
  if 'stop' in terminal:self.stopped=True
  self.count['event-ledger']+=1
  if 'Quote' in phases and r['event'] in ('entry','literal','local','call'):
   require(fs[phases.index('Quote')]['requested']==[1,0],'unit-price')
   self.count['unit-price']+=1
 def run(self,stream):
  h=hashlib.sha256();start=time.monotonic();status='PASS LISTED CHECKS'
  try:
   while True:
    raw=stream.readline(MAX_LINE+1)
    if not raw:break
    self.lines+=1;self.bytes+=len(raw);h.update(raw)
    self.feed(strict(raw),decoded=True)
   require(self.finished,'missing-projection')
  except (Refuse,KeyError,TypeError,ValueError,IndexError,AttributeError,RecursionError,UnicodeError) as e:
   status='REFUSED '+(str(e) if isinstance(e,Refuse) else type(e).__name__)
  return dict(status=status,lines=self.lines,events=self.events,bytes=self.bytes,sha256_prefix=h.hexdigest(),checks=dict(self.count),max_open_subjects=self.peak_subjects,seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def main():
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
 r=Reader().run(sys.stdin.buffer)
 print(json.dumps(r));return 0 if r['status'].startswith('PASS') else 1
if __name__=='__main__':sys.exit(main())
