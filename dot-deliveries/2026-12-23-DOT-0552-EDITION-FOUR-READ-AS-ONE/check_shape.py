#!/usr/bin/env python3
"""Generic schema consumer, NOT a record/semantic verifier."""
import json,re,sys
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
class Shape(ValueError):pass
def need(b,m):
 if not b:raise Shape(m)
def pairs(items):
 d={}
 for k,v in items:need(k not in d,'duplicate member');d[k]=v
 return d
def bad(x):raise Shape('noninteger or non-JSON number')
def load(raw):
 return json.loads(raw.decode('utf-8','strict'),object_pairs_hook=pairs,parse_float=bad,parse_constant=bad)
def wire(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def same(x,y):return type(x)==type(y) and wire(x)==wire(y)
def path(x,root,p):
 if p and p[0]=='@':x=root;p=p[1:]
 for k in p:
  if not isinstance(x,dict) or k not in x:return None
  x=x[k]
 return x
def pred(c,x,root):
 t,*a=c
 if t=='eq':return same(path(x,root,a[0]),a[1])
 if t=='in':return any(same(path(x,root,a[0]),v) for v in a[1])
 if t=='has':return isinstance(x,dict) and a[0] in x
 if t=='root_has':return path(x,root,a[0]) is not None
 if t=='type':
  v=path(x,root,a[0]);return (type(v)==int and v>=0) if a[1]=='number' else type(v)==str if a[1]=='text' else False
 if t=='not':return not pred(a[0],x,root)
 if t=='and':return all(pred(z,x,root) for z in a)
 if t=='or':return any(pred(z,x,root) for z in a)
 raise Shape('unknown predicate')
def validate(s,x,root,defs,p='$'):
 if isinstance(s,str):
  ok={'number':type(x)==int and x>=0,'positive':type(x)==int and x>0,'text':type(x)==str and all(ord(c)>=32 for c in x) if type(x)==str else False,'truth':type(x)==bool,'map':type(x)==dict,'list':type(x)==list,'null':x is None}
  need(s in ok and ok[s],p+' expected '+s);return
 t,*a=s
 if t=='ref':return validate(defs[a[0]],x,root,defs,p)
 if t=='const':need(same(x,a[0]),p+' constant');return
 if t=='enum':need(any(same(x,v) for v in a[0]),p+' enumeration');return
 if t=='regex':need(type(x)==str and re.fullmatch(a[0],x),p+' string grammar');return
 if t=='or':
  msgs=[]
  for z in a:
   try:validate(z,x,root,defs,p);return
   except Shape as e:msgs.append(str(e))
  raise Shape(p+' alternatives: '+min(msgs,key=len) if msgs else p+' no alternative')
 if t in ('array','nonempty','tuple'):
  need(type(x)==list,p+' list')
  if t=='tuple':need(len(x)==len(a),p+' tuple length');ss=a
  else:
   if t=='nonempty':need(bool(x),p+' nonempty')
   ss=[a[0]]*len(x)
  for i,(z,v) in enumerate(zip(ss,x)):validate(z,v,root,defs,p+'/'+str(i))
  return
 if t=='head':
  need(type(x)==list and bool(x),p+' nonempty list');validate(a[0],x[0],root,defs,p+'/0')
  for i,v in enumerate(x[1:],1):validate(a[1],v,root,defs,p+'/'+str(i))
  return
 if t=='mapof':
  need(type(x)==dict,p+' map')
  for k,v in x.items():validate(a[0],v,root,defs,p+'/'+k)
  return
 if t=='where':
  need(pred(a[0],x,root),p+' discriminator');return validate(a[1],x,root,defs,p)
 if t=='object':
  need(type(x)==dict,p+' object')
  fields={r[0]:r for r in a[0]};required={r[0] for r in a[0] if not r[2]}
  need(required<=x.keys()<=fields.keys(),p+' members missing '+str(sorted(required-x.keys()))+' extra '+str(sorted(x.keys()-fields.keys())))
  for c in a[1] if len(a)>1 else []:
   if c[0]=='if':
    branch=c[2] if pred(c[1],x,root) else c[3]
    need(set(branch[0])<=x.keys() and not set(branch[1])&x.keys(),p+' conditional members')
   elif c[0]=='field_if':
    if c[2] in x:validate(c[3] if pred(c[1],x,root) else c[4],x[c[2]],root,defs,p+'/'+c[2])
   elif c[0]=='assert':need(pred(c[1],x,root),p+' literal discriminator')
   elif c[0]=='one':need(sum(k in x for k in c[1])==1,p+' exclusive members')
   else:raise Shape('unknown object rule')
  for k,v in x.items():validate(fields[k][1],v,root,defs,p+'/'+k)
  return
 raise Shape('unknown schema form '+t)
def check_line(schema,raw):
 try:
  x=load(raw);need(wire(x)==raw,'noncanonical wire')
  def scalars(v):
   if type(v)==list:
    for z in v:scalars(z)
   elif type(v)==dict:
    for k,z in v.items():scalars(k);scalars(z)
   else:need(v is None or type(v)==bool or type(v)==int and v>=0 or type(v)==str and all(ord(c)>=32 for c in v),'invalid JSON scalar')
  scalars(x);validate(schema['line'],x,x,schema['defs'])
  return True,'shape only'
 except (Shape,ValueError,UnicodeError,KeyError,TypeError,RecursionError) as e:return False,str(e)
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('usage: check_shape.py SCHEMA.json RECORD.jsonl')
 schema=json.load(open(sys.argv[1]));n=badn=0
 with open(sys.argv[2],'rb') as f:
  for raw in f:
   n+=1;ok,why=check_line(schema,raw);badn+=not ok
   if not ok:print(n,why)
 print(f'{n-badn}/{n} lines fit shape; semantics NOT CHECKED')
 sys.exit(bool(badn))
