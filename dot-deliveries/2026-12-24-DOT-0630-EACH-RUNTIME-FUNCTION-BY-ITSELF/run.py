"""Ordinary mathematical API observations only; no raw state."""
import json,sys,pathlib,subprocess,hashlib,collections,time
D=pathlib.Path(__file__).parent
panel=(D/'PANEL.json').read_bytes()
assert hashlib.sha256(panel).hexdigest()==(D/'PANEL.sha256').read_text().split()[0]
rows=json.loads(panel)['rows'];counts=collections.Counter();matches=collections.Counter();results=[];bad=[]
for row in rows:
 t=time.monotonic()
 try:
  p=subprocess.run([sys.argv[1],row['op'],*row['args']],capture_output=True,text=True,timeout=5)
  got=p.stdout.strip();match=p.returncode==0 and got==row['expect']
  r=dict(**row,got=got,exit=p.returncode,match=match,seconds=round(time.monotonic()-t,5))
 except subprocess.TimeoutExpired:
  r=dict(**row,exit=None,match=False,reason='5-second timeout')
 counts[row['op']]+=1;matches[row['op']]+=r['match'];results.append(r)
 if not r['match']:bad.append(r)
# Log only public outputs and aggregate, not private structure.
out={'rows':len(rows),'matched':sum(matches.values()),'counts':dict(counts),'matches':dict(matches),'bad':bad,'observations_sha256':hashlib.sha256(json.dumps(results,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
print(json.dumps(out,indent=2))
