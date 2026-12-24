"""Author-run supplemental execution of independent reader's unfuelled AST model.
Not an evaluator run and not part of reader's own claim."""
import json,sys,hashlib,runpy
from pathlib import Path
base=Path(__file__).parent
sys.path.insert(0,str(base/'examples/11-prime-certificate'))
from panel import mutants
from make_program import build
sys.setrecursionlimit(50000)
# Rebind only file path so delivered independent model runs at delivery path.
p=base/'reader/reader_model.py'
env={'__file__':str(p),'DELIVERY_ROOT':base}
source=p.read_text(); old="P=Path(__file__).parent/'delivery/examples/11-prime-certificate/program.json'"
assert source.count(old)==1
source=source.replace(old,"P=DELIVERY_ROOT/'examples/11-prime-certificate/program.json'")
exec(compile(source,str(p),'exec'),env)
fun=env['call']; Case=env['Case']; original=env['defs']
mu={k:p['program']['definitions'] for k,_,_,_,p in mutants()}
def tup(v):return tuple(map(tup,v)) if isinstance(v,list) else v
with (base/'MODEL-COVERAGE.tsv').open('w') as f:
 f.write('key\texpected\tobtained\tstatus\n')
 for l in (base/'CORPUS.jsonl').open():
  x=json.loads(l)
  if x['data'] is None:continue
  env['defs']=mu.get(x['key'],original)
  try:r=fun('check',[tup(x['data'])]);v='prime' if r==Case('prime',0) else 'not-shown' if r==Case('not-shown',0) else str(r)
  except Exception as e:v='error:'+str(e).replace('\t',' ')[:100]
  f.write(f"{x['key']}\t{x['expected']}\t{v}\t{'pass' if x['expected']==v else 'different'}\n")
