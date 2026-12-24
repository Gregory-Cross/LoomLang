import pathlib,subprocess,json,hashlib,sys,fcntl,resource
p=pathlib.Path(sys.argv[1]);base={'batch':'dot552head','start':'empty-head','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'x':1},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':20,'C':20},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}},'f':{'parameters':[],'rules':[{'patterns':[],'body':'r'}],'sites':{'r':['literal','x']}}}},'selection':['d','r',1]}
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
res=[]
for k in ('empty-head','arity','nullary-call'):
 d=json.loads(json.dumps(base));d['start']=k
 if k=='arity':d['program']['definitions']['f']['rules'][0]['patterns']=[['var','v']]
 if k=='nullary-call':d['program']['definitions']['d']['sites']['r']=['call','f',[]]
 b=(json.dumps(d,separators=(',',':'))+'\n').encode();tmp=p/'head-control-start.json';tmp.write_bytes(b)
 for o in ('ordinary','linked-exact'):
  with open(p.parent/'loom-workshop-r5/build.lock','w') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   a=subprocess.run(['node',str(p/'delivery/model/blind.mjs'),str(tmp),o],capture_output=True,timeout=12,preexec_fn=cap)
   c=subprocess.run([str(p/'native-build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
   fcntl.flock(lock,fcntl.LOCK_UN)
  h=lambda t:hashlib.sha256(t).hexdigest()
  lines=[json.loads(x) for x in a.stdout.splitlines()];summary={}
  if k=='empty-head':summary=lines[0]['start_context']['meaning_manifest']
  if k=='arity':summary={'cause':lines[0]['report']['cause'],'expected':lines[0]['report']['expected'],'observed':lines[0]['report']['observed']}
  res.append(dict(name=k,observer=o,start_sha=h(b),model_exit=a.returncode,reference_exit=c.returncode,model_sha=h(a.stdout),reference_sha=h(c.stdout),agree=a.returncode==c.returncode and a.stdout==c.stdout,summary=summary))
print(json.dumps(res,indent=2))
