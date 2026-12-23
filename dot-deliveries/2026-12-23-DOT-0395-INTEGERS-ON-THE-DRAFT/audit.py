import json,pathlib,collections
P=pathlib.Path('..')
out=[]
for name in ('native','matrix-extra','offset'):
 for r in map(json.loads,(P/(name+'.jsonl')).read_text().splitlines()):
  if 'edition' not in r:continue
  # Original harness compared result typed JSON integer against human display string.
  # Only normalize exact int, not bool, null, case or tuple.
  raw=r['result'];normalized=str(raw) if type(raw)==int else raw
  agree=normalized==r['expected'] and r['price']==r['expected_price'] and r['exit']==0 and not r['fault'] and not r['parse'] and not r['stderr']
  # Original false rows here are exactly integer/string disagreements; no other relaxations.
  if agree and not r['match']:assert type(raw)==int and raw==int(r['expected'])
  out.append(dict(arm=name,key=r['key'],edition=r['edition'],raw_match=r['match'],display_match=agree,correction=agree and not r['match']))
pathlib.Path('NATIVE-AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
print(collections.Counter((x['arm'],x['display_match'],x['correction'])for x in out))
