"""Independent E3/E4 page-only admission and grounding judge.
No compiler/evaluator source or answers. Counts and sole report.
Not a full lexical byte-offset diagnostic reader or legacy-profile judge."""
import json,sys,collections
LIMIT=100_000
class Bad(ValueError):pass
class Outside(ValueError):pass
def ok(x,why):
 if not x:raise Bad(why)
def obj(x,keys):ok(type(x)==dict and set(x)==set(keys.split()),'members')
def arr(x,k=None):ok(type(x)==list and (k is None or len(x)==k),'array')
def string(x):ok(type(x)==str,'string');return x
def nat(x):ok(type(x)==int and x>=0,'natural');return x
def name(x,entry=True):string(x);ok(x and '.' not in x and (entry or x!='entry'),'name');return x
def pairs(x):
 if type(x)==dict:return list(x.items())
 arr(x)
 for a in x:arr(a,2)
 return x
def read(raw):
 ok(len(raw)<=8_000_000,'document size')
 text=raw.decode('utf-8','strict');ok(not text.startswith('\ufeff') and '\\' not in text,'lexical spelling')
 depth=0;quote=False
 for c in text:
  if c=='"':quote=not quote
  elif quote:ok(ord(c)>=32,'control in string')
  elif c in '[{':depth+=1;ok(depth<=64,'open containers')
  elif c in ']}':depth-=1
  elif c.isspace():ok(c in ' \r\n\t','whitespace')
 def unique(p):
  d={}
  for k,v in p:ok(k not in d,'duplicate member');d[k]=v
  return d
 def n(s):ok(not s.startswith('-'),'signed numeral');return int(s)
 def bad(s):raise Bad('non-natural token')
 d=json.loads(text,object_pairs_hook=unique,parse_int=n,parse_float=bad,parse_constant=bad)
 # bool not permitted anywhere
 st=[d]
 while st:
  v=st.pop()
  if type(v)==dict:st.extend(v.values())
  elif type(v)==list:st.extend(v)
  else:ok(type(v) in (str,int,type(None)),'scalar')
 return d

