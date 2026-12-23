from native_corrected import *
cases=[('power-neg-odd',(z(-3),5),'zrow.1(242)'),('power-neg-even',(z(-3),4),'zrow.0(81)'),('power-zero-zero',(z(0),0),'zrow.0(1)'),('power-positive',(z(2),6),'zrow.0(64)')]
if sys.argv[1]=='freeze':
 pathlib.Path('POWER-FREEZE.json').write_text(json.dumps([dict(key=k,args=serialize(v),expected=e)for k,v,e in cases],indent=2)+'\n')
else:
 for k,v,e in cases:
  d=wrap(new,'power');p=result(d,v);assert p['answer']==e
  print(json.dumps(run(d,v,k,4,p),ensure_ascii=False),flush=True)
