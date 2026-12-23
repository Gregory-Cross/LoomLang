import json,collections,pathlib,gzip,sys
P=pathlib.Path(__file__).resolve().parent
S=next((P.parent/'inputs/cloud-deliveries').glob('*/set'))
M=next((P.parent/'inputs/dot-deliveries').glob('*0406*'))
sys.path.insert(0,str(M))
import blind,compare
def census(streams):
 C=collections.Counter()
 for b in streams:
  for line in b.splitlines():
   r=json.loads(line);kind=r['kind']
   if kind=='private-event':
    C['event '+r['event']+' '+r['phase']]+=1
    terminal=r['terminal'];stop=terminal.get('stop',{})
    if 'after' in stop:C['hook '+r['event']+' '+stop['after']]+=1
    for f in r['fragments']:
     if f['phase']=='Stage' and 'route'in f:C['stage '+r['event']+' '+f['route']]+=1
    if 'primitive'in r:C['primitive '+r['event']+' '+r['primitive']['route']]+=1
   elif kind=='private-structure':
    s=r.get('selection','')
    if isinstance(s,dict):s=s['kind']
    C['structure '+r['transition']+' '+s]+=1
   elif kind=='public-projection':C['projection '+next(k for k in ('result','stop','failure') if k in r['projection'])]+=1
   elif kind=='pre-entry':C['pre-entry '+r['report']['cause']]+=1
 return C
sealed=census(s.encode() for n,o,s in map(json.loads,gzip.decompress((S/'records.jsonl.gz').read_bytes()).splitlines()) if o=='ordinary')
def drawn():
 for d in compare.draws():
  raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();rc,b=blind.evaluate(raw,'ordinary');yield b
draw=census(drawn())
rows=[dict(kind=k,sealed=sealed[k],drawn=draw[k]) for k in sorted(sealed.keys()|draw.keys())]
(P/'COVERAGE.json').write_text(json.dumps(rows,indent=2)+'\n')
print('only drawn:',[(r['kind'],r['drawn']) for r in rows if not r['sealed']])
print('only sealed:',[(r['kind'],r['sealed']) for r in rows if not r['drawn']])