def validate(d):
 obj(d,'batch start context pool admissions offered builtin_pool grant declarations program selection')
 for k in ('batch','start'):string(d[k])
 c=d['context'];obj(c,'admission admission_map build descriptors export program schedule scope')
 for k in ('admission','admission_map','build','export','program','scope'):string(c[k])
 ok(c['export']=='b' and c['scope']=='serial-root','context')
 desc=c['descriptors'];obj(desc,'canonical hash profile')
 for v in desc.values():string(v)
 ok(desc['canonical']=='K0' and desc['hash']=='H0','descriptor')
 profile=desc['profile'];ok(profile in ('a3a-pair','a3b-pair','a4-pair'),'profile not trial')
 p=d['pool'];ok(type(p)==dict,'pool');shape={};deps={}
 for k,v in p.items():
  if type(v)==int:nat(v);shape[k]=('N',v);deps[k]=[];continue
  arr(v);ok(bool(v),'pool value');tag=v[0]
  if tag=='natural':
   arr(v,3);w=nat(v[1]);s=string(v[2]);ok(w>=1 and len(s)==w and all(x in '01' for x in s) and (s[-1]=='1' or s=='0'),'binary spelling')
   shape[k]=('N',int(s[::-1],2));deps[k]=[]
  elif tag=='tuple':
   arr(v,2);arr(v[1]);deps[k]=[string(a) for a in v[1]];shape[k]=('T',)
  elif tag=='case':
   arr(v,5);shape[k]=('C',string(v[1]),nat(v[2]),nat(v[3]));deps[k]=[string(v[4])]
  else:raise Bad('pool kind')
 for xs in deps.values():ok(all(k in p for k in xs),'pool reference')
 # Unique content: intern canonical DAG nodes bottom-up; no giant expansions.
 codes={};visiting=set();intern={};order=[]
 for r in p:
  if r in codes:continue
  stack=[(r,False)]
  while stack:
   k,done=stack.pop()
   if k in codes:continue
   if done:
    key=shape[k]+tuple(codes[x] for x in deps[k]);ok(key not in intern,'equal catalogue contents')
    codes[k]=len(intern);intern[key]=k;visiting.remove(k);order.append(k)
   else:
    ok(k not in visiting,'cycle');visiting.add(k);stack.append((k,True))
    for a in reversed(list(dict.fromkeys(deps[k]))):
     if a not in codes:stack.append((a,False))
 a=d['admissions'];ok(type(a)==dict and all(type(v)==str and v in p for v in a.values()),'admissions')
 arr(d['offered'],1);h=string(d['offered'][0]);arr(d['builtin_pool']);ok(all(type(k)==str and k in p for k in d['builtin_pool']),'reserved root')
 grant=d['grant'];ok(type(grant)==dict and set(grant)<=set('WC'),'grant')
 for v in grant.values():nat(v)
 dc=pairs(d['declarations'])
 for n,v in dc:string(n);nat(v);ok(not any(c in n for c in '.(),⟨⟩'),'choice name')
 prog=d['program'];obj(prog,'entry definitions');entry=name(prog['entry']);defs=prog['definitions'];ok(type(defs)==dict and entry in defs,'entry')
 allsites={};parameters={};roots={};patterns={};rule_vars={}
 ops={'add','sub','compare'}|({'mul','divmod','shl','shr','and','or','xor'} if profile=='a4-pair' else set())
 for n,z in defs.items():
  name(n);ok(type(z)==dict and set(z) in ({'parameters','sites','root'},{'parameters','sites','rules'}),'definition members')
  ps=z['parameters'];arr(ps);ps=[name(k,False) for k in ps];ok(len(set(ps))==len(ps),'parameter identity');parameters[n]=ps
  ss=z['sites'];ok(type(ss)==dict and not set(ps)&set(ss),'site/param collision');allsites[n]=ss
  for s,x in ss.items():name(s,False);arr(x);ok(bool(x),'empty site');string(x[0])
  if 'root'in z:roots[n]=[string(z['root'])];patterns[n]=None
  else:
   arr(z['rules']);roots[n]=[];patterns[n]=[]
   for i,r in enumerate(z['rules']):
    obj(r,'patterns body');roots[n].append(string(r['body']));arr(r['patterns']);patterns[n].append(r['patterns']);vs=set();rule_vars[n,i]=vs
    for x in r['patterns']:
     while True:
      arr(x);ok(bool(x),'pattern')
      if x[0]=='var':arr(x,2);vs.add(name(x[1]));break
      ok(x[0]=='con','pattern kind');arr(x,4);string(x[1]);nat(x[2]);arr(x[3]);ok(len(x[3])<=1,'pattern arity')
      if not x[3]:break
      x=x[3][0]
 ok('root'in defs[entry] and len(parameters[entry])==1,'entry unary plain')
 childs={};literals=[]
 for n,ss in allsites.items():
  cc={};childs[n]=cc
  for s,x in ss.items():
   k=x[0];ch=[]
   if k=='literal':arr(x,2);ok(string(x[1]) in p,'literal reference');literals.append((n,s,x[1]))
   elif k=='local':arr(x,2);string(x[1])
   elif k=='let' or k=='get':arr(x,3);ch=x[1:]
   elif k=='length':arr(x,2);ch=x[1:]
   elif k in ('call','prim'):
    arr(x,3);string(x[1]);arr(x[2]);ch=x[2]
    if k=='call':ok(x[1] in defs and len(ch)==len(parameters[x[1]]) and len(ch)>0,'call target/arity')
    else:ok(x[1] in ops and len(ch)==2,'primitive')
   elif k=='tuple':arr(x,2);arr(x[1]);ch=x[1]
   elif k=='case':arr(x,4);string(x[1]);nat(x[2]);ch=[x[3]]
   elif k=='case_of':
    arr(x,5);string(x[2]);arr(x[3]);ch=[x[1]]
    for a in x[3]:arr(a,2);nat(a[0]);ch.append(a[1])
    if x[4] is not None:ch.append(x[4])
   else:raise Bad('site form')
   ok(all(type(z)==str and z in ss for z in ch),'child reference')
   ok(len(set(ch))==len(ch) or (k=='prim' and len(ch)==2 and ch[0]==ch[1]),'shared site')
   cc[s]=ch
  ok(all(r in ss for r in roots[n]),'root reference')
  seen=set();work=[]
  for j,r in enumerate(roots[n]):
   env={n+'.'+p:1 for p in parameters[n]} if patterns[n] is None else {n+'.r'+str(j)+'.'+p:1 for p in rule_vars[n,j]}
   work.append((r,env))
  while work:
   s,env=work.pop();ok(s not in seen,'tree scope/duplicate path');seen.add(s);x=ss[s];k=x[0];ch=cc[s]
   if k=='local':ok(env.get(x[1],0)==1,'local scope')
   if k=='let':
    label=n+'.'+s;work.extend([(ch[0],env),(ch[1],env|{label:env.get(label,0)+1})])
   elif k=='case_of':
    work.append((ch[0],env))
    for j,(_,r) in enumerate(x[3]):
     label=n+'.'+s+'.b'+str(j);work.append((r,env|{label:env.get(label,0)+1}))
    if x[4] is not None:work.append((x[4],env))
   else:work.extend((r,env) for r in dict.fromkeys(ch))
  ok(seen==set(ss),'disconnected site')
 def select(t):
  arr(t,3);return string(t[0]),string(t[1]),nat(t[2])
 def select_class(t):
  n,s,v=select(t)
  if n not in defs or (s!='entry' and s not in allsites[n]):return 'unknown'
  if s=='entry':return 'priced' if n==entry else 'structural'
  return 'structural' if allsites[n][s][0] in ('let','case_of') else 'priced'
 sel=d['selection'];select(sel)
 sch=c['schedule']
 if sch!='no-external-interruption':
  obj(sch,'selection after cause');ok(sch['after'] in ('before-quote','hold','commit'),'schedule edge');string(sch['cause']);ok(select_class(sch['selection'])=='priced' and sch['selection'][2]>0,'schedule target')
 roots1=([a[h]] if h in a else [])+[v for n,s,v in literals]
 visits={}
 for k in order:visits[k]=min(LIMIT+1,1+sum(visits[v] for v in deps[k]))
 ok(sum(visits[k] for k in roots1)<=LIMIT,'offered/literal walk excess')
 seen=set();work=list(d['builtin_pool'])
 while work:
  k=work.pop()
  if k in seen:continue
  seen.add(k);ok(len(seen)<=LIMIT,'reserved fresh labels excess');work.extend(deps[k])
 return dict(profile=profile,defs=defs,entry=entry,allsites=allsites,parameters=parameters,roots=roots,patterns=patterns,childs=childs,literals=literals,order=order,deps=deps,shape=shape,decl=dc,handle=h,select_class=select_class,roots1=roots1)

