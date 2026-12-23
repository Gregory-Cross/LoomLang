"""Partial external E3 record invariant verifier; not an implementation of E3."""
import json,sys,hashlib,copy,pathlib,argparse
H=lambda b:hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def chain(prev,b):return H(bytes.fromhex(prev)+len(b).to_bytes(8,'big')+b)
def ref(x):return canon(x).decode()
def integer(x):return isinstance(x,int) and not isinstance(x,bool) and x>=0
def pair(x):return isinstance(x,list) and len(x)==2 and all(integer(i) for i in x)
class Reject(Exception):
 def __init__(self,i,msg):self.i=i;self.msg=msg;super().__init__(msg)
def req(flag,i,msg):
 if not flag:raise Reject(i,msg)
def load_start(p):return json.loads(pathlib.Path(p).read_bytes())
def init(d,start_sha,observer):
 g=d.get('grant',{}); w,c=g.get('W'),g.get('C');vals={}
 for k,v in d.get('pool',{}).items():
  if integer(v):vals[ref(k)]=v
  elif isinstance(v,list) and v:
   if v[0]=='natural' and len(v)==3:vals[ref(k)]=sum((x=='1')<<i for i,x in enumerate(v[2]))
   elif v[0]=='tuple' and len(v)==2:vals[ref(k)]=['tuple',v[1]]
   elif v[0]=='case' and len(v)==5:vals[ref(k)]=['case',v[1],v[2],v[3],v[4]]
 vals[ref(['canonical','natural-zero'])]=0
 return dict(i=0,digest='0'*64,start_sha=start_sha,observer=observer,prefix=0,spent=[0,0],grant=[w,c],visits={},paid={},formed=0,values=vals,terminal=False)
def paid_id(x):
 return [x.get(k) for k in ('activation','commit_ordinal','definition','occurrence','site','visit')]
def rec_supplier(x,s,i):
 if isinstance(x,dict):
  # The paid origin supplies a value, but a structural transfer can replace the reference.
  for k,v in x.items():
   if (k=='paid_event' or k.endswith('_paid_event')) and isinstance(v,dict):
    n=v.get('commit_ordinal')
    req(integer(n) and str(n) in s['paid'],i,'supplier ordinal not paid in prefix')
    req(paid_id(v)==s['paid'][str(n)]['id'],i,'supplier identity')
   else:rec_supplier(v,s,i)
 elif isinstance(x,list):
  for a in x:rec_supplier(a,s,i)
def lookup(s,r):
 return s['values'].get(ref(r))
def h(v):
 return max(1,v.bit_length()) if integer(v) else 1 if isinstance(v,list) else None
def event_price(op,operands,s,pub):
 v=[lookup(s,x.get('reference')) for x in operands] if isinstance(operands,list) else []
 if op in ('entry','literal','local','call'):return [1,0],None
 if op in ('add','sub','compare') and len(v)==2 and all(x is not None for x in v):
  a,b=map(h,v)
  if not all(integer(x) for x in v):return [a+b+1,0],None
  x,y=v;m=max(a,b);p=(2*(a+b+2)).bit_length()
  if op=='compare':return [a+b+3+4*p+1+(2*m if a==b else 0),2],None
  z=x+y if op=='add' else max(x-y,0)
  return [a+b+(m+1 if op=='add' else a)+4*p+2*(m+1),h(z)],z
 if op=='tuple' and all(a is not None for a in v):return [sum(map(h,v))+len(v)+1,len(v)+1],None
 if op=='case' and len(v)==1 and v[0] is not None:return [h(v[0])+2,2],None
 if op=='length' and len(v)==1 and v[0] is not None:
  if isinstance(v[0],list) and v[0][0]=='tuple':
   n=len(v[0][1]);return [1+h(n),h(n)],None
  return [h(v[0])+1,0],None
 if op=='get' and len(v)==2 and all(a is not None for a in v):return [h(v[0])+h(v[1])+1,0],None
 return None,None
