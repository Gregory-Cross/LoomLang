"""Fail closed on new/missing/moved pins; output reviewed changed-name list."""
import sys,re,pathlib
def read(p):
 d={}
 for l in pathlib.Path(p).read_text().splitlines():
  n,h,defs,total=l.split()
  assert re.fullmatch('[0-9a-f]{64}',h) and n not in d
  assert 0<=int(defs)<=int(total)
  d[n]=(h,defs,total)
 assert d
 return d
a,b=map(read,sys.argv[1:3])
bad=False
for n in sorted(a.keys()|b.keys()):
 if a.get(n)!=b.get(n):
  bad=True; print(n,'CHANGED' if n in a and n in b else 'MISSING' if n in a else 'NEW')
print('DIFFERENT' if bad else 'MATCH',len(a),len(b))
sys.exit(int(bad))
