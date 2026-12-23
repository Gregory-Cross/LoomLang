"""Replay exact archived starts and independent separating controls."""
from pathlib import Path
import json,base64,gzip,hashlib,tarfile,io,copy,collections,resource,fcntl,subprocess,tempfile,time,sys
from corners import *
from model import *
R=Path(__file__).resolve().parent.parents[2];D=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
exe=R/'workshop-base356/build/evaluator';lock=R/'loom-workshop-r5/build.lock'
def archive(name):
 a=next(a for a in json.loads((D/'ARCHIVE-INDEX.json').read_text()) if a['name']==name)
 z=b''.join(base64.b64decode((D/p).read_bytes()) for p in a['parts'])
 assert sha(z)==a['gzip_sha256']
 raw=gzip.decompress(z);assert sha(raw)==a['raw_sha256'] and len(raw)==a['raw_bytes']
 if 'members'in a:
  with tarfile.open(fileobj=io.BytesIO(raw)) as t:
   return {m['path']:verified(t.extractfile(m['path']).read(),m)for m in a['members']}
 return raw
def verified(b,m):
 assert len(b)==m['bytes'] and sha(b)==m['sha256'];return b
def from_record(members,a):
 z=b''.join(base64.b64decode(members['captures/'+p])for p in a['parts'])
 assert sha(z)==a['gz_sha256'];return verified(gzip.decompress(z),a)
def baseline():
 tar=archive('captures.tar')
 out=[];stored={}
 for a in map(json.loads,(D/'NATIVE.jsonl').read_text().splitlines()):
  inp=from_record(tar,a['input']);raw=from_record(tar,a['output']);err=from_record(tar,a['error'])
  doc=json.loads(inp);assert sha(inp)==a['input']['sha256']
  rows=list(map(json.loads,raw.splitlines()))
  # Prior correction is a field filter, not a reinterpretation of old output.
  sel=[r for r in rows if r.get('transition')=='rule-selection']
  assert all(r['kind']=='private-structure' and r.get('selection')in('matched','unmatched','unreached') for r in sel)
  stored[a['key']]=doc
  out.append(dict(key=a['key'],cohort='old-capture',observer='ordinary',input_b64=base64.b64encode(inp).decode(),expect={'status':a['status'],'stdout_sha256':sha(raw),'stderr_sha256':sha(err),'selection_count':len(sel),'projection':a['result'],'paid':a['paid']}))
 for a in map(json.loads,(D/'TUPLE-CORNERS.jsonl').read_text().splitlines()):
  key=a['key'];inp=(D/'corner-starts'/(key+'.json')).read_bytes()
  b=gzip.decompress(base64.b64decode(tar['captures/'+key+'-raw.gz.b64']))
  assert sha(b)==a['raw_sha'] and len(b)==a['bytes']
  sel=[r for r in map(json.loads,b.splitlines())if r.get('transition')=='rule-selection']
  out.append(dict(key=key,cohort='old-tuple-corner',observer='ordinary',input_b64=base64.b64encode(inp).decode(),expect=dict(status=a['status'],stdout_sha256=sha(b),stderr_sha256=sha(b''),selection_count=len(sel),projection=a['result'],paid=a['paid'])))
 return out,stored
def add_control(out,key,s,paid,projection,selectors=None,extra=None,status=0):
 for obs in ('ordinary','linked-exact'):
  x=copy.deepcopy(s);x['start']=key;x['selection']=[x['program']['entry'],'entry',1]
  e=dict(status=status,paid=paid,projection=projection,selections=selectors,extra=extra or {})
  out.append(dict(key=key+'-'+obs,cohort='new-control',observer=obs,input_b64=base64.b64encode(enc(x)).decode(),expect=e))
