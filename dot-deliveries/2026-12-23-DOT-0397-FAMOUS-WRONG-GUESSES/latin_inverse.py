import pathlib,sys,json,resource,time
from checkers_latin_inverse import *
P=pathlib.Path(sys.argv[1]);orig=[x for x in json.loads((P/'PANEL.json').read_text())if x['kind']=='latin'];p=orig[0]['input'];AA=p[1::2];BB=p[2::2]
maps=[]
for xs in (AA,BB):
 maps += [next(c for c in range(10)if xs[10*r+c]==s)for r in range(10)for s in range(10)]
for xs in (AA,BB):
 maps += [next(r for r in range(10)if xs[10*r+c]==s)for c in range(10)for s in range(10)]
maps += [next(k for k in range(100)if AA[k]==a and BB[k]==b)for a in range(10)for b in range(10)]
cases=[dict(x,input=x['input']+maps)for x in orig]
for j in range(5):
 p=cases[0]['input'][:];p[201+100*j]=(p[201+100*j]+1)%(100 if j==4 else 10);cases.append(dict(kind='latin',name='wrong-map-'+str(j),input=p,expected=1))
(P/'LATIN-INVERSE-PANEL.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
(P/'latin-inverse-E3.json').write_text(json.dumps(program('latin'),separators=(',',':'))+'\n')
(P/'latin-inverse-START.json').write_text(json.dumps(start('latin',cases[0]['input'],'historic'),separators=(',',':'))+'\n')
sys.setrecursionlimit(100000)
for x in cases:
 for b in (False,True):
  d=start('latin',x['input'],x['name'],b);m=Meter(d,cap=200000)
  try:v=m.run();status='complete'
  except Cut as exc:v=None;status='incomplete:'+str(exc)
  print(json.dumps({'kind':'latin','name':x['name'],'builtin':b,'out':v,'expected':x['expected'],'status':status,'W':m.W,'C':m.C,'events':m.E,'match':v==x['expected']}),flush=True)
