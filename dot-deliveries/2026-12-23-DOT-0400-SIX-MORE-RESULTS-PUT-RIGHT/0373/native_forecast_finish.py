"""Physical replay of accessible starts in original 40. No unbound files."""
import pathlib,json,sys,fcntl,time
from panel_r1 import folder,read,lines,checker_cases,load_checkers,result
from model import Model
from rewrites_r1 import rewrite
from rewrites import simple
import copy
def only_mul(doc,k):
 x=copy.deepcopy(doc);n='mul' if k in ('pell','prime') else 'nmul';d=x['program']['definitions']
 if n in d:d[n]=simple(n,d[n]['parameters'],'mul')
 return x
# forecast.py has top-level loop; importing it emits records, so avoid import side effects in replay: local equivalent.
from native_panel import capture
Q=pathlib.Path(sys.argv[1]);oldexe=sys.argv[2];newexe=sys.argv[3];lock=sys.argv[4]
docs=load_checkers();cases={(k,key):inp for k,key,inp,_,_ in checker_cases()}
done={(r['card'],r['id'],r['arm']) for r in map(json.loads,(Q/'native-forecast.jsonl').open())}
with open(lock,'ab') as l:
 held=False;slot=0
 for r in lines(folder('0365'),'REWRITE-CASES.jsonl'):
  c=r['card'];key=r['key'];kind=None
  if c=='0353':kind='pell'
  if c=='0354':kind='ob' if key.startswith('OB') else 'snf'
  if c=='0360':kind='poly'
  if kind:doc=docs[kind];inp=cases[kind,key]
  elif c=='0361':
   doc=read(folder('0361'),key+'-START.json');inp=Model(doc).values[doc['admissions']['input']];kind='library'
  else:continue
  for name,ed,x in [('old',3,doc),('mul-only',4,only_mul(doc,kind)),('full',4,rewrite(doc,kind)[0])]:
   if (c,key,name) in done:continue
   p=result(x,inp)
   if not held or time.monotonic()-slot>4:
    if held:fcntl.flock(l,fcntl.LOCK_UN);held=False;time.sleep(.01)
    fcntl.flock(l,fcntl.LOCK_EX);held=True;slot=time.monotonic()
   y=capture(oldexe if ed==3 else newexe,x,inp,c+'-'+key+'-'+name,ed,p)
   y.update(card=c,id=key,arm=name);print(json.dumps(y,ensure_ascii=False),flush=True);time.sleep(.01)
