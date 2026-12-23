from starts import *
from pathlib import Path
with open(P/'SELECTIONS.jsonl','w') as f:
 for x in map(json.loads,(P/'NATIVE.jsonl').read_text().splitlines()):
  if x['key'][0] not in 'SC':continue
  z=b''.join(base64.b64decode((P/'captures'/p).read_bytes()) for p in x['output']['parts']);b=gzip.decompress(z);assert sha(b)==x['output']['sha256']
  rr=[r for r in map(json.loads,b.splitlines()) if r.get('structure')=='rule-selection' or r.get('selection') in ('matched','unmatched','unreached') and r.get('kind')=='private-structure']
  a=[{'selection':r['selection'],'phase':r['phase'],'site':r['site'],'callee_activation':r.get('callee_activation'),'first':r.get('selected',{}).get('rule') if isinstance(r.get('selected'),dict) else None,'rejections':[{'rule':t['rule'],'failure':t['failure']} for t in r.get('rejected',[])],'prefix':r.get('committed_prefix')} for r in rr]
  print(json.dumps({'key':x['key'],'selections':a}),file=f)
