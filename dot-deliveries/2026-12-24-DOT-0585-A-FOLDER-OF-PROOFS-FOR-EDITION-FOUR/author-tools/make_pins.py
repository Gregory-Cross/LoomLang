from pathlib import Path
import hashlib,json
p=Path('q0585/stage/reference/lean');own=p/'E4-shelf'
files=set()
for d in ('E3','E3-shelf','E4','E4-shelf'):
 for f in (p/d).rglob('*.lean'):
  if '.lake' not in f.parts:files.add(f)
for f in own.rglob('*'):
 if f.is_file() and '__pycache__' not in f.parts and f.name!='pins.json':files.add(f)
rows=[]
for f in sorted(files):
 b=f.read_bytes();rows.append(dict(path=f.relative_to(p).as_posix(),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
(own/'pins.json').write_text(json.dumps(dict(format=1,base='c6ef29ca759246421c4fe2946d47aae9620f1528',dependencies={'E3':'three-installs07','E3-shelf':'three-installs08 + two-last-readings09–14','E4':'edition-four-final7-lean (series 1–8 in installation)'},files=rows),ensure_ascii=False,indent=2)+'\n')
print('pins',len(rows),'bytes',sum(r['bytes'] for r in rows),'pin file', (own/'pins.json').stat().st_size)
