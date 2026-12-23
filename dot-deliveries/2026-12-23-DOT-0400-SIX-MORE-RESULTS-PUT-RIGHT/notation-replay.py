"""Replay bound original notation corpora/data and exact native records using corrected graph transports."""
import json,sys,os,hashlib,importlib.util,gzip,base64,io,tarfile,collections,pathlib,tempfile,time,subprocess,resource,fcntl,copy
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'0374'))
import notation as E
def module(name,p):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
N=module('nc',P/'0379/notation.py')
G=module('name_panel',P/'name-panel.py');forms,frozen,hashv,tiny=G.forms,G.frozen,G.hashv,G.tiny
sha=lambda b:hashlib.sha256(b).hexdigest()
exe=pathlib.Path(sys.argv[1]);lock=pathlib.Path(sys.argv[2]);assert sha(exe.read_bytes())==E.EV_SHA
assert len(json.load(open(P/'0383/R1-SOURCE-BINDINGS.json'))['source'])==19
def run(b,obs,cap=8000001,seconds=5):
 d=json.loads(b);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 def limit():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(cap,cap))
 with tempfile.TemporaryFile()as f,tempfile.TemporaryFile()as e,open(lock,'a')as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:
   try:p=subprocess.run([str(exe.resolve()),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))],input=b,stdout=f,stderr=e,timeout=seconds,preexec_fn=limit);rc=p.returncode;err=None
   except subprocess.TimeoutExpired:rc=None;err='timeout'
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
  f.seek(0);e.seek(0);a=f.read(cap);b=e.read(cap)
 if len(a)>=cap or len(b)>=cap:err='stream-cap'
 return rc,a,b,err
def unpack(p):
 m=json.load(open(p));parts=[]
 for q in m['parts']:
  b=(p.parent/q['path']).read_bytes();assert sha(b)==q['sha256']and len(b)==q['bytes'];parts.append(b.strip())
 z=base64.b64decode(b''.join(parts));assert sha(z)==m['compressed_sha256']and len(z)==m['compressed_bytes']
 b=gzip.decompress(z);assert sha(b)==m['tar_sha256']and len(b)==m['tar_bytes']
 data={}
 with tarfile.open(fileobj=io.BytesIO(b))as t:
  for q in m['members']:
   raw=t.extractfile(q['path']).read();assert sha(raw)==q['sha256']and len(raw)==q['bytes'];data[q['path']]=raw
 return data
def gzipcap(row,p):
 z=b''.join(base64.b64decode((p/x).read_bytes().strip())for x in row['parts'])
 assert sha(z)==row['gzip_sha256'];b=gzip.decompress(z);assert len(b)==row['bytes']and sha(b)==row['sha256'];return b
def same_graph(g):
 rows={}
 for name,emit,parse in forms:
  t=emit(g);h=parse(t);rows[name]=frozen(h)==frozen(g)and emit(h)==t
 return rows
D4=P/'0374';D9=P/'0379'
archive=unpack(D4/'CORPUS-ARCHIVE.json')
prior={};text_report=[];native=[]
for k,b in archive.items():
 if k.endswith('.loom'):
  try:
   g=E.parse(b.decode(),graph_only=True)[0];h=sha(E.canonical(g));stem=pathlib.Path(k).stem
   if len(stem)==64:assert h==stem
   prior[h]=g;text_report.append({'path':k,'graph_sha256':h,'match':same_graph(g)})
  except Exception as e:text_report.append({'path':k,'error':str(e)})
 elif k.endswith('.start.json'):
  d=json.loads(b);g=d['program'];h=sha(E.canonical(g));prior[h]=g
  # Preserve input spelling, including original full ordered graph. Canonical archived record bytes depended on actual input bytes.
  native.append((k,b,d))
