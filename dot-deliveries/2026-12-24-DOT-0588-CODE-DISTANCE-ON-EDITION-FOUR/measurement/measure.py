from pathlib import Path
import sys,json,hashlib,subprocess,tempfile,time,os,copy,resource,fcntl
M=Path(__file__).parent.resolve()
P=M.parent/'inputs/examples/13-code-distance'
h=lambda b:hashlib.sha256(b).hexdigest()
def raw(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
templates={'E3':json.loads((P/'program.json').read_text()),'E4':json.loads((M.parent/'delivery/program-e4.json').read_text())}
def panel():
 out=[]
 for no in (1,2):
  a=json.loads((P/f'input-{no}.json').read_text());out.append((f'shelf{no}',a, no==1))
 for n in (1,2,4,8,16,32):
  for m in (1,2,3,4):
   G=[[int(j==i%n) for j in range(n)] for i in range(m)];out.append((f'n{n}m{m}',certificate(G),True))
 G=[[int(j%2==0) for j in range(16)],[int(j%3==0) for j in range(16)],[1]*16]
 out.append(('dense16m3',certificate(G),True))
 return out
def certificate(G):
 n=len(G[0]);m=len(G)
 words=[[sum(G[i][j] for i in range(m) if mask>>i&1)%2 for j in range(n)] for mask in range(2**m)]
 d,i=min((sum(w),i) for i,w in enumerate(words) if any(w))
 return {'data':{'question':{'n':n,'G':G,'d':d,'claim':'plain'},'evidence':{'witness':[[i>>j&1 for j in range(m)],words[i]],'lower':words}},'grant':{'W':10**9,'C':10**9}}
def doc(arm,i,a):
 t=copy.deepcopy(templates[arm]);pool=t['pool'];memo={}
 def val(v):
  key=raw(v)
  if key in memo:return memo[key]
  vv=next((name for name,n in pool.items() if isinstance(v,int) and type(n)==int and n==v),None)
  if vv is not None:return vv
  if v==[]:return 'empty'
  if isinstance(v,list):node=['tuple',[val(x) for x in v]]
  elif type(v)==int:node=v
  else:raise ValueError(v)
  k='input'+str(len(pool));pool[k]=node;memo[key]=k;return k
 x=a['data']['question'];e=a['data']['evidence'];ref=val([x['n'],x['G'],x['d'],0,e['witness'],e['lower']])
 t.update(batch='Grid0588',start=i,admissions={'h0':ref},offered=['h0'],grant=a['grant'],selection=None,context={'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair' if arm=='E3' else 'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'})
 # selection is a purchasable ordinary linked-exact sample marker, optional.
 t['selection']=['check','s3',1]
 return t
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(arm,i,a,expect):
 d=doc(arm,i,a);b=raw(d);ev=M/('oldbuild' if arm=='E3' else 'newbuild')/'evaluator'
 t=time.monotonic();digest=hashlib.sha256();bytes_=lines=commits=0;paid=[0,0];reason=None;last=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,open(M.parent.parent/'loom-workshop-r5/build.lock','r') as lock:
  inp.write(b);inp.seek(0)
  while True:
   try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()-t>180:raise TimeoutError('lock wait')
    time.sleep(.1)
  childstart=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','55',str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  for line in iter(p.stdout.readline,b''):
   bytes_+=len(line);lines+=1;digest.update(line)
   if bytes_>512*1024*1024:
    reason='stream cap';p.stdout.close();break
   try:r=json.loads(line)
   except ValueError:reason='invalid JSON';continue
   if r.get('kind')=='private-event':
    debit=r.get('event_debit',[0,0]);paid=[x+y for x,y in zip(paid,debit)];commits+=int('commit' in r.get('terminal',{}))
    if r.get('committed_pair')!=paid or r.get('committed_prefix_after')!=commits:reason='accounting mismatch'
   last=r
  p.stdout.close();_,status,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status);p.returncode=rc;elapsed=time.monotonic()-childstart;fcntl.flock(lock,fcntl.LOCK_UN);err.seek(0);errs=err.read();rss=ru.ru_maxrss
 ending=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if rc:reason=reason or ('timeout' if rc==124 else 'nonzero exit')
 if not ending:reason=reason or 'no projection'
 v=ending.get('result') if ending else None
 return {'id':i,'arm':arm,'width':a['data']['question']['n'],'rows':len(a['data']['question']['G']),'start_sha256':h(b),'start_bytes':len(b),'program_sha256':h(raw(templates[arm])),'record_sha256':digest.hexdigest(),'record_bytes':bytes_,'lines':lines,'commits':commits,'paid':paid,'complete':not reason,'reason':reason,'exit':rc,'stderr_bytes':len(errs),'stderr_sha256':h(errs),'diagnostic':errs.decode(errors='replace')[:300],'peak_rss_kib':rss,'elapsed_child':round(elapsed,4),'elapsed_including_lock':round(time.monotonic()-t,4),'result':v,'expect_yes':expect,'matches_expected':not reason and v==('code.0(⟨⟩)' if expect else 'truth.0(⟨⟩)')}
if __name__=='__main__':
 p=panel()
 if sys.argv[1]=='freeze':
  (M/'CASES.json').write_text(json.dumps([{ 'id':i,'input':a,'yes':e} for i,a,e in p],indent=1)+'\n')
 else:
  lo,hi=map(int,sys.argv[1:3])
  for i,a,e in p[lo:hi]:
   for arm in templates:
    row=run(arm,i,a,e);print(json.dumps(row,ensure_ascii=False),flush=True)
