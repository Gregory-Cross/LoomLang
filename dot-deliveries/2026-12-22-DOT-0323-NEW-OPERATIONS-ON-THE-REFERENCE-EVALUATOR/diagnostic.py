from bank import *
from replay import proc,LOCK,PEER,sk
from records import Normalizer,canonical,diff
import fcntl
doc={'batch':'DOT0323-DIAG','start':'zero-product-width2','context':{'admission':'dot0323','admission_map':'dot0323-map','build':'dot-study','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'t10-separator','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'zero':0,'two':2},'admissions':{'input':'zero'},'offered':['input'],'grant':{'W':51,'C':1},'declarations':[],'program':{'entry':'main','definitions':{'main':{'parameters':['arg'],'root':'s0','sites':{'s0':['prim','mul',['s1','s2']],'s1':['literal','zero'],'s2':['literal','two']}}}},'selection':['main','entry',1],'builtin_pool':[]}
raw=(json.dumps(doc,separators=(',',':'))+'\n').encode();(D/'T10-START.json').write_bytes(raw)
rows=[]
exe=(D.parent/'patched-build/evaluator').resolve()
for arm,args in [('patched',[str(exe),'DOT0323-DIAG/zero-product-width2','ordinary','program-stdin',str(len(raw))]),('peer',['node','--jitless','--max-old-space-size=128',str(PEER),'ordinary'])]:
 with open(LOCK,'a+b') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX);v,f=proc(args,raw)
  b=f.read();f.close()
  assert len(b)<200000 # tiny template only; if surprise, cap verification not a pass
  (D/f'T10-{arm}.jsonl').write_bytes(b)
  event=next((json.loads(l) for l in b.splitlines() if json.loads(l).get('event')=='mul'),None)
  rec={'arm':arm,'doc_sha':sha(raw),'result':v.get('projection',{}).get('result') if v.get('projection') else None,'paid':v['paid']+[v['events']],'exit':v['exit'],'incomplete':v['incomplete'],'rss_kib':v['rss_kib'],'wall_s':v['wall_s'],'stdout_sha':v['stdout_sha']}
  if event:
   stage=next(f for f in event['fragments'] if f['phase']=='Stage');size=next(f for f in event['fragments'] if f['phase']=='SizePass')
   rec.update(stage=stage,size=size)
  rows.append(rec)
(D/'T10-RESULTS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(rows)
