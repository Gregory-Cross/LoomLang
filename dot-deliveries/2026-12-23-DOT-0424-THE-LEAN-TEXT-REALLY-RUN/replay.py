"""Serial replay with raw source identities. No old evaluator executable run.
Peer comparison's projection imported from exact source; prior model digests rechecked."""
import pathlib,sys,json,gzip,base64,hashlib,subprocess,collections,importlib.util,ast,random,time
from itertools import islice
P=pathlib.Path(sys.argv[1]); old=pathlib.Path(sys.argv[2]); pc=pathlib.Path(sys.argv[3]); exe=sys.argv[4]; mode=sys.argv[5]; output=pathlib.Path(sys.argv[6])
def module(name,where):
 spec=importlib.util.spec_from_file_location(name,where);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
cmp=module('peer_compare',pc)
def sha(b):return hashlib.sha256(b).hexdigest()
def saved():
 r={}
 with gzip.open(P/'records.jsonl.gz','rt') as f:
  for line in f:
   n,o,s=json.loads(line);r[n,o]=s.encode()
 for line in (P/'expected.jsonl').read_text().splitlines():
  x=json.loads(line);n=x['name'];b=(P/'documents'/f'{n}.json').read_bytes();assert sha(b)==x['document']
  answers={}
  for o,e in x['answers'].items():
   if e['exit']==0:
    raw=r[n,o];assert sha(raw)==e['sha256']; answers[o]=cmp.answer(0,raw,'',o)
   elif 'grounds' in e['ending']:answers[o]={'grounds':int(e['ending'].split()[0])}
   else:answers[o]={'refused':True}
  yield n,b,cmp.both(answers['ordinary'],answers['linked-exact']),x['answers']
def drawn():
 s=(old/'compare.py').read_text();tree=ast.parse(s);body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='draws']
 env={'random':random};exec(compile(ast.Module(body=body,type_ignores=[]),'bound generator','exec'),env)
 a=json.loads((old/'ARCHIVE.json').read_text());payload={}
 for row in a:
  b=gzip.decompress(b''.join(base64.b64decode((old/c).read_text()) for c in row['chunks']))
  assert len(b)==row['bytes'] and sha(b)==row['sha256']
  payload[row['raw']]={(x['start'],x['observer']):x for x in map(json.loads,b.splitlines()) if x['group']=='drawn'}
 blind=module('bound_old_model',old/'blind.py')
 for d in islice(env['draws'](),2000):
  raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();n=d['start'];ans={};evidence={}
  for o in cmp.OBSERVERS:
   x=payload['EXPECTED.jsonl'][n,o];y=payload['COMPARISON.jsonl'][n,o];assert x['input_sha256']==y['input_sha256']==sha(raw)
   rc,b=blind.evaluate(raw,o)
   assert rc==x['rc']==y['actual_rc'] and sha(b)==x['sha256']==y['actual_sha256']
   ans[o]=cmp.answer(rc,b,'',o)
   evidence[o]={'prior_sha256':sha(b),'exit':rc}
  yield n,raw,cmp.both(ans['ordinary'],ans['linked-exact']),evidence
def normalize(o):
 if 'refused' in o and not str(o['refused']).startswith('internal'):return {'refused':True}
 return o
def compare(n,expected,actual,mode):
 diff={}
 for k in cmp.OBSERVERS:
  x=expected[k];y=normalize(actual[k])
  if mode=='draw' and x=={'refused':True} and 'grounds' in y:continue # archive does not preserve error text
  if x!=y:diff[k]=cmp.difference(y,x)
 return diff
def call(file):
 t=time.monotonic()
 try:
  a=subprocess.run([exe,str(file)],capture_output=True,timeout=4)
  if a.returncode!=0:return 'tool-error',{'rc':a.returncode,'stderr':a.stderr.decode(errors='replace')[:800]},time.monotonic()-t
  lines=a.stdout.split(b'\n'); rows=[json.loads(x) for x in lines if x]
  return 'ok',rows,time.monotonic()-t
 except subprocess.TimeoutExpired:return 'timeout',{},time.monotonic()-t
 except (UnicodeDecodeError,json.JSONDecodeError) as e:return 'bad-json',{'error':str(e)},time.monotonic()-t
output.parent.mkdir(exist_ok=True,parents=True);work=output.parent/'one.jsonl'
counts=collections.Counter()
if mode=='trial':
 itr=saved()
else:itr=drawn()
# one independently isolated trial file; drawn batches of 20, fallback to isolated for any faulty block.
batch=[]
def runbatch(batch,f):
 work.write_bytes(b'\n'.join(b for _,b,_,_ in batch)+b'\n')
 state,data,seconds=call(work)
 if state!='ok' or len(data)!=len(batch):
  if len(batch)>1:
   for item in batch:runbatch([item],f)
   return
  n,b,e,provenance=batch[0];row={'name':n,'input_sha256':sha(b),'status':state if state!='ok' else 'wrong-output-count','actual':data,'expected':e,'seconds':seconds}
  f.write(json.dumps(row,ensure_ascii=False)+'\n');counts[row['status']]+=1;return
 for (n,b,e,provenance),a in zip(batch,data):
  diff=compare(n,e,a,mode)
  # compare start identity to parsed input, unless both refused without name (document invalid).
  try:want=json.loads(b)['start']
  except Exception:want=None
  if a.get('start')!=want and not (a.get('start')=='' and all('refused' in a[o] for o in cmp.OBSERVERS)):
   diff['start']=[want,a.get('start')]
  row={'name':n,'input_sha256':sha(b),'status':'difference' if diff else 'equal','diff':diff,'seconds':seconds/len(batch),'actual':a,'expected':e}
  f.write(json.dumps(row,ensure_ascii=False)+'\n');counts[row['status']]+=1
with output.open('w') as f:
 for item in itr:
  batch.append(item)
  if len(batch)==(1 if mode=='trial' else 20):runbatch(batch,f);batch=[];f.flush()
 if batch:runbatch(batch,f)
print(mode,dict(counts))
