import json,sys,tempfile
from pathlib import Path
from convert import parse,start
from wayback import back,expected
from run import run
p=Path(__file__).resolve().parent/'cases'
for name,k,e in json.loads((p/'panel.json').read_text()):
 a,b=p/(name+'.txt'),p/(name+'.json')
 x=start(k,parse(k,a,b)); assert back(k,x)==expected(k,a,b)
 with tempfile.NamedTemporaryFile(mode='w') as t:
  json.dump(x,t);t.flush()
  r=run(t.name,*sys.argv[1:]);print(json.dumps(dict(name=name,expected=e,**r)),flush=True)
