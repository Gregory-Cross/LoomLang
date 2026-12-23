from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
f=P.parent/'inputs/cloud-deliveries/2026-12-23-repaired-set-review/patch/second.patch'
(P/'documents').mkdir(exist_ok=True);out=[]
for part in f.read_bytes().split(b'\ndiff --git '):
 h=part.split(b'\n',1)[0]
 if b'/set/documents/' not in h:continue
 assert b'new file mode 100644\n' in part and b'@@ -0,0 +1 @@\n' in part and b'\\ No newline at end of file' not in part
 name=h.rsplit(b'/set/documents/',1)[1].decode();tail=part.split(b'@@ -0,0 +1 @@\n',1)[1];lines=tail.splitlines();assert len(lines)==1 and lines[0].startswith(b'+');b=lines[0][1:]+b'\n';(P/'documents'/name).write_bytes(b);out.append(dict(name=name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
assert len(out)==22;(P/'DOCS-RECONSTRUCTED.json').write_text(json.dumps(out,indent=2)+'\n');print('22 reconstructed inputs, one final LF per patch (no no-LF marker)')