def step(d,s,raw):
 i=s['i']+1
 req(not s['terminal'],i,'row after terminal')
 try:r=json.loads(raw)
 except Exception:raise Reject(i,'invalid JSON')
 req(isinstance(r,dict) and r.get('batch')==d.get('batch') and r.get('start')==d.get('start') and r.get('observer')==s['observer'],i,'purchase identity')
 k=r.get('kind')
 if k=='private-event':
  # The committed ordinal ledger determines prior paid origin identity.
  req(r.get('committed_prefix_before')==s['prefix'],i,'prefix before')
  debit=r.get('event_debit');req(pair(debit),i,'debit pair')
  avail=[g-x for g,x in zip(s['grant'],s['spent'])] if all(integer(q) for q in s['grant']) else None
  if avail is not None:req(r.get('balances_before')==avail,i,'balances before')
  terminal=r.get('terminal',{}); p=terminal.get('commit');paid=p is not None
  req(r.get('committed_prefix_after')==s['prefix']+paid,i,'prefix after')
  req(paid or debit==[0,0],i,'unpaid charged')
  req(not paid or debit[0]>0,i,'zero paid work')
  if avail is not None:req(all(a>=b for a,b in zip(avail,debit)),i,'overspent')
  new=[a+b for a,b in zip(s['spent'],debit)];req(r.get('committed_pair')==new,i,'committed pair')
  if avail is not None:req(r.get('settled')==[a-b for a,b in zip(s['grant'],new)],i,'settled')
  req(r.get('outstanding')==[0,0],i,'outstanding after row')
  req(r.get('holds_consumed')==([debit] if paid else []),i,'hold consumption')
  key=ref([r.get('definition'),r.get('occurrence')]); visit=s['visits'].get(key,0)+1
  req(r.get('visit')==visit,i,'visit count');s['visits'][key]=visit
  # Supplier references from source and pending frames are to earlier events;
  # skip terminal and Commit to avoid treating current event as prior.
  for field in ('source','pending_arguments','pending_primitives','pending_construction'):
   rec_supplier(r.get(field),s,i)
  if r.get('event')=='case':
   definition=d.get('program',{}).get('definitions',{}).get(r.get('definition'),{})
   site=definition.get('sites',{}).get(r.get('occurrence'))
   req(isinstance(site,list) and len(site)==4 and site[0]=='case',i,'written case site')
   source=r.get('source',{})
   # At before-quote the source still identifies the written case.
   req(source.get('choice')==site[1] and source.get('alternative')==site[2],i,'written case choice/alternative')
  frag=r.get('fragments');req(isinstance(frag,list),i,'fragments')
  stages=[x for x in frag if x.get('phase')=='Stage'];commits=[x for x in frag if x.get('phase')=='Commit']
  if paid:
   req(len(stages)==len(commits)==1,i,'paid stage/commit count')
   pub=commits[0].get('publication',{})
   req(pub=={a:b for a,b in stages[0].items() if a!='phase'},i,'stage/commit publication')
   req(commits[0].get('debit')==debit,i,'commit debit')
   req(paid_id(commits[0].get('paid_event',{}))==paid_id(p),i,'commit identity')
   req(p.get('commit_ordinal')==s['prefix']+1 and all(p.get(z)==r.get(z) for z in ('definition','occurrence','site','visit')),i,'paid identity')
   expect,z=event_price(r.get('event'),r.get('source',{}).get('operands',[]),s,pub)
   if expect is not None:req(expect==debit,i,'known page price')
   if z is not None:req(pub.get('natural')==z,i,'known arithmetic value')
   rr=pub.get('reference')
   # Formations are distinguished by source operation and route, not equality.
   op=r.get('event');route=r.get('primitive',{}).get('route')
   form=(op in ('tuple','case') or (op in ('add','sub','compare') and route!='wrong-kind') or (op=='length' and pub.get('route')=='tuple'))
   if form:
    s['formed']+=1;req(rr==['formed',s['formed']],i,'fresh formed name')
    if integer(pub.get('natural')):s['values'][ref(rr)]=pub['natural']
    elif op=='length' and integer(pub.get('arity')):s['values'][ref(rr)]=pub['arity']
    elif isinstance(pub.get('header'),dict):
     hdr=pub['header'];slots=pub.get('slots',[])
     if hdr.get('kind')=='tuple':s['values'][ref(rr)]=['tuple',slots]
     elif hdr.get('kind')=='case':s['values'][ref(rr)]=['case',hdr.get('choice'),hdr.get('count'),hdr.get('alternative'),slots[0] if slots else None]
   if op=='literal':
    label=r.get('source',{}).get('literal');v=d.get('pool',{}).get(label)
    expected=['canonical','natural-zero'] if v==0 else label
    req(rr==expected,i,'literal source reference')
   s['paid'][str(s['prefix']+1)]={'id':paid_id(p),'reference':rr}
  else:req(not commits,i,'unpaid commit fragment')
  s['prefix']+=paid;s['spent']=new
 elif k=='private-structure':
  req(r.get('committed_prefix')==s['prefix'],i,'structural prefix')
  if all(integer(q) for q in s['grant']):req(r.get('available')==[a-b for a,b in zip(s['grant'],s['spent'])],i,'structural available')
  rec_supplier(r,s,i)
 elif k in ('public-projection','pre-entry'):
  if k=='pre-entry':req(s['prefix']==0 and s['i']==0,i,'pre-entry after paid prefix')
  s['terminal']=True
 else:raise Reject(i,'unsupported record kind')
 s['i']=i;s['digest']=chain(s['digest'],raw)
