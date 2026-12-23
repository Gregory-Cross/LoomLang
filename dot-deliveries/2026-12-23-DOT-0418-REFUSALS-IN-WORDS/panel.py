"""Conditional writer replay. The only stub is edition() pin resolution."""
import base64,copy,gzip,hashlib,json,pathlib,sys,traceback
from collections import Counter
p=pathlib.Path(sys.argv[1]);arm=pathlib.Path(sys.argv[2]);sys.path.insert(0,str(arm.resolve()))
import a1_emit,calls
def pin(profile=None):
 return hashlib.sha256(("TEST ONLY "+a1_emit.edition_name(profile)).encode()).hexdigest()
a1_emit.edition=pin
calls.edition=pin
def sha(x):return hashlib.sha256(x).hexdigest()
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def mutants(g,n):
 def walk(v,path):
  if path:yield path,'delete',None
  for x in (None,0,'?',[],{}):
   if type(v)!=type(x) or v!=x:yield path,'set',x
  if isinstance(v,dict):
   yield path+['unexpected'],'set',0
   for k,x in v.items():yield from walk(x,path+[k])
  if isinstance(v,list):
   if v:yield path,'set',v+[v[-1]]
   for i,x in enumerate(v):yield from walk(x,path+[i])
 for i,(path,op,v) in enumerate(walk(g,[])):
  yield dict(id=f'MUT-{n}-{i:04d}',base=n,path=path,op=op,value=v)
def mutate(d,c):
 d=copy.deepcopy(d)
 if 'raw_hex' in c:return bytes.fromhex(c['raw_hex'])
 if 'op' not in c:return wire(d)
 if c['op']=='raw':
  b=wire(d);old=c['old'].encode();new=c['new'].encode()
  assert b.count(old)==1;return b.replace(old,new,1)
 path=c['path'];a=d
 if not path:return wire(c['value'])
 for k in path[:-1]:a=a[k]
 if c['op']=='delete':del a[path[-1]]
 else:a[path[-1]]=c['value']
 return wire(d)
def outcome(f):
 try:
  objs=f()
  return dict(status='OK',parts=[dict(bytes=len(b),sha256=sha(b)) for b in [*objs[:-1],wire(objs[-1])]])
 except Exception as e:
  frame=traceback.extract_tb(e.__traceback__)[-1]
  return dict(status=type(e).__name__,reason=str(e),place=pathlib.Path(frame.filename).name+':'+str(frame.lineno),function=frame.name)
a=json.loads((p/'CATALOGUE-FINAL.json').read_text());good=a['good']
work=[dict(id='GOOD-'+k,base=k) for k in good]+a['cases']+a['supplement']+[x for k in a['mutation_bases'] for x in mutants(good[k],k)]
for m in work:
 try:raw=mutate(good.get(m.get('base'),{}),m)
 except (KeyError,IndexError,TypeError,AssertionError) as e:
  print(json.dumps(dict(id=m['id'],generation_error=type(e).__name__)));continue
 row=dict(id=m['id'],base=m.get('base'),input_sha256=sha(raw),path=m.get('path'),op=m.get('op'),value=m.get('value'))
 for obs in ('ordinary','linked-exact'):
  row['prepare-'+obs]=outcome(lambda:a1_emit.prepare(raw,obs))
 for mode in ('production','development'):
  row['emit-'+mode]=outcome(lambda:a1_emit.emit(raw,mode))
 print(json.dumps(row,ensure_ascii=False,separators=(',',':')))
