"""Independent admission evidence from E4-a/d and E3-d; no evaluator imports."""
import json
class DocError(Exception):pass
def need(b):
 if not b:raise DocError()
def natural(x):return type(x)==int and x>=0
def keys(x,ks):need(type(x)==dict and set(x)==set(ks.split()))
def validate(d,observer):
 def walk(x,k):
  need(k<=64)
  if isinstance(x,dict):
   for v in x.values():walk(v,k+1 if isinstance(v,(dict,list)) else k)
  elif isinstance(x,list):
   for v in x:walk(v,k+1 if isinstance(v,(dict,list)) else k)
  else:need(x is None or type(x)==str or natural(x))
 walk(d,1)
 keys(d,'batch start context pool admissions offered builtin_pool grant declarations program selection')
 ctx=d['context'];keys(ctx,'admission admission_map build descriptors export program schedule scope')
 keys(ctx['descriptors'],'canonical hash profile');need(ctx['export']=='b' and ctx['scope']=='serial-root' and ctx['descriptors']['canonical']=='K0' and ctx['descriptors']['hash']=='H0')
 profile=ctx['descriptors']['profile']
 keys(d['program'],'entry definitions');defs=d['program']['definitions'];entry=d['program']['entry'];need(entry in defs)
 need('root' in defs[entry] and len(defs[entry]['parameters'])==1)
 need(type(d['grant'])==dict and set(d['grant'])<= {'W','C'} and all(natural(v) for v in d['grant'].values()))
 need(type(d['pool'])==dict and type(d['admissions'])==dict and len(d['offered'])==1 and all(type(x)==str for x in d['offered']))
 pool=d['pool'];need(all(x in pool for x in d['admissions'].values()));need(all(x in pool for x in d['builtin_pool']))
 values={};active=set()
 def resolve(l):
  need(l in pool and l not in active)
  if l in values:return values[l]
  active.add(l);z=pool[l]
  if natural(z):v=('n',z)
  else:
   need(type(z)==list and bool(z))
   if z[0]=='natural':
    need(len(z)==3 and natural(z[1]) and type(z[2])==str and len(z[2])==z[1]>=1 and all(c in '01' for c in z[2]) and (z[1]==1 or z[2][-1]=='1'))
    v=('n',int(z[2][::-1],2))
   elif z[0]=='tuple':
    need(len(z)==2 and type(z[1])==list);v=('t',tuple(resolve(c) for c in z[1]))
   elif z[0]=='case':
    need(len(z)==5 and type(z[1])==str and natural(z[2]) and natural(z[3]));v=('c',z[1],z[2],z[3],resolve(z[4]))
   else:raise DocError()
  active.remove(l);values[l]=v;return v
 for l in pool:resolve(l)
 need(len(set(values.values()))==len(values))
 def name(x):return type(x)==str and x and '.' not in x
 ops=set('add sub compare'.split()) if profile!='a4-pair' else set('add sub compare mul divmod shl shr and or xor'.split())
 livecalls={};literal=[]
 def children(n):
  if n[0] in ('prim','call'):return n[2]
  if n[0]=='tuple':return n[1]
  if n[0]=='case':return [n[3]]
  if n[0] in ('get','let'):return n[1:3]
  if n[0]=='length':return [n[1]]
  if n[0]=='case_of':return [n[1]]+[x[1] for x in n[3]]+([] if n[4] is None else [n[4]])
  return []
 for f,de in defs.items():
  need(name(f));need(set(de)=={'parameters','sites','root'} or set(de)=={'parameters','sites','rules'})
  pars=de['parameters'];sites=de['sites'];need(len(set(pars))==len(pars) and all(name(p) and p!='entry' and p not in sites for p in pars))
  need(all(name(s) and s!='entry' for s in sites))
  seen=set();on=set()
  def visit(o,env):
   need(o in sites and o not in seen and o not in on);seen.add(o);on.add(o)
   n=sites[o];need(type(n)==list and n and n[0] in ['local','literal','let','call','tuple','case','case_of','prim','length','get'])
   op=n[0];need(len(n)==dict(local=2,literal=2,let=3,call=3,tuple=2,case=4,case_of=5,prim=3,length=2,get=3)[op])
   if op=='local':need(n[1] in env)
   if op=='literal':need(n[1] in pool);literal.append((f,o,n[1]))
   if op=='call':need(n[1] in defs and len(n[2])>0 and len(n[2])==len(defs[n[1]]['parameters']))
   if op=='prim':need(n[1] in ops and len(n[2])==2)
   if op=='let':visit(n[1],env);visit(n[2],env|{f+'.'+o})
   elif op=='case_of':
    visit(n[1],env)
    for j,(tag,b) in enumerate(n[3]):need(natural(tag));visit(b,env|{f+'.'+o+'.b'+str(j)})
    if n[4] is not None:visit(n[4],env)
   else:
    cs=children(n)
    if op=='prim' and cs[0]==cs[1]:cs=cs[:1]
    for c in cs:visit(c,env)
   on.remove(o)
  def patvars(p):
   need(type(p)==list and p and p[0] in ('var','con'))
   if p[0]=='var':need(len(p)==2 and name(p[1]));return [p[1]]
   need(len(p)==4 and natural(p[2]) and len(p[3])<=1);return patvars(p[3][0]) if p[3] else []
  if 'root' in de:visit(de['root'],{f+'.'+p for p in pars})
  else:
   for j,rule in enumerate(de['rules']):
    keys(rule,'patterns body')
    env={f+'.r'+str(j)+'.'+v for p in rule['patterns'] for v in patvars(p)}
    visit(rule['body'],env)
  need(seen==set(sites))
 # Count independent grounds as complete report objects.
 grounds=[]
 def g(category,cause,locus,**extra):grounds.append(dict(category=category,cause=cause,detail=cause,phase='pre-entry',subject={'kind':'program','program':ctx['program']},locus=locus,**extra))
 def locus(kind,**k):return dict(kind=kind,**k)
 if set(d['grant'])!={'W','C'}:g('configuration','missing-required-grant',locus('export',export=ctx['export']))
 h=d['offered'][0]
 if h not in d['admissions']:g('admission','unadmitted-handle',locus('handle',admission_map=ctx['admission_map'],offered=d['offered']))
 if observer=='linked-exact':
  f,o,v=d['selection'];loc=locus('selection',selection=d['selection'])
  if not v:g('configuration','visit-zero',loc)
  if f not in defs or (o!='entry' and o not in defs[f]['sites']):g('configuration','unknown-occurrence',loc)
  elif (o=='entry' and f!=entry) or (o!='entry' and defs[f]['sites'][o][0] in ('let','case_of')):g('admission','structural-selection',loc)
 decl=list(d['declarations'].items()) if isinstance(d['declarations'],dict) else d['declarations']
 choice={'option':2,'order':3,'truth':2};seen=set();amb=set()
 for i,(ch,count) in enumerate(decl):
  need(type(ch)==str and not any(c in ch for c in '.(),⟨⟩') and natural(count))
  if ch in ('option','order','truth'):g('admission','built-in-choice-redeclared',locus('declaration',declaration_position=i),choice=ch);amb.add(ch)
  if ch in seen:g('admission','duplicate-choice-declaration',locus('declaration',declaration_position=i),choice=ch);amb.add(ch)
  seen.add(ch);choice[ch]=count
 for ch in amb:choice.pop(ch,None)
 # roots with every path (reserved distinct labels per contract)
 visits=0;reserved=set()
 def root(l,path,loc,res=False):
  nonlocal visits
  if res:
   if not bad(l):return
  else:
   visits+=1;need(visits<=100000)
  z=pool[l];path=path+[l]
  if isinstance(z,list) and z[0]=='case':
   ch,count,alt,p=z[1:];extra=dict(alternative=alt,catalogue_reference=l,choice=ch,count=count,path=path)
   if ch not in amb and (ch not in choice or count!=choice[ch]):g('admission','choice-descriptor-outside-program',loc,**extra)
   if alt>=count:g('admission','root-case-number-out-of-range',loc,**extra)
   root(p,path,loc,res)
  elif isinstance(z,list) and z[0]=='tuple':
   for p in z[1]:root(p,path,loc,res)
 if h in d['admissions']:
  l=d['admissions'][h];root(l,[],locus('input',handle=h,reference=l))
 for f,o,l in literal:root(l,[],locus('literal',definition=f,occurrence=o,reference=l,site=f+'.'+o))
 memo={}
 def bad(l):
  if l in memo:return memo[l]
  reserved.add(l);need(len(reserved)<=100000)
  z=pool[l];count=0
  if type(z)==list and z[0]=='case':
   ch,num,alt,p=z[1:];count=int(ch not in amb and (ch not in choice or num!=choice[ch]))+int(alt>=num)+bad(p)
  elif type(z)==list and z[0]=='tuple':
   count=sum(bad(p) for p in z[1])
  memo[l]=min(100001,count);return memo[l]
 total_reserved=0
 for l in d['builtin_pool']:
  total_reserved+=bad(l);need(total_reserved<=100000)
  if bad(l):root(l,[],locus('builtin',reference=l),True)
 for f,de in defs.items():
  for o,n in de['sites'].items():
   if n[0]=='case':
    ch,alt=n[1:3];loc=locus('constructor',definition=f,occurrence=o)
    if ch not in amb and ch not in choice:g('admission','undeclared-choice',loc,choice=ch,alternative=alt)
    elif ch in choice and alt>=choice[ch]:g('admission','case-number-out-of-range',loc,choice=ch,alternative=alt,count=choice[ch])
   elif n[0]=='case_of':
    ch=n[2];loc=locus('occurrence',definition=f,occurrence=o)
    if ch not in amb and ch not in choice:g('admission','undeclared-analysis-choice',loc,choice=ch)
    tags=set()
    for j,(tag,b) in enumerate(n[3]):
     ex=dict(choice=ch,position=j,alternative=tag)
     if ch in choice:ex['count']=choice[ch]
     if tag in tags:g('admission','duplicate-branch-number',loc,**ex)
     tags.add(tag)
     if ch in choice and tag>=choice[ch]:g('admission','branch-number-out-of-range',loc,**ex)
    if ch in choice and n[4] is None and len({x for x in tags if x<choice[ch]})!=choice[ch]:g('admission','incomplete-case-coverage',loc)
    if profile=='a3a-pair':g('profile','missing-operation-row',loc,operation='analysis',profile=profile)
  if 'rules' in de:
   if not de['rules']:g('admission','empty-rule-definition',locus('definition',definition=f))
   if profile=='a3a-pair':g('profile','missing-operation-row',locus('definition',definition=f),operation='rule-selection',profile=profile)
   for j,rule in enumerate(de['rules']):
    if len(rule['patterns'])!=len(de['parameters']):g('admission','rule-head-arity',locus('rule-head',definition=f,rule=j),expected=len(de['parameters']),observed=len(rule['patterns']))
    variables=set()
    def patt(p,i,dep):
     loc=locus('rule-head',definition=f,rule=j,parameter_position=i,payload_depth=dep)
     if p[0]=='var':
      if p[1] in variables:g('admission','duplicate-pattern-variable',loc,variable=p[1])
      variables.add(p[1])
     else:
      ch,alt,cs=p[1:]
      if ch not in amb and ch not in choice:g('admission','undeclared-pattern-choice',loc,choice=ch)
      elif ch in choice and alt>=choice[ch]:g('admission','pattern-alternative-out-of-range',loc,choice=ch,alternative=alt,count=choice[ch])
      for c in cs:patt(c,i,dep+1)
    for i,p in enumerate(rule['patterns'],1):patt(p,i,0)
 if grounds:return grounds
 # live B14 screen: every written branch, fixed point calls, rule heads up to first all-var inclusive.
 done=set()
 def screen(f):
  if f in done:return
  done.add(f);de=defs[f];sites=de['sites']
  def dfs(o):
   n=sites[o]
   if n[0] in ['prim','length','get']:
    for ch in children(n):
     while sites[ch][0]=='let':ch=sites[ch][2]
     need(sites[ch][0]!='case_of')
   if n[0]=='call':screen(n[1])
   for ch in set(children(n)):dfs(ch)
  if 'root' in de:dfs(de['root'])
  else:
   for r in de['rules']:
    dfs(r['body'])
    if all(p[0]=='var' for p in r['patterns']) and len({p[1] for p in r['patterns']})==len(r['patterns']):break
 screen(entry)
 return []
