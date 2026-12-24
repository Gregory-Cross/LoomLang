"""Complete-byte comparison with exact source-matched evaluator. No raw record written."""
import sys,pathlib,collections,json,subprocess,tempfile,resource,hashlib,time
import draw,rule_reader,rule_machine
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);ev=pathlib.Path(sys.argv[3]).resolve();sys.path.insert(0,str(root/'compiler/m2/machine'));import a1_emit
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(ev.read_bytes())=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840'
def actual(raw,d,obs):
 k=d['batch']+'/'+d['start']
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  p=subprocess.run([str(ev),k,obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));f.seek(0);b=f.read();e.seek(0);err=e.read(100)
 if p.returncode==2 and not b and err and b'Fatal error'not in err:return 'document-refused',b
 if p.returncode or err:return 'aborted',b
 rr=[json.loads(l) for l in b.splitlines()]
 if len(rr)==1 and rr[0].get('kind')=='pre-entry':return 'pre-entry',b
 if rr and rr[-1].get('kind')=='public-projection' and rr[0].get('event')=='entry':return 'admitted',b
 return 'unknown',b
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
 A=pred.splitlines(keepends=True);B=real.splitlines(keepends=True)
 for n,(x,y) in enumerate(zip(A,B),1):
  if x!=y:return n,diff(json.loads(x),json.loads(y)) or '[serialization]'
 return (len(A),'exact') if len(A)==len(B) else (min(len(A),len(B))+1,'[line-count]')
def stored():
 for p in sorted((root/'compiler/m2/editions/E3/tests/documents').glob('*.json')):
  raw=p.read_bytes()
  try:d=json.loads(raw);defs=d['program']['definitions'];has=type(defs)==dict and any(type(v)==dict and 'rules'in v for v in defs.values())
  except Exception:continue
  if has:yield p.stem,raw,d
def fresh(i):
 d=draw.draw(i);return str(i),(json.dumps(d,separators=(',',':'))+'\n').encode(),d
def main(items,tag):
 c=collections.Counter();reasons=collections.Counter();ledger=[];t0=time.monotonic()
 for name,raw,d in items:
  t=time.monotonic();c['starts']+=1;admit=[]
  for obs in ('ordinary','linked-exact'):
   try:st,real=actual(raw,d,obs)
   except Exception as e:c['ref unknown']+=1;reasons[type(e).__name__]+=1;continue
   c[st]+=1
   if st=='admitted':admit.append((obs,real))
  if not admit:continue
  try:
   text=a1_emit.emit(raw,'production')[0];c['text']+=1
   m=rule_reader.read(text,d);c['parsed']+=1
   ma=rule_machine.Machine(m,d);e,end,sample,n=ma.run();c['complete']+=1;c['steps']+=n
  except Exception as e:
   reason=type(e).__name__+':'+str(e)[:120];reasons[reason]+=1;c['outside']+=len(admit);ledger.append([name,'outside',reason,sha(raw)]);continue
  for obs,real in admit:
   pred=ma.printer.render(obs,end,sample);line,why=compare(pred,real);c['exact' if why=='exact' else 'diff']+=1
   if why=='exact':c['lines']+=line;c['bytes']+=len(real)
   else:reasons[why]+=1
   if why!='exact' or tag=='stored':ledger.append([name,obs,line,why,sha(pred),sha(real),sha(text),round(time.monotonic()-t,3)])
 print(tag,'counts',repr(sorted(c.items())),'reasons',repr(reasons.most_common(30)),'seconds',round(time.monotonic()-t0,3),flush=True)
 (out/f'ledger-{tag}.json').write_text(json.dumps(ledger,indent=2)+'\n')
if __name__=='__main__':
 tag=sys.argv[4]
 if tag=='stored':main(stored(),tag)
 else:
  lo,hi=map(int,tag.split('-'));main((fresh(i) for i in range(lo,hi)),tag)
