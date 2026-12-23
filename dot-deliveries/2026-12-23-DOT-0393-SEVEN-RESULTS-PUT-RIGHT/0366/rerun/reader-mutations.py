import pathlib,json,base64,copy,unicodedata,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
p=pathlib.Path(__file__).resolve().parent
rows=[x for x in map(json.loads,(p/'added.jsonl').open()) if x['observer']=='ordinary']
def loaded(x):
 b=base64.b64decode(x['stdout_b64']);return b,[json.loads(s)for s in b.split(b'\n')if s]
def canonical(q):return b''.join((json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()for x in q)
def mutate(q,fn):
 def rec(x):
  if isinstance(x,dict):return fn({k:rec(v)for k,v in x.items()})
  if isinstance(x,list):return [rec(v)for v in x]
  return x
 return rec(q)
def find(kind,name=None):
 z=[x for x in rows if x['kind']==kind and(name is None or x['name']==name)]
 if not z:return None
 return z[0]
def emit(name,good,detail):print(json.dumps(dict(fault=name,caught=good,detail=detail),ensure_ascii=True))
for name,label in [('reserved-label','none'),('trim-label',' lead')]:
 x=find('label',label)
 if not x:emit(name,None,'NOT RUN');continue
 raw,q=loaded(x)
 def bad(z):
  if z.get('admitted_input')==label:z['admitted_input']=['builtin','none'] if name=='reserved-label' else label.strip()
  return z
 emit(name,canonical(mutate(q,bad))!=canonical(q),'admitted_input field altered')
x=find('label','a\x85b')
if x:
 b,q=loaded(x);emit('unicode-splitlines',len(b.decode().splitlines())!=len(q),[len(q),len(b.decode().splitlines())])
else:emit('unicode-splitlines',None,'NOT RUN')
x=find('choice-sort')
if x:
 b,q=loaded(x)
 def utf16(z):
  if isinstance(z,dict):return {k:utf16(z[k])for k in sorted(z,key=lambda t:t.encode('utf-16be'))}
  if isinstance(z,list):return [utf16(v)for v in z]
  return z
 bad=b''.join((json.dumps(utf16(x),ensure_ascii=False,separators=(',',':'))+'\n').encode()for x in q);emit('utf16-key-order',bad!=b,'canonical actual vs reordered')
 def nfc(z):
  if 'choices'in z:z['choices']={unicodedata.normalize('NFC',k):v for k,v in z['choices'].items()}
  return z
 emit('normalize-keys',canonical(mutate(q,nfc))!=canonical(q),'distinct NFC/NFD collapsed')
else:
 for n in ('utf16-key-order','normalize-keys'):emit(n,None,'NOT RUN')
x=find('binder-twice')
if x:
 q=x['details'].get('equal_binder_events',[]);d={'f.r0.b0':e for e in q};emit('binder-display-key',len(q)==2 and len(d)==1,[len(q),len(d)])
else:emit('binder-display-key',None,'NOT RUN')
x=[r for r in rows if r['kind']=='batch-start' and r['name'] in [['R/a','b'],['R','a/b']]]
if len(x)==2:
 d={'/'.join(r['name']):r for r in x};emit('joined-purchase-key',len(d)==1 and x[0]['sha256']!=x[1]['sha256'],'two distinct streams, same joined key')
else:emit('joined-purchase-key',None,'NOT RUN')
