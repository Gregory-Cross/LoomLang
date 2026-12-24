import json,sys
def row(*xs):return ''.join(f'{len(str(v).encode())}:{v}'for v in xs)+'\n'
a=json.load(open(sys.argv[1]));p=a['program'];pool=a['pool'];defs=p['definitions'];names=[n for n in defs];decl=dict(a['declarations']);counts={**decl,'order':3,'option':2,'truth':2}
def val(k):
 v=pool[k]
 if type(v)is int:return row('nat',v)
 if v[0]=='tuple':return row('tuple',len(v[1]))+''.join(val(t)for t in v[1])
 return row('case',v[1],v[2],v[3])+val(v[4])
out=row('entry',names.index(p['entry']),len(decl),len(names))+''.join(row('declared',n,k)for n,k in decl.items())
for n in names:
 d=defs[n];out+=row('definition',n,len(d['parameters']))+row('plain')
 def walk(s,bindings):
  e=d['sites'][s];k=e[0];pre=[n,s,k]
  if k=='local':return row(*pre,bindings.index(e[1]))
  if k=='literal':return row(*pre)+val(e[1])
  child=lambda b:walk(b,bindings)
  if k=='prim':return row(*pre,e[1])+''.join(map(child,e[2]))
  if k=='call':return row(*pre,names.index(e[1]),len(e[2]))+''.join(map(child,e[2]))
  if k=='tuple':return row(*pre,len(e[1]))+''.join(map(child,e[1]))
  if k=='let':return row(*pre)+child(e[1])+walk(e[2],[n+'.'+s]+bindings)
  if k=='get':return row(*pre)+child(e[1])+child(e[2])
  if k=='length':return row(*pre)+child(e[1])
  if k=='case':return row(*pre,e[1],counts[e[1]],e[2])+child(e[3])
  if k=='case_of':return row(*pre,e[2],counts[e[2]],len(e[3]),int(e[4]is not None))+child(e[1])+''.join(row('arm',j)+walk(b,[n+'.'+s+'.b'+str(i)]+bindings)for i,(j,b)in enumerate(e[3]))+(child(e[4])if e[4]is not None else '')
  raise ValueError(k)
 out+=walk(d['root'],[n+'.'+k for k in d['parameters']])
sys.stdout.write(out)
