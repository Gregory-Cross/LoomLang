"""Extract only exact added files from the card's three named public patches."""
import json,hashlib,sys
from pathlib import Path
i=Path(sys.argv[1]).resolve();s=Path(sys.argv[2]).resolve()
root=i/'cloud-deliveries/2026-12-24-proofs-joined'
extract=[]
for path in [root/'e3/03-program-10.patch',root/'e4/01-program-08.patch',root/'e4/02-program-10.patch']:
 raw=path.read_text().splitlines(True);body=None
 def finish():
  if body and name and new:
   b=''.join(row[1:] for row in body if row.startswith('+') and not row.startswith('+++')).encode()
   dst=s/'patch'/name;dst.parent.mkdir(parents=True,exist_ok=True)
   with dst.open('xb') as f:f.write(b)
   extract.append(dict(path=name,sha256=hashlib.sha256(b).hexdigest(),patch=str(path.relative_to(i))))
 name=None;new=False
 for line in raw:
  if line.startswith('diff --git '):
   finish();name=None;new=False;body=[]
  elif line.startswith('new file mode '):new=True
  elif line.startswith('+++ b/'):name=line[6:].rstrip()
  elif body is not None and new and name and line.startswith('+'):body.append(line)
 finish()
print(json.dumps(extract,indent=2))
