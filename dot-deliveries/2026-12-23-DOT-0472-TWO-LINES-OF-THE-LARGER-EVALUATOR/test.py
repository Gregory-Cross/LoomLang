import json,pathlib,random,hashlib,subprocess,resource,sys,copy
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery'
def doc(name,profile,x,y,op,W=100000,C=100000,stop=None):
 pool={'x':x}
 ykey='x' if x==y else 'y'
 if x!=y:pool['y']=y
 sites={'a':['local','d.p'],'b':['literal',ykey],'r':['prim',op,['a','b']]}
 decl=[]
 if op=='tuple':sites['r']=['tuple',['a','b']]
 if op=='case':
  sites={'a':['local','d.p'],'r':['case','newChoice',0,'a']};decl=[['newChoice',1]]
 if op=='length':sites={'a':['local','d.p'],'r':['length','a']};pool={'x':['tuple',['z','u']],'z':0,'u':1}
 if op=='get':sites['r']=['get','a','b'];pool={'x':['tuple',['z','u']],'z':0,'u':1};sites['b']=['literal','z' if y%2==0 else 'u']
 sch='no-external-interruption' if stop is None else dict(after=stop,cause='width-border',selection=['d','r',1])
 return dict(admissions={'h':'x'},batch='DOT0472',builtin_pool=[],context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program='P',schedule=sch,scope='serial-root'),declarations=decl,grant=dict(C=C,W=W),offered=['h'],pool=pool,program=dict(definitions={'d':dict(parameters=['p'],root='r',sites=sites)},entry='d'),selection=['d','r',1],start=name)
def raw(doc):return json.dumps(doc,separators=(',',':')).encode()
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(image,doc,cap=20):
 b=raw(doc);path=q/(image+'-build')/'evaluator';res=subprocess.run([str(path),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=cap,preexec_fn=lim)
 lines=[];target=None;projection=None
 for s in res.stdout.splitlines():
  x=json.loads(s)
  if x.get('kind')=='public-projection':projection=x['projection']
  if x.get('kind')=='private-event' and x.get('occurrence')=='r':
   target=dict(phase=x.get('phase'),committed='commit' in x.get('terminal',{}),debit=x.get('event_debit'),requested=x.get('requested'),deficits=x.get('deficits'))
 row=dict(exit=res.returncode,sha256=hashlib.sha256(res.stdout).hexdigest(),bytes=len(res.stdout),lines=len(res.stdout.splitlines()),stderr_sha256=hashlib.sha256(res.stderr).hexdigest(),stderr=res.stderr.decode(errors='replace').replace(str(q.parent),'<scratch>'),projection=projection,target=target)
 return row,res.stdout,res.stderr
def two(image1,image2,doc):
 a,x,e=run(image1,doc);b,y,f=run(image2,doc)
 return dict(name=doc['start'],same=(x==y and e==f and a['exit']==b['exit']),before=a,after=b)
def write(name,rows):
 with (d/name).open('w') as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush()
def e3():
 rng=random.Random(472)
 for prof in ['a3a-pair','a3b-pair']:
  for i in range(100):
   op=['add','sub','compare','get','length','tuple','case'][i%7];x=rng.randrange(256);y=rng.randrange(256)
   z=doc(f'{prof}-{i}',prof,x,y,op)
   yield two('old','new',z)
def divisions():
 rng=random.Random(472)
 for i in range(1000):
  if i<200:x,y=divmod(i,14)
  elif i<400:
   w=1+(i-200)%20;x=rng.randrange(1<<(w-1),1<<w);y=rng.randrange(1<<(w-1),1<<w)
  elif i<600:y=rng.randrange(1,300);x=y*rng.randrange(300)
  elif i<800:x=rng.randrange(1<<16) if i%2 else i%2;y=i%2 if i%4 else rng.randrange(1<<12)
  else:x=rng.randrange(1<<rng.randrange(1,33));y=rng.randrange(1<<rng.randrange(1,33))
  z=doc(f'div-{i}','a4-pair',x,y,'divmod')
  r=two('new','division',z);expected=(0,x) if y==0 else divmod(x,y)
  want=f'⟨{expected[0]},{expected[1]}⟩'
  r.update(x=x,y=y,expected=want,math_ok=r['after']['projection']=={'result':want})
  yield r
def borders():
 z=[('exact',64,64,65,8,None),('one-more',128,128,70,9,None),('work-short',128,128,69,9,None),('construction-short',128,128,70,8,None),('hold',128,128,70,9,'hold'),('commit',128,128,70,9,'commit')]
 for name,x,y,w,c,s in z:
  for prof in ['a4-pair','a3a-pair','a3b-pair']:
   t=doc(name+'-'+prof,prof,x,y,'add',w,c,s);r=two('probe-old','probe-new',t);yield r
 for image,name,x,y,w,c,s,prof in [
  ('reject-equal','reject-equal',64,64,65,8,None,'a4-pair'),
  ('early','early-C',128,128,70,8,None,'a4-pair'),
  ('early','early-hold',128,128,70,9,'hold','a4-pair'),
  ('e3-leak','e3-leak',128,128,70,9,None,'a3b-pair')]:
  t=doc(name,prof,x,y,'add',w,c,s);yield two('probe-new',image,t)
if __name__=='__main__':
 mode=sys.argv[1];write(mode.upper()+'.jsonl',dict(e3=e3,divisions=divisions,borders=borders)[mode]())
