"""Finite trusted arithmetic source/text/prefix projection check; no C execution."""
import fcntl,hashlib,json,pathlib,re,resource,signal,subprocess,sys,tempfile
d=pathlib.Path(__file__).parent
st=pathlib.Path('/tmp/loom-0619-text-stage')
sys.path.insert(0,str(st/'compiler/m2/machine'))
import a1_emit
ev=pathlib.Path('/tmp/loom-0619-text-build/evaluator')
h=lambda b:hashlib.sha256(b).hexdigest()
expected_cleanup=['if(!a1_release(r,&f,2,false)) return M1_INVALID;',
'if(!a1_release(r,&f,1,false)) return M1_INVALID;',
'if(!a1_move(r,&f,3)) goto stop;',
'if(!a1_release(r,&f,0,false)) return M1_INVALID;',
'if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }',
'if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;',
'return M1_DONE;','stop:',
'if(r->fault) return M1_INVALID;',
'for(size_t i=4;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;',
'a1_abandon(r,&f);',
'if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }',
'return a1_project(r)?M1_DONE:M1_INCOMPLETE;']
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
def alarm(*args):raise TimeoutError('shared slot timeout')
def actual(raw,key,observer):
 with open('loom-workshop-r5/build.lock','a') as lk:
  prior=signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,prior)
  try:
   with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
    p=subprocess.run([str(ev),key,observer,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=10,preexec_fn=cap)
    f.seek(0);b=f.read();e.seek(0);err=e.read()
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
 return p.returncode,b,err
out=d/'RESULTS.jsonl'
with out.open('w') as log:
 for row in json.loads((d/'FORECAST.json').read_text()):
  raw=(d/'starts'/(row['name']+'.json')).read_bytes();assert h(raw)==row['sha256']
  doc=json.loads(raw);body=doc['program']['definitions']['d']['sites']
  text,metadata=a1_emit.emit(raw,'production')
  s=text.decode()
  sequence=[int(x) for x in re.findall(r'^if\(!a1_step\(r,&f,(\d+)\)\) goto stop;',s,re.M)]
  match_nodes=re.findall(r'^\{"(entry|a|b|r)","d\.(?:entry|a|b|r)",(NULL|"k"),(ENTRY|LOCAL|LITERAL|ADD),',s,re.M)
  expect_nodes=[('entry','NULL','ENTRY'),('a','"k"' if body['a'][0]=='literal' else 'NULL',body['a'][0].upper()),('b','"k"' if body['b'][0]=='literal' else 'NULL',body['b'][0].upper()),('r','NULL','ADD')]
  at=s.index('if(!a1_release(r,&f,2,false)) return M1_INVALID;')
  # All success+stop lines to function's closing brace.
  expect='\n'.join(expected_cleanup)+'\n}'
  textok=sequence==[0,1,2,3] and match_nodes==expect_nodes and 'cell frame[4]={0};' in s and 'static const size_t args_3[]={1,2};' in s and s[at:at+len(expect)]==expect
  if row['name'].endswith('-large'):
   (d/(row['name']+'.c.txt')).write_bytes(text)
  for obs in ('ordinary','linked-exact'):
   try:ec,raw_record,err=actual(raw,'0619/'+row['name'],obs)
   except (TimeoutError,subprocess.TimeoutExpired):
    log.write(json.dumps({'name':row['name'],'obs':obs,'status':'INCOMPLETE','reason':'time-bound'})+'\n');log.flush();continue
   result=dict(name=row['name'],obs=obs,start_sha=row['sha256'],text_sha=h(text),text_bytes=len(text),text_relation=textok,record_sha=h(raw_record),record_bytes=len(raw_record),exit=ec,stderr_bytes=len(err))
   try:
    records=[json.loads(x) for x in raw_record.splitlines()];final=records[-1];proj=final['projection'];paid=next((r['committed_pair'] for r in reversed(records) if 'committed_pair'in r),[0,0])
    count=next((r['committed_prefix_after'] for r in reversed(records) if 'committed_prefix_after'in r),0)
    normal=proj.get('result') if 'result'in proj else None
    if 'result'in row['result']:ending='result'in proj and normal==row['result']['result']
    else:ending='stop'in proj and all(proj['stop'].get(k)==v for k,v in row['result']['stop'].items())
    sample=(obs=='ordinary' and 'selected_debit' not in proj and 'available'not in proj) or (obs=='linked-exact' and proj.get('selected_debit')==row['selected_debit'] and proj.get('available')==row['available'])
    result.update(lines=len(records),ending_match=ending,paid=paid,paid_count=count,paid_match=paid==row['paid'] and count==row['count'],sample_match=sample,public_controls=proj.get('public_actions')==[] and proj.get('later_readable_state')=={})
    result['status']='MATCH' if ec==0 and not err and textok and all(result[x] for x in ('ending_match','paid_match','sample_match','public_controls')) else 'MISMATCH'
   except (KeyError,ValueError,IndexError,TypeError):result['status']='INCOMPLETE'
   log.write(json.dumps(result,separators=(',',':'))+'\n');log.flush()
