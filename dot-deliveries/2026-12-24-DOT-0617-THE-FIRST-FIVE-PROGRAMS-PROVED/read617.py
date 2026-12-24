# Separate source reader: no call to the generator or theorem evaluator.
import json,sys,pathlib
from collections import deque
chunks=[]
def emit(*xs):
 b=[str(x).encode() for x in xs];chunks.append(b''.join(str(len(v)).encode()+b':'+v for v in b)+b'\n')
for f in sorted(pathlib.Path(sys.argv[1]).glob('0[1-5]*/program.json')):
 d=json.loads(f.read_text());p=d['program'];ids={name:k for k,name in enumerate(p['definitions'])}
 choices={'order':3,'option':2,'truth':2,**dict(d['declarations'])}
 emit('program',ids[p['entry']],len(d['declarations']),len(ids))
 for c,k in d['declarations']:emit('choice',c,k)
 for nm,definition in p['definitions'].items():
  sites=definition['sites']; emit('def',nm,len(definition['parameters']));visited=set()
  def walk(s,scope):
   assert s not in visited;visited.add(s);kind,*args=sites[s]
   if kind=='local':
    emit(nm,s,kind,scope[args[0]])
   elif kind=='literal':
    emit(nm,s,kind);emit('N',d['pool'][args[0]])
   elif kind=='prim':
    emit(nm,s,kind,args[0]);[walk(t,scope) for t in args[1]]
   elif kind=='call':
    emit(nm,s,kind,ids[args[0]],len(args[1]));[walk(t,scope) for t in args[1]]
   elif kind in ('get','length'):
    emit(nm,s,kind);[walk(t,scope) for t in args]
   elif kind=='case_of':
    root,c,arms,other=args;emit(nm,s,kind,c,choices[c],len(arms),int(other is not None));walk(root,scope)
    for k,(j,t) in enumerate(arms):
     emit('arm',j);v={name:index+1 for name,index in scope.items()};v[f'{nm}.{s}.b{k}']=0;walk(t,v)
    if other is not None:walk(other,scope)
   else:raise ValueError(kind)
  if 'rules' in definition:
   emit('ruled',len(definition['rules']))
   for j,r in enumerate(definition['rules']):
    scope={};emit('rule',len(r['patterns']))
    def pat(t):
     if t[0]=='var':emit('var');scope[f'{nm}.r{j}.{t[1]}']=len(scope)
     else:
      _,c,k,sub=t;emit('con'+str(len(sub)),c,choices[c],k)
      for x in sub:pat(x)
    for t in r['patterns']:pat(t)
    walk(r['body'],scope)
  else:
   emit('plain');walk(definition['root'],{f'{nm}.{v}':i for i,v in enumerate(definition['parameters'])})
  assert visited==set(sites),(nm,set(sites)-visited)
sys.stdout.buffer.write(b''.join(chunks))
