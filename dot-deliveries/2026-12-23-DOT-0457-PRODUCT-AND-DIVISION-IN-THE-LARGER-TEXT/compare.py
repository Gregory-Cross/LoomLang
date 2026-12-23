import json,collections
a=open('actual.tsv').read().splitlines(); b=[json.loads(x) for x in open('expected.jsonl')]
assert len(a)==len(b)==1792
c=collections.Counter(); failures=[]
for r,s in zip(a,b):
 t=r.split('\t')
 assert len(t)==9
 actual=[int(t[1]),int(t[2]),list(map(int,t[4:6])),int(t[6]),list(map(int,filter(None,t[7].split(',')))),t[8]]
 expected=[s[k] for k in ('W','C','settled','next','forms','result')]
 for k,x,y in zip(('W','C','settled','next','forms','result'),actual,expected):
  c[k+(' match' if x==y else ' DIFFER')]+=1
 if actual!=expected:failures.append((s,t))
print(c,'failures',len(failures));print(failures[:3])
assert not failures
