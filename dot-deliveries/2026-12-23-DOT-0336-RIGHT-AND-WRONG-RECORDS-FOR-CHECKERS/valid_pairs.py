"""Separate valid input-byte reordering controls after corpus frozen, not included in 884 runner.
Only change order of grant members (same two named natural amounts); reexecute unchanged old
evaluator and translate. Expect identical record bytes, though exact offer digest differs."""
from positive import *
import collections
pos={x['id']:x for x in map(json.loads,(W/'positive.jsonl').read_bytes().splitlines())}
targets=['S01-add-ordinary','S01-add-linked-exact','S-cut-WC-ordinary','S-cut-WC-linked-exact']
cases=[]
for id in targets:
 x=pos[id];old=base64.b64decode(x['doc_b64']);d=json.loads(old);d['grant']=dict(reversed(list(d['grant'].items())))
 changed=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert old!=changed and json.loads(old)==json.loads(changed)
 cases.append((x,changed))
(D/'VALID-PAIR-FREEZE.jsonl').write_bytes(b''.join(enc({'id':x['id'],'original_doc_sha':x['doc_sha256'],'changed_doc_b64':b64(b),'changed_doc_sha':S(b),'expected_same_record_sha':x['record_sha256']}) for x,b in cases))
(D/'VALID-PAIR-FREEZE.sha256').write_text(S((D/'VALID-PAIR-FREEZE.jsonl').read_bytes())+'  VALID-PAIR-FREEZE.jsonl\n')
exe=Q.parent/'workshop-base3332/build/evaluator';assert S(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a');results=[]
for x,b in cases:
 d=json.loads(b);obs=x['observer'];fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
   p=subprocess.run([str(exe),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=4,preexec_fn=limit);assert o.tell()<=2000000 and e.tell()==0;o.seek(0);raw=o.read()
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 assert p.returncode==0
 r,stats=forward(raw,d)
 equal=S(r)==x['record_sha256'];assert equal
 results.append(dict(id=x['id'],changed_doc_sha=S(b),original_doc_sha=x['doc_sha256'],old_actual_sha=S(raw),new_expected_sha=S(r),same_translated_record=equal,old_record_b64=b64(raw),expected_record_b64=b64(r)))
(W/'valid-pair-results.jsonl').write_bytes(b''.join(enc(x) for x in results));print('valid input-byte changes exact',len(results))
