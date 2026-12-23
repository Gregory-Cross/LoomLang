"""Shared reversible UTF-8 atom transport and typed graph validation (no evaluator admission)."""
import re,json
BARE=re.compile(r'[A-Za-z_][A-Za-z0-9_.-]*\Z')
KEYWORDS=frozenset('entry def root rules rule end orphan order const choice import read literal add sub compare tuple make choose get length let call again comparebranch else var con lit'.split())
HEX=re.compile(r'%[0-9a-fA-F]*\Z')
class ShapeError(ValueError):
 def __init__(self,path,msg):self.path=path or '/';super().__init__(f'{self.path}: {msg}')
def need(ok,path,msg):
 if not ok:raise ShapeError(path,msg)
def at(p,k):return p+'/'+str(k).replace('~','~0').replace('/','~1')
def string(v,p):
 need(type(v)is str,p,'expected string')
 try:v.encode('utf8')
 except UnicodeEncodeError:raise ShapeError(p,'expected Unicode scalar string (not lone surrogate)') from None
 return v
def encode(s):
 string(s,'/name')
 return s if BARE.fullmatch(s) and s not in KEYWORDS else '%'+s.encode('utf8').hex()
def decode(s):
 if s.startswith('%'):
  if not HEX.fullmatch(s) or len(s[1:])%2:raise ValueError('name escape needs complete hexadecimal UTF-8 bytes')
  try:return bytes.fromhex(s[1:]).decode('utf8')
  except UnicodeDecodeError:raise ValueError('name escape is not scalar UTF-8') from None
 if not BARE.fullmatch(s):raise ValueError('expected bare identifier or %hex name')
 return s
def natural(v,p):need(type(v)is int and v>=0,p,'expected natural (not Boolean/string)');return v
def array(v,p):
 need(type(v)is list,p,'expected array')
 return v
def textvec(v,p):
 for i,x in enumerate(array(v,p)):string(x,at(p,i))
def obj(v,p):
 need(type(v)is dict,p,'expected object')
 for k in v:string(k,at(p,k))
 return v
def members(v,p,*allowed):
 obj(v,p);ks=set(v)
 if ks not in allowed:
  best=max(allowed,key=lambda q:len(ks&q));extra=sorted(ks-best);missing=sorted(best-ks)
  key=extra[0]if extra else missing[0]
  raise ShapeError(at(p,key),'unexpected member'if extra else 'missing member')
def pat(v,p):
 array(v,p);need(bool(v),p,'expected pattern tag')
 k=v[0];need(k in ('var','con'),at(p,0),'unknown pattern tag')
 need(len(v)==(2 if k=='var' else 4),p,'wrong pattern arity');string(v[1],at(p,1))
 if k=='con':
  natural(v[2],at(p,2));xs=array(v[3],at(p,3));need(len(xs)<=1,at(p,3),'constructor has zero or one subpattern')
  for i,q in enumerate(xs):pat(q,at(at(p,3),i))
def check(g):
 p='/program';members(g,p,{'entry','definitions'});string(g['entry'],at(p,'entry'));defs=obj(g['definitions'],at(p,'definitions'))
 for d,v in defs.items():
  x=at(at(p,'definitions'),d);members(v,x,{'parameters','sites','root'},{'parameters','sites','rules'})
  textvec(v['parameters'],at(x,'parameters'))
  if 'root'in v:string(v['root'],at(x,'root'))
  else:
   for i,r in enumerate(array(v['rules'],at(x,'rules'))):
    q=at(at(x,'rules'),i);members(r,q,{'patterns','body'});string(r['body'],at(q,'body'))
    for j,z in enumerate(array(r['patterns'],at(q,'patterns'))):pat(z,at(at(q,'patterns'),j))
  for s,n in obj(v['sites'],at(x,'sites')).items():
   y=at(at(x,'sites'),s);array(n,y);need(bool(n),y,'expected node tag');k=n[0]
   sizes={'local':2,'literal':2,'length':2,'tuple':2,'let':3,'get':3,'call':3,'prim':3,'case':4,'case_of':5}
   need(type(k)is str and k in sizes,at(y,0),'unknown node');need(len(n)==sizes[k],y,'wrong node arity')
   if k in ('local','literal','length','let','get'):
    for j in range(1,len(n)):string(n[j],at(y,j))
   elif k=='tuple':textvec(n[1],at(y,1))
   elif k in ('call','prim'):
    string(n[1],at(y,1));textvec(n[2],at(y,2))
    if k=='prim':
     need(n[1]in ('add','sub','compare'),at(y,1),'unknown primitive')
     need(len(n[2])==2,at(y,2),'primitive must have exactly two child positions')
   elif k=='case':
    string(n[1],at(y,1));natural(n[2],at(y,2));string(n[3],at(y,3))
   else:
    string(n[1],at(y,1));string(n[2],at(y,2))
    for j,a in enumerate(array(n[3],at(y,3))):
     z=at(at(y,3),j);array(a,z);need(len(a)==2,z,'arm must have exactly two members');natural(a[0],at(z,0));string(a[1],at(z,1))
    if n[4] is not None:string(n[4],at(y,4))
 return g
def program(obj):
 if type(obj)is dict and 'program'in obj and 'entry'not in obj and 'definitions'not in obj:return check(obj['program'])
 return check(obj)
def equal(a,b):
 """Exact typed graph equality; only definition-map and site-map written order are significant."""
 def val(a,b):
  if type(a)is not type(b):return False
  if type(a)is list:return len(a)==len(b)and all(val(x,y)for x,y in zip(a,b))
  if type(a)is dict:return set(a)==set(b)and all(val(a[k],b[k])for k in a)
  return a==b
 return val(a,b)and list(a['definitions'])==list(b['definitions'])and all(list(a['definitions'][d]['sites'])==list(b['definitions'][d]['sites'])for d in a['definitions'])
class Pairs(list):pass
def load(b):
 try:raw=json.loads(b.decode('utf8')if isinstance(b,bytes)else b,object_pairs_hook=Pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonfinite JSON '+s)))
 except (UnicodeDecodeError,json.JSONDecodeError)as e:raise ValueError(str(e))from None
 def go(a,p):
  if type(a)is Pairs:
   d={}
   for k,v in a:
    q=at(p,k);string(k,q);need(k not in d,q,'duplicate JSON member');d[k]=go(v,q)
   return d
  if type(a)is list:return [go(x,at(p,i))for i,x in enumerate(a)]
  if type(a)is str:string(a,p)
  return a
 return go(raw,'')
def source_lines(text):
 lines=text.split('\n')
 out=[]
 for i,x in enumerate(lines,1):
  if i<len(lines)and x.endswith('\r'):x=x[:-1]
  for j,c in enumerate(x,1):
   if c!='\t'and not c.isprintable():raise ValueError(f'line {i}, column {j}, U+{ord(c):04X}: invisible character; encode name')
  out.append(x)
 return out[:-1]if out and out[-1]==''else out
