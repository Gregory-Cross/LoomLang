import sys,pathlib,json,hashlib
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/independent'),str(q/'tree/compiler/m2/machine')]
import a1_emit,checker,e3_checker
from rule_machine import Machine
from canonical_writer import from_text
from example15 import starts
p=next((q/'inputs/dot-deliveries').glob('*0582*/STARTS.json'))
docs=json.loads(p.read_text())
ans={x['input']:x for x in json.loads((q/'tree/examples/15-divisible-by-three/answers.json').read_text())}
for d in docs+list(starts(q)):
 r=dict(name=d['start'],source='example15' if d['batch']=='shelf15' else '0582')
 c,_=a1_emit.emit(json.dumps(d,ensure_ascii=False,separators=(',',':')).encode(),'production');a,_=from_text(d,c);r['text_exact']=a==c;r['text_sha']=hashlib.sha256(c).hexdigest()
 for obs in ('ordinary','linked-exact'):
  mod=checker if d['context']['descriptors']['profile']=='a4-pair' else e3_checker
  ok,b=mod.examine(c,d,obs);x=dict(r,observer=obs,model=ok,bytes=len(b),sha=hashlib.sha256(b).hexdigest())
  if d['batch']=='shelf15':
   m,_=checker.relation(c,d);ma=Machine(m,d,limit=400_000);_,end,sample,steps=ma.run();v=ans[d['start']+'.json'];x.update(ending_match=end[0]=='result' and end[1]==v['ending']['result'],paid_match=ma.spent==v['paid'])
  print(json.dumps(x),flush=True)