def parse(p):return json.loads(pathlib.Path(p).read_bytes())
def make(start,record,stride,observer):
 raw=pathlib.Path(start).read_bytes();d=json.loads(raw);s=init(d,H(raw),observer);states=[copy.deepcopy(s)]
 for b in pathlib.Path(record).read_bytes().splitlines(keepends=True):
  step(d,s,b)
  if s['i']%stride==0:states.append(copy.deepcopy(s))
 if states[-1]['i']!=s['i']:states.append(copy.deepcopy(s))
 req(s['terminal'],s['i']+1,'missing terminal')
 return {'version':1,'start_sha':H(raw),'observer':observer,'states':states}
def check(start,record,m,j):
 raw=pathlib.Path(start).read_bytes();d=json.loads(raw);req(m['start_sha']==H(raw),0,'start digest')
 lo,hi=m['states'][j:j+2];s=copy.deepcopy(lo);req(0<=lo['i']<hi['i'],lo['i'],'slice range')
 rec=pathlib.Path(record).read_bytes().splitlines(keepends=True)
 for b in rec[lo['i']:hi['i']]:step(d,s,b)
 req(s==hi,hi['i'],'end summary or digest mismatch')
 return dict(index=j,begin_sha=H(canon(lo)),end_sha=H(canon(hi)),lo=lo['i'],hi=hi['i'],status='PARTIAL_OK')
def join(start,m,results):
 raw=pathlib.Path(start).read_bytes();d=json.loads(raw);states=m['states'];req(states[0]==init(d,H(raw),m['observer']),0,'initial summary')
 req(states[-1]['terminal'],states[-1]['i'],'final not terminal')
 req(len(results)==len(states)-1,0,'missing/extra stretch')
 r=sorted(results,key=lambda x:x['index'])
 for j,x in enumerate(r):
  a,b=states[j:j+2];req(x==dict(index=j,begin_sha=H(canon(a)),end_sha=H(canon(b)),lo=a['i'],hi=b['i'],status='PARTIAL_OK'),a['i'],'seam/coverage mismatch')
 return dict(status='PARTIAL_OK',lines=states[-1]['i'],digest=states[-1]['digest'])
def bind_whole_record(record,manifest):
 # Defend against appended unclaimed lines when full bytes are available.
 digest='0'*64;n=0
 with pathlib.Path(record).open('rb') as f:
  for line in f:
   n+=1;digest=chain(digest,line)
 end=manifest['states'][-1]
 req(n==end['i'],min(n,end['i'])+1,'whole-record length mismatch')
 req(digest==end['digest'],end['i'],'whole-record digest mismatch')
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['make','check','join']);p.add_argument('start');p.add_argument('record_or_manifest');p.add_argument('manifest_or_result',nargs='*');p.add_argument('--stride',type=int,default=3);p.add_argument('--observer',default='ordinary');p.add_argument('--whole-record');a=p.parse_args()
 try:
  if a.mode=='make':
   m=make(a.start,a.record_or_manifest,a.stride,a.observer);pathlib.Path(a.manifest_or_result[0]).write_bytes(canon(m)+b'\n');out={'status':'PARTIAL_OK','stretches':len(m['states'])-1}
  elif a.mode=='check':out=check(a.start,a.record_or_manifest,parse(a.manifest_or_result[0]),int(a.manifest_or_result[1]))
  else:
   m=parse(a.record_or_manifest);out=join(a.start,m,[parse(x) for x in a.manifest_or_result])
   if a.whole_record:bind_whole_record(a.whole_record,m)
  print(json.dumps(out))
 except Reject as e:print(json.dumps(dict(status='REFUSED',line=e.i,reason=e.msg)));sys.exit(1)
 except Exception as e:print(json.dumps(dict(status='UNKNOWN',reason=type(e).__name__)));sys.exit(2)
if __name__=='__main__':main()
