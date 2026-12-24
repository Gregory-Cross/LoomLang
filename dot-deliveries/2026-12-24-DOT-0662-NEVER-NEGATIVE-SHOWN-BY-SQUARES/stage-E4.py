"""Exact new-file extraction of the explicitly named E4 Lean series patch7."""
from pathlib import Path
import re,sys,hashlib,json
I=Path(sys.argv[1]).resolve();T=Path(sys.argv[2]).resolve();assert not T.exists();T.mkdir();(T/'reference').mkdir();(T/'reference/E3').symlink_to(I/'reference/lean/E3',target_is_directory=True)
p=I/'cloud-deliveries/2026-12-24-last-lines-four/series/7-lean.patch';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='5b86aa1f039d4443c3c773c34b03596cbef41a4a52c900a6e9314ae5bfdbcfdb'
rows=[]
for m in re.split(b'(?=^diff --git )',raw,flags=re.M):
 h=m.splitlines()
 if not h or not h[0].startswith(b'diff --git a/reference/lean/E4/'):continue
 path=h[0].decode().split(' b/')[1];assert b'--- /dev/null' in h,path
 body=m[m.index(b'@@ -0,0 +'):].splitlines(keepends=True);match=re.match(rb'@@ -0,0 \+1(?:,(\d+))? @@',body[0]);assert match,path
 count=int(match.group(1) or b'1');data=b''.join(x[1:] for x in body[1:] if x.startswith(b'+'));assert len(data.splitlines())==count,path
 out=T/'reference'/path.removeprefix('reference/lean/');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data);rows.append((path,hashlib.sha256(data).hexdigest(),len(data)))
D=Path(__file__).resolve().parent;expected=(D/'E4-STAGE.tsv').read_text();actual='\n'.join('\t'.join(map(str,x)) for x in rows)+'\n';assert actual==expected
src=I/'reference/lean/E3-shelf/Shelf/Meaning.lean';(T/'Meaning662.lean').write_text(src.read_text().replace('LoomE3','LoomE4'));print(len(rows),'E4 new-file source identities matched; Meaning adaptation only namespace change')
