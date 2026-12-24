import pathlib,sys,json,hashlib,importlib.util,time
q=pathlib.Path(sys.argv[1]).resolve();sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine'),str(q/'delivery')]
import checker,a1_emit
from rule_machine import Machine
spec=importlib.util.spec_from_file_location('ep',q/'delivery/extra-panel.py');ep=importlib.util.module_from_spec(spec);spec.loader.exec_module(ep)
answers={x['input']:x for x in json.loads((q/'tree/examples/15-divisible-by-three/answers.json').read_text())}
for name,d in ep.docs():
 r=dict(name=name)
 raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 try:
  c,_=a1_emit.emit(raw,'production')
  m,why=checker.relation(c,d)
  if m is None:raise ValueError(why)
  ma=Machine(m,d,limit=400_000);_,end,sample,steps=ma.run()
  out=ma.printer.render('ordinary',end,sample);r.update(outcome='YES_MODEL',bytes=len(out),sha=hashlib.sha256(out).hexdigest(),steps=steps)
  if name.startswith('example15-'):
   a=answers[d['start']+'.json']
   r.update(example_end_match=(end[0]=='result' and end[1]==a['ending']['result']),example_paid_match=ma.spent==a['paid'])
 except Exception as e:r.update(outcome='MODEL_NO',reason=type(e).__name__+': '+str(e)[:140])
 print(json.dumps(r),flush=True)
