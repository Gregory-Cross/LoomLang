"""Benign report-copy checks only; exact model and documents never changed."""
import json,pathlib,copy
D=pathlib.Path(__file__).parent
rows=[r for i in range(1,6) for r in json.loads((D/f'MODEL-{i:02}.json').read_text())]
choices=[(1,1),(2,2),(3,2),(4,3),(5,4),(6,2),(7,3),(9,4),(10,3),(11,3),(12,4),(13,4)]
out=[]
for idx,(f,j) in enumerate(choices,1):
 candidates=[r for r in rows if r['family']==f and len(r['hand']['requests'])>=j]
 hits=[]
 for r in candidates:
  orig=r['model']['generous']['requests'];changed=copy.copy(orig);changed[j-1]+=1
  if changed!=r['hand']['requests']:hits.append(r['id'])
 out.append(dict(control=idx,family=f,check_ordinal=j,detected=len(hits),offered=len(candidates),representative=hits[0],detected_by=hits))
assert len(out)==12 and all(x['offered']==x['detected']for x in out)
(D/'REPORT-CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n')
print('12/12 exaggeration report controls detected; case observations',sum(x['detected'] for x in out))
