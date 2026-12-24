"""Compare independent abstract predictions to public bound digest sheet only."""
import pathlib,sys,json,hashlib,time,csv,resource
q=pathlib.Path(sys.argv[1]).resolve()
sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine')]
import checker,a1_emit
from rule_printer import canon
from rule_machine import Machine
obs=('ordinary','linked-exact')
class Digests:
 def __init__(self):self.h={o:hashlib.sha256() for o in obs};self.n={o:0 for o in obs};self.stop=None
 def add(self,o,b):
  self.n[o]+=len(b)
  if self.n[o]>128*1024*1024:raise ValueError('stream cap')
  self.h[o].update(b)
 def append(self,x):
  if 'stop' in x.get('terminal',{}):self.stop=x
  for o in obs:self.add(o,canon(dict(x,observer=o)))
 def __iter__(self):return iter(())
 def __reversed__(self):return iter([self.stop] if self.stop else [])
t=q/'tree/compiler/m2/editions/E4/tests'
exp={(r['name'],r['observer']):r for r in csv.DictReader((t/'expected.tsv').open(),delimiter='\t')}
a,b=map(int,sys.argv[2:4])
for j,raw in enumerate((t/'starts.jsonl').open('rb')):
 if not a<=j<b:continue
 start=time.monotonic()
 r=dict(index=j)
 try:d=json.loads(raw);name=d['start'];r['name']=name
 except Exception as e:r.update(outcome='NO_START');print(json.dumps(r),flush=True);continue
 if any(exp[(name,o)]['exit']!='0' for o in obs):
  r.update(outcome='EXPECTED_REFUSAL_OUTSIDE');print(json.dumps(r),flush=True);continue
 try:c,_=a1_emit.emit(raw,'production')
 except Exception as e:r.update(outcome='NO_TEXT',reason=type(e).__name__+': '+str(e)[:130])
 else:
  m,why=checker.relation(c,d)
  if m is None:r.update(outcome='NO_STATIC',reason=why)
  else:
   try:
    ma=Machine(m,d,limit=400_000);dig=Digests();ma.printer.lines=dig
    _,end,sample,steps=ma.run()
    for o in obs:dig.add(o,ma.printer.render(o,end,sample))
    matches={o:(dig.n[o]==int(exp[(name,o)]['bytes']) and dig.h[o].hexdigest()==exp[(name,o)]['sha256']) for o in obs}
    r.update(outcome='EXACT' if all(matches.values()) else 'DIFFERENT',matches=matches,model_bytes=dig.n,model_sha={o:dig.h[o].hexdigest() for o in obs},steps=steps)
   except Exception as e:r.update(outcome='MODEL_NO',reason=type(e).__name__+': '+str(e)[:150])
 r['seconds']=round(time.monotonic()-start,6);r['rss_kb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 print(json.dumps(r,ensure_ascii=False),flush=True)
