import re,json,pathlib,sys
from fractions import Fraction
from allow11_r2 import bound2
p=pathlib.Path(sys.argv[1]);summary={}
for code,log in [('11','11-bridge.log'),('13','13-panel.log')]:
 P={x['name']:x for x in json.loads((p/f'PANEL{code}.json').read_text())}
 R={x['name']:x for x in map(json.loads,(p/f'MODEL{code}.jsonl').read_text().splitlines())}
 s=(p/'logs'/log).read_text() if (p/'logs'/log).exists() else ''
 actual={}
 for name,choice,ordinal,w,c in re.findall(r'\("([^"]+)",\s+some \(LoomE3\.Value\.case \{ name := "([^"]+)", count := \d+ \} (\d+) \(LoomE3\.Value\.tuple \[\]\), \{ W := (\d+), C := (\d+) \}\)\)',s):
  assert name not in actual;actual[name]=dict(answer=choice+'.'+ordinal,paid=[int(w),int(c)])
 mismatches=[x for x in P if x in actual and any(actual[x][k]!=R[x][k] for k in ('answer','paid'))]
 ratios={}
 for arm in (('grant','R2') if code=='11' else ('refined','short')):
  def b(name):return bound2(P[name]['M']) if arm=='R2' else P[name][arm]
  rr=[]
  for i in (0,1):
   name=max(R,key=lambda n:Fraction(R[n]['paid'][i],b(n)[i]))
   rr.append(dict(name=name,ratio=str(Fraction(R[name]['paid'][i],b(name)[i])),paid=R[name]['paid'][i],grant=b(name)[i]))
  ratios[arm]=rr
 summary[code]=dict(planned=len(P),model_complete=len(R),lean_completed=len(set(P)&set(actual)),mismatches=mismatches,missing=sorted(set(P)-set(actual)),ratios=ratios,reader=actual.get('reader17'))
print(json.dumps(summary,indent=2))
