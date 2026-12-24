"""Independently resolve only the two bound plain shelf inputs."""
import sys,json
def row(*xs):return ''.join(f'{len(str(x).encode())}:{x}' for x in xs)+'\n'
def frame(f):
 d=json.load(open(f));P=d['program'];D=P['definitions']; names=list(D);pool=d['pool'];out=row('entry',names.index(P['entry']),len(d['declarations']),len(names))
 assert not d['declarations']
 for n,df in D.items():
  env=[n+'.'+s for s in df['parameters']];out+=row('definition',n,len(env))+row('plain')
  def walk(s,env):
   x=df['sites'][s];k=x[0];p=[n,s,k]
   if k=='literal':return row(*p)+row('nat',pool[x[1]])
   if k=='local':return row(*p,env.index(x[1]))
   if k=='prim':return row(*p,x[1])+''.join(walk(t,env) for t in x[2])
   if k=='case_of':
    assert x[2]=='order'
    return row(*p,'order',3,len(x[3]),int(x[4] is not None))+walk(x[1],env)+''.join(row('arm',j)+walk(t,[n+'.'+s+'.b'+str(i)]+env) for i,(j,t) in enumerate(x[3]))+(walk(x[4],env) if x[4] is not None else '')
   raise ValueError(k)
  out+=walk(df['root'],env)
 return out
sys.stdout.write(''.join(frame(f) for f in sys.argv[1:]))
