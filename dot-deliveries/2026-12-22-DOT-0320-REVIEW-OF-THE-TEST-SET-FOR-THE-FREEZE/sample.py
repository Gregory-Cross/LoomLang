import re,hashlib,json,pathlib
p=pathlib.Path('../inputs/compiler/m2/editions/E3/EDITION.md')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564'
rows=[];fenced=False
for n,line in enumerate(b.decode().splitlines(),1):
 line=line.strip()
 if line.startswith(('```','~~~')):
  fenced=not fenced;continue
 if fenced or not line or line.startswith(('#','|','---')):continue
 for j,s in enumerate(re.split(r'(?<=[.!?])\s+(?=[A-Z\*\[`"“])',line),1):
  if len(s.split())<4:continue
  key=hashlib.sha256(f'0320-independent-sentence-sample-v1|{n}|{j}|{s}'.encode()).hexdigest()
  rows.append((n,j,s,key))
selected=sorted(sorted(rows,key=lambda x:x[-1])[:60])
assert len(selected)==60
with open('SAMPLE.json','w') as f:json.dump({'frame_count':len(rows),'sample':[{'id':i,'line':n,'fragment':j,'text':s,'draw_hash':h} for i,(n,j,s,h) in enumerate(selected,1)]},f,indent=2);f.write('\n')
for i,(n,j,s,h) in enumerate(selected,1):print(f'{i:2d} L{n}.{j} {s}')
