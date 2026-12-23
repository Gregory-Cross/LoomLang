import pathlib,sys,json,subprocess,time,hashlib,resource,math
from checker import document,fields,offsets
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parent
fs=json.load(open(P/'CERTIFICATES.json'))
pan=[]
for f in fs:
 a=fields(f);d,p,q=offsets(f);a[d:p]=[0]*(p-d)
 pan.append((f,a,'zeroD-'+f['name'],None,0))
for i,(W,C,axis) in enumerate([(0,500000,'work'),(4706,500000,'work'),(5000000,234,'construction')]):
 pan.append((fs[0],fields(fs[0]),'underfunded-'+str(i),{'W':W,'C':C},axis))
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def sha(b):return hashlib.sha256(b).hexdigest()
with open(P/'SUPPLEMENT.jsonl','w') as log:
 for f,a,n,g,expected in pan:
  doc=document(f,a,n,g);b=(json.dumps(doc,separators=(',',':'))+'\n').encode()
  with open(ROOT/'supp.out','w+b') as o,open(ROOT/'supp.err','w+b') as e:
   try: st=subprocess.run([str(ROOT.parent/'workshop-base356/build/evaluator'),'DOT0368/'+n,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
   except subprocess.TimeoutExpired:st='TIMEOUT'
   o.seek(0);e.seek(0);raw=o.read();err=e.read()
  rs=list(map(json.loads,raw.splitlines())) if st==0 else []
  l=rs[-1].get('projection',{}) if rs else {};events=[x for x in rs if x.get('kind')=='private-event']
  actual=l.get('result') if expected==0 else l.get('stop',{}).get('axis')
  row={'start':n,'status':st,'expected':expected,'actual':actual,'matches':st==0 and not err and actual==expected,'paid':events[-1].get('committed_pair') if events else None,'stdout_bytes':len(raw),'stdout_sha256':sha(raw),'input_sha256':sha(b)}
  log.write(json.dumps(row,separators=(',',':'))+'\n')
for j in range(1,21):
 a=[]
 for n in range(11):
  true=sum(math.comb(n,k) for k in range(n+1))
  q=1+j*math.prod(n-t for t in range(10));false=2**n*q
  a.append({'n':n,'actual':true,'candidate':false,'agree':true==false})
 assert all(x['agree'] for x in a[:10]) and not a[10]['agree']
 with open(P/'LATE-FALSE.jsonl','a') as log:log.write(json.dumps({'lambda':j,'values':a},separators=(',',':'))+'\n')
