"""Frozen prediction compared against independent captured reference, no raw bytes retained."""
import sys,pathlib,json,collections,subprocess,tempfile,resource,hashlib,time
import panel0553 as source,reader,static_plus,machine
q=source.root;out=source.out;ev=pathlib.Path(sys.argv[3]).resolve();assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840';h=lambda b:hashlib.sha256(b).hexdigest()
def actual(raw,d,obs):
 try:k=d.get('fixture_key') or d['batch']+'/'+d['start'];k.encode();assert '\0'not in k
 except Exception:k='start/unread'
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  p=subprocess.run([str(ev),k,obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));f.seek(0);b=f.read();e.seek(0);err=e.read(100)
 if p.returncode==2 and not b and err and b'Fatal error'not in err:return 'document-refused',b
 if p.returncode or err:return 'aborted',b
 rr=[json.loads(l) for l in b.splitlines()]
 if len(rr)==1 and rr[0].get('kind')=='pre-entry':return 'pre-entry',b
 first=next((x for x in rr if x.get('kind')=='private-event'),{})
 if first.get('event')!='entry' or not rr or rr[-1].get('kind')!='public-projection':return 'unknown',b
 return 'admitted',b
def diff(a,b,path=''):
 if type(a)!=type(b):return path+' [type]'
 if isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:return path+'/'+k+' [presence]'
   z=diff(a[k],b[k],path+'/'+k)
   if z:return z
 elif isinstance(a,list):
  if len(a)!=len(b):return path+' [length]'
  for i,(x,y) in enumerate(zip(a,b)):
   z=diff(x,y,path+'/'+str(i))
   if z:return z
 elif a!=b:return path+' [value]'
 return None
def compare(pred,real):
 A=pred.splitlines(keepends=True);B=real.splitlines(keepends=True);n=0
 for x,y in zip(A,B):
  if x!=y:return n+1,diff(json.loads(x),json.loads(y)) or '[serialization]'
  n+=1
 return (n+1,'[line-count]') if len(A)!=len(B) else (n,'exact')
def main():
 draw,_=source.draws();items=[('stored',p.stem,p.read_bytes()[:-1]) for p in sorted((q/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[('drawn',str(i),(json.dumps(draw(i),separators=(',',':'))+'\n').encode()) for i in range(500)]
 counts=collections.Counter();reasons=collections.Counter();ledger=[];maxrow=None;steps=0
 for cohort,name,raw in items:
  try:d=json.loads(raw)
  except Exception:continue
  if not source.no_rules(d):continue
  try:b=source.a1_emit.emit(raw,'production')[0];t=time.monotonic();m=static_plus.check(reader.read(b,d),d);elapsed=time.monotonic()-t
  except Exception:continue
  counts[cohort,'structural']+=1;admitted=[]
  if maxrow is None or len(b)>maxrow[0]:maxrow=(len(b),name,elapsed,h(b))
  for obs in ('ordinary','linked-exact'):
   try:st,real=actual(raw,d,obs)
   except Exception as e:counts[cohort,'capture unknown']+=1;continue
   counts[cohort,st]+=1
   if st=='admitted':admitted.append((obs,real))
  if not admitted:continue
  host=isinstance(d['context']['schedule'],dict)
  try:ma=machine.Machine(m,d);t=time.monotonic();events,end,sample,n=ma.run();dt=time.monotonic()-t;steps+=n;counts[cohort,'model complete']+=1
  except Exception as e:counts[cohort,'model unknown']+=1;reasons[cohort,'unknown',type(e).__name__,str(e)[:90]]+=1;ledger.append((cohort,name,'model unknown',type(e).__name__,str(e)[:80]));continue
  if host:counts[cohort,'schedule model complete']+=1
  for obs,real in admitted:
   try:pred=ma.printer.render(obs,end,sample);line,why=compare(pred,real)
   except Exception as e:counts[cohort,'printer unknown']+=1;ledger.append((cohort,name,obs,'print unknown',type(e).__name__));continue
   if why=='exact':counts[cohort,'whole exact']+=1;counts[cohort,'exact lines']+=line
   else:counts[cohort,'whole differs']+=1;reasons[cohort,'difference',why]+=1;ledger.append((cohort,name,obs,line,why,h(pred),h(real)))
   if host:counts[cohort,'schedule '+('exact' if why=='exact' else 'difference')]+=1
 print('counts',repr(sorted(counts.items())),flush=True);print('first differences',repr(reasons.most_common(30)),flush=True);print('largest',maxrow,'checked steps',steps,flush=True)
 for i in range(0,len(ledger),200):(out/f'ledger-{i//200+1}.json').write_text(json.dumps(ledger[i:i+200],indent=2)+'\n')
if __name__=='__main__':main()
