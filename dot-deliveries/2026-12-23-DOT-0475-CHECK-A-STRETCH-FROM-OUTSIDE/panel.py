import json,pathlib,hashlib,collections
D=pathlib.Path(__file__).resolve().parent; I=D.parent/'inputs';Q=D.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
for x in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/x['path']).read_bytes();assert len(b)==x['bytes'] and sha(b)==x['sha256']
group=collections.defaultdict(list)
for p in sorted((I/'compiler/m2/editions/E3').rglob('*.json')):
 try:
  d=json.loads(p.read_text())
  if d['context']['descriptors']['profile'] not in ('a3a-pair','a3b-pair') or not isinstance(d['program'],dict):continue
 except:continue
 group[p.parent.name].append(p.relative_to(I).as_posix())
panel=[];groups=sorted(group)
while len(panel)<100 and any(group.values()):
 for g in groups:
  if len(panel)>=100:break
  if group[g]:panel.append(group[g].pop(0))
assert len(panel)==100
(D/'PANEL.json').write_text(json.dumps(panel,indent=1)+'\n')
print(sha((D/'PANEL.json').read_bytes()))