def controls(stored):
 out=[]
 # Two heads with distinguishable answers; first successful one is semantic.
 _,s,_,_=small('first',Case('option',1,7),[(V('whole'),'zero'),(K(1,V('p')),'p')],'0')
 add_control(out,'first-general',s,[4,0],{'result':0},[('matched',0)])
 _,s,_,_=small('empty-check',Case('option',0,5),[(K(0),'zero'),(V('whole'),'whole')],'')
 add_control(out,'empty-not-nonempty',s,[4,0],{'result':'option.0(5)'},[('matched',1)],{'reason':'non-empty-payload'})
 _,s,_,_=small('unmatched',7,[(K(1,V('p')),'p')],None)
 add_control(out,'unmatched',s,[3,0],{'failure':{'payload':{'definition':'f','arguments':[7]},'held':[]}},[('unmatched',None)])
 _,s,_,_=small('tuple-cut',Case('option',1,7),[(K(1,V('p')),'p')],None,grant=(20,2))
 f=s['program']['definitions']['f'];f['sites']={'body0':['tuple',['val','zero']],'val':['local','f.r0.p'],'zero':['literal','zero']}
 add_control(out,'construction-short',s,[5,0],{'stop':{'axis':'construction'}},[('matched',0)])
 # Crosswise patterns, variable on the other argument, explicit fallback.
 for k,v,j,r in [('cross-first-wrong',(5,Case('option',1,7)),1,7),('cross-second-wrong',(Case('option',0,()),5),2,0)]:
  p={'entry':'main','definitions':{'main':{'parameters':['p'],'root':'call','sites':{'call':['call','f',['a','b']],'a':['get','p0','i0'],'p0':['local','main.p'],'i0':['literal','zero'],'b':['get','p1','i1'],'p1':['local','main.p'],'i1':['literal','one']}},'f':{'parameters':['a','b'],'rules':[{'patterns':[K(1,V('x')),V('y')],'body':'r0'},{'patterns':[V('z'),K(1,V('w'))],'body':'r1'},{'patterns':[V('r'),V('s')],'body':'r2'}],'sites':{'r0':['local','f.r0.x'],'r1':['local','f.r1.w'],'r2':['literal','zero']}}}}
  s=start(dict(program=p,declarations=[],pool={'zero':0,'one':1},builtin_pool=[]),v,k,grant=(20,2))
  add_control(out,k,s,[13,0],{'result':r},[('matched',j)])
 for n in (28,29):
  v=7;p=V('x')
  for _ in range(n):v=Case('option',1,v);p=K(1,p)
  _,s,_,_=small(f'depth{n}',v,[(p,'x'),(V('other'),'zero')],'7')
  if n==28:add_control(out,'depth28',s,[4,0],{'result':7},[('matched',0)])
  else:add_control(out,'depth29',s,None,None,None,{'stderr_contains':'nesting bound reached'},2)
 # Work refusal on quotient of widths where exact construction width not determined.
 p={'entry':'main','definitions':{'main':{'parameters':['p'],'root':'r','sites':{'r':['prim','add',['x','one']],'x':['local','main.p'],'one':['literal','one']}}}}
 s=start(dict(program=p,declarations=[],pool={'one':1},builtin_pool=[]),2,'add-width',grant=(3,0))
 add_control(out,'add-width-short',s,[3,0],{'stop':{'axis':'work'}},[],{'last_requested':[28,None],'requested_construction_null':True})
 # Reuse exact archived graph, alter only input and grant for new z_size pair.
 for mode in ('old','new'):
  orig=stored['L07-valid-'+mode]
  x=start(orig,(Case('zrow',0,5),),'size8-'+mode,grant=(8,0))
  add_control(out,'size8-'+mode,x,[8,0],{'result':5} if mode=='new' else {'stop':{'axis':'work'}},None)
 return out
def model_audit(rows):
 # Existing full-funded Meter is not a cut implementation; compare only
 # captured returned cases for which data is available.
 for a in rows:
  if a['cohort'] not in ('old-capture','old-tuple-corner'):continue
  p=a['expect']['projection']
  if 'result' not in p:yield dict(key=a['key'],status='NOT RUN',reason='model does not implement grant cut/failure');continue
  s=json.loads(base64.b64decode(a['input_b64']));m=Meter(s)
  try:
   v=show(m.result(s['program']['entry'],[m.val(s['admissions']['input'])]));ok=v==str(p['result'])and m.price()[:2]==a['expect']['paid']
   yield dict(key=a['key'],status='RETURN',got=v,price=m.price(),expected=p['result'],match=ok,rules=m.rules,fallbacks=m.fallback)
  except (Cap,RecursionError,Unmatched)as e:yield dict(key=a['key'],status='CAP_OR_FAILURE',reason=type(e).__name__)
