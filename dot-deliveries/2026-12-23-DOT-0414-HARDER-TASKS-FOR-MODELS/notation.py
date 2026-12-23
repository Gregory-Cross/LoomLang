"""Occurrence notation: canonical E3 graph data with explicit priced sites."""
import argparse,collections,hashlib,json,pathlib,re,sys,subprocess,resource,fcntl,tempfile
import name_rule as NR
EV_SHA='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def ordered_bytes(g):return (json.dumps(g,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(p):
 d={}
 for k,v in p:
  if k in d:raise ValueError('duplicate JSON member '+k)
  d[k]=v
 return d
def load(b):return NR.load(b)
def word(s):return NR.encode(s)
def source_lines(text):
 try:return NR.source_lines(text)
 except ValueError as e:
  m=re.match(r'line (\d+), column (\d+), (U\+[0-9A-F]+):',str(e))
  if m:raise Error(int(m[1]),int(m[2]),m[3],'printable characters only; encode name')from None
  raise
class Error(ValueError):
 def __init__(self,line,col,token,expected):super().__init__(f'line {line}, column {col}, word {token!r}: expected {expected}');self.location=[line,col,token,expected]
class Lex:
 rx=re.compile(r'\s+|#[^\n]*|"(?:[^"\\]|\\.)*"|->|%[0-9a-fA-F]*|[(),:=]|-|[A-Za-z0-9_][A-Za-z0-9_.-]*')
 def __init__(self,line,n):
  self.n=n;self.ts=[];i=0
  while i<len(line):
   m=self.rx.match(line,i)
   if not m:raise Error(n,i+1,line[i:i+12],'a word, quoted name, punctuation or comment')
   s=m.group();i=m.end()
   if not s.isspace() and not s.startswith('#'):self.ts.append((s,m.start()+1))
  self.ts.append(('<end>',len(line)+1));self.i=0
 def peek(self):return self.ts[self.i][0]
 def where(self):s,c=self.ts[self.i];return [self.n,c,s]
 def pop(self):
  s,c=self.ts[self.i]
  if s=='<end>':raise Error(self.n,c,s,'another word')
  self.i+=1;return s
 def error(self,expected):raise Error(*self.where(),expected)
 def eat(self,s):
  if self.peek()!=s:self.error(s)
  self.pop()
 def name(self):
  s=self.peek()
  if s.startswith('"'):
   try:v=json.loads(s)
   except ValueError:self.error('valid JSON quoted name')
   try:NR.string(v,'/name')
   except ValueError:self.error('Unicode scalar name')
   self.pop();return v
  if s.startswith('%'):
   try:v=NR.decode(s)
   except ValueError:self.error('complete percent UTF-8 name')
   self.pop();return v
  if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*',s):self.error('identifier or quoted name')
  self.pop();return s
 def num(self):
  s=self.peek()
  if not re.fullmatch(r'0|[1-9][0-9]*',s):self.error('natural numeral without leading zeros')
  self.pop();return int(s)
 def end(self):
  if self.peek()!='<end>':self.error('end of line')
 def many(self,fn,closing=')'):
  out=[]
  if self.peek()!=closing:
   out.append(fn())
   while self.peek()==',':self.pop();out.append(fn())
  self.eat(closing);return out
 def args(self,fn=None):
  self.eat('(');return self.many(fn or self.name)
def valid_id(x,loc,kind='name'):
 if not x or '.' in x or (kind in ('site','parameter') and x=='entry'):raise Error(*loc,'nonempty '+kind+' without dot or reserved entry')
def pattern(l):
 op=l.pop();l.eat('(')
 if op=='var':
  x=l.name();l.eat(')');return ['var',x]
 if op!='con':l.error('var(name) or con(choice,tag[,pattern])')
 a=l.name();l.eat(',');j=l.num();xs=[]
 if l.peek()==',':l.pop();xs=[pattern(l)]
 l.eat(')');return ['con',a,j,xs]
