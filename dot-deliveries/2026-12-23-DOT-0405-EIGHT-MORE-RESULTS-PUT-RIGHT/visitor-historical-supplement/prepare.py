"""Construct four fresh resolved starts from exact historical source templates and existing model results."""
from pathlib import Path
import json,hashlib,copy
P=Path(__file__).resolve().parent
ROOT=P.parent
def encode(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()
plan=[]
for n,template,keys,old_controls in [('0372','tic-tac-toe-late',['ttt-last-X-wins','ttt-last-draw'],['cycle-draw','dead-end']),('0376','impostor-M7',['trap-M7-point-1-7','trap-M7-point-1-5'],['impostor-M7','school-strict'])]:
 q=ROOT/n
 d=json.loads((q/'raw'/(template+'.start.json')).read_text())
 assert d['program']==json.loads((q/'PROGRAM.json').read_text())
 pool=json.loads((q/'LITERAL-POOL.json').read_text())
 # Preserve original named fixed builtin values including builtin pool.
 for k,v in d['pool'].items():
  if not k.startswith('v') and not (k.startswith('a') and k[1:].isdigit()):pool[k]=v
 base=copy.deepcopy(d);base['pool']=pool
 rows={r['key']:r for r in map(json.loads,(q/'VISITOR-INPUTS.jsonl').read_text().splitlines())}
 results={r['key']:r for r in map(json.loads,(q/'VISITOR-RESULTS.jsonl').read_text().splitlines())}
 for k in keys:
  x=rows[k]['input'];b=copy.deepcopy(base);cache={encode(v):i for i,v in b['pool'].items()}
  def make(x):
   if type(x)==int:v=x
   elif type(x)==dict:
    ch,j,p=x['case'];v=['case',ch,3 if ch in ('order','game','form') else 2,j,make(p)]
   else:v=['tuple',[make(a) for a in x]]
   a=encode(v)
   if a in cache:return cache[a]
   i='visitor'+str(len(b['pool']));b['pool'][i]=v;cache[a]=i;return i
  b['admissions']={b['offered'][0]:make(x)};b['start']=k;r=results[k];b['grant']={'W':r['W'],'C':r['C']}
  raw=encode(b);p=P/(k+'.start.json');p.write_bytes(raw);plan.append(dict(key=k,sha256=sha(raw),bytes=len(raw),expected_result=r['result'],W=r['W'],C=r['C'],E=r['E'],kind='new'))
 for k in old_controls:
  raw=(q/'raw'/(k+'.start.json')).read_bytes();d=json.loads(raw);old=ROOT.parent/'restored-math'/n/'PREDICTIONS.jsonl'
  r=next(r for r in map(json.loads,old.read_text().splitlines()) if r['key']==k)
  assert r['sha256']==sha(raw) and r['bytes']==len(raw)
  v=r.get('result')
  if v is None:v=f"{r['out'][0]}.{r['out'][1]}(⟨⟩)"
  (P/(k+'.start.json')).write_bytes(raw);plan.append(dict(key=k,sha256=sha(raw),bytes=len(raw),expected_result=v,W=r['W'],C=r['C'],E=r['E'],kind='historical'))
(P/'PLAN.json').write_bytes(encode(plan))
