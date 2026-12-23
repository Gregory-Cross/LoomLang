import pathlib,json,hashlib
D=pathlib.Path(__file__).resolve().parent;P=next((D.parent/'inputs/dot-deliveries').glob('*0438*'))
prior={r['id']:r for r in map(json.loads,(P/'TRIAL.jsonl').read_text().splitlines())}
rows=[]
for r in map(json.loads,(D/'CONTROLS.jsonl').read_text().splitlines()):
 if r['variant']=='canonical self-control':
  q=prior[r['id']]
  rows.append({'id':r['id'],'same_sha256':r['sha256']==q['sha256'],'same_length':r['bytes']==q['bytes'],'prior_accept':q['accepted']})
assert len(rows)==505 and all(x['same_sha256'] and x['same_length'] and x['prior_accept'] for x in rows)
(D/'DIGEST-AUDIT.json').write_text(json.dumps(rows,indent=2)+'\n')
print('505/505 canonical forms match prior writer C hashes and sizes')
