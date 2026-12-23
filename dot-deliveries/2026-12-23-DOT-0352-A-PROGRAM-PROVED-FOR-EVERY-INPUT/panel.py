"""Independent price-sequence model and serial native reference checks."""
import argparse,hashlib,json,pathlib,resource,subprocess,tempfile,time
P=pathlib.Path
def bits(n):return max(1,n.bit_length())
def cmpq(x,y):
 a,b=bits(x),bits(y);p=bits(2*(a+b+2));return a+b+3+4*p+1+(2*max(a,b) if a==b else 0),2
def subq(x,y):
 a,b=bits(x),bits(y);p=bits(2*(a+b+2));return a+b+a+4*p+2*(max(a,b)+1),bits(max(x-y,0))
def trace(n):
 es=[('parity.entry',(1,0))]
 while True:
  es.extend([('parity.n1',(1,0)),('parity.one',(1,0)),('parity.cmp',cmpq(n,1))])
  if n<2:
   es.append(('parity.zero' if n==0 else 'parity.oneBase',(1,0)));return es
  es.extend([('parity.n2',(1,0)),('parity.two',(1,0)),('parity.sub',subq(n,2)),('parity.rec',(1,0))]);n-=2
def sumq(es):return [sum(x[1][i] for x in es) for i in (0,1)]
def expected(n,grant):
 paid=[];bal=grant.copy()
 for tag,q in trace(n):
  if bal[0]<q[0]:return paid,'work',None,bal,tag
  if bal[1]<q[1]:return paid,'construction',None,bal,tag
  paid.append((tag,list(q)));bal=[a-b for a,b in zip(bal,q)]
 return paid,'return',n%2,bal,None
def doc(n,grant,mode):
 pool={'e':['tuple',[]],'none':['case','option',2,0,'e'],'v0':0,'v1':1,'v2':2}
 inp='v'+str(n) if n<=2 else 'input'
 if n>2:pool[inp]=n
 sites={'test':['case_of','cmp','order',[[0,'zero'],[1,'oneBase']],'rec'],
 'cmp':['prim','compare',['n1','one']],'n1':['local','parity.p'],'one':['literal','v1'],
 'zero':['literal','v0'],'oneBase':['literal','v1'],'rec':['call','parity',['sub']],
 'sub':['prim','sub',['n2','two']],'n2':['local','parity.p'],'two':['literal','v2']}
 if mode=='wrongbase':sites['oneBase']=['literal','v0']
 if mode=='wrongstep':sites['two']=['literal','v1']
 if mode=='wrongreturn':
  sites['rec']=['local','parity.p']
  for s in ('sub','n2','two'):del sites[s]
 return {'batch':'DOT0352','start':str(n)+'-'+mode,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'PParity','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':inp},'offered':['h'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[],'program':{'entry':'parity','definitions':{'parity':{'parameters':['p'],'root':'test','sites':sites}}},'selection':['parity','cmp',1],'builtin_pool':['e','none']}
def encode(d):return (json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def panel():
 for n in [*range(200),255,256,257,511,512,513]:
  f=sumq(trace(n))
  for mode,g in [('exact',f),('Wshort',[f[0]-1,f[1]]),('Cshort',[f[0],f[1]-1])]:
   paid,end,ans,bal,ref=expected(n,g)
   d=doc(n,g,mode)
   yield d,{'n':n,'mode':mode,'full':f,'grant':g,'paid':sumq(paid),'paid_events':len(paid),'end':end,'result':ans,'balance':bal,'refused_site':ref,'sequence_sha256':digest(json.dumps(paid,separators=(',',':')).encode())},paid
 for n,mode,ans in [(1,'wrongbase',0),(2,'wrongstep',1),(2,'wrongreturn',2)]:
  d=doc(n,[10000,1000],mode)
  yield d,{'n':n,'mode':mode,'grant':[10000,1000],'end':'return','result':ans,'control':True},None
def digest(b):return hashlib.sha256(b).hexdigest()
CAP=8_000_001
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def capture(exe,d,e,paid,out):
 b=encode(d);key=d['batch']+'/'+d['start'];t=time.monotonic();fault=None
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as err:
  try:status=subprocess.run([str(exe),key,'linked-exact','program-stdin',str(len(b))],input=b,stdout=f,stderr=err,timeout=12,preexec_fn=lim).returncode
  except subprocess.TimeoutExpired:status=None;fault='timeout'
  f.seek(0);body=f.read(CAP);err.seek(0);diag=err.read(CAP)
 if len(body)>=CAP or len(diag)>=CAP:fault='stream cap'
 if status is not None and status<0:fault='signal '+str(-status)+((' '+fault) if fault else '')
 actual={'exit':status,'fault':fault,'input_sha256':digest(b),'stdout_sha256':digest(body),'stdout_bytes':len(body),'stderr_sha256':digest(diag),'stderr':diag.decode(errors='replace'),'wall_s':round(time.monotonic()-t,6)}
 differences=[]
 if fault or status!=0 or diag:differences.append('run-not-complete')
 elif not fault:
  try:
   rows=[json.loads(x) for x in body.splitlines()]
   events=[r for r in rows if r.get('kind')=='private-event']
   committed=[(r['site'],r['event_debit']) for r in events if r['event_debit']!=[0,0]]
   pr=[r['projection'] for r in rows if r.get('kind')=='public-projection'];assert len(pr)==1
   x=pr[0];end='return' if 'result' in x else x.get('stop',{}).get('axis','other')
   ref=next((r['site'] for r in events if 'stop' in r.get('terminal',{})),None)
   actual.update(end=end,result=x.get('result'),paid=sumq(committed),paid_events=len(committed),balance=[g-s for g,s in zip(e['grant'],sumq(committed))],refused_site=ref,sequence_sha256=digest(json.dumps(committed,separators=(',',':')).encode()))
   keys=['end','result'] if e.get('control') else ['end','result','paid','paid_events','balance','refused_site','sequence_sha256']
   for k in keys:
    if actual[k]!=e[k]:differences.append(k)
   if paid is not None and paid!=committed:differences.append('sequence')
  except (KeyError,TypeError,ValueError,AssertionError) as ex:
   differences.append('parse');actual['parse_error']=str(ex)
 if e['n']<=2 or e.get('control'):
  (out/(d['start']+'.json')).write_bytes(b);(out/(d['start']+'.jsonl')).write_bytes(body);(out/(d['start']+'.stderr')).write_bytes(diag)
 return {'expected':e,'actual':actual,'differences':differences}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['freeze','run']);ap.add_argument('out',type=P);ap.add_argument('--exe',type=P);ap.add_argument('--forecasts',type=P);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=621);args=ap.parse_args()
 if args.mode=='freeze':
  for d,e,p in panel():
   e=dict(e,input_sha256=digest(encode(d)));print(json.dumps(e,separators=(',',':'),ensure_ascii=False))
  return
 assert args.exe and args.forecasts
 exe=args.exe.resolve();assert digest(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 wanted=list(map(json.loads,args.forecasts.read_text().splitlines()));args.out.mkdir()
 for i,(d,e,paid) in enumerate(panel()):
  assert dict(e,input_sha256=digest(encode(d)))==wanted[i]
  if args.start <= i < args.stop: print(json.dumps(capture(exe,d,e,paid,args.out),separators=(',',':'),ensure_ascii=False),flush=True)
 assert i+1==len(wanted)
if __name__=='__main__':main()