def parse(text,library=None,graph_only=False,external_pool=False):
 if len(text.encode())>8_000_000:raise Error(1,1,'file','at most 8 MB')
 graph={'entry':None,'definitions':{}};mp={'definitions':{},'sites':{},'rules':{},'constants':{},'choices':{},'imports':[]};data={'constants':{},'choices':{},'import_pool':{},'import_choices':{}};current=None;total=0;again=set();locs={}
 def E(l,expected):l.error(expected)
 def addsite(n,node,loc):
  nonlocal total
  if not graph_only:valid_id(n,loc,'site')
  d=graph['definitions'][current]
  if n in d['sites']:raise Error(*loc,'fresh site name')
  total+=1
  if total>100000:raise Error(*loc,'at most 100000 sites')
  d['sites'][n]=node;locs[current,n]=loc;mp['sites'][current][n]={'line':loc[0],'column':loc[1],'word':loc[2]}
 lines=source_lines(text)
 for i,line in enumerate(lines,1):
  l=Lex(line,i)
  if l.peek()=='<end>':continue
  loc=l.where();op=l.pop()
  if current is None:
   if op=='entry':
    if graph['entry'] is not None:E(l,'one entry declaration')
    eloc=l.where();graph['entry']=l.name();mp['entry']={'line':eloc[0],'column':eloc[1],'word':eloc[2]};l.end()
   elif op in ('const','choice'):
    label=l.name();n=l.num();l.end();tab='constants' if op=='const' else 'choices'
    if label in data[tab]:raise Error(*loc,'unique '+op+' declaration')
    data[tab][label]=n;mp[tab][label]={'line':i,'column':loc[1]}
   elif op=='import':
    key=l.name();digest=l.pop()
    if not re.fullmatch('[0-9a-f]{64}',digest):raise Error(*loc,'full SHA256 of library')
    names=[l.name()]
    while l.peek()==',':l.pop();names.append(l.name())
    l.end()
    if key!='numbers' or library is None:raise Error(*loc,'explicit --library bound file and numbers name')
    b=pathlib.Path(library).read_bytes()
    if sha(b)!=digest:raise Error(*loc,'matching library SHA256')
    a=load(b);g=a.get('program',a);libpool=a.get('pool',{});libchoices=dict(a.get('declarations',[]))
    for name in names:
     if name not in g['definitions'] or name in graph['definitions']:raise Error(*loc,'existing noncolliding named library definition')
     d=g['definitions'][name];graph['definitions'][name]=d
     origin={'line':i,'column':loc[1],'word':name,'import_sha256':digest,'definition':name}
     mp['definitions'][name]=origin;mp['sites'][name]={k:dict(origin,occurrence=k) for k in d['sites']};mp['rules'][name]=[]
     for k in d['sites']:locs[name,k]=[i,loc[1],k]
     total+=len(d['sites'])
     def need(label):
      if label in data['import_pool']:return
      if label not in libpool:raise Error(*loc,'literal label in bound library pool')
      v=libpool[label];data['import_pool'][label]=v
      if type(v)is list:
       if v[0]=='tuple':
        for z in v[1]:need(z)
       elif v[0]=='case':need(v[4])
     for st in d['sites'].values():
      if st[0]=='literal':need(st[1])
      if st[0] in ('case','case_of'):
       ch=st[1] if st[0]=='case' else st[2]
       if ch in libchoices:data['import_choices'][ch]=libchoices[ch]
    mp['imports'].append({'sha256':digest,'names':names,'line':i})
   elif op=='def':
    dloc=l.where();name=l.name()
    if not graph_only:valid_id(name,dloc,'definition')
    if name in graph['definitions']:raise Error(*dloc,'unique definition name')
    param_locs=[]
    def pname():param_locs.append(l.where());return l.name()
    ps=l.args(pname)
    if not graph_only:
     for p,ploc in zip(ps,param_locs):valid_id(p,ploc,'parameter')
    if not graph_only and len(ps)!=len(set(ps)):
     idx=next(i for i,p in enumerate(ps) if p in ps[:i]);raise Error(*param_locs[idx],'distinct parameter names')
    kind=l.pop();d={'parameters':ps,'sites':{}}
    if kind=='root':d['root']=l.name()
    elif kind=='rules':d['rules']=[]
    else:raise Error(*loc,'def name(params) root SITE or rules')
    l.end();graph['definitions'][name]=d;current=name;mp['definitions'][name]={'line':i,'column':loc[1],'word':name};mp['sites'][name]={};mp['rules'][name]=[]
   else:raise Error(*loc,'entry, const, choice, import, def')
   continue
  d=graph['definitions'][current]
  if op=='end':l.end();current=None;continue
  if op=='rule':
   if 'rules' not in d:raise Error(*loc,'rule in a ruled definition')
   pats=[pattern(l)] if l.peek()!='->' else []
   while l.peek()==',':l.pop();pats.append(pattern(l))
   l.eat('->');body=l.name();l.end();d['rules'].append({'patterns':pats,'body':body});mp['rules'][current].append({'line':i,'column':loc[1]});continue
  # first token may be quoted identifier
  l.i-=1;n=l.name();l.eat('=');kloc=l.where();kind=l.pop()
  if kind in ('read','literal'):
   nloc=l.where();node=['local' if kind=='read' else kind,l.name()]
   if graph_only and kind=='read' and '.' not in node[1] and not nloc[2].startswith('%'):raise Error(*nloc,'fully written binder (definition.binder) in graph-only mode')
  elif kind in ('add','sub','compare'):
   xs=l.args()
   if len(xs)!=2:raise Error(*loc,'two primitive child occurrences')
   node=['prim',kind,xs]
  elif kind in ('get','length','let'):
   xs=l.args();cnt=1 if kind=='length' else 2
   if len(xs)!=cnt:raise Error(*loc,f'{cnt} child occurrences')
   node=[kind,*xs]
  elif kind=='tuple':
   l.eat('(');labels=set()
   def field():
    x=l.name()
    if l.peek()==':':
     l.pop()
     if x in labels:E(l,'distinct tuple field label')
     labels.add(x);return l.name()
    return x
   node=['tuple',l.many(field)]
  elif kind=='make':
   l.eat('(');a=l.name();l.eat(',');j=l.num();l.eat(',');b=l.name();l.eat(')');node=['case',a,j,b]
  elif kind=='choose':
   l.eat('(');a=l.name();l.eat(',');ch=l.name();arms=[];other=None;done=False
   while l.peek()==',':
    l.pop()
    if l.peek()=='else':
     l.pop();l.eat(':')
     if l.peek()=='-':l.pop()
     else:other=l.name()
     done=True;break
    j=l.num();l.eat(':');b=l.name();arms.append([j,b])
   if not done:E(l,'explicit else:site or else:-')
   l.eat(')');node=['case_of',a,ch,arms,other]
  elif kind=='call':target=l.name();node=['call',target,l.args()]
  elif kind=='again':node=['call',current,l.args()];again.add((current,n))
  elif kind=='comparebranch':
   l.eat('(');cloc=l.where();xs=l.many(l.name)
   if len(xs)!=6:raise Error(*loc,'comparebranch(compareSite,left,right,low,equal,high)')
   c,a,b,lo,eq,hi=xs;addsite(c,['prim','compare',[a,b]],cloc);node=['case_of',c,'order',[[0,lo],[1,eq],[2,hi]],None]
  else:raise Error(*kloc,'read, literal, add/sub/compare, tuple, make, choose, get, length, let, call, again or comparebranch')
  l.end();addsite(n,node,loc)
 if current is not None:raise Error(len(lines)+1,1,'EOF','end')
 if graph['entry'] is None:raise Error(1,1,'entry','entry declaration')
 if total>100000:raise Error(1,1,'program','at most 100000 sites')
 if not graph_only:
  validate(graph,locs,again,data,external_pool,lines,mp['definitions'])
  for k,v in data['import_pool'].items():
   if k in data['constants'] and data['constants'][k]!=v:raise Error(1,1,k,'constant agrees with bound library value')
  for k,v in data['import_choices'].items():
   if k in data['choices'] and data['choices'][k]!=v:raise Error(1,1,k,'choice count agrees with bound library')
 NR.check(graph)
 return graph,mp,data
