"""Compare pre-reveal hand prices against actual model and author Linux evaluator."""
import pathlib,importlib.util,subprocess,json,fcntl,resource,hashlib,sys
p=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('g',p/'fresh-generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
hand=[('mul',0,0,4,2,34,5,43,1),('mul',1,7,4,4,36,11,55,3),('mul',0,13,4,5,37,14,61,1),('mul',2,3,4,4,36,12,56,3),('mul',9,6,5,7,47,26,87,6),('divmod',0,1,4,5,35,11,53,5),('divmod',5,3,4,7,37,20,69,6),('divmod',15,4,5,8,46,25,86,7),('divmod',3,8,5,6,40,6,58,6),('divmod',7,0,4,3,0,1,8,3)]
ref=sys.argv[1];lock=sys.argv[2]
def run(op,x,y,w,c,i):
 doc=g.document(op,x,y,'exact',str(i),'hand535',work=w,construction=c); b=(json.dumps(doc,separators=(',',':'))+'\n').encode()
 with open(lock,'w') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  m=subprocess.run(['node',str(p/'model/blind.mjs'),'/dev/stdin','ordinary'],input=b,capture_output=True,timeout=12,preexec_fn=cap)
  r=subprocess.run([ref,'hand535/'+str(i),'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
  fcntl.flock(l,fcntl.LOCK_UN)
 assert m.returncode==r.returncode==0 and m.stdout==r.stdout
 rr=[json.loads(z) for z in m.stdout.splitlines()]
 e=next(z for z in rr if z.get('site')=='d.n' and z.get('event')==op)
 fragment=next(z for z in e['fragments'] if z['phase']=='Quote')
 ph=[z['phase'] for z in e['fragments']]
 return e,fragment['e4_price'],ph,hashlib.sha256(m.stdout).hexdigest()
for i,(op,x,y,pw,R,T,gamma,w,c) in enumerate(hand):
 e,q,ph,h=run(op,x,y,w,c,i)
 assert [q[k] for k in ('p','R','T','gamma')]==[pw,R,T,gamma],(op,x,y,q)
 assert e['event_debit']==[w,c] and e['deficits']==[0,0],e['event_debit']
 if q['route'] in ('mul.natural','divmod.funded'):
  size=next(z for z in e['fragments'] if z['phase']=='SizePass')
  stage=next(z for z in e['fragments'] if z['phase']=='Stage')
  assert stage['digit_ranges']==[]
  assert size['construction']==c
 print(json.dumps({'case':i,'op':op,'x':x,'y':y,'p':pw,'R':R,'T':T,'gamma':gamma,'w':w,'c':c,'actual_event_debit':e['event_debit'],'sha256':h}))
controls=[
 ('mul',0,13,60,3,[1,None],False),('mul',0,13,60,4,[1,0],False),('mul',0,13,61,0,[0,1],True),
 ('divmod',5,3,68,6,[1,None],False),('divmod',5,3,69,5,[0,1],True),
 ('divmod',7,0,7,2,[1,1],False),('divmod',3,8,57,5,[1,1],False),
]
for i,(op,x,y,w,c,df,size) in enumerate(controls,10):
 e,q,ph,h=run(op,x,y,w,c,i)
 assert e['deficits']==df and ('SizePass' in ph)==size,(op,x,y,w,c,e['deficits'],ph)
 assert e['event_debit']==[0,0] or e['event_debit'] is None
 print(json.dumps({'case':i,'op':op,'x':x,'y':y,'W_at_event':w,'C':c,'deficits':df,'size_pass':size,'sha256':h}))
