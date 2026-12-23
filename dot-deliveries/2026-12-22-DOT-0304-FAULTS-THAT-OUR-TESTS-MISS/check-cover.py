"""Independent finite certificate checker; no native execution or set-cover solver."""
import json, hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
chosen=json.loads((p/'CHOSEN.json').read_bytes())
rows=[s.split('\t') for s in (p/'FINAL-MEASURED-MATRIX.tsv').read_text().splitlines()]
cols=rows[0][1:]; assert len(cols)==len(set(cols))
assert all(len(r)==len(cols)+1 for r in rows[1:])
mat={r[0]:dict(zip(cols,r[1:])) for r in rows[1:]};assert len(mat)==len(rows)-1
obs={m:{c for c in cols if any(k in 'PRDE' for k in row[c])} for m,row in mat.items()}
universe={m for m,v in obs.items() if v}
covered=set()
for x in chosen['selected_documents']:
 f=p/'chosen-starts'/(x['id']+'.json'); raw=f.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==x['sha256'] and len(raw)==x['bytes']
 expected={m for m,v in obs.items() if x['id'] in v}
 assert expected==set(x['notice_mutants']);covered|=expected
assert covered==universe and len(covered)==chosen['covered']
assert set(mat)-covered==set(chosen['survivors'])
# Lower bound over *all* original candidate columns: 52 mutants whose detector sets are pairwise disjoint.
packed=[]; used=set()
for m in sorted(universe,key=lambda m:(len(obs[m]),m)):
 assert obs[m]
 if not used & obs[m]:used|=obs[m];packed.append(m)
assert len(packed)==len(chosen['selected_documents'])
cert={'matrix':'FINAL-MEASURED-MATRIX.tsv','candidate_count':len(cols),'mutants':len(mat),'covered':len(covered),'survivors':sorted(set(mat)-covered),'chosen_count':len(chosen['selected_documents']),'lower_bound':len(packed),'pairwise_disjoint_mutants':[{'id':m,'all_detectors':sorted(obs[m])} for m in packed]}
print(json.dumps(cert,indent=2))