def validate(g,locs,again,data,external_pool=False,text_lines=None,deflocs=None):
 defs=g['definitions'];entry=g['entry']
 if entry not in defs or len(defs[entry]['parameters'])!=1 or 'root' not in defs[entry]:raise Error(1,1,'entry','defined plain unary entry')
 def err(d,s,msg,token=None):
  loc=locs.get((d,s))
  if loc is None and deflocs and d in deflocs:
   item=deflocs[d];loc=[item['line'],item['column'],item['word']]
  loc=loc or [1,1,s]
  if token is not None and text_lines:
   for t,c in Lex(text_lines[loc[0]-1],loc[0]).ts:
    if t==token or (t.startswith(chr(34)) and json.loads(t)==token) or (t.startswith('%') and NR.decode(t)==token):loc=[loc[0],c,t];break
  raise Error(*loc,msg)
 ch={'option':2,'order':3,'truth':2,**data['choices']}
 for d,df in defs.items():
  sites=df['sites'];params=df['parameters']
  if any(p in sites for p in params):err(d,params[0] if params else d,'parameter name distinct from every site')
  if not ('root' in df or df.get('rules')):err(d,d,'one root or at least one rule')
  bindings=set()
  def claim(x,site):
   if x in bindings:err(d,site,'distinct resolved binder identity '+x)
   bindings.add(x)
  for p in params:claim(d+'.'+p,p)
  for site,node in sites.items():
   if node[0]=='let':claim(d+'.'+site,site)
   elif node[0]=='case_of':
    for i,_ in enumerate(node[3]):claim(d+'.'+site+'.b'+str(i),site)
  def bind_pat(p,i,site):
   if p[0]=='var':claim(d+'.r'+str(i)+'.'+p[1],site)
   else:
    for q in p[3]:bind_pat(q,i,site)
  for i,r in enumerate(df.get('rules',[])):
   for p in r['patterns']:bind_pat(p,i,r['body'])
  seen={};stack=set();tailset=set();parents=collections.Counter()
  def walk(s,env,tail=False):
   if s not in sites:err(d,s,'defined child/root site')
   if s in stack:err(d,s,'acyclic occurrence tree')
   n=sites[s];k=n[0]
   if s in seen:
    if env!=seen[s]:err(d,s,'same scope at repeated primitive position')
    if tail:tailset.add(s)
    return
   seen[s]=env;stack.add(s)
   if tail:tailset.add(s)
   children=[]
   def sub(t,e=env,tail=False):
    if t not in sites:err(d,s,'defined child occurrence '+t,t)
    children.append(t);walk(t,e,tail)
   if k=='local':
    x=n[1]
    if x not in env:
     match=[v for v in env if v.endswith('.'+x)]
     if len(match)!=1:err(d,s,'one in-scope binder named '+x,x)
     n[1]=match[0]
   elif k=='literal':
    if data['constants'] and not external_pool and n[1] not in data['constants']:err(d,s,'declared constant or external start pool label',n[1])
   elif k=='call':
    if n[1] not in defs:err(d,s,'defined called function '+n[1],n[1])
    if not n[2] or len(n[2])!=len(defs[n[1]]['parameters']):err(d,s,'positive matching call arity')
    for t in n[2]:sub(t)
   elif k=='prim':
    for t in n[2]:sub(t)
   elif k=='tuple':
    for t in n[1]:sub(t)
   elif k=='case':
    if n[1] in ch and n[2]>=ch[n[1]]:err(d,s,'choice alternative in range')
    sub(n[3])
   elif k=='get':
    for t in n[1:]:sub(t)
   elif k=='length':sub(n[1])
   elif k=='let':sub(n[1]);sub(n[2],env|{d+'.'+s},tail)
   elif k=='case_of':
    sub(n[1]);tags=[x[0] for x in n[3]]
    if len(tags)!=len(set(tags)):err(d,s,'distinct choice alternatives')
    if n[2] in ch and (any(j>=ch[n[2]] for j in tags) or (n[4] is None and set(tags)!=set(range(ch[n[2]])))):err(d,s,'in-range covered alternatives or explicit else')
    for i,(tag,t) in enumerate(n[3]):sub(t,env|{d+'.'+s+'.b'+str(i)},tail)
    if n[4] is not None:sub(n[4],env,tail)
   else:err(d,s,'supported E3 operation')
   # Each child reaches one written parent except repeated identical prim position.
   if k=='prim':children=list(dict.fromkeys(children))
   for t in children:
    parents[t]+=1
    if parents[t]>1:err(d,t,'one written parent (only equal primitive positions may share)')
   stack.remove(s)
  if 'root' in df:walk(df['root'],frozenset(d+'.'+p for p in params),True)
  else:
   for i,r in enumerate(df['rules']):
    if len(r['patterns'])!=len(params):err(d,r['body'],'rule head matching parameter count')
    vs=[]
    def pat(p):
     if p[0]=='var':
      valid_id(p[1],locs.get((d,r['body']),[1,1,p[1]]),'variable');vs.append(p[1])
     else:
      if p[1] in ch and p[2]>=ch[p[1]]:err(d,r['body'],'constructor pattern alternative in range')
      for x in p[3]:pat(x)
    for p in r['patterns']:pat(p)
    if len(vs)!=len(set(vs)):err(d,r['body'],'distinct pattern variables')
    walk(r['body'],frozenset(d+'.r'+str(i)+'.'+x for x in vs),True)
  if set(seen)!=set(sites):err(d,next(s for s in sites if s not in seen),'reachable site')
  for _,s in (x for x in again if x[0]==d):
   if s not in tailset:err(d,s,'again in whole-result tail position')
  # B14 exact candidate on all syntactic trees, not only live subset? Check only live
  # definition and rule-body subset from entry in second walk below.
 # B14: follow live calls; all alternatives, rules through first all-variable head.
 active=[entry];done=set()
 while active:
  d=active.pop()
  if d in done:continue
  done.add(d);f=defs[d];sites=f['sites'];roots=[f['root']] if 'root'in f else []
  if 'rules'in f:
   for r in f['rules']:
    roots.append(r['body'])
    if all(p[0]=='var' for p in r['patterns']):break
  todo=roots[:];visited=set()
  while todo:
   s=todo.pop()
   if s in visited:continue
   visited.add(s);n=sites[s];k=n[0]
   if k=='call':active.append(n[1]);todo+=n[2]
   elif k=='prim':cs=n[2];todo+=cs
   elif k in ('get','length','let'):cs=n[1:];todo+=cs
   elif k=='tuple':todo+=n[1]
   elif k=='case':todo.append(n[3])
   elif k=='case_of':todo+=[n[1]]+[a[1] for a in n[3]]+([n[4]] if n[4] is not None else [])
   if k in ('prim','get','length'):
    for t in cs:
     while sites[t][0]=='let':t=sites[t][2]
     if sites[t][0]=='case_of':err(d,s,'B14: no live analysis as primitive/get/length operand; explicit ordinary helper boundary')
