import json
from pathlib import Path
p=Path(__file__).resolve().parent
a=[json.loads(s) for s in (p/'NATIVE.log').read_text().splitlines()]
b=[json.loads(s) for s in (p/'rival'/'MEASUREMENTS.jsonl').read_text().splitlines()]
def args(x):return tuple(tuple(z) if isinstance(z,list) else z for z in x)
def key(x):return tuple(('tuple',) if z==() else z for z in args(x))
lookup={(r['op'],key(r['args'])):r for r in b}
print('name\targuments\tresult\tE4_W\tE4_C\tE3_W\tE3_C\tE3_adjusted_W\tE4_bytes\tE3_bytes\tE4_s\tE3_s')
for r in a:
 z=lookup.get((r['name'],key(r['args'])))
 if not z:continue
 assert r['complete'] and z['complete'] and r['result']==z['result']
 print(r['name'],json.dumps(r['args'],separators=(',',':')),r['result'],*r['paid'],*z['paid'],z['paid'][0]+(4 if r['name']=='mask' else 0),r['bytes'],z['bytes'],r['seconds'],z['seconds'],sep='\t')
