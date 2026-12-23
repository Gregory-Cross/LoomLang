"""Grade frozen abstract tasks on historical Linux E3 image, with a shared native lock."""
import sys,json,hashlib,pathlib,subprocess,resource,tempfile,time,fcntl
import notation as N
P=pathlib.Path(__file__).resolve().parent
EXE=pathlib.Path(sys.argv[3]).resolve();LOCK=pathlib.Path(sys.argv[4]).resolve()
assert hashlib.sha256(EXE.read_bytes()).hexdigest()==N.EV_SHA
R=pathlib.Path(sys.argv[1]); mode=sys.argv[2];lim=64*1024**2
TESTS=json.loads((P/'HIDDEN-TESTS.json').read_text())
def fmt(x):return str(x) if type(x)==int else '⟨'+','.join(fmt(a) for a in x)+'⟩'
def capture(g,cs,row,key):
 pool=dict(cs);data={json.dumps(v,separators=(',',':')):k for k,v in pool.items()}
 def mk(x):
  v=x if type(x)==int else ['case',x['case'][0],2,x['case'][1],mk(x['case'][2])] if type(x)==dict else ['tuple',[mk(a) for a in x]]
  s=json.dumps(v,separators=(',',':'))
  if s not in data:
   k='val'+str(len(pool))
   while k in pool:k+='x'
   pool[k]=v;data[s]=k
  return data[s]
 root=mk(row['input'])
 d={'batch':'DOT0414','start':key,'context':{'admission':'a','admission_map':'m','build':'historical-linux','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'teaching','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':row['W'],'C':row['C']},'declarations':[],'program':g,'selection':[g['entry'],'entry',1],'builtin_pool':[]}
 raw=N.canonical(d)
 def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(lim,lim))
 with LOCK.open('ab') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);start=time.monotonic();rc=None;fault=None
  try:rc=subprocess.run([str(EXE),'DOT0414/'+key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  secs=time.monotonic()-start;fcntl.flock(l,fcntl.LOCK_UN)
  if o.tell()>=lim or e.tell()>=lim:fault='stream-cap'
  if rc is not None and rc<0:fault='signal-'+str(-rc)
  sz=o.tell();o.seek(0);e.seek(0);err=e.read().decode(errors='replace');paid=[0,0];E=0;proj=None;pre=None;h=hashlib.sha256();consistent=True
  for ln in o:
   h.update(ln)
   if fault:continue
   v=json.loads(ln)
   if v['kind']=='private-event':
    consistent &= v['committed_prefix_before']==E;E=v['committed_prefix_after'];paid=[paid[j]+v['event_debit'][j] for j in (0,1)];consistent &= paid==v['committed_pair']
   if v['kind']=='public-projection':proj=v['projection']
   if v['kind']=='pre-entry':pre=v
  value=proj.get('result') if proj else None
  want=row['expected'];ok=(value==want if type(want)==int else value==fmt(want)) and consistent
  status='PHYSICAL_CAP' if fault else 'PRE_ENTRY' if pre or (rc!=0 and E==0) else 'WRONG' if rc!=0 or proj is None else 'RIGHT' if ok else 'TOO_DEAR' if 'stop' in proj or 'stop' in str(proj.get('result','')).lower() else 'WRONG'
  return dict(status=status,result=value,projection=proj,pre=pre,W=paid[0],C=paid[1],E=E,rc=rc,cap=fault,stderr=err[:500],stdout_bytes=sz,stdout_sha256=h.hexdigest(),input_sha256=hashlib.sha256(raw).hexdigest(),seconds=round(secs,6),consistent=consistent)
def load(f):
 if mode=='notation':g,_,data=N.parse(f.read_text());cs=data['constants'];assert not data['choices'] and not data['imports'] if 'imports' in data else not data['choices']
 else:
  a=N.load(f.read_bytes());assert set(a)=={'constants','program'};g=N.NR.program(a['program']);cs=a['constants'];before=N.canonical(g);N.validate(g,{},set(),{'constants':cs,'choices':{}},False);assert before==N.canonical(g),'unresolved local binder'
 assert all(type(v)==int and v>=0 for v in cs.values()) and len(set(cs.values()))==len(cs)
 assert all('root' in d for d in g['definitions'].values()),'plain definitions only'
 return g,cs
for i in range(1,13):
 tests=[r for r in TESTS if r['task']==i];f=R/(f'{i:02d}'+('.loom' if mode=='notation' else '.json'))
 try:g,cs=load(f)
 except Exception as e:
  print(json.dumps(dict(task=i,status='PRE_ENTRY',diagnostic=str(e),filename=f.name),ensure_ascii=False),flush=True);continue
 if i==3:
  defs=g['definitions']
  def calls(n,t):return n in defs and any(s[0]=='call' and s[1]==t for s in defs[n]['sites'].values())
  if not (calls('main','even') and calls('even','odd') and calls('odd','even')):
   print(json.dumps(dict(task=i,status='WRONG',diagnostic='required direct reachable even/odd mutual call graph absent')),flush=True);continue
 for j,row in enumerate(tests):
  q=capture(g,cs,row,f'{i:02d}-{j}');print(json.dumps(dict(task=i,test=j,expected=row['expected'],**q),ensure_ascii=False),flush=True)
