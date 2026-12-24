# Independently read source JSON (do not import the graph generator).
import json,sys
d=json.load(open(sys.argv[1])); p=d['program']
def line(*xs):
 b=[str(x).encode() for x in xs]
 return b''.join(str(len(v)).encode()+b':'+v for v in b)+b'\n'
def val(k):
 v=d['pool'][k]
 if isinstance(v,int):return line('N',v)
 if v[0]=='tuple':return line('T',len(v[1]))+b''.join(val(t) for t in v[1])
 if v[0]=='case':return line('C',v[1],v[2],v[3])+val(v[4])
 raise ValueError(v)
names=list(p['definitions']); b=line('program',names.index(p['entry']),len(d['declarations']),len(names))
for c,k in d['declarations']:b+=line('choice',c,k)
for n,f in p['definitions'].items():
 s=f['sites'];visited=set();b+=line('def',n,len(f['parameters']))+line('plain')
 def walk(i,env):
  assert i not in visited;visited.add(i)
  k,*args=s[i]; r=line(n,i,k)
  if k=='local':return line(n,i,k,env.index(args[0]))
  if k=='literal':return r+val(args[0])
  if k=='prim':return line(n,i,k,args[0])+b''.join(walk(t,env) for t in args[1])
  if k in ('length','get'):return r+b''.join(walk(t,env) for t in args)
  if k=='case_of':
   subject,c,arms,other=args; assert c=='order';r=line(n,i,k,c,3,len(arms),int(other is not None))+walk(subject,env)
   for j,(ordn,t) in enumerate(arms):r+=line('arm',ordn)+walk(t,[f'{n}.{i}.b{j}']+env)
   if other is not None:r+=walk(other,env)
   return r
  raise ValueError(k)
 b+=walk(f['root'],[n+'.'+v for v in f['parameters']])
 assert visited==set(s)
sys.stdout.buffer.write(b)
