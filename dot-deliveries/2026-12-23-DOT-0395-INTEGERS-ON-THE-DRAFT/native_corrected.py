from panel import *
import subprocess,tempfile,resource,fcntl,time
CAP=64*2**20
EXES=['../../workshop-base356/build/evaluator','../../q0373/build-draft/build2/evaluator']
SHAS=['c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad','8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7']
def sha(b):return hashlib.sha256(b).hexdigest()
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(d,v,key,ed,pred):
 i=ed-3;assert sha(pathlib.Path(EXES[i]).read_bytes())==SHAS[i]
 s=start(d,v,key,ed,pred['W'],pred['C']);s['batch']='DOT0395';b=(json.dumps(s,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 t=time.monotonic();rc=None;fault=None;err=b''
 with tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e,open('../../loom-workshop-r5/build.lock','rb')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([EXES[i],'DOT0395/'+key,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=12,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  e.seek(0);err=e.read();o.seek(0);H=hashlib.sha256();n=0;paid=[0,0];E=0;projection=None;parse=None;lf=False
  for line in o:
   H.update(line);n+=len(line);lf=line.endswith(b'\n')
   if parse:continue
   try:
    a=json.loads(line)
    if a['kind']=='private-event':paid=[x+y for x,y in zip(paid,a['event_debit'])];E=a['committed_prefix_after'];assert paid==a['committed_pair']
    elif a['kind']=='public-projection':projection=a['projection']
   except Exception as x:parse=type(x).__name__
  if n>CAP:fault='stream-cap'
  elif rc is not None and rc<0:fault='signal-'+str(-rc)
 ans=projection.get('result') if projection else None
 ok=not fault and rc==0 and not err and not parse and lf and (str(ans) if type(ans)==int else ans)==pred['answer'] and [*paid,E]==[pred[k]for k in ['W','C','E']]
 return dict(key=key,edition=ed,expected=pred['answer'],expected_price=[pred[k]for k in ['W','C','E']],result=ans,price=[*paid,E],exit=rc,fault=fault,parse=parse,LF=lf,match=bool(ok),bytes=n,sha256=H.hexdigest(),stderr=err[:500].decode(errors='replace'),input_sha256=sha(b),seconds=round(time.monotonic()-t,6))
def checker_samples():
 p=folder('0373')
 for tag,pat,name in [('pell-pos','sample-pell-positive-2-e4-input-*','PELL-SIGNED.json'),('pell-neg','sample-pell-negative-2-e4-input-*','PELL-SIGNED.json'),('matrix','sample-snf-P00-e4-input-*','MATRIX-SIGNED.json')]:
  a=json.loads(lzma.decompress(base64.b64decode(b''.join(x.read_bytes()for x in sorted(p.glob(pat))))))
  v=Model(a).values[a['admissions']['input']]
  d=load(name)
  yield tag,a,v,d
def freeze():
 a=list(map(json.loads,pathlib.Path('../model.jsonl').read_text().splitlines()));seen=set();rows=[]
 # first and first bad per op, large signed mul/div at width16 one each, small nonzero operation cases
 for r in a:
  tag=(r['op'],r['group'])
  if tag not in seen and (r['group']in ['bad','fraction','check'] or (r['group']=='w16'and r['op']in ['mul','div','gcd']) or r['group']=='small'):
   if r['op'] in ('add','sub','mul','cmp','div','gcd') and r['group']=='small' and r['id']%30!=1:continue
   seen.add(tag);rows.append(r)
 pathlib.Path('NATIVE-SCHEDULE.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
 cases=[]
 for key,a,v,d in checker_samples():
  baseline=result(a,v);candidate=result(d,v);cases.append(dict(key=key,baseline=baseline,candidate=candidate,args=serialize(v)))
 pathlib.Path('CHECKER-COMPARISONS.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
def main():
 if sys.argv[1]=='freeze':freeze();return
 for r in load('NATIVE-SCHEDULE.json'):
  op=r['op'];v=deserialize(r['args'])
  for ed,d,pr in [(3,old,r['old']),(4,new,r['new'])]:
   # old/new extension comparison; new gcd/power historical baseline not 0361 API
   if pr['status']!='return':continue
   print(json.dumps(run(wrap(d,op),v,'n'+str(r['id'])+'-'+op,ed,pr),ensure_ascii=False),flush=True)
 for key,a,v,d in checker_samples():
  pred=result(d,v)
  if pred['status']=='return':print(json.dumps(run(d,v,key,4,pred),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
