"""Mutation campaign. One worker, bounded each evaluation; compare exit/stdout exactly."""
import sys,os,pathlib,json,hashlib,collections,base64,signal,time,traceback,types,resource,ast
import mutants
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def jline(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n'
def module(code):
 m=types.ModuleType('e');exec(code,m.__dict__);return m
def bounded(m,raw,obs,trace=False):
 lines=set()
 def tracer(frame,event,arg):
  if frame.f_code.co_filename=='model-mutant' and event=='line':lines.add(frame.f_lineno)
  return tracer
 def cap(*_):raise TimeoutError
 signal.signal(signal.SIGALRM,cap);signal.setitimer(signal.ITIMER_REAL,.18)
 try:
  if trace:sys.settrace(tracer)
  try:rc,b=m.evaluate(raw,obs)
  except TimeoutError:return ('TIME',None),lines,None
  except Exception as ex:return ('EXC:'+type(ex).__name__,None),lines,None
  if len(b)>4*1024*1024:return ('SIZE',None),lines,None
  return (rc,sha(b)),lines,b
 finally:sys.settrace(None);signal.setitimer(signal.ITIMER_REAL,0)
def keys(v):
 if isinstance(v,dict):
  yield from v
  for x in v.values():yield from keys(x)
 elif isinstance(v,list):
  for x in v:yield from keys(x)
def read_docs():
 return [(r['group'],r['id'],base64.b64decode(r['raw']),r.get('answers')) for r in map(json.loads,(P/'FIXTURES.jsonl').open())]
def bank():
 a=mutants.enum();counts=collections.Counter();keep=[]
 # Exhaustive comparators, arithmetic, counters and width faults. Systematic budget for other families:
 # every third among textual occurrence ordering for constants, every second conditional/drop.
 for x in a:
  k=x['family'];n=counts[k];counts[k]+=1
  if k=='bound' and n%3 or k in ('then','else','bool-drop') and n%2:continue
  keep.append(x)
 return keep
def freeze():
 (P/'BANK.json').write_text(json.dumps(bank(),indent=2,ensure_ascii=False)+'\n')
 print('bank',collections.Counter(x['family'] for x in bank()),len(bank()))
def baseline():
 m=module(compile(mutants.SRC,'model-mutant','exec')); docs=read_docs();out=[]
 for i,(g,n,b,exp) in enumerate(docs):
  for o in ('ordinary','linked-exact'):
   r,ls,rec=bounded(m,b,o,True)
   kk=set()
   if rec:
    try:
     for row in rec.split(b'\n'):
      if row:kk.update(keys(json.loads(row)))
    except ValueError:raise RuntimeError('baseline malformed output')
   ref=(exp or {}).get(o) if exp else None
   out.append((g,n,o,b,r,ls,kk,ref))
 with (P/'BASELINE.jsonl').open('w') as f:
  for g,n,o,b,r,ls,kk,ref in out:f.write(jline(dict(group=g,id=n,observer=o,sha256=sha(b),result=r,lines=sorted(ls),keys=sorted(kk),reference=ref)))
 print('baseline',len(out),collections.Counter((x[0],str(x[4][0]))for x in out),flush=True)
 return out
def run():
 docs=read_docs();raw={(g,n):b for g,n,b,_ in docs}
 out=[(q['group'],q['id'],q['observer'],raw[q['group'],q['id']],tuple(q['result']),set(q['lines']),set(q['keys']),q['reference'])for q in map(json.loads,(P/'BASELINE.jsonl').open())]
 baselen=sum(x[0]!='candidate' for x in out);assert baselen==860
 a=json.loads((P/'BANK.json').read_text());assert a==bank()
 # Test likely cheapest cases first but emit bitsets in original fixture ordering. Candidate tests only if no original kill.
 order=sorted(range(baselen),key=lambda i:(len(out[i][3]),i))
 cand=sorted(range(baselen,len(out)),key=lambda i:(len(out[i][3]),i))
 end=time.monotonic()+200;done=0
 with (P/'CAMPAIGN.jsonl').open('w') as f:
  for x in a:
   if time.monotonic()>end:break
   start=time.monotonic();kill=unknown=0;attempt=skip=0;wit=None
   if x['family']=='record-omit':
    for i,(_,n,o,b,r,ls,kk,ref) in enumerate(out):
     if type(r[0])!=int:unknown|=1<<i
     elif x['key']in kk:kill|=1<<i
    attempt=0;skip=len(out)
   else:
    m=module(mutants.mutation(int(x['id'][1:])))
    for i in order:
     g,n,o,b,r,ls,kk,ref=out[i]
     if type(r[0])!=int:unknown|=1<<i;continue
     if x['line']not in ls:skip+=1;continue
     rr,_,_=bounded(m,b,o);attempt+=1
     if rr[0] in ('TIME','SIZE'):unknown|=1<<i
     elif rr!=r:kill|=1<<i
     if time.monotonic()>end:break
    else:
     # all candidate tests for original survivors, finite set cover exact relation. No candidate scores for already killed.
     if not kill:
      for i in cand:
       g,n,o,b,r,ls,kk,ref=out[i]
       if type(r[0])!=int:unknown|=1<<i;continue
       if x['line']not in ls:skip+=1;continue
       rr,_,_=bounded(m,b,o);attempt+=1
       if rr[0] in ('TIME','SIZE'):unknown|=1<<i
       elif rr!=r:kill|=1<<i
       if time.monotonic()>end:break
      else:pass
    if time.monotonic()>end:
     (P/'INCOMPLETE-MUTANT.json').write_text(jline(dict(id=x['id'],attempt=attempt,skip=skip,kill=hex(kill),unknown=hex(unknown))))
     break
   f.write(jline(dict(id=x['id'],kill=hex(kill),unknown=hex(unknown),evaluated=attempt,line_skip=skip,seconds=round(time.monotonic()-start,6))));f.flush();done+=1
   if done%25==0:print('complete',done,x['id'],flush=True)
 print('campaign finished',done,'of',len(a),flush=True)
if __name__=='__main__':
 globals()[sys.argv[1]]()