def inverse(g):
 # the text carries the program only; a text that does not give back this very program is refused, never written
 g=NR.program(g)
 t=write(g)
 if not NR.equal(parse(t,graph_only=True)[0],g):raise ValueError('this program has a part the text cannot carry')
 return t
def write(g):
 def w(x):return word(x)
 def args(xs):return '('+','.join(map(w,xs))+')'
 def pt(p):
  return 'var('+w(p[1])+')' if p[0]=='var' else 'con('+w(p[1])+','+str(p[2])+('' if not p[3] else ','+pt(p[3][0]))+')'
 lines=['entry '+w(g['entry'])]
 for name,d in g['definitions'].items():
  lines.append('def '+w(name)+args(d['parameters'])+(' root '+w(d['root']) if 'root' in d else ' rules'))
  for r in d.get('rules',[]):lines.append('  rule '+','.join(map(pt,r['patterns']))+' -> '+w(r['body']))
  for s,n in d['sites'].items():
   k=n[0]
   if k in ('local','literal'):v=('read' if k=='local' else k)+' '+(('%'+n[1].encode('utf8').hex()) if k=='local' and '.' not in n[1] else w(n[1]))
   elif k=='prim':v=n[1]+args(n[2])
   elif k in ('get','length','let'):v=k+args(n[1:])
   elif k=='tuple':v=k+args(n[1])
   elif k=='call':v='call '+w(n[1])+args(n[2])
   elif k=='case':v='make('+w(n[1])+','+str(n[2])+','+w(n[3])+')'
   elif k=='case_of':v='choose('+w(n[1])+','+w(n[2])+''.join(','+str(j)+':'+w(t) for j,t in n[3])+',else:'+('-' if n[4] is None else w(n[4]))+')'
   else:raise ValueError('unsupported graph op '+k)
   lines.append('  '+w(s)+' = '+v)
  lines.append('end')
 return '\n'.join(lines)+'\n'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20))
