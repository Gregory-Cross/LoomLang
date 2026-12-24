"""Independent serialized constructor reader for exact packed JSON, no evaluator."""
import json,sys
from pathlib import Path
d=json.loads(Path(sys.argv[1]).read_text());p=d['program'];names=list(p['definitions']);pool=d['pool'];choices={'truth':2,'order':3,'option':2,**dict(d['declarations'])}
chunks=[]
def emit(*xs):
 b=[str(x).encode('utf-8') for x in xs]
 chunks.append(b''.join(str(len(x)).encode()+b':'+x for x in b)+b'\n')
def value(ref):
 obj=pool[ref]
 if type(obj)==int:emit('nat',obj)
 elif obj[0]=='tuple':
  emit('tuple',len(obj[1]))
  for r in obj[1]:value(r)
 else:
  assert obj[0]=='case';emit('case',obj[1],obj[2],obj[3]);value(obj[4])
def walk(n,s,bind):
 t=p['definitions'][n]['sites'][s];k=t[0]
 if k=='local':emit(n,s,'local',len(bind)-1-bind[t[1]])
 elif k=='literal':emit(n,s,'literal');value(t[1])
 elif k=='prim':emit(n,s,'prim',t[1]);[walk(n,z,bind) for z in t[2]]
 elif k=='call':emit(n,s,'call',names.index(t[1]),len(t[2]));[walk(n,z,bind) for z in t[2]]
 elif k=='get':emit(n,s,'get');walk(n,t[1],bind);walk(n,t[2],bind)
 elif k=='length':emit(n,s,'length');walk(n,t[1],bind)
 elif k=='let':emit(n,s,'let');walk(n,t[1],bind);walk(n,t[2],{**bind,n+'.'+s:len(bind)})
 elif k=='tuple':emit(n,s,'tuple',len(t[1]));[walk(n,z,bind) for z in t[1]]
 elif k=='case':emit(n,s,'case',t[1],choices[t[1]],t[2]);walk(n,t[3],bind)
 elif k=='case_of':
  emit(n,s,'case_of',t[2],choices[t[2]],len(t[3]),int(t[4] is not None));walk(n,t[1],bind)
  for b,(j,z) in enumerate(t[3]):
   emit('arm',j);walk(n,z,{**bind,f'{n}.{s}.b{b}':len(bind)})
  if t[4] is not None:walk(n,t[4],bind)
 else:raise ValueError(t)
emit('entry',names.index(p['entry']),len(d['declarations']),len(names))
for n,k in d['declarations']:emit('declared',n,k)
for n in names:
 defn=p['definitions'][n];pars=defn['parameters'];emit('definition',n,len(pars))
 if 'rules' in defn:
  emit('ruled',len(defn['rules']))
  for r in defn['rules']:
   emit('rule',len(r['patterns']));bind={}
   for pat in r['patterns']:
    if pat[0]=='var':emit('var');bind[n+'.'+pat[1]]=len(bind)
    else:assert pat[0]=='con' and not pat[3];emit('con0',pat[1],choices[pat[1]],pat[2])
   walk(n,r['body'],bind)
 else:
  emit('plain')
  walk(n,defn['root'],{n+'.'+v:len(pars)-1-j for j,v in enumerate(pars)})
sys.stdout.buffer.write(b''.join(chunks))
