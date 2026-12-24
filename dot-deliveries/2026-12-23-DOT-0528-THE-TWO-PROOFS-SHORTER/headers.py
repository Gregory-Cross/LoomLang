from pathlib import Path
import re,json,hashlib
d0=Path('q0522/work/refactored/reference/lean/E3/LoomE3/Programs/Shortest')
d1=Path('q0528/work/lean/LoomE3/Programs/Shortest')
headers=[]
for p in sorted(d0.glob('*.lean')):
 a=p.read_text();b=(d1/p.name).read_text()
 def scan(s):
  items={}
  for m in re.finditer(r'^theorem\s+(\w+)',s,re.M):
   pos=s.find(':=',m.end())
   items[m[1]]=s[m.start():pos]
  return items
 x,y=scan(a),scan(b)
 assert x==y,(p.name,set(x)^set(y),[k for k in x.keys()&y.keys() if x[k]!=y[k]])
 for name,header in x.items():
  headers.append(dict(file=p.name,name=name,sha256=hashlib.sha256(header.encode()).hexdigest()))
Path('q0528/delivery/WALK-HEADERS.json').write_text(json.dumps(headers,indent=2)+'\n')
print('exact theorem header equality:',len(headers))
