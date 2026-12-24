"""E4-a/e document shape, lexical identities by written place, E3-a scope."""
import json
from admission import DocError
def need(b,why):
 if not b:raise DocError(why)
def natural(x):return type(x)==int and x>=0
def text(x):return type(x)==str
def name(x):return text(x) and bool(x) and '.' not in x
def arr(x,n=None):return type(x)==list and (n is None or len(x)==n)
def obj(x,keys=None):return type(x)==dict and (keys is None or set(x)==set(keys.split()))
def textarr(x):return arr(x) and all(map(text,x))
def triple(x):return arr(x,3) and text(x[0]) and text(x[1]) and natural(x[2])
def decode(b):
 need(type(b)==bytes and len(b)<=8_000_000 and not b.startswith(b'\xef\xbb\xbf'),'Text bytes/BOM')
 try:s=b.decode('utf-8','strict')
 except UnicodeDecodeError:raise DocError('Text UTF-8')
 need('\\' not in s,'Text escape')
 # Bound open containers before host parser recursion; quote toggles safely as backslashes forbidden.
 k=0;inside=False
 for c in s:
  if c=='"':inside=not inside
  elif not inside:
   if c in '[{':k+=1;need(k<=64,'Text depth')
   elif c in ']}':k-=1

 def fail(t):raise DocError('Text number '+t)
 def integer(t):
  need(t[0]!='-','Text signed number')
  return int(t)
 def object_pairs(xs):
  d={}
  for k,v in xs:need(k not in d,'Text duplicate member');d[k]=v
  return d
 try:d=json.loads(s,object_pairs_hook=object_pairs,parse_int=integer,parse_float=fail,parse_constant=fail)
 except (json.JSONDecodeError,UnicodeError):raise DocError('Text grammar')
 def depth(x,k):
  if type(x) in (dict,list):
   need(k<=64,'Text depth')
   for y in x.values() if type(x)==dict else x:depth(y,k+1)
  else:need(x is None or text(x) or natural(x),'Text scalar')
 depth(d,1)
 return d