def plan():
 old,stored=baseline();new=controls(stored)
 rows=old+new
 assert len(old)==71 and len(new)==22,(len(old),len(new))
 # Reconstruct and check all archive payload hashes in all comparison logs.
 hist={}
 for n in ('LIBRARY-COMPARE.jsonl','CHECKER-COMPARE.jsonl'):
  r=list(map(json.loads,archive(n).splitlines()))
  hist[n]=dict(count=len(r),has_args=sum('args'in x or 'input'in x for x in r),all_reports_equal=sum(x.get('equal',x.get('same',False)) for x in r))
 (D/'R1-HISTORICAL-ARCHIVES.json').write_bytes(enc(hist))
 (D/'R1-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in rows))
 # Capture original selection records directly, rather than trust old filter.
 print('plan',len(old),len(new),'old selections',sum(r['expect']['selection_count'] for r in old))
 print('historic',hist)
 (D/'R1-MODEL-REPLAY.jsonl').write_bytes(b''.join(enc(r)for r in model_audit(old)))
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def native(r):
 inp=base64.b64decode(r['input_b64']);s=json.loads(inp);e=r['expect'];rc=None;fault=None
 with lock.open('ab') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as er:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),s['batch']+'/'+s['start'],r['observer'],'program-stdin',str(len(inp))],input=inp,stdout=o,stderr=er,timeout=12,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  finally:fcntl.flock(l,fcntl.LOCK_UN)
  elapsed=time.monotonic()-t;o.seek(0);er.seek(0);raw=o.read();err=er.read()
 if len(raw)>=8000000 or len(err)>=8000000:fault='stream-cap'
 rows=[];bad=None
 if not fault:
  try:rows=list(map(json.loads,raw.splitlines()))
  except ValueError:bad='parse'
 sel=[x for x in rows if x.get('transition')=='rule-selection']
 ev=[x for x in rows if x.get('kind')=='private-event']
 last=ev[-1]if ev else {}
 proj=next((x['projection']for x in reversed(rows)if x.get('kind')=='public-projection'),None)
 got_sel=[(x['selection'],x.get('selected',{}).get('rule'))for x in sel]
 ok=not fault and not bad and rc==e['status']
 if 'stdout_sha256'in e:ok=ok and sha(raw)==e['stdout_sha256'] and sha(err)==e['stderr_sha256'] and len(sel)==e['selection_count']
 else:
  if rc==2:ok=ok and not raw and e['extra']['stderr_contains'].encode()in err
  else:
   ok=ok and not err and proj is not None and last.get('committed_pair')==e['paid'] and all(proj.get(k)==v for k,v in e['projection'].items())
   if e['selections'] is not None:ok=ok and got_sel==[tuple(x)for x in e['selections']]
   if 'reason'in e['extra']:ok=ok and any(y['failure']['reason']==e['extra']['reason']for x in sel for y in x.get('rejected',[]))
   if e['extra'].get('requested_construction_null'):ok=ok and last.get('requested')==e['extra']['last_requested']
   if r['observer']=='linked-exact':ok=ok and proj.get('selected_debit')==[1,0] and proj.get('available')==[s['grant']['W']-1,s['grant']['C']]
 return dict(key=r['key'],cohort=r['cohort'],observer=r['observer'],status=rc,match=bool(ok),fault=fault,parse_error=bad,paid=last.get('committed_pair'),requested=last.get('requested'),projection=proj,selection_count=len(sel),selection_summary=got_sel,selection_records=sel if r['cohort']=='new-control'else [],stdout_bytes=len(raw),stdout_sha256=sha(raw),stderr_bytes=len(err),stderr_sha256=sha(err),stderr_head=err[:300].decode('utf8','replace'),seconds=round(elapsed,5)),raw,err
def replay():
 assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 rows=list(map(json.loads,(D/'R1-PLAN.jsonl').read_text().splitlines()))
 with open(D/'R1-NATIVE-REPLAY.jsonl','x',buffering=1)as f:
  for r in sorted(rows,key=lambda x:x['cohort']!='new-control'):
   res,raw,err=native(r)
   # Exact old bytes live in original archives; new complete outputs kept as compressed deterministic text.
   if r['cohort']=='new-control':
    for kind,b in [('stdout',raw),('stderr',err)]:
     z=gzip.compress(b,mtime=0);parts=[]
     for i in range(0,len(z),65000):
      name=f'R1-captures/{r["key"]}-{kind}-{i//65000}.gz.b64';(D/name).parent.mkdir(exist_ok=True);(D/name).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(name)
     res[kind+'_parts']=parts;res[kind+'_gzip_sha256']=sha(z)
   f.write(enc(res).decode())
   print(r['key'],res['match'],res['fault'],flush=True)
if __name__=='__main__':plan() if sys.argv[1]=='plan' else replay()
