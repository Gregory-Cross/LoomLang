import pathlib,json,subprocess,resource,re,sys,importlib.util
from panel import *
q=pathlib.Path(__file__).resolve().parents[1]
resource.setrlimit(resource.RLIMIT_AS,(4194304*1024,4194304*1024))
def actual(x,o):
 b=dump(x)
 try:r=subprocess.run([str(q/'new-build/evaluator'),x['batch']+'/'+x['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=8)
 except subprocess.TimeoutExpired:return ['incomplete','timeout']
 lines=r.stdout.splitlines();z=json.loads(lines[-1]) if lines else {};err=r.stderr.decode('utf8','replace')
 if r.returncode==0 and z.get('kind')=='pre-entry':return ['reported',z['report']['cause'],z['report']['locus']]
 if r.returncode==0 and z.get('kind')=='public-projection':return ['taken']
 if r.returncode==2 and not lines:
  match=re.search(r'(\d+) (?:independent |established |pre-entry )*(?:grounds|faults)',err)
  if match:return ['refused','multiple grounds',int(match.group(1))]
  return ['refused','document']
 return ['incomplete',r.returncode]
if __name__=='__main__':
 p=next((q/'inputs').glob('dot-deliveries/*0486*/reader.py'))
 spec=importlib.util.spec_from_file_location('old',p);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 for i in range(1,7):
  x=six(i)
  for o in ('ordinary','linked-exact'):print(json.dumps([i,o,old.classify(dump(x),o),actual(x,o)]))
