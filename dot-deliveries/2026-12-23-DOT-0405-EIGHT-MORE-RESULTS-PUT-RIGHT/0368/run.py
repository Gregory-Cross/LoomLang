import pathlib,sys,json,subprocess,time,hashlib,resource,gzip,base64
from checker import document,make_program
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parent
fs=json.load(open(P/'CERTIFICATES.json'))+json.load(open(P/'PRICE-FAMILIES.json'))
families={(x['name'],x['degree'],x['claimdegree']):x for x in fs}
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def sha(x):return hashlib.sha256(x).hexdigest()
def archive(name,b):
 z=gzip.compress(b,mtime=0);paths=[]
 for i in range(0,len(z),65000):
  fn=f'captures/{name}-{i//65000:02}.gz.b64';(P/fn).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');paths.append(fn)
 return {'sha256':sha(b),'bytes':len(b),'gzip_sha256':sha(z),'chunks':paths}
(P/'captures').mkdir(exist_ok=True)
panel=json.load(open(P/'PANEL.json'))
with open(P/'RUNS.jsonl','w') as log,open(P/'CAPTURES.jsonl','w') as ac:
 for i,t in enumerate(panel):
  f=families[t['family'],t['degree'],t['claimdegree']];d=document(f,t['values'],t['start'])
  data=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();st=time.monotonic()
  with open(ROOT/'last.out','w+b') as a,open(ROOT/'last.err','w+b') as e:
   try:p=subprocess.run([str(ROOT.parent/'workshop-base356/build/evaluator'),'DOT0368/'+t['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=a,stderr=e,timeout=12,preexec_fn=cap);status=p.returncode
   except subprocess.TimeoutExpired:status='TIMEOUT'
   elapsed=time.monotonic()-st;a.seek(0);e.seek(0);raw=a.read();err=e.read()
  try:rs=[json.loads(x) for x in raw.splitlines()]
  except (ValueError,UnicodeDecodeError):rs=[]
  last=rs[-1] if rs else {};proj=last.get('projection',{}); result=proj.get('result')
  completed=status==0 and not err and last.get('kind')=='public-projection'
  yes=completed and type(result)==int and result==1
  # Stop is unknown, not a successful refusal of false certificate.
  no=completed and (result==0 or result=='option.0(⟨⟩)')
  matched=(yes if t['expected'] else no)
  events=[x for x in rs if x.get('kind')=='private-event']
  paid=[x for x in events if x.get('terminal',{}).get('commit')]
  final=events[-1].get('committed_pair') if events else None
  graph,constants,eq=make_program(f); M=len(graph['definitions']['main']['sites'])
  b=max([1]+[x.bit_length() for x in t['values'] if isinstance(x,int)]+[c.bit_length() for c in constants])
  B=b+(M-1).bit_length();boundW=(M+1)*(5*B+3+4*(4*B+4).bit_length());boundC=(M+1)*max(B,2)
  record={'row':i,'start':t['start'],'family':t['family'],'kind':t['kind'],'degree':t['degree'],'expected':t['expected'],'status':status,'stderr':err.decode(errors='replace')[:500],'input_sha256':sha(data),'output_sha256':sha(raw),'bytes':len(raw),'seconds':round(elapsed,6),'completed':completed,'result':result,'stop':proj.get('stop'),'matched':matched,'events':len(events),'commits':len(paid),'paid':final,'sites':M,'b':b,'B':B,'boundW':boundW,'boundC':boundC,'bound_ok':final is not None and final[0]<=boundW and final[1]<=boundC}
  log.write(json.dumps(record,separators=(',',':'))+'\n');log.flush()
  if t['kind']=='valid' or not matched or t['start'] in ('badP-vandermonde-01','latefalse-01','price-d3-b12','badtype-row-0','badfixed-row-0'):
   ac.write(json.dumps({'start':t['start'],'input':archive(t['start']+'-input',data),'stdout':archive(t['start']+'-stdout',raw),'stderr':archive(t['start']+'-stderr',err)},separators=(',',':'))+'\n');ac.flush()
  if i%20==0: print(i,t['start'],status,result,final,matched,flush=True)
