"""Benign source programs; compare only public result and aggregate totals. Keep no raw records."""
import json,re,pathlib,subprocess,sys,hashlib,resource
q=pathlib.Path(__file__).resolve().parent
w=pathlib.Path(sys.argv[1]); expected=json.loads((q/'EXPECTED.json').read_text())
lean={}
for f in ['Panel3-R5.log','PANEL4.log']:
 for line in (q/f).read_text().splitlines():
  m=re.fullmatch(r'(\S+) graph=true result=true paid=(\d+),(\d+) events=(\d+)',line)
  if m:lean[m[1]]=[int(m[2]),int(m[3])]
for p in sorted((q/'documents').glob('*.json')):
 data=p.read_bytes(); d=json.loads(data)
 for observer in ('ordinary','linked-exact'):
  key=d['batch']+'/'+d['start']
  def cap():
   resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(64_000_000,64_000_000))
  proc=subprocess.run([str(w/'native/evaluator'),key,observer,'program-stdin',str(len(data))],input=data,capture_output=True,timeout=12,preexec_fn=cap)
  row={'doc':p.stem,'observer':observer,'exit':proc.returncode,'stdout_bytes':len(proc.stdout),'sha256':hashlib.sha256(proc.stdout).hexdigest()}
  if proc.returncode==0:
   rs=[json.loads(s) for s in proc.stdout.splitlines()]
   last=rs[-1]; paid=next((x['committed_pair'] for x in reversed(rs) if 'committed_pair'in x),None)
   result=last.get('projection',{}).get('result')
   row.update(result=result,paid=paid,correct=result==expected[p.stem]['result'] and paid==lean.get(p.stem),lines=len(rs))
  print(json.dumps(row,sort_keys=True),flush=True)
