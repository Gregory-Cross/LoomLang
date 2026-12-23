from harness import *
from cases import *
def controls():
 for i in range(100):
  p=('a3a-pair','a3b-pair')[i%2];d=base('E3-synth-'+str(i),p)
  d['pool']['input']=i+2;d['grant']={'W':100000,'C':100000}
  op=('add','sub','compare','local','let')[i%5]
  if op in ('add','sub','compare'):sites={'r':['prim',op,['a','b']],'a':['local','d.x'],'b':['literal','one']}
  elif op=='local':sites={'r':['local','d.x']}
  else:sites={'r':['let','a','b'],'a':['local','d.x'],'b':['local','d.r']}
  d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites=sites);yield d
phase=sys.argv[1]
rows=[]
for d in controls():
 b=written(d);c,_=emit(b,'production');rows.append(dict(doc=d['start'],input=sha(b),c=sha(c)))
 if phase=='before': pass
(D/('E3-SYNTH-'+phase.upper()+'-TEXT.json')).write_text(json.dumps(rows,indent=2)+'\n')
for d in controls():
 r=trial(d,'ordinary');print(json.dumps(r),flush=True)
