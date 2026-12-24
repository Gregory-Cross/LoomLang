import pathlib,json,re,importlib.util
D=pathlib.Path(__file__).resolve().parent
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
new=load(D/'allow_code650.py','new')
old=load(D.parent/'inputs/dot-deliveries/2026-12-24-DOT-0646-THREE-MORE-ALLOWANCES-PROVED/allow_code646.py','old')
cases=json.loads((D/'PANEL.json').read_text())
raw=(D/'PANEL.log').read_text()
pat=r'\("(\d\d)-[^"]+",\s*\{ W := (\d+), C := (\d+) \},\s*some \(LoomE3.Value.case \{ name := "([^"]+)", count := \d+ \} (\d+) \(LoomE3.Value.tuple \[\]\), \{ W := (\d+), C := (\d+) \}\)\)'
matches=re.findall(pat,raw)
assert len(matches)==len(cases)==15
def tup(x):return tuple(map(tup,x)) if type(x)is list else x
result=[]
for i,c in enumerate(cases):
 k,gw,gc,kind,tag,w,cost=matches[i]
 assert int(k)==i
 G,W,coef,word=map(tup,[c['G'],c['W'],c['coef'],c['word']])
 inp=(c['n'],G,c['d'],0,(coef,word),W)
 assert new.valid(inp)
 pair=(int(gw),int(gc)); price=(int(w),int(cost)); prior=old.allowance(inp)
 assert new.allowance(inp)==pair and all(x<=y for x,y in zip(price,pair)) and all(x<=y for x,y in zip(pair,prior))
 assert kind+'.'+tag in ('code.0',) if c['case']=='right' else kind+'.'+tag in ('truth.0', 'option.0')
 result.append(dict(m=c['m'],n=c['n'],d=c['d'],case=c['case'],answer=kind+'.'+tag,price=price,allowance=pair,prior=prior,ratio=[round(x/y,4) for x,y in zip(pair,price)],saved=[a-b for a,b in zip(prior,pair)]))
(D/'RATIOS.json').write_text(json.dumps(result,indent=2)+'\n')
print('15/15 formula cross-check and bound, observed outcomes all expected')
for r in result: print(r)
