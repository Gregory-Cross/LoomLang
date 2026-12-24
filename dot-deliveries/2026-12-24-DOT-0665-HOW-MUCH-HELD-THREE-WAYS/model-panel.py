import importlib.util,json,sys,hashlib,time
from pathlib import Path
H=Path(__file__).parent
spec=importlib.util.spec_from_file_location('independent',H/'hold-model.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
D=Path(sys.argv[1]);out=Path(sys.argv[2])
def fmt(x):
 if type(x) is int:return str(x)
 if type(x) is list:return '⟨'+','.join(map(fmt,x))+'⟩'
 return str(x[0])+'.'+str(x[1])+'('+fmt(x[2])+')'
def projection(x):return x if type(x) is int else fmt(x)
with out.open('w') as f:
 for r in json.loads((D/'PANEL.json').read_text()):
  name=r['name'];b=(D/(name+'.json')).read_bytes();assert hashlib.sha256(b).hexdigest()==r['start_sha256']
  t=time.monotonic()
  try:
   x=m.count(json.loads(b));p=projection(x.pop('result'))
   y={'name':name,**x,'result_sha256':hashlib.sha256(json.dumps(p,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'status':'complete','seconds':round(time.monotonic()-t,3)}
  except (ValueError,OverflowError,RecursionError,KeyError) as exc:y={'name':name,'status':'incomplete','reason':type(exc).__name__}
  f.write(json.dumps(y,separators=(',',':'))+'\n');f.flush()
  print(name,y.get('peaks'),y['status'],flush=True)
