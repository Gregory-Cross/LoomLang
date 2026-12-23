"""Independent page-derived E3/A4 gate. Non-E3 routes UNKNOWN. No evaluation."""
import json,sys,collections
sys.set_int_max_str_digits(0)
class Bad(Exception): pass
def ck(c,m):
 if not c: raise Bad(m)
def nat(x):return type(x)==int and x>=0
def st(x):return isinstance(x,str)
def ls(x):return isinstance(x,list)
def obj(x):return type(x)==dict
def fields(x,required,optional=()):
 ck(obj(x) and set(required)<=set(x)<=set(required)|set(optional),'members')
def name(x):return st(x) and x and '.' not in x and x!='entry'
def uniq(pairs):
 d={}
 for k,v in pairs:ck(k not in d,'duplicate member');d[k]=v
 return d
def drain(gen):
 stack=[gen];val=None
 while stack:
  try:
   child=stack[-1].send(val);stack.append(child);val=None
  except StopIteration as e:
   stack.pop();val=e.value
 return val
def parse(b):
 s=b.decode('utf-8');d=0;inside=False
 for c in s:
  if inside:
   ck(c!='\\' and ord(c)>=32,'string')
   if c=='"':inside=False
  elif c=='"':inside=True
  elif c in '[{':d+=1;ck(d<=64,'depth')
  elif c in ']}':d-=1
 def num(s):
  ck(s[0]!='-','natural');return int(s)
 def bad(s):raise Bad('non-natural')
 x=json.loads(s,object_pairs_hook=uniq,parse_int=num,parse_float=bad,parse_constant=bad)
 todo=[x]
 while todo:
  z=todo.pop()
  if obj(z):todo.extend(z.values())
  elif ls(z):todo.extend(z)
  else:ck(z is None or st(z) or nat(z),'kind')
 return x
def classify(b,observer='ordinary'):
 try:return gate(parse(b),observer)
 except (Bad,UnicodeError,ValueError,KeyError,IndexError,TypeError,RecursionError) as e:return ['refused',str(e)[:120]]