def start(g,data,i,w,c):
 pool=dict(data['constants'])
 for k,v in data.get('import_pool',{}).items():
  if k not in pool or pool[k]!=v:raise ValueError('import literal '+k+' needs matching explicit pool value; use external start for compound values')
 for k,v in data.get('import_choices',{}).items():
  if data['choices'].get(k)!=v:raise ValueError('import choice '+k+' needs matching explicit declaration')
 if i in pool.values():label=next(k for k,v in pool.items() if v==i)
 else:
  label='input_value';j=0
  while label in pool:j+=1;label='input_value_'+str(j)
  pool[label]=i
 if len(set(pool.values()))!=len(pool):raise ValueError('duplicate constant content')
 return {'batch':'NOTATION0374','start':sha(ordered_bytes([g,{k:v for k,v in data.items() if k in ('constants','choices') or v},i,w,c])),'context':{'admission':'notation','admission_map':'map','build':'linux','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'notation','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':w,'C':c},'declarations':[[k,v] for k,v in data['choices'].items()],'program':g,'selection':[g['entry'],'entry',1],'builtin_pool':[]}
def execute(doc,evaluator,lock,observer='ordinary'):
 if sha(pathlib.Path(evaluator).read_bytes())!=EV_SHA:raise ValueError('wrong evaluator binary')
 b=ordered_bytes(doc)
 with tempfile.TemporaryDirectory() as t:
  f=pathlib.Path(t)/'out';e=pathlib.Path(t)/'err'
  with open(lock,'a') as lk:
   fcntl.flock(lk,fcntl.LOCK_EX)
   try:
    with f.open('wb') as o,e.open('wb') as er:
     try:r=subprocess.run([str(pathlib.Path(evaluator).resolve()),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(b))],input=b,stdout=o,stderr=er,timeout=5,preexec_fn=cap);rc=r.returncode
     except subprocess.TimeoutExpired:rc='timeout'
   finally:fcntl.flock(lk,fcntl.LOCK_UN)
  return rc,f.read_bytes(),e.read_bytes()
def locate(data,mp):
 rows=[load(l) for l in data.splitlines()]
 if not rows:return {'status':'NOT_RUN','reason':'no record'}
 if rows[0]['kind']=='pre-entry':
  report=rows[0]['report'];lu=report.get('locus',{});loc=mp['sites'].get(lu.get('definition'),{}).get(lu.get('occurrence')) or mp['definitions'].get(lu.get('definition'));return {'status':'PRE_ENTRY','report':report,'price':[0,0],'location':loc,'note':'start configuration or ground without expression' if loc is None else 'source occurrence/definition'}
 if not data.endswith(b'\n') or rows[-1]['kind']!='public-projection':return {'status':'INCOMPLETE','reason':'no complete projection'}
 events=[r for r in rows if r['kind']=='private-event'];r=events[-1];q=rows[-1]['projection'];loc=mp['sites'].get(r['definition'],{}).get(r['occurrence'],mp['definitions'].get(r['definition']))
 term='stop' if 'stop' in q else 'failure' if 'failure' in q else 'result'
 if term=='failure':
  s=next((x for x in reversed(rows[:-1]) if x.get('transition')=='rule-selection' and x.get('selection')=='unmatched'),None)
  if s:loc=mp['sites'].get(s['definition'],{}).get(s['occurrence'],loc)
 return {'status':term.upper(),'result':q[term],'price':r['committed_pair'],'left':r['settled'],'paid_events':r['committed_prefix_after'],'site':[r['definition'],r['occurrence']],'location':loc,'requested':r.get('requested') if 'stop' in r['terminal'] else None,'deficits':r.get('deficits') if 'stop' in r['terminal'] else None}
def trace(data,mp):
 rows=[load(l) for l in data.splitlines()];out=[]
 if not rows or rows[-1].get('kind')!='public-projection':return out
 for r in rows[:-1]:
  if r.get('kind')!='private-event':continue
  loc=mp['sites'].get(r['definition'],{}).get(r['occurrence'],mp['definitions'].get(r['definition']))
  out.append({'event':r['event'],'definition':r['definition'],'occurrence':r['occurrence'],'visit':r['visit'],'location':loc,'debit':r['event_debit'],'cumulative':r['committed_pair'],'left':r['settled'],'requested':r.get('requested'),'deficits':r.get('deficits'),'terminal':r['terminal']})
 return out
def main():
 sys.setrecursionlimit(max(sys.getrecursionlimit(),12000)) # bounded nested validation; report recursion/memory caps
 a=argparse.ArgumentParser();s=a.add_subparsers(dest='cmd',required=True)
 t=s.add_parser('translate');t.add_argument('source');t.add_argument('program');t.add_argument('map');t.add_argument('--library');t.add_argument('--graph-only',action='store_true')
 t=s.add_parser('inverse');t.add_argument('program');t.add_argument('source')
 t=s.add_parser('run');t.add_argument('source');t.add_argument('--input',type=int,required=True);t.add_argument('--work',type=int,required=True);t.add_argument('--construction',type=int,required=True);t.add_argument('--evaluator',required=True);t.add_argument('--lock',required=True);t.add_argument('--record');t.add_argument('--trace');t.add_argument('--library')
 x=a.parse_args()
 try:
  if x.cmd=='inverse':
   a=load(pathlib.Path(x.program).read_bytes());pathlib.Path(x.source).write_bytes(inverse(a).encode())
   if 'program' in a:print('not in the text: '+', '.join(k for k in a if k!='program'),file=sys.stderr)
   return
  g,mp,d=parse(pathlib.Path(x.source).read_bytes().decode('utf-8'),x.library,getattr(x,'graph_only',False))
  if x.cmd=='translate':encoded=ordered_bytes(g);pathlib.Path(x.program).write_bytes(encoded);pathlib.Path(x.map).write_bytes(canonical({'source_sha256':sha(pathlib.Path(x.source).read_bytes()),'graph_sha256':sha(encoded),'canonical_content_sha256':sha(canonical(g)),'map':mp,'data':d}));return
  if min(x.input,x.work,x.construction)<0:raise Error(1,1,'run','natural input and allowances')
  doc=start(g,d,x.input,x.work,x.construction);rc,b,err=execute(doc,x.evaluator,x.lock)
  if x.record:pathlib.Path(x.record).write_bytes(b)
  if rc!=0 or err:print(json.dumps({'status':'UNKNOWN','exit':rc,'bytes':len(b),'stderr_bytes':len(err)}));return 1
  if x.trace:pathlib.Path(x.trace).write_bytes(b''.join(canonical(r) for r in trace(b,mp)))
  print(json.dumps(locate(b,mp),ensure_ascii=False));return 0
 except (Error,ValueError,TypeError,KeyError,IndexError,OSError,RecursionError,MemoryError) as e:print(str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