print('0374 archive',len(archive),'source texts',len(text_report),'starts',len(native),flush=True)
# Match prior graph digests whenever exact staged program bytes are available, avoiding unbound old generators.
for p in sorted((P.parent/'inputs').rglob('*.json')):
 try:d=json.loads(p.read_bytes());g=d.get('program',d)
 except (ValueError,AttributeError):continue
 if type(g)is dict and set(g)=={'entry','definitions'} and type(g['definitions'])is dict:
  try:E.NR.check(g);prior.setdefault(sha(E.canonical(g)),g)
  except ValueError:pass
# 0379 6 original examples all displays parse to same exact canonical graph and new stable text.
scenarios=[]
for p in sorted((D9/'programs').glob('*.start.json')):
 d=json.load(open(p));g=d['program'];h=sha(E.canonical(g));prior[h]=g;sc=p.name.removesuffix('.start.json')
 forms_old={'explicit':('.loom',lambda t:E.parse(t,graph_only=True)[0]),'nested':('.nested',N.parse_nested),'compact':('.compact',N.parse_compact)}
 x={name:sha(E.canonical(parse((D9/'programs'/(sc+ext)).read_text())))==h for name,(ext,parse)in forms_old.items()}
 scenarios.append({'case':sc,'old_display':x,'new_display':same_graph(g)})
# Historical unique corpus tables (only exact graphs present, not guessed).
exact=[]
for num,key in [('0374','UNIQUE-GRAPHS.json'),('0379','UNIQUE.json')]:
 D=P/num
 for row in json.load(open(D/key)):
  h=row.get('graph_sha256',row.get('sha256'));g=prior.get(h)
  if g is not None:
   try:matches=same_graph(g);status='MATCH'if all(matches.values())else'DIFF'
   except Exception as e:status='REFUSED:'+str(e);matches={}
  else:status='NOT RUN—original graph bytes absent';matches={}
  exact.append({'card':num,'graph_sha256':h,'status':status,'matches':matches})
(D4/'R1-ARCHIVE-REPLAY.json').write_text(json.dumps({'texts':text_report,'unique':exact},ensure_ascii=True,indent=1)+'\n');(D9/'R1-SCENARIO-GRAPHS.json').write_text(json.dumps(scenarios,indent=1)+'\n')
# Rerun all old 40 diagnostics with source fragment check.
diagn=[]
for row in json.load(open(D4/'DIAGNOSTIC-FREEZE.json')):
 try:E.parse(row['text']);msg='ACCEPTED'
 except ValueError as e:msg=str(e)
 diagn.append({'name':row['name'],'expected':row['expected'],'actual':msg,'match':row['expected']in msg})
(D4/'R1-DIAGNOSTICS.json').write_text(json.dumps(diagn,ensure_ascii=True,indent=1)+'\n')
# Original three feature checks: two import-dependent unavailable; reproduce remaining with exact old source.
txt='entry f\nconst one 1\ndef f(x) root sum\na = read x\nb = again(a)\nc = literal one\nsum = add(b,c)\nend\n'
try:E.parse(txt);tail='ACCEPTED'
except ValueError as e:tail=str(e)
g,mp,dat=E.parse('entry main\nconst input_value 9\ndef main(x) root a\na = read x\nend\n')
s=E.start(g,dat,5,10,10);assert s['pool']['input_value']==9 and s['pool'][s['admissions']['input']]==5
(D4/'R1-FEATURES.json').write_text(json.dumps({'non_tail_again':tail,'input_label_collision':s['admissions'],'import_bad_hash/bad_pool/native':'NOT RUN—0361 exact LIBRARY.json absent'},indent=1)+'\n')
# Old 0374 exact three checker starts and raw hashes.
wanted={}
for line in (D4/'THREE.log').read_text().splitlines():
 try:j=json.loads(line)
 except ValueError:continue
 if j.get('kind')=='native':wanted[j['name']+'-'+j['case']]=j
