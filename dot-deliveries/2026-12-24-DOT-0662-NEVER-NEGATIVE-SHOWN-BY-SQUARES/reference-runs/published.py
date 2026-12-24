"""Encode the lead's independently transcribed published examples, freeze exact inputs."""
import json
from pathlib import Path
from fixtures import HERE,identity,poly,raw,make_start
src=Path(__file__).resolve().parent.parent/'delivery/published-examples.json'
t=json.loads((HERE/'program.json').read_text())
D=Path((HERE/'workpath').read_text().strip())/'starts'
cases=[]
for r in json.loads(src.read_text()):
 squares=[(w,{tuple(e):c for e,c in q}) for w,q in r['W']]
 x=identity(r['n'],r['D'],squares)
 assert x[2]==poly({tuple(e):c for e,c in r['P']})
 name=r['name'];cases.append({'name':name,'data':x,'expect':True})
 (D/(name+'.json')).write_bytes(raw(make_start(t,x,name)))
(HERE/'FORECAST-PUBLISHED.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