def gate(d,obs):
 fields(d,'batch start context pool admissions offered grant declarations program selection builtin_pool'.split())
 for k in ('batch','start'):ck(st(d[k]),'label')
 c=d['context'];fields(c,'admission admission_map build descriptors export program schedule scope'.split())
 for k in ('admission','admission_map','build','export','program','scope'):ck(st(c[k]),'context label')
 ck(c['export']=='b' and c['scope']=='serial-root','context')
 dd=c['descriptors'];fields(dd,('canonical','hash','profile'));ck(dd['canonical']=='K0' and dd['hash']=='H0','descriptor')
 p=dd['profile']
 if p not in ('a3a-pair','a3b-pair','a4-pair'):return ['unknown','outside E3/A4']
 g=d['grant'];fields(g,(),('W','C'));ck(all(nat(x) for x in g.values()),'grant')
 grounds=[]
 def note(cause,kind,**where):grounds.append((cause,dict(kind=kind,**where)))
 if len(g)!=2:note('missing-required-grant','export',export=c['export'])
 def choice(x):ck(st(x) and not any(y in x for y in '.(),⟨⟩'),'choice name')
 dec=d['declarations'];dec=list(dec.items()) if obj(dec) else dec;ck(ls(dec),'declarations')
 seen=collections.Counter();choices={'option':2,'order':3,'truth':2}
 for di,z in enumerate(dec):
  ck((ls(z) or type(z)==tuple) and len(z)==2 and nat(z[1]),'choice declaration')
  k,n=z;choice(k)
  if k in ('option','order','truth'):note('built-in-choice-redeclared','declaration',declaration_position=di)
  if seen[k]:note('duplicate-choice-declaration','declaration',declaration_position=di)
  seen[k]+=1
  choices[k]=None if seen[k]>1 or k in ('option','order','truth') else n
 pool=d['pool'];ck(obj(pool),'pool');children={};vals={};active=set();intern=set()
 def content(k):
  ck(k in pool and k not in active,'pool reference/cycle')
  if k in vals:return vals[k]
  active.add(k);v=pool[k];cs=[]
  if nat(v):z=('natural',v)
  else:
   ck(ls(v) and len(v)>0,'pool node')
   if v[0]=='natural':
    ck(len(v)==3 and nat(v[1]) and v[1]>0 and st(v[2]) and len(v[2])==v[1] and set(v[2])<={'0','1'} and (v[1]==1 or v[2][-1]=='1'),'binary natural')
    z=('natural',int(v[2][::-1],2))
   elif v[0]=='tuple':
    ck(len(v)==2 and ls(v[1]) and all(st(x) for x in v[1]),'tuple');cs=v[1];ids=[]
    for x in cs:ids.append((yield content(x)))
    z=('tuple',tuple(ids))
   elif v[0]=='case':
    ck(len(v)==5 and nat(v[2]) and nat(v[3]) and st(v[4]),'case');ck(st(v[1]),'choice reference');cs=[v[4]];z=('case',v[1],v[2],v[3],(yield content(v[4])))
   else:raise Bad('pool form')
  # Canonical content intern IDs; avoids exponential recursive hash.
  ck(z not in intern,'duplicate content');intern.add(z);vals[k]=len(vals);children[k]=cs;active.remove(k);return vals[k]
 for k in pool:drain(content(k))
 a=d['admissions'];o=d['offered'];r=d['builtin_pool'];ck(obj(a) and all(st(v) and v in pool for v in a.values()),'admissions')
 ck(ls(o) and len(o)==1 and st(o[0]),'offered');ck(ls(r) and all(st(x) and x in pool for x in r),'builtin_pool')
 offered=[a[o[0]]] if o[0] in a else []
 if not offered:note('unadmitted-handle','handle',admission_map=c['admission_map'],offered=o)
 prog=d['program'];fields(prog,('entry','definitions'));defs=prog['definitions'];entry=prog['entry'];ck(obj(defs) and st(entry) and entry in defs,'entry')
 for k,f in defs.items():
  ck(st(k) and bool(k) and '.' not in k,'definition name');fields(f,('parameters','sites'),('root','rules'));ck(('root'in f)^('rules'in f),'definition kind')
  pars=f['parameters'];sites=f['sites'];ck(ls(pars) and all(name(x) for x in pars) and len(set(pars))==len(pars) and obj(sites) and all(name(x) for x in sites) and not set(pars)&set(sites),'parameters/sites')
 ck('root'in defs[entry] and len(defs[entry]['parameters'])==1,'entry unary')
 literals=[];live={}
 def tag(k,n,missing,rangebad,kind,**loc):
  ck(st(k) and nat(n),'ordinal/choice')
  if k not in choices:note(missing,kind,**loc)
  elif choices[k] is not None and n>=choices[k]:note(rangebad,kind,**loc)
 def pat(x,vs,definition,rule,parameter_position):
  depth=0
  while True:
   loc=dict(definition=definition,rule=rule,parameter_position=parameter_position,payload_depth=depth)
   ck(ls(x) and x,'pattern')
   if x[0]=='var':
    ck(len(x)==2 and st(x[1]) and x[1] and '.' not in x[1],'variable')
    if x[1] in vs:note('duplicate-pattern-variable','rule-head',**loc)
    vs.add(x[1]);return
   ck(x[0]=='con' and len(x)==4 and ls(x[3]) and len(x[3])<=1,'constructor pattern')
   tag(x[1],x[2],'undeclared-pattern-choice','pattern-alternative-out-of-range','rule-head',**loc)
   if not x[3]:return
   x=x[3][0];depth+=1
 for k,f in defs.items():
  sites=f['sites'];visited=set();live[k]=set()
  def visit(s,scope,is_live):
   ck(st(s) and s in sites and s not in visited,'site tree');visited.add(s)
   if is_live:live[k].add(s)
   x=sites[s];ck(ls(x) and x,'site form');op=x[0]
   if op=='literal':ck(len(x)==2 and st(x[1]) and x[1] in pool,'literal');literals.append((x[1],dict(kind='literal',definition=k,occurrence=s,reference=x[1],site=k+'.'+s)))
   elif op=='local':ck(len(x)==2 and scope.count(x[1])==1,'local scope')
   elif op=='let':
    ck(len(x)==3,'let');yield visit(x[1],scope,is_live);yield visit(x[2],scope+[k+'.'+s],is_live)
   elif op in ('tuple','call','prim'):
    if op=='tuple':ck(len(x)==2 and ls(x[1]),'tuple site');args=x[1]
    elif op=='call':ck(len(x)==3 and st(x[1]) and x[1] in defs and ls(x[2]) and len(x[2])>0 and len(x[2])==len(defs[x[1]]['parameters']),'call');args=x[2]
    else:
     ck(len(x)==3 and ls(x[2]) and len(x[2])==2 and x[1] in ('add','sub','compare')+ (('and','or','xor','shl','shr','mul','divmod') if p=='a4-pair' else ()),'prim');args=list(dict.fromkeys(x[2]))
    for y in args:yield visit(y,scope,is_live)
   elif op=='case':
    ck(len(x)==4,'case site');tag(x[1],x[2],'undeclared-choice','case-number-out-of-range','constructor',definition=k,occurrence=s);yield visit(x[3],scope,is_live)
   elif op in ('get','length'):
    ck(len(x)==(3 if op=='get' else 2),'get/length'); 
    for y in x[1:]:yield visit(y,scope,is_live)
   elif op=='case_of':
    ck(len(x)==5 and ls(x[3]),'analysis');ck(st(x[2]),'analysis choice');yield visit(x[1],scope,is_live)
    if p=='a3a-pair':note('missing-operation-row','occurrence',definition=k,occurrence=s)
    if x[2] not in choices:note('undeclared-analysis-choice','occurrence',definition=k,occurrence=s)
    n=choices.get(x[2]);seenb=set()
    for i,b in enumerate(x[3]):
     ck(ls(b) and len(b)==2 and nat(b[0]),'branch')
     if b[0] in seenb:note('duplicate-branch-number','occurrence',definition=k,occurrence=s)
     seenb.add(b[0])
     if n is not None and b[0]>=n:note('branch-number-out-of-range','occurrence',definition=k,occurrence=s)
     yield visit(b[1],scope+[k+'.'+s+'.b'+str(i)],is_live)
    if x[4] is not None:yield visit(x[4],scope,is_live)
    elif n is not None and len({i for i in seenb if i<n})!=n:note('incomplete-case-coverage','occurrence',definition=k,occurrence=s)
   else:raise Bad('unknown form')
  if 'root'in f:drain(visit(f['root'],[k+'.'+z for z in f['parameters']],True))
  else:
   rr=f['rules'];ck(ls(rr),'rules')
   if not rr:note('empty-rule-definition','definition',definition=k)
   if p=='a3a-pair':note('missing-operation-row','definition',definition=k)
   alive=True
   for i,t in enumerate(rr):
    fields(t,('patterns','body'));pp=t['patterns'];ck(ls(pp),'patterns')
    if len(pp)!=len(f['parameters']):note('rule-head-arity','rule-head',definition=k,rule=i)
    vs=set()
    for pi,x in enumerate(pp,1):pat(x,vs,k,i,pi)
    drain(visit(t['body'],[k+'.r'+str(i)+'.'+z for z in vs],alive))
    if len(pp)==len(f['parameters']) and len(vs)==len(pp) and all(x[0]=='var' for x in pp):alive=False
  ck(visited==set(sites),'unreached site')
 def select(s):
  ck(ls(s) and len(s)==3 and st(s[0]) and st(s[1]) and nat(s[2]),'selection')
  if s[0] not in defs:return 'unknown-occurrence'
  if s[1]=='entry':return None if s[0]==entry else 'structural-selection'
  if s[1] not in defs[s[0]]['sites']:return 'unknown-occurrence'
  if defs[s[0]]['sites'][s[1]][0] in ('let','case_of'):return 'structural-selection'
  return None
 ss=select(d['selection'])
 if obs=='linked-exact':
  if ss:note(ss,'selection',selection=d['selection'])
  if d['selection'][2]==0:note('visit-zero','selection',selection=d['selection'])
 sc=c['schedule']
 if sc!='no-external-interruption':
  fields(sc,('selection','after','cause'));ck(st(sc['cause']) and sc['after'] in ('before-quote','hold','commit') and select(sc['selection']) is None and sc['selection'][2]>0,'schedule')
 def faults(k):
  v=pool[k];out=[]
  if ls(v) and v[0]=='case':
   if v[1] not in choices or choices[v[1]] is not None and choices[v[1]]!=v[2]:out.append('choice-descriptor-outside-program')
   if v[3]>=v[2]:out.append('root-case-number-out-of-range')
  return out
 todo=[(j,dict(kind='input',handle=o[0],reference=j)) for j in offered]+literals;count=0
 while todo:
  k,loc=todo.pop();count+=1;ck(count<=100000,'offered/literal walk');grounds.extend((f,loc) for f in faults(k));todo.extend((j,loc) for j in children[k])
 seenr=set();todo=r[:]
 while todo:
  k=todo.pop()
  if k in seenr:continue
  seenr.add(k);ck(len(seenr)<=100000,'reserved labels');todo.extend(children[k])
 cache={}
 for k in vals:
  if k not in seenr:continue
  z=faults(k)
  for j in children[k]:z+=cache[j];ck(len(z)<=100000,'reserved grounds')
  cache[k]=z
 rg=[]
 for k in r:
  rg.extend((f,dict(kind='builtin',reference=k)) for f in cache[k]);ck(len(rg)<=100000,'reserved grounds')
 grounds+=rg
 if len(grounds)>1:return ['refused','multiple grounds',len(grounds)]
 if grounds:return ['reported',*grounds[0]]
 reach=[entry];seen=set()
 while reach:
  k=reach.pop()
  if k in seen:continue
  seen.add(k);sites=defs[k]['sites']
  for s in live[k]:
   x=sites[s]
   if x[0]=='call':reach.append(x[1])
   args=x[2] if x[0]=='prim' else x[1:] if x[0] in ('length','get') else []
   for a in args:
    y=sites[a]
    while y[0]=='let':y=sites[y[2]]
    ck(y[0]!='case_of','B14 analysis operand')
 return ['taken','zero grounds']
if __name__=='__main__':print(json.dumps(classify(open(sys.argv[1],'rb').read(),sys.argv[2] if len(sys.argv)>2 else 'ordinary')))
