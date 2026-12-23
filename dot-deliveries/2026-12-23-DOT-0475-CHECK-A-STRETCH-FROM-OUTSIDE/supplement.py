"""Producer only: run bound regular evaluator; pass records privately to independent checker via fresh processes."""
import pathlib,json,hashlib,subprocess,sys,time,resource,random,os
D=pathlib.Path(__file__).resolve().parent;Q=D.parent;I=Q/'inputs';W=Q/'work';runner=W/'ref/evaluator'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(32<<20,32<<20))
sha=lambda b:hashlib.sha256(b).hexdigest()
def cmd(args,inp=None,limit=5):
 t=time.monotonic()
 try:
  p=subprocess.run(args,input=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=limit)
  return dict(exit=p.returncode,seconds=time.monotonic()-t,sha256=sha(p.stdout),bytes=len(p.stdout),stderr_sha256=sha(p.stderr)),p.stdout
 except subprocess.TimeoutExpired as e:return dict(status='TIMEOUT',seconds=time.monotonic()-t),b''
def j(b):
 try:return json.loads(b)
 except:return dict(status='UNKNOWN',reason='invalid checker response')
def run(k,src):
 dpath=D/src;raw=dpath.read_bytes();doc=json.loads(raw);case=W/f'case{k:03}';case.mkdir(exist_ok=True)
 a,rr=cmd([str(runner),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],raw,10)
 row=dict(id=k,source=src,evaluator=a,record_lines=len(rr.splitlines()),record_bytes=len(rr))
 if a.get('exit')!=0:return row
 start=case/'start.json';rec=case/'record.jsonl';man=case/'manifest.json';start.write_bytes(raw);rec.write_bytes(rr)
 base=['python','-B',str(D/'stretch.py')]
 aa,bb=cmd(base+['make',str(start),str(rec),str(man),'--stride',str(max(3,(row['record_lines']+5)//6))]);z=j(bb);row['make']=z;row['make_time']=aa['seconds']
 if z.get('status')!='PARTIAL_OK':return row
 m=json.loads(man.read_text());row['state_bytes']=sum(len(json.dumps(s,separators=(',',':'),sort_keys=True).encode()) for s in m['states']);row['manifest_bytes']=man.stat().st_size
 js=list(range(len(m['states'])-1));random.Random(k+475).shuffle(js);row['order']=js;results=[];files=[]
 for p in js:
  aa,bb=cmd(base+['check',str(start),str(rec),str(man),str(p)]);z=j(bb);results.append(dict(index=p,response=z,seconds=aa['seconds']));f=case/f'result{p}.json';f.write_bytes(bb);files.append(str(f))
 row['checks']=results
 aa,bb=cmd(base+['join',str(start),str(man),*files]);row['join']=j(bb);row['join_time']=aa['seconds']
 return row
t=time.monotonic()
for k,src in enumerate(['supplement/before-quote.json','supplement/hold.json','supplement/commit.json','supplement/shared.json'],100):
 if time.monotonic()-t>240:break
 row=run(k,src)
 with (D/'SUPPLEMENT.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(k,row.get('make'),row.get('join'),flush=True)