rows=[]
for name,b,d in native:
 k=pathlib.Path(name).name.removesuffix('.start.json');assert k in wanted,(k,wanted.keys())
 g=d['program'];frozen_src=b
 for mode,emit,parse in forms:
  q=dict(d,program=parse(emit(g)));data=E.canonical(q);assert data==b,(k,mode)
  rc,a,e,err=run(data,'ordinary',cap=64<<20,seconds=5);w=wanted[k]
  rows.append({'key':k,'mode':mode,'input_sha256':sha(data),'stdout_sha256':sha(a),'stderr_sha256':sha(e),'stdout_bytes':len(a),'stderr_bytes':len(e),'rc':rc,'cap':err,'match':rc==0 and err is None and not e and sha(a)==w['record_sha256']})
(D4/'R1-NATIVE-REPLAY.json').write_text(json.dumps(rows,indent=1)+'\n')
# 0379 exact archived ten raw captures times three corrected display programs.
rows9=[]
for line in (D9/'NATIVE-CAPTURES.jsonl').read_text().splitlines():
 r=json.loads(line);b=gzipcap(r['input'],D9);aa=gzipcap(r['stdout'],D9);ee=gzipcap(r['stderr'],D9);d=json.loads(b)
 for mode,emit,parse in forms:
  data=E.canonical(dict(d,program=parse(emit(d['program']))));assert data==b
  rc,a,e,err=run(data,'ordinary',cap=8000000,seconds=12)
  rows9.append({'key':r['scenario'],'mode':mode,'input_sha256':sha(data),'stdout_sha256':sha(a),'stderr_sha256':sha(e),'stdout_bytes':len(a),'rc':rc,'cap':err,'match':rc==0 and err is None and a==aa and e==ee})
(D9/'R1-NATIVE-REPLAY.json').write_text(json.dumps(rows9,indent=1)+'\n')
# Added name data, actual original vs new graph transport in both observer modes. Exact result not presumed valid; admission checked by old reference.
names=['end','rule','entry','a.b','',':','space here','"q"','\\','中文','é','e\u0301','\u2028','\u2029','\x85','\n','\x00','%']
outer=[]
for i,x in enumerate(names):
 # pool-label name (all scalar strings allowed by current E3-a subject to PI restrictions) and site name (may be refused)
 for role in ('site','literal'):
  key=f'name-{i}-{role}';g=tiny(role,x)
  s=g['definitions']['main']['root'];pool={'input':2,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
  if role=='literal':
   # use one unique natural constant, alternate when name conflicts with scaffold (none here except empty-string).
   if x in pool:continue
   pool[x]=1
  d={'batch':'dot0400-names','start':key,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':key,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'input'},'offered':['h'],'grant':{'W':20,'C':20},'declarations':[['c',2]],'program':g,'selection':['main',s,1],'builtin_pool':['empty','none']}
  for obs in ('ordinary','linked-exact'):
   data=E.canonical(d);base=run(data,obs,seconds=5);rc,a,e,err=base
   for mode,emit,parse in forms:
    q=dict(d,program=parse(emit(g)));new=E.canonical(q);same=new==data;actual=run(new,obs,seconds=5)
    outer.append({'key':key,'name':x,'role':role,'observer':obs,'mode':mode,'base_rc':rc,'base_error':err,'base_stdout_sha256':sha(a),'base_stderr_sha256':sha(e),'input_sha256':sha(data),'same_input':same,'new_rc':actual[0],'new_error':actual[-1],'match':same and actual==base and err is None,'stdout_bytes':len(a),'stderr_bytes':len(e)})
(D4/'R1-UGLY-NATIVE.json').write_text(json.dumps(outer,ensure_ascii=True,separators=(',',':'))+'\n')
print('prior unique',collections.Counter((r['card'],r['status'])for r in exact),'diagnostics',sum(r['match']for r in diagn),'/40','0374 native',sum(x['match']for x in rows),len(rows),'0379 native',sum(x['match']for x in rows9),len(rows9),'ugly actual',sum(x['match']for x in outer),len(outer),'rc',collections.Counter(x['base_rc']for x in outer),flush=True)
