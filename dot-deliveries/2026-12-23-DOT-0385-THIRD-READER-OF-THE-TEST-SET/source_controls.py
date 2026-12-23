import os,select,subprocess,sys,time,resource,hashlib,json,re,fcntl,base64,lzma,io
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def limit():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
code='''import os,select\nr,w=os.pipe()\nos.write(w,b"x")\nwith os.fdopen(r,"rb") as f:\n print("ready",bool(select.select([f],[],[],0.1)[0]),flush=True)\n print(f.read(2),flush=True)\nos.close(w)'''
with (R/'loom-workshop-r5/build.lock').open('ab') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  p=subprocess.run([sys.executable,'-B','-c',code],capture_output=True,timeout=.5,preexec_fn=limit);raise AssertionError('unexpected completion')
 except subprocess.TimeoutExpired as e:assert e.stdout==b'ready True\n';hang=dict(initial_readiness=True,timeout_s=.5,stdout=e.stdout.decode(),bounded_child='subprocess.run killed/reaped own child at timeout only')
 fcntl.flock(lock,fcntl.LOCK_UN)

def ready(r,seconds):
 b=b'';deadline=time.monotonic()+seconds
 while len(b)<2:
  remain=deadline-time.monotonic()
  if remain<=0 or not select.select([r],[],[],remain)[0]:break
  c=os.read(r,2-len(b))
  if not c:break
  b+=c
 return b
checks=[]
for message,close in ((b'x',False),(b'xy',False),(b'x',True),(b'',True)):
 r,w=os.pipe();os.write(w,message)
 if close:os.close(w)
 t=time.monotonic();out=ready(r,.08);elapsed=time.monotonic()-t;os.close(r)
 if not close:os.close(w)
 assert out==message and (len(out)==2)==(message==b'xy');checks.append(dict(input=message.decode(),writer_closed=close,returned=out.decode(),complete=len(out)==2,elapsed_s=elapsed))
old_expected=b'{"name":"d","document":"same","decided":{"ordinary":{"exit":0,"sha256":"A"}}}\n';new_expected=old_expected.replace(b'"A"',b'"B"');old_top=json.dumps({'files':{'expected.jsonl':sha(old_expected)}}).encode();seal=sha(old_top);run=(f'SEAL = "{seal}"\n').encode();LINE=re.compile(rb'(?m)^SEAL = "([^"]*)"');damaged_old_expected=new_expected;assert sha(old_top).encode()==LINE.search(run)[1] and sha(damaged_old_expected)!=json.loads(old_top)['files']['expected.jsonl'];a=json.loads(damaged_old_expected);b=json.loads(new_expected);assert a['decided']==b['decided'];compare=dict(old_seal_matches=True,old_expected_sealed_sha=sha(old_expected),old_actual_sha=sha(damaged_old_expected),new_sha=sha(new_expected),old_actual_hash_mismatch=True,computed_answers_changed=0,file_digest_changes=True)
old=sha(b'old descriptor');new=sha(b'new descriptor');page=f'Use descriptor.json exactly as supplied, SHA-256 `{old}`.\nUnrelated note: {new}\n'.encode();pattern=rb'Use descriptor\.json exactly as supplied, SHA-256 `([0-9a-f]{64})`';assert new.encode() in page and re.findall(pattern,page)==[old.encode()];descriptor=dict(old=old,new=new,substring_accepts=True,operative_field_accepts=False)
# Recover genuine input/name record where definition or occurrence equals interned from bound 0366 binary archive. Use actual record as proof of legal data spelling (today), remove old interned fixed fields only to isolate the prospective decided predicate, not claim a decided evaluator run.
D=next((P.parent/'inputs/dot-deliveries').glob('*0366*'));x=json.load(open(D/'ARCHIVE-INDEX.json'))['name_records'];comp=base64.b64decode(b''.join((D/n).read_bytes().strip()for n in x['chunks']));found=None
with lzma.LZMAFile(io.BytesIO(comp)) as f:
 while True:
  line=f.readline()
  if not line:break
  z=json.loads(line);vals=[f.read(z[k+'_bytes'])for k in ('input','stdout','stderr')];
  if not vals[1] or vals[2] or b'"interned"' not in vals[0]:continue
  d=json.loads(vals[0]);ls=[json.loads(q)for q in vals[1].split(b'\n')if q];raw=vals[1];assert sha(raw)==z['stdout_sha256']
  hit=next((e for e in ls if e.get('definition')=='interned' or e.get('occurrence')=='interned' or e.get('batch')=='interned' or e.get('start')=='interned'),None)
  if hit is None:continue
  for e in ls:
   for frag in e.get('fragments',[]):
    frag.pop('interned',None);frag.get('publication',{}).pop('interned',None)
  text=b''.join((json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n').encode()for e in ls);assert b'"interned"' in text
  found=dict(archive='0366 name_records',id=z['id'],observer=z['observer'],input_sha256=sha(vals[0]),original_sha256=sha(raw),copied_without_fixed_interned_sha256=sha(text),semantic_hit={k:hit.get(k)for k in ('batch','start','definition','occurrence')},substring_rejects=True,formed_names_not_translated='scope predicate only; not a decided expected record')
  (P/'INTERNED-WORD-INPUT.b64').write_bytes(base64.b64encode(vals[0])+b'\n');(P/'INTERNED-WORD-EXCERPT.json').write_text(json.dumps(hit,ensure_ascii=False,indent=1)+'\n');break
if found is None:
 text=b'{"kind":"private-event","definition":"interned","fragments":[]}\n';assert b'"interned"'in text;found=dict(synthetic=True,substring_rejects=True,record=text.decode())
(P/'SOURCE-CONTROLS.json').write_text(json.dumps(dict(pipe_original=hang,pipe_proposed=checks,damaged_OLD=compare,descriptor=descriptor,interned_user_word=found),indent=1)+'\n');print('bounded exact-read readiness repro:',hang,'proposed four controls',checks);print('old compare',compare);print('substring digest',descriptor);print('interned user word',found)