def evaluate(d,observer='ordinary',static=False):
 x=validate(d);c=d['context'];g=[];ncount=0
 def add(category,cause,locus,**extra):
  nonlocal ncount
  ncount+=1
  if len(g)<2:g.append(dict(category=category,cause=cause,detail=cause,phase='pre-entry',subject={'kind':'program','program':c['program']},locus=locus,**extra))
 def loc(k,**xx):return {'kind':k,**xx}
 def ad(cause,locus,**e):add('admission',cause,locus,**e)
 if not static and set(d['grant'])!=set('WC'):add('configuration','missing-required-grant',loc('export',export=c['export']))
 if not static and observer=='linked-exact':
  s=d['selection'];l=loc('selection',selection=s);cl=x['select_class'](s)
  if s[2]==0:add('configuration','visit-zero',l)
  if cl=='unknown':add('configuration','unknown-occurrence',l)
  elif cl=='structural':ad('structural-selection',l)
 h=x['handle']
 if not static and h not in d['admissions']:ad('unadmitted-handle',loc('handle',admission_map=c['admission_map'],offered=d['offered']))
 builtin={'option':2,'order':3,'truth':2};choices=builtin.copy();seen=set();spoiled=set()
 for i,(n,k) in enumerate(x['decl']):
  l=loc('declaration',declaration_position=i)
  if n in builtin:ad('built-in-choice-redeclared',l,choice=n);spoiled.add(n)
  if n in seen:ad('duplicate-choice-declaration',l,choice=n);spoiled.add(n)
  seen.add(n);choices[n]=k
 for n in spoiled:choices.pop(n,None)
 def choice(n):return None if n in spoiled else choices.get(n,'absent')
 # Own ground descriptors at each catalogue label. Counts combine over paths.
 own={};total={}
 for k in x['order']:
  s=x['shape'][k];a=[]
  if s[0]=='C':
   _,n,count,j=s;v=choice(n)
   if v=='absent' or v is not None and v!=count:a.append('choice-descriptor-outside-program')
   if j>=count:a.append('root-case-number-out-of-range')
  own[k]=a;total[k]=min(LIMIT+1,len(a)+sum(total[z] for z in x['deps'][k]))
 reserved=sum(total[k] for k in d['builtin_pool']);ok(reserved<=LIMIT,'reserved grounds excess')
 def walk_root(k,l):
  nonlocal ncount
  # If we already know multiplicity >=2, only exact count matters. Still
  # add every path via dynamic-program count, not an actual huge path list.
  z=total[k];ok(z<=LIMIT,'root grounds bound')
  if ncount+z>1:ncount+=z;return
  if not z:return
  path=[k];cur=k
  while not own[cur]:
   cur=next(v for v in x['deps'][cur] if total[v]);path.append(cur)
  _,n,count,j=x['shape'][cur];ad(own[cur][0],l,alternative=j,catalogue_reference=cur,choice=n,count=count,path=path)
 if not static and h in d['admissions']:
  k=d['admissions'][h];walk_root(k,loc('input',handle=h,reference=k))
 if not static:
  for n,s,k in x['literals']:walk_root(k,loc('literal',definition=n,occurrence=s,site=n+'.'+s,reference=k))
  for k in d['builtin_pool']:walk_root(k,loc('builtin',reference=k))
 for n,ss in x['allsites'].items():
  for s,v in ss.items():
   k=v[0];l=loc('occurrence',definition=n,occurrence=s)
   if k=='case':
    nm,j=v[1:3];count=choice(nm);l2=loc('constructor',definition=n,occurrence=s)
    if count=='absent':ad('undeclared-choice',l2,choice=nm,alternative=j)
    elif count is not None and j>=count:ad('case-number-out-of-range',l2,choice=nm,alternative=j,count=count)
   elif k=='case_of':
    nm=v[2];count=choice(nm);seenb=set();valid=set()
    if count=='absent':ad('undeclared-analysis-choice',l,choice=nm)
    for p,(j,_) in enumerate(v[3]):
     fields=dict(choice=nm,position=p,alternative=j)
     if type(count)==int:fields['count']=count
     if j in seenb:ad('duplicate-branch-number',l,**fields)
     seenb.add(j)
     if type(count)==int:
      if j>=count:ad('branch-number-out-of-range',l,**fields)
      else:valid.add(j)
    if type(count)==int and v[4] is None and len(valid)!=count:ad('incomplete-case-coverage',l)
    if x['profile']=='a3a-pair':add('profile','missing-operation-row',l,operation='analysis',profile=x['profile'])
  rules=x['patterns'][n]
  if rules is not None:
   if not rules:ad('empty-rule-definition',loc('definition',definition=n))
   for r,head in enumerate(rules):
    if len(head)!=len(x['parameters'][n]):ad('rule-head-arity',loc('rule-head',definition=n,rule=r),expected=len(x['parameters'][n]),observed=len(head))
    vars_=set()
    for i,p in enumerate(head,1):
     depth=0
     while True:
      l=loc('rule-head',definition=n,rule=r,parameter_position=i,payload_depth=depth)
      if p[0]=='var':
       if p[1] in vars_:ad('duplicate-pattern-variable',l,variable=p[1])
       vars_.add(p[1]);break
      nm,j=p[1:3];count=choice(nm)
      if count=='absent':ad('undeclared-pattern-choice',l,choice=nm)
      elif count is not None and j>=count:ad('pattern-alternative-out-of-range',l,choice=nm,alternative=j,count=count)
      if not p[3]:break
      p=p[3][0];depth+=1
   if x['profile']=='a3a-pair':add('profile','missing-operation-row',loc('definition',definition=n),operation='rule-selection',profile=x['profile'])
 if ncount>1:return {'kind':'MULTI','count':ncount}
 if ncount==1:
  assert len(g)==1
  return {'kind':'REPORT','count':1,'report':g[0]}
 # Screen reachable source; record no assumed diagnostic order.
 reached=set();work=[x['entry']];hits=set()
 while work:
  n=work.pop()
  if n in reached:continue
  reached.add(n);ss=x['allsites'][n];live=[]
  if x['patterns'][n] is None:live=list(ss)
  else:
   for r,root in enumerate(x['roots'][n]):
    todo=[root];seen=set()
    while todo:
     z=todo.pop()
     if z in seen:continue
     seen.add(z);live.append(z);todo.extend(x['childs'][n][z])
    h=x['patterns'][n][r]
    if all(p[0]=='var' for p in h) and len({p[1] for p in h})==len(h):break
  for s in live:
   v=ss[s]
   if v[0]=='call':work.append(v[1])
   if v[0] in ('prim','get','length'):
    for z in x['childs'][n][s]:
     while ss[z][0]=='let':z=ss[z][2]
     if ss[z][0]=='case_of':hits.add(n+'.'+z)
 if hits:return {'kind':'SCREEN','sites':sorted(hits)}
 return {'kind':'ACTIVE'}

def judge(raw,observer='ordinary'):
 try:d=read(raw);return evaluate(d,observer)
 except (Bad,ValueError,UnicodeError,TypeError,KeyError,IndexError,RecursionError) as e:return {'kind':'DOCUMENT','reason':str(e)[:100]}
def report_line(raw,observer,j):
 d=read(raw)
 return (json.dumps(dict(batch=d['batch'],start=d['start'],observer=observer,kind='pre-entry',report=j['report']),ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