def places(d):
 need(obj(d,'batch start context pool admissions offered builtin_pool grant declarations program selection'),'top members')
 need(text(d['batch']) and text(d['start']),'batch/start type')
 c=d['context'];need(obj(c,'admission admission_map build descriptors export program schedule scope'),'context members')
 need(all(text(c[k]) for k in ('admission','admission_map','build','export','program','scope')),'context text')
 desc=c['descriptors'];need(obj(desc,'canonical hash profile') and desc['canonical']=='K0' and desc['hash']=='H0' and desc['profile'] in ('a3a-pair','a3b-pair','a4-pair') and c['export']=='b' and c['scope']=='serial-root','context descriptor')
 need(obj(d['grant']) and set(d['grant'])<={'W','C'} and all(map(natural,d['grant'].values())),'grant shape')
 need(obj(d['pool']) and obj(d['admissions']) and all(map(text,d['admissions'].values())) and textarr(d['offered']) and len(d['offered'])==1 and textarr(d['builtin_pool']),'pool/offered shape')
 pool=d['pool'];need(all(x in pool for x in d['admissions'].values()) and all(x in pool for x in d['builtin_pool']),'catalogue root mapping')
 for x in pool.values():
  if natural(x):continue
  need(arr(x) and bool(x),'pool entry')
  if x[0]=='natural':need(arr(x,3) and natural(x[1]) and text(x[2]) and x[1]==len(x[2])>=1 and all(c in '01' for c in x[2]) and (x[1]==1 or x[2][-1]=='1'),'binary natural')
  elif x[0]=='tuple':need(arr(x,2) and textarr(x[1]) and all(l in pool for l in x[1]),'pool tuple')
  elif x[0]=='case':need(arr(x,5) and text(x[1]) and natural(x[2]) and natural(x[3]) and text(x[4]) and x[4] in pool,'pool case')
  else:raise DocError('pool constructor')
 dec=d['declarations'];need(obj(dec) or arr(dec),'declaration shape')
 for e in dec.items() if obj(dec) else dec:
  need(type(e) in (list,tuple) and len(e)==2 and text(e[0]) and natural(e[1]) and not any(k in e[0] for k in '.(),⟨⟩'),'declaration member')
 need(triple(d['selection']),'selection triple')
 p=d['program'];need(obj(p,'entry definitions') and text(p['entry']) and obj(p['definitions']),'program shape')
 defs=p['definitions'];entry=p['entry'];need(entry in defs,'entry exists')
 for f,de in defs.items():
  need(name(f) and (obj(de,'parameters sites root') or obj(de,'parameters sites rules')),'definition')
  pars=de['parameters'];sites=de['sites']
  need(textarr(pars) and len(set(pars))==len(pars) and obj(sites) and all(name(t) and t!='entry' for t in sites) and all(name(t) and t!='entry' and t not in sites for t in pars),'site/parameter names')
  if 'root' in de:need(text(de['root']),'root type')
  else:need(arr(de['rules']),'rules type')
 need('root' in defs[entry] and len(defs[entry]['parameters'])==1,'unary plain entry')
 schedule=c['schedule']
 if schedule!='no-external-interruption':
  need(obj(schedule,'selection after cause') and triple(schedule['selection']) and schedule['after'] in ('before-quote','hold','commit') and text(schedule['cause']),'schedule shape')
  f,o,v=schedule['selection'];need(v>0 and f in defs and ((o=='entry' and f==entry) or o in defs[f]['sites']),'schedule target')
  if o!='entry':
   n=defs[f]['sites'][o];need(arr(n) and n and n[0] not in ('let','case_of'),'schedule priced target')
 resolution={}
 ops=set('add sub compare'.split()) if desc['profile']!='a4-pair' else set('add sub compare mul divmod shl shr and or xor'.split())
 for f,de in defs.items():
  sites=de['sites'];seen=set()
  def walk(o,env):
   need(text(o) and o in sites and o not in seen,'written site tree');seen.add(o)
   n=sites[o];need(arr(n) and n and text(n[0]),'node shape')
   op=n[0];arity={'local':2,'literal':2,'let':3,'call':3,'tuple':2,'case':4,'case_of':5,'prim':3,'length':2,'get':3}
   need(op in arity and len(n)==arity[op],'node form')
   if op=='local':
    need(text(n[1]),'local text');ids={i for s,i in env if s==n[1]};need(len(ids)==1,'unique local resolution');resolution[f,o]=next(iter(ids));return
   if op=='literal':need(text(n[1]) and n[1] in pool,'literal label');return
   if op=='let':
    walk(n[1],env);walk(n[2],env+[(f+'.'+o,('let',f,o))]);return
   if op=='case_of':
    need(text(n[2]) and arr(n[3]) and (n[4] is None or text(n[4])),'analysis shape')
    walk(n[1],env)
    for j,b in enumerate(n[3]):
     need(arr(b,2) and natural(b[0]) and text(b[1]),'arm shape');walk(b[1],env+[(f+'.'+o+'.b'+str(j),('arm',f,o,j))])
    if n[4] is not None:walk(n[4],env)
    return
   if op=='call':
    need(text(n[1]) and n[1] in defs and textarr(n[2]) and len(n[2])>=1 and len(n[2])==len(defs[n[1]]['parameters']),'call arity');cs=n[2]
   elif op=='prim':
    need(text(n[1]) and n[1] in ops and arr(n[2],2) and textarr(n[2]),'primitive profile and arity');cs=n[2][:1] if n[2][0]==n[2][1] else n[2]
   elif op=='tuple':need(textarr(n[1]),'tuple operands');cs=n[1]
   elif op=='case':need(text(n[1]) and natural(n[2]) and text(n[3]),'case operands');cs=[n[3]]
   else:cs=n[1:]
   for x in cs:walk(x,env)
  def vars(p):
   need(arr(p) and p and p[0] in ('var','con'),'pattern kind')
   if p[0]=='var':need(arr(p,2) and name(p[1]),'variable pattern');return [p[1]]
   need(arr(p,4) and text(p[1]) and natural(p[2]) and arr(p[3]) and len(p[3])<=1,'constructor pattern');return vars(p[3][0]) if p[3] else []
  if 'root' in de:walk(de['root'],[(f+'.'+v,('parameter',f,j)) for j,v in enumerate(de['parameters'])])
  else:
   for j,r in enumerate(de['rules']):
    need(obj(r,'patterns body') and arr(r['patterns']) and text(r['body']),'rule shape')
    names={v for p in r['patterns'] for v in vars(p)}
    walk(r['body'],[(f+'.r'+str(j)+'.'+v,('rule',f,j,v)) for v in names])
  need(seen==set(sites),'disconnected site')
 return resolution
