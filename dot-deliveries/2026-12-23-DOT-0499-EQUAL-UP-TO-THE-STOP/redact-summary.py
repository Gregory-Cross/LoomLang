# Omit internal-record labels, retaining lengths and digests.
import pathlib,json
d=pathlib.Path(__file__).resolve().parent
for name in ('runs','corrected','controls'):
 p=d/(name+'.jsonl');rs=[json.loads(x) for x in p.read_text().splitlines()]
 for r in rs:
  for k in list(r):
   if k.startswith(('ref_first_','ref_last_','native_first_','native_last_')) and k.endswith(('_kind','_phase','_cause','_keys')):del r[k]
 p.write_text(''.join(json.dumps(r)+'\n' for r in rs))
