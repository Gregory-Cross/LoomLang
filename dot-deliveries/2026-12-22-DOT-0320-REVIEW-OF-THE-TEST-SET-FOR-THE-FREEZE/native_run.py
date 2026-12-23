"""Strict independent serial baseline comparison of the 132 bound suite docs."""
import pathlib,json,gzip,hashlib,re,subprocess,sys,fcntl,time,collections,resource
S=pathlib.Path('../suite').resolve();exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2])
rows=[json.loads(l) for l in open(S/'set/EXPECTED.jsonl')];assert len(rows)==132 and len({r['name'] for r in rows})==132
records={}
for l in gzip.open(S/'set/records-today.jsonl.gz','rt'):
 n,o,t=json.loads(l);assert (n,o) not in records;records[n,o]=t.encode('utf-8')
assert set(records)=={(r['name'],o) for r in rows for o in ('ordinary','linked-exact') if r['today'][o]['exit']==0}
def sha(b):return hashlib.sha256(b).hexdigest()
def key(raw):
 try:d=json.loads(raw);return f'{d["batch"]}/{d["start"]}'
 except (ValueError,KeyError,TypeError):return 'x/x'
def first(w,h):
 wl=w.split(b'\n');hl=h.split(b'\n')
 for i,(a,b) in enumerate(zip(wl,hl),1):
  if a!=b:
   def dive(x,y,p=''):
    if type(x)==type(y)==dict:
     for k in sorted(x.keys()|y.keys()):
      if k not in x or k not in y:return p+'/'+k
      if x[k]!=y[k]:return dive(x[k],y[k],p+'/'+k)
    if type(x)==type(y)==list and len(x)==len(y):
     for j,(u,v) in enumerate(zip(x,y)):
      if u!=v:return dive(u,v,p+'/'+str(j))
    return p
   try:x,y=json.loads(a),json.loads(b);return {'line':i,'field':dive(x,y),'site':x.get('site'),'kind':x.get('kind')}
   except Exception:return {'line':i,'field':'byte/parse difference'}
 return {'line':min(len(wl),len(hl)),'field':'length or final LF'}
def run():
 start=time.monotonic();tot=collections.Counter();by=collections.Counter()
 with open('NATIVE-RUNS.jsonl','w') as f,open(lock,'a+b') as lf:
  for r in rows:
   n=r['name'];raw=(S/'set'/f'{n}.json').read_bytes();assert sha(raw)==r['document_sha256']
   for o in ('ordinary','linked-exact'):
    want=r['today'][o];exp=records.get((n,o),b'')
    if want['exit']==0:
     assert exp and exp.endswith(b'\n') and sha(exp)==want['sha256']
    fcntl.flock(lf,fcntl.LOCK_EX)
    t=time.monotonic()
    try:
     try:
      p=subprocess.run([str(exe),key(raw),o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
      out,err,code=p.stdout,p.stderr,p.returncode;timed=False
     except subprocess.TimeoutExpired as e:out=e.stdout or b'';err=e.stderr or b'';code='timeout';timed=True
    finally:fcntl.flock(lf,fcntl.LOCK_UN)
    em=err.decode('utf-8','replace');m=re.search(r'has (\d+) pre-entry faults',em);grounds=int(m.group(1)) if m else None
    match=(code==want['exit'] and out==exp and grounds==want['grounds'] and not timed)
    if code==0 and out:
     try:term=json.loads(out.rstrip(b'\n').split(b'\n')[-1]).get('kind');valid=term in ('private-event','pre-entry','public-projection') and term!='private-event' and out.endswith(b'\n')
     except Exception:valid=False
     match=match and valid
    elif code!=0:match=match and not out
    if match:cls='exact-success' if code==0 else 'expected-refusal'
    elif timed:cls='timeout'
    elif code!=want['exit']:cls='exit-difference'
    elif code!=0 and out:cls='refusal-nonvoid'
    elif grounds!=want['grounds']:cls='ground-difference'
    else:cls='byte-difference'
    x={'name':n,'source':r['source'],'observer':o,'start_sha256':sha(raw),'actual_exit':code,'expected_exit':want['exit'],'actual_grounds':grounds,'expected_grounds':want['grounds'],'actual_bytes':len(out),'expected_bytes':len(exp),'actual_sha256':sha(out),'expected_sha256':sha(exp),'classification':cls,'elapsed_seconds':round(time.monotonic()-t,6)}
    if not match:x['first_difference']=first(exp,out);x['diagnostic']=em[:240] if '/workspace/' not in em and '/home/' not in em else '<computer-specific diagnostic withheld>'
    f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    tot[cls]+=1;by['new' if r['source']=='new' else 'reused',cls]+=1
 print(json.dumps({'evaluator_sha256':sha(exe.read_bytes()),'documents':len(rows),'observations':sum(tot.values()),'classes':dict(tot),'by_provenance':[[i,j,v] for (i,j),v in by.items()],'elapsed_seconds':time.monotonic()-start,'peak_child_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss},indent=2))
if __name__=='__main__':run()
