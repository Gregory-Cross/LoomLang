"""Edition-3 compiled-text certificate reader, one file, stdlib only.
Precondition: the supplied start has already passed the authoritative E3
admission/observer check. No C is executed: validate closed token templates
and source identity, then predict the whole abstract record. Runtime helpers,
C compiler, stack and memory, output transport and start admission (by the
evaluator, for the same observer) remain unproved. Refusals include scope and bounded resource failures.
"""
import collections,re,json,copy
from collections import namedtuple
Word=namedtuple('Word','value line')
# All bytes must be classified; space is discarded. No comment, slash or CR: the emitter writes none, and a compiler splices and ends lines in them differently.
TOKEN=re.compile(rb"""(?P<space>[ \t\v\f\n]+)|(?P<word>(?:u8|u|U|L)?(?:"(?:[^"\\\r\n]|\\[^\r\n])*"|'(?:[^'\\\r\n]|\\[^\r\n])*')|(?:[0-9]|\.[0-9])(?:[eEpP][+-]|[A-Za-z_0-9.])*|[A-Za-z_][A-Za-z_0-9]*|%:%:|>>=|<<=|\.\.\.|##|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[+*/%&^|=-]=|<:|:>|<%|%>|%:|[\[\](){}.&*+~!/%<>^|?:;=,#-])""")
def cut(raw):
 if not isinstance(raw,bytes) or not raw.isascii() or re.search(rb'[\0\r/]|\\\s|\?\?',raw):raise Outside('line 1: outside the ASCII dialect: comment, slash, CR, splice or trigraph')
 words=[];i=0;line=1
 while i<len(raw):
  m=TOKEN.match(raw,i)
  if not m:raise Outside(f'line {line}: unsupported token')
  if m.lastgroup=='word':words.append(Word(m.group(),line))
  line+=m.group().count(b'\n');i=m.end()
 return words
def tokens(s):return tuple(w.value.decode('ascii') for w in cut(s.encode()))
class Outside(ValueError):pass
class Reject(ValueError):pass
D=r'(?:0|[1-9][0-9]*)'; S=r'"(?:[A-Za-z0-9_. -]|\\[0-3][0-7][0-7])*"'
def check(c,msg):
 if not c:raise Reject(msg)
def atom(xs):
 check(len(xs)==1,'one-token field');return xs[0]
def nat(x,wide=False):
 check(len(x.rstrip('u'))<=20 and bool(re.fullmatch(D+('u?' if wide else ''),x)),'decimal field');n=int(x.rstrip('u'));check(n<2**64 and x.endswith('u')==(wide and n>=2**63),'integer range/suffix');return n
def whole(x):check(bool(re.fullmatch(D,x)),"choice count");return int(x)
def string(x,nullable=False):
 if nullable and x=='NULL':return None
 check(bool(re.fullmatch(S,x)),'canonical string')
 b=re.sub(rb'\\([0-3][0-7][0-7])',lambda m:bytes([int(m[1],8)]),x[1:-1].encode());check(b'\0' not in b,'NUL');return b.decode()
def parts(xs):
 check(xs[0]=='{' and xs[-1]=='}','initializer');a=[];b=[];stack=[]
 for x in xs[1:-1]:
  if x in ('{','(','['):stack.append({'{':'}','(':')','[':']'}[x])
  elif x in ('}',')',']'):check(bool(stack) and stack.pop()==x,'delimiter type')
  if x==',' and not stack:a.append(tuple(b));b=[]
  else:b.append(x)
 if b:a.append(tuple(b))
 check(not stack,'initializer delimiter');return a
class Cursor:
 def __init__(self,words):self.w=words;self.v=tuple(w.value.decode() for w in words);self.i=0
 def peek(self):return self.v[self.i] if self.i<len(self.v) else ''
 def line(self):return self.w[min(self.i,len(self.w)-1)].line if self.w else 1
 def need(self,c,msg):
  if not c:raise Reject(f'line {self.line()}: {msg}')
 def take(self):x=self.peek();self.need(bool(x),'unexpected EOF');self.i+=1;return x
 def expect(self,s):
  t=tokens(s);self.need(self.v[self.i:self.i+len(t)]==t,'expected '+s[:80]);self.i+=len(t)
 def group(self,a,b):
  start=self.i;self.need(self.take()==a,'expected group');depth=1
  while depth:
   x=self.take();depth+=(x==a)-(x==b)
  return self.v[start:self.i]
def parse(raw):
 words=cut(raw);p=Cursor(words)
 defines=[]
 while p.v[p.i:p.i+2]==('#','define'):
  ln=p.line();begin=p.i;p.expect('#define');name=p.take();value=p.take();p.need(all(w.line==ln for w in p.w[begin:p.i]),'directive spans lines');p.need((name,value) in [('LOOM_A1','1'),('LOOM_A2','1'),('LOOM_A3','1'),('A1_DEPTH','64'),('A1_FILL','0')] and name not in defines,'build prefix');p.need(p.line()>ln,'directive line');defines.append(name)
 ln=p.line();begin=p.i;p.expect('#include "a1.h"');p.need(p.line()>ln and all(w.line==ln for w in p.w[begin:p.i]) and len(defines) in (0,5),'include line or part of the prefix')
 tab={};header={}
 while True:
  h=[]
  while p.peek() not in ('=',';','{',''):
   h.append(p.take())
  p.need(p.peek()=='=','expected metadata declaration');p.take();data=p.group('{','}');p.expect(';')
  n=h[h.index('[')-1] if '[' in h else h[-1];p.need(n not in tab and len(data)>2 and ('nodes' in tab)==(n=='program'),'table twice, empty or after nodes');tab[n]=parts(data);header[n]=tuple(h)
  if n=='program':break
 def arr(n,typ):
  p.need(n in tab and header[n]==tokens(f'{typ} {n}[]'),'array header '+n);return tab[n]
 def zarr(n,typ,k):
  if not k:p.need(n not in tab,'zero array present '+n);return
  p.need(n in tab and header[n]==tokens(f'{typ} {n}[{k}]') and tab[n]==[('0',)],'zero array '+n)
 def ints(n):return [nat(atom(a)) for a in arr(n,'static const size_t')]
 img=tab['program'];p.need(header['program']==tokens('static const image program') and len(img)==31,'image shape')
 for i in range(31):
  if i not in (9,24):atom(img[i])
 p.need(img[9]==tokens('&loom_a1_projection') and img[24]==tokens('{NULL,NULL}'),'image pointers')
 iv=lambda i:atom(img[i]); subject,profile,entry,binder=map(lambda i:string(iv(i)),range(4));p.need(profile in ('a3a-pair','a3b-pair') and re.fullmatch('[0-9a-f]{64}',subject),'profile/digest')
 N,T=nat(iv(5)),nat(iv(6));Snum,Pnum=nat(iv(12)),nat(iv(13));Q=nat(iv(27));p.need(iv(4)=='nodes' and iv(7)=='loom_a1_tickets' and iv(8)=='loom_a1_visits','image binding')
 p.need([iv(i) for i in (14,18,20,22)]==['written','declared','choices','spoiled'] and iv(16)=='0' and iv(17)=='3' and iv(23)=='0' and iv(28)==iv(29)=='NULL' and iv(30)=='0','outside grounds, screened or rule image')
 p.need((iv(10),iv(11),iv(26))==('loom_a1_sets' if Snum else 'NULL','loom_a1_positions' if Pnum else 'NULL','loom_a1_subjects' if Q else 'NULL'),'optional array pointers')
 zarr('loom_a1_tickets','ticket',T);zarr('loom_a1_visits','uint64_t',N);zarr('loom_a1_sets','argument_set',Snum);zarr('loom_a1_positions','producer',Pnum);zarr('loom_a1_subjects','open_subject',Q)
 p.need(header.get('loom_a1_projection')==tokens('cell loom_a1_projection') and tab['loom_a1_projection']==[('0',)],'projection storage')
 def choices(n,count):
  a=arr(n,'static const m1_choice');p.need(len(a)==count+1 and a[-1]==tokens('{NULL,NULL}'),'choice array sentinel')
  return [(string(atom(u)),whole(string(atom(v)))) for u,v in map(parts,a[:-1])]
 decl=choices('declared',nat(iv(19)));ch=choices('choices',nat(iv(21)));p.need(ch[:3]==[('option',2),('order',3),('truth',2)] and len({x[0] for x in ch})==len(ch),'built-in choices');p.need(arr('spoiled','static const char *const')==[('NULL',)],'spoiled')
 rows=[];allowed={'loom_a1_tickets','loom_a1_visits','loom_a1_projection','program','nodes','written','declared','choices','spoiled'}|{n for n,k in [('loom_a1_sets',Snum),('loom_a1_positions',Pnum),('loom_a1_subjects',Q)] if k}
 for i,x in enumerate(arr('nodes','static const node')):
  v=[atom(a) for a in parts(x)];p.need(len(v)==20,'node columns');op=v[3];p.need(op in 'ENTRY LOCAL LITERAL CALL LET ADD SUB COMPARE TUPLE GET LENGTH CASE ANALYSIS'.split() and v[4:6]==['0','0'] and v[19]=='NULL','node type')
  r=dict(occ=string(v[0]),site=string(v[1]),literal=string(v[2],True),op=op,parent=nat(v[6]),position=nat(v[7]),definition=string(v[8]),callee=string(v[9],True),arity=nat(v[10]),binding=nat(v[11]),dest=nat(v[12]),formals=v[14],binder=nat(v[15]),choice=nat(v[16],True),alt=nat(v[17],True),arms=[],children=[])
  p.need(r['site']==r['definition']+'.'+r['occ'] and (i>0 or v[0]=='"entry"' and v[6:8]+v[10:12]==['0']*4),'qualified site or entry row')
  p.need((op=='LOCAL' or v[15]=='0') and (op in ('CASE','ANALYSIS') or v[16:18]==['0','0']) and (op in ('LOCAL','LET') or v[11]=='0'),'column without use')
  if v[13]!='NULL':
   n=f'args_{i}';p.need(v[13]==n,'args identity');r['children']=ints(n);allowed.add(n)
  p.need(len(r['children'])==r['arity'] and all(0<j<i for j in r['children']) and len(set(r['children']))==len(r['children']) and r['children'][-1:] in ([],[i-1]) and (v[13]=='NULL')==(r['arity']==0),'child arity/order')
  for k,j in enumerate(r['children'],1):p.need(rows[j]['parent']==i and rows[j]['position']==k and rows[j]['definition']==r['definition'],'parent/position')
  if v[18]!='NULL':
   n=f'arms_{i}';p.need(v[18]==n and op=='ANALYSIS','arm identity');allowed.add(n)
   for a in arr(n,'static const arm'):
    tag,cell,label=map(atom,parts(a));r['arms'].append((nat(tag,True),nat(cell),string(label)))
  if op=='CALL':
   n=v[14];p.need(re.fullmatch('formals_'+D,n) is not None and r['callee'] is not None and r['arity']>0,'call formals');r['formal_names']=[string(atom(z)) for z in arr(n,'static const char *const')];p.need(len(r['formal_names'])==r['arity'],'formal arity');allowed.add(n)
  else:p.need(v[14]=='NULL' and r['callee'] is None,'noncall callee')
  ar={'ENTRY':0,'LOCAL':0,'LITERAL':0,'LET':2,'ADD':2,'SUB':2,'COMPARE':2,'GET':2,'LENGTH':1,'CASE':1}.get(op)
  if ar is not None:p.need(ar==r['arity'],'operation arity')
  if op in ('LET','ANALYSIS'):p.need(all(rows[j]['dest']==r['dest'] for j in r['children'][1:]),'result cell of a part in last place')
  if op=='LET':p.need(rows[r['children'][0]]['dest']!=r['binding'],'let binds its own operand')
  if op=='ANALYSIS':p.need(r['alt']==len(r['arms']) and len(r['arms'])+1<=r['arity']<=len(r['arms'])+2,'analysis arity')
  p.need((r['literal']is not None)==(op=='LITERAL'),'literal identity');rows.append(r)
 p.need(len(rows)==N and N>=2 and rows[0]['op']=='ENTRY' and rows[0]['dest']==0 and rows[0]['definition']==entry and all(r['op']!='ENTRY' for r in rows[1:]),'entry/count')
 written=ints('written');p.need(written[-1:]==[0] and len(written)==nat(iv(15))+1 and all(0<i<N and rows[i]['op']=='LITERAL' for i in written[:-1]) and len(set(written))==len(written),'literal roots')
 if iv(25)=='first':
  first=ints('first');allowed.add('first')
 else:p.need(iv(25)=='NULL','copy table');first=list(range(N))
 p.need(set(tab)==allowed,'extra metadata table')
 roots={}
 for i,r in enumerate(rows[1:],1):
  if r['parent']==0:p.need(r['definition'] not in roots and r['position']==0,'unique root');roots[r['definition']]=i
  else:p.need(i<r['parent']<N and i in rows[r['parent']]['children'],'row coverage')
 p.expect('const image *a1_image(void) {return &program;} A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5;})')
 proto=set()
 while p.v[p.i:p.i+2]==('static','bool'):
  p.expect('static bool');n=p.take();p.need(re.fullmatch('definition_'+D,n) is not None and n not in proto,'prototype');proto.add(n);p.expect('(run *,activation *,size_t,cell *);')
 bodies={};pending=[]
 while p.peek()=='static':
  p.expect('static __attribute__((');p.expect('noinline');top=p.peek()==')'
  p.expect('))' if top else ',unused))');p.expect('m1_status' if top else 'bool');name=p.take();p.need(name not in bodies and (name=='root' if top else name in proto),'body name')
  p.expect('(run *r)' if top else '(run *r,activation *caller,size_t call,cell *pass)');p.expect('{cell frame[');F=nat(p.take());p.expect(']={0};')
  p.expect('activation f={.cells=frame};' if top else 'activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};')
  start=p.i;depth=1
  while depth:
   x=p.take();depth+=(x=='{')-(x=='}')
  bodies[name]=(F,p.v[start:p.i],words[start].line)
 p.need(set(bodies)-{'root'}==proto,'prototype coverage')
 p.expect('m1_status a1_root(run *r) {A1_GUARD(stack_entry,fill();) return root(r);}')
 diagnostics=[]
 for head in ['const char *a1_empty(size_t i,bool read)','const char *a1_full(size_t i)','const char *a1_cell_name(size_t call,size_t i,bool read)','const char *a1_cell_full(size_t call,size_t i)']:p.expect(head);diagnostics.append(p.group('{','}'))
 p.need(not p.peek(),'extra text')
 return dict(rows=rows,roots=roots,bodies=bodies,entry=entry,binder=binder,profile=profile,subject=subject,decl=decl,choices=ch,first=first,written=written[:-1],caps=(T,Snum,Pnum,Q),diagnostics=diagnostics)
def children(x):
 k=x[0]
 if k in ('local','literal'):return []
 if k in ('call','prim'):return x[2]
 if k=='tuple':return x[1]
 if k=='case':return x[3:]
 if k=='case_of':return [x[1],*(a[1] for a in x[3]),*([x[4]] if x[4] is not None else [])]
 return x[1:]
def enc(x):
 if type(x)==list:return b'L'+str(len(x)).encode()+b':'+b''.join(map(enc,x))
 if type(x)==bytes:b=x
 elif type(x) in (str,int):b=str(x).encode()
 else:raise Outside('subject encoding type')
 return b'A'+str(len(b)).encode()+b':'+b
def bind_source(doc,m):
 import hashlib
 pr=doc['program'];defs=pr['definitions'];entry=pr['entry'];names=[entry,*sorted(set(defs)-{entry})];m['ids']=dict(enumerate(names))
 check(set(names)==set(m['roots']) and entry==m['entry'],'source definitions');m['params']={n:len(defs[n]['parameters']) for n in names}
 check(m['binder']==entry+'.'+defs[entry]['parameters'][0],'source entry binder');rows=m['rows'];literals=[];trees=[];target={n:i for i,n in enumerate(defs)}
 for n,d in defs.items():
  if 'rules' in d:raise Outside('rules')
  sites=d['sites'];idx={s:i for i,s in enumerate(sites)};srows={}
  for i,r in enumerate(rows[1:],1):
   if r['definition']==n:srows.setdefault(r['occ'],[]).append(i)
  check(set(srows)==set(sites) and rows[m['roots'][n]]['occ']==d['root'],'source row coverage/root')
  records={};seen=set()
  def visit(s,env):
   x=sites[s];k=x[0];ch=children(x);seen.add(s);item=idx[s];op={'prim':x[1].upper() if k=='prim' else '', 'case_of':'ANALYSIS'}.get(k,k.upper())
   for i in srows[s]:
    r=rows[i];check(r['op']==op and [rows[j]['occ'] for j in r['children']]==ch,'source operation/children')
    if k=='literal':check(r['literal']==x[1],'source literal')
    if k=='call':check(r['callee']==x[1] and len(ch)==len(defs[x[1]]['parameters']) and m['ids'].get(int(r['formals'][8:]))==x[1] and r['formal_names']==[x[1]+'.'+p for p in defs[x[1]]['parameters']],'source call/formals')
    if k=='local':
     check(x[1] in env and len(env[x[1]])==1,'source local scope');kind,site,slot=env[x[1]][0]
     if kind=='param':check(r['binder']==0 and r['binding']==slot,'resolved formal')
     else:
      child=i
      while rows[child]['parent'] and rows[child]['parent'] not in srows[site]:child=rows[child]['parent']
      parent=rows[child]['parent'];check(parent!=0 and r['binder']==parent and rows[child]['position']==(2 if kind=='let' else slot+2),'physical lexical binder')
      check(r['binding']==(rows[parent]['binding'] if kind=='let' else rows[parent]['arms'][slot][1]),'physical binding cell')
    if k=='case':
     cs={a:j for j,(a,b) in enumerate(m['choices'])};check(r['choice']==cs[x[1]] and r['alt']==x[2],'case tags')
    if k=='case_of':
     cs={a:j for j,(a,b) in enumerate(m['choices'])};check(r['choice']==cs[x[2]] and [z[0] for z in r['arms']]==[a[0] for a in x[3]] and [z[2] for z in r['arms']]==[n+'.'+s+'.b'+str(j) for j in range(len(x[3]))] and all(z[1]>=len(d['parameters']) for z in r['arms']),'analysis tags/binder labels')
   if k=='local':
    a,b,c=env[x[1]][0];rec=['local',a,c] if a=='param' else ['local',a,idx[b]]+([c] if a=='arm' else [])
   elif k=='literal':rec=x
   elif k=='call':rec=['call',target[x[1]],list(map(idx.__getitem__,ch))]
   elif k=='case':rec=['case',x[1],x[2],idx[ch[0]]]
   elif k=='case_of':rec=['case_of',idx[x[1]],x[2],[[a,idx[b]] for a,b in x[3]],[] if x[4] is None else [idx[x[4]]]]
   elif k=='prim':rec=[x[1],*map(idx.__getitem__,ch)]
   elif k=='tuple':rec=['tuple',list(map(idx.__getitem__,ch))]
   else:rec=[k,*map(idx.__getitem__,ch)]
   check(s not in records or records[s]==rec,'inconsistent shared site binding');records[s]=rec
   if k=='let':visit(ch[0],env);label=n+'.'+s;visit(ch[1],env|{label:env.get(label,[])+[('let',s,0)]})
   elif k=='case_of':
    visit(ch[0],env)
    for k2,(_,b) in enumerate(x[3]):
     label=n+'.'+s+'.b'+str(k2);visit(b,env|{label:env.get(label,[])+[('arm',s,k2)]})
    if x[4] is not None:visit(x[4],env)
   else:
    for j in dict.fromkeys(ch):visit(j,env)
  visit(d['root'],{n+'.'+p:[('param',None,i)] for i,p in enumerate(d['parameters'])});check(seen==set(sites),'source disconnected')
  trees.append([n,d['parameters'],['root',idx[d['root']]],[[s,records[s]] for s in sites]])
  for s,x in sites.items():
   if x[0]=='literal':literals.append([target[n],idx[s],x[1]])
 dec=doc['declarations'];dec=[list(a) for a in (dec.items() if isinstance(dec,dict) else dec)]
 check([tuple(x) for x in dec]==m['decl'],'source declarations')
 check(m['choices']==[('option',2),('order',3),('truth',2)]+sorted([tuple(x) for x in dec]),'choice table source')
 pool=doc['pool'];closure=set()
 def follow(k):
  if k in closure:return
  closure.add(k);v=pool[k]
  for z in (v[1] if isinstance(v,list) and v[0]=='tuple' else [v[4]] if isinstance(v,list) and v[0]=='case' else []):follow(z)
 for _,_,l in literals:follow(l)
 pp=[]
 for k,v in pool.items():
  if k in closure:pp.append([k,['natural',v] if type(v)==int else ['binary',v[2]] if v[0]=='natural' else v])
 c=doc['context'];check(c['descriptors']['profile']==m['profile'],'source profile')
 rec=['P2-2',enc([c['program'],target[entry],trees]),dec,literals,pp,m['profile'],c['build'],[list(x) for x in c['descriptors'].items()],[c['admission'],c['admission_map']],[list(x) for x in doc['admissions'].items()]]
 check(hashlib.sha256(enc(rec)).hexdigest()==m['subject'],'source digest');return m
def body_check(m):
 rows=m['rows'];names=m['ids'];bodies=m['bodies'];plans={}
 expected_bodies={'root'}|{f'definition_{i}' for i in names if i!=0 or f'definition_{i}' in bodies};check(set(bodies)==expected_bodies,'definition body coverage')
 for name,(F,actual,ln) in bodies.items():
  top=name=='root';f=0 if top else int(name[11:]);owner=names[f];root=m['roots'][owner];n=m['params'][owner];bad='M1_INVALID' if top else 'false'
  own=[i for i,r in enumerate(rows) if r['definition']==owner and i]
  again=set();silent=set()
  def tails(i):
   r=rows[i]
   if r['op'] in ('LET','ANALYSIS'):
    for j in r['children'][1:]:tails(j)
   elif r['op']=='CALL' and r['callee']==owner:again.add(i)
  tails(root)
  for i in again:
   silent.add(i)
   while rows[i]['parent'] and rows[rows[i]['parent']]['op']=='LET' and rows[i]['position']==2:i=rows[i]['parent'];silent.add(i)
  has_branch=any(rows[i]['op']=='ANALYSIS' for i in own);plan=[];out=[]
  def add(s):out.extend(tokens(s))
  def step(a,i):plan.append((a,i));add(f'if(!a1_{a}(r,&f,{i})) goto stop;')
  def release(c):plan.append(('release',c));add(f'if(!a1_release(r,&f,{c},false)) return {bad};')
  if not top and n==0:add('(void)pass;')
  if has_branch:add('int b;')
  if top:step('step',0)
  else:
   for i in range(n):add(f'if(!a1_receive(r,&f,{i},pass+{i})) return false;');plan.append(('receive',i))
   add('a1_close(r,&f);');plan.append(('close',0))
  if again:add('body:');plan.append(('body',0))
  def walk(i):
   r=rows[i];op=r['op'];ch=r['children']
   if op=='LET':
    walk(ch[0]);step('bind',i);walk(ch[1]);
    if ch[1] not in silent:release(r['binding'])
    return
   if op=='ANALYSIS':
    step('enter',i);walk(ch[0]);add(f'b=a1_select(r,&f,{i}); if(b<0) goto stop;');plan.append(('select',i))
    for k,j in enumerate(ch[1:]):
     add('if(b==0) {' if k==0 else f'}} else if(b=={k}) {{');plan.append(('arm',k));walk(j)
     if j not in silent and k<len(r['arms']):release(r['arms'][k][1])
    if len(ch)>1:add('}');plan.append(('join',i))
    return
   if op=='CALL':step('open',i)
   for j in ch:walk(j)
   if i in again:
    step('tail',i);j=i
    while rows[j]['parent']:
     z=rows[rows[j]['parent']]
     if z['op']=='LET':release(z['binding'])
     elif z['op']=='ANALYSIS' and rows[j]['position']-2<len(z['arms']):release(z['arms'][rows[j]['position']-2][1])
     j=rows[j]['parent']
    for j in reversed(range(n)):release(j)
    step('jump',i);add('goto body;');return
   step('step',i)
   if op=='CALL':
    cs=[f'frame[{rows[j]["dest"]}]' for j in ch];spare=int(has_branch);add(f'{{cell pass[{len(cs)+spare}]={{{",".join(cs)}{",{NULL,0,0}" if spare else ""}}};')
    check('definition_'+str(int(r['formals'][8:])) in bodies,'called body')
    for c in cs:add(c+(f'=pass[{len(cs)}];' if spare else '=(cell){0};'))
    add(f'A1_GUARD(stack_call,fill();) if(!definition_{int(r["formals"][8:])}(r,&f,{i},pass)) goto stop;}}');plan.append(('pass',i))
   else:
    for j in reversed(ch):release(rows[j]['dest'])
  walk(root)
  if root not in silent:
   step('move' if top else 'return',rows[root]['dest'])
   for j in reversed(range(n)):release(j)
   if top:add('if(!a1_project(r)) {if(r->transport_stop || r->resource) goto stop;return M1_INVALID;} if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;');plan.extend([('project',0),('release_projection',0)])
   add('return M1_DONE;' if top else 'return true;');plan.append(('finish',0))
  add(f'stop: if(r->fault) return {bad}; for(size_t i={F};i-->0;) if(!a1_release(r,&f,i,true)) return {bad}; a1_abandon(r,&f);')
  add('if(r->transport_stop || r->resource) {if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID;return M1_INCOMPLETE;} return a1_project(r)?M1_DONE:M1_INCOMPLETE;}' if top else 'return false;}')
  if tuple(out)!=actual:
   i=next((i for i,(a,b) in enumerate(zip(out,actual)) if a!=b),min(len(out),len(actual)));raise Reject(f'line {ln}: body {name} token {i} expected {out[i:i+1]}')
  plans[name]=plan
 def match_diag(x,kind,cell):
  p=0
  def expect(s):
   nonlocal p;t=tokens(s);check(x[p:p+len(t)]==t,'diagnostic syntax');p+=len(t)
  def word():
   nonlocal p;check(p<len(x),'diagnostic EOF');z=x[p];p+=1;return z
  def ret():
   expect('return read?' if kind=='empty' else 'return');a=string(word());check(a.startswith('empty read source ' if kind=='empty' else 'full destination '),'diagnostic string')
   if kind=='empty':expect(':');check(string(word()).startswith('empty '),'empty diagnostic')
   expect(';')
  def cases():
   seen=set()
   while x[p:p+2]==('if','('):
    expect('if(i==');j=nat(word());check(j not in seen,'duplicate diagnostic cell');seen.add(j);expect(')');ret()
  expect('{')
  if cell:
   expect(f'if(i==SIZE_MAX) return a1_{kind}(i'+(',read' if kind=='empty' else '')+'); switch(call){')
   seen=set()
   while p<len(x) and x[p]=='case':
    while x[p:p+1]==('case',):expect('case');j=nat(word());check(j not in seen and j<len(rows) and rows[j]['op']=='CALL','diagnostic call');seen.add(j);expect(':')
    cases();expect('break;')
   expect(f'}} return a1_{kind}(i'+(',read' if kind=='empty' else '')+');')
  else:cases();ret()
  expect('}');check(p==len(x),'extra diagnostic tokens')
 for x,k,cell in zip(m['diagnostics'],('empty','full','empty','full'),(0,0,1,1)):match_diag(x,k,cell)
 m['plans']=plans;return m
def read_text(raw,doc):return body_check(bind_source(doc,parse(raw)))
def check_caps(m,d):
 rows=m['rows'];first={};by={}
 for i,r in enumerate(rows):first.setdefault(r['site'],i);by.setdefault((r['definition'],r['occ']),i)
 check(m['first']==[first[r['site']] for r in rows],'canonical FIRST mapping')
 expected=[by[n,s] for n,df in d['program']['definitions'].items() for s,v in df['sites'].items() if v[0]=='literal']
 check(m['written']==expected,'ordered literal first roots')
 names=m['ids'];weights={};edges={}
 for i,n in names.items():
  b='root' if i==0 else 'definition_'+str(i);F=m['bodies'][b][0];own=[r for r in rows if r['definition']==n];used=[m['params'][n]-1]+[z for r in own for z in [r['dest'],r['binding'],*[c for _,c,_ in r['arms']]]]
  check(F==max(used)+1 and 24*F<4000,'canonical frame length')
  if i==0 and 'definition_0' in m['bodies']:check(m['bodies']['definition_0'][0]==F,'wrapper frame length')
  targets=set()
  def walk(j,last):
   r=rows[j];op=r['op'];ch=r['children'];g=[walk(k,last and op in ('LET','ANALYSIS') and p>0) for p,k in enumerate(ch)]
   s=max((a for a,b,c in g),default=0);p=max((b for a,b,c in g),default=0);q=max((c+int(op=='ANALYSIS' and z==0) for z,(a,b,c) in enumerate(g)),default=0)
   if op=='CALL':
    s+=1;p+=len(ch)
    if not(last and r['callee']==n):targets.add(r['callee'])
   return s,p,q
  weights[n]=(F,*walk(m['roots'][n],True));edges[n]=targets
 chain=weights.copy()
 for _ in range(63):
  nxt={n:tuple(w+max((chain[g][j] for g in edges[n]),default=0) for j,w in enumerate(ww)) for n,ww in weights.items()}
  if nxt==chain:break
  chain=nxt
 T,S,P,Q=chain[m['entry']];check(m['caps']==(T+1,S,P,Q),'canonical table capacities')
 return m
class Unknown(ValueError):pass
class Cut(Exception):pass
def bits(x):return max(1,x.bit_length())
def width(x):return bits(x) if type(x)==int else 1
def is_tuple(x):return type(x)==tuple and x[0]=='t'
def is_case(x):return type(x)==tuple and x[0]=='c'
def render(x):
 if type(x)==int:return str(x)
 if is_tuple(x):return '⟨'+','.join(map(render,x[1]))+'⟩'
 if is_case(x):return x[1]+'.'+str(x[2])+'('+render(x[3])+')'
 raise Unknown('value')
def pub(x):return x if type(x)==int else render(x)
EMPTY=('t',());NONE=('c','option',0,EMPTY)
def resolve(pool,label,seen=()):
 if label in seen:raise Unknown('cyclic pool')
 v=pool[label]
 if type(v)==int:return v
 if v[0]=='natural':return int(v[2][::-1],2)
 if v[0]=='tuple':return 't',tuple(resolve(pool,z,seen+(label,)) for z in v[1])
 if v[0]=='case' and v[3]<2**64:return 'c',v[1],v[3],resolve(pool,v[4],seen+(label,))
 raise Unknown('pool')
def op_value(op,vs,r,choices):
 h=list(map(width,vs));s=sum(h)
 if op=='TUPLE':return ('t',tuple(vs)),(s+len(vs)+1,len(vs)+1)
 if op=='CASE':return ('c',choices[r['choice']][0],r['alt'],vs[0]),(s+2,2)
 if op=='LENGTH':
  if is_tuple(vs[0]):j=len(vs[0][1]);return j,(1+bits(j),bits(j))
  return NONE,(s+1,0)
 if op=='GET':
  if is_tuple(vs[0]) and type(vs[1])==int and 0<=vs[1]<len(vs[0][1]):return vs[0][1][vs[1]],(2+bits(vs[1]),0)
  return NONE,(s+1,0)
 if op in ('ADD','SUB','COMPARE'):
  x,y=vs
  if type(x)!=int or type(y)!=int:return NONE,(s+1,0)
  a,b=h;m=max(h);p=bits(2*(a+b+2))
  if op=='ADD':z=x+y;return z,(a+b+3*(m+1)+4*p,bits(z))
  if op=='SUB':z=max(0,x-y);return z,(a+b+a+4*p+2*(m+1),bits(z))
  return ('c','order',(x>y)-(x<y)+1,EMPTY),(a+b+4+4*p+(2*m if a==b else 0),2)
 raise Unknown('operation '+op)
class Unsupported(ValueError):pass
def site(r):return dict(definition=r['definition'],occurrence=r['occ'],site=r['site'])
def header(v,choices):
 if type(v)==int:return {'kind':'natural'}
 if is_tuple(v):return dict(kind='tuple',arity=len(v[1]))
 if is_case(v):return dict(kind='case',choice=v[1],count=dict(choices)[v[1]],alternative=v[2])
 raise Unsupported('header')
def canon(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
class Printer:
 def __init__(self,machine):
  self.ma=machine;self.d=machine.d;self.m=machine.m;self.rows=machine.rows;self.lines=[];self.pending=None;self.lookup={r['site']:r for r in self.rows};self.base=dict(batch=self.d['batch'],start=self.d['start']);self.choices=self.m['choices'];self.ctx=dict(self.d['context']);self.ctx.update(offered=self.d['offered'],selection=self.d['selection'],choices=dict(self.choices),entry=self.m['entry'],grant=self.d['grant'],admitted_input=self.ma.heap.blocks[self.ma.pool[self.ma.input_label]]['name'])
  if any(x['name']==['canonical','natural-zero'] for x in self.ma.heap.blocks.values()):self.ctx['canonical_zero']=['canonical','natural-zero']
  if self.m['profile']=='a3b-pair':self.ctx['meaning_manifest']={'head_coverage':{},'possible_effects':[]}
 def paid(self,p):
  n,a,s,v=p;return dict(**site(self.lookup[s]),activation=a,commit_ordinal=n,visit=v)
 def snap(self,t):x=self.ma.heap.get(t);b=self.ma.heap.blocks[x['block']];return dict(ref=copy.deepcopy(b['name']),value=b['value'],paid=x['paid'],role=x['role'],bound=x['bound'],origin=x['origin'],act=x['act'])
 def operand(self,t,pos,child=None,ready=False):
  z=self.snap(t);a={'position':pos,'reference':z['ref']}
  if child is not None:a['site']=site(self.rows[child])
  if z['origin'] is not None and z['paid'] is not None:a['origin']=self.origin(z)
  if 'origin' not in a or ready:a['paid_event']=self.paid(z['paid'])
  return a
 def origin(self,z):
  if z['origin'] is not None and z['paid'] is not None:
   fid,j,v,p=z['origin'];return dict(**site(self.rows[j]),visit=v,activation=z['act'],origin='Q-CaseNone')
  return self.paid(z['paid'])
 def contribution(self,t,j):z=self.snap(t);return dict(access='argument-contribution',phase='OperandObtained',position=j,reference=z['ref'],contribution=width(z['value']))
 def pending_frames(self,f,i):
  # Ancestor paths reconstruct pending arguments of suspended callers.
  args=[];prims=[];cons=[]
  for k,fr in enumerate(self.ma.frames):
   j=i if fr is f else self.ma.frames[k+1]['call'][0]
   chain=[]
   while self.rows[j]['parent']:
    child=j;j=self.rows[j]['parent'];p=self.rows[j];pos=self.rows[child]['position']
    if p['op'] not in ('CALL','ADD','SUB','COMPARE','GET','LENGTH','TUPLE','CASE'):continue
    completed=[];reads=[]
    for z,c in enumerate(p['children'][:pos-1],1):
     t=fr['cells'][self.rows[c]['dest']];completed.append(self.operand(t,z,None if p['op']=='CALL' else c));reads.append(self.contribution(t,z))
    d=dict(**site(p),activation=fr['act'],position=pos,child=self.rows[child]['occ'],completed=completed)
    if p['op']=='CALL':d['target']=p['callee'];kind='call'
    elif p['op'] in ('TUPLE','CASE'):d['event']=p['op'].lower();d['contribution_reads']=reads;kind='cons'
    else:d['event']=p['op'].lower();kind='prim'
    chain.append((kind,d))
   for kind,d in reversed(chain):{'call':args,'cons':cons,'prim':prims}[kind].append(d)
  out={'pending_arguments':args}
  if prims:out['pending_primitives']=prims
  if cons:out['pending_construction']=cons
  return out
 def begin(self,f,i,price,args):
  r=self.rows[i];op=r['op'];m=self.ma;vs=[self.snap(t) for t in args];v=m.visits[m.m['first'][i]]+1;before=[g-s for g,s in zip(m.grant,m.spent)];ordinal=m.prefix+1;act=None if op=='ENTRY' else f['act'];source={}
  if op=='ENTRY':source=dict(binder=m.m['binder'],handle=self.d['offered'][0],reference=self.ctx['admitted_input'])
  elif op=='LITERAL':source=dict(literal=r['literal'],reference=m.heap.blocks[m.pool[r['literal']]]['name'])
  elif op=='LOCAL':
   z=self.snap(f['cells'][r['binding']]);n=r['definition']
   if z['role']=='parameter':
    params=self.d['program']['definitions'][n]['parameters'];source=dict(binder=n+'.'+params[r['binding']],bound_by_commit=z['bound'],reference=z['ref'])
   elif z['role']=='let':
    ls=self.rows[r['binder']];source=dict(binder=ls['site'],let_site=site(ls),activation=f['act'],bound_at_prefix=z['bound'],reference=z['ref'])
    if z['origin'] is not None:source['initializer_origin']=self.origin(z)
    else:source['initializer_paid_event']=self.paid(z['paid'])
   elif z['role']=='branch':
    x=m.heap.get(f['cells'][r['binding']]);source=copy.deepcopy(x['branch_binding'])
   else:raise Unsupported('local role '+z['role'])
  elif op=='CALL':source=dict(target=r['callee'],child_sites=[self.rows[c]['occ'] for c in r['children']],formals=r['formal_names'])
  else:
   source['operands']=[self.operand(t,j,c) for j,(t,c) in enumerate(zip(args,r['children']),1)]
   if op=='CASE':nm,count=self.choices[r['choice']];source.update(choice=nm,count=count,alternative=r['alt'])
  line=dict(**self.base,kind='private-event',start_context=self.ctx,**site(r),visit=v,activation=act,event=op.lower(),source=source,initial=list(m.grant),balances_before=before,held_account=[],request_prefix=[],trail_prefix=[],outstanding=[0,0],committed_prefix_before=m.prefix,**self.pending_frames(f,i))
  self.pending=(line,f,i,price,vs,args,ordinal)
 def finish(self,block=None,stop=None):
  line,f,i,price,vs,args,ordinal=self.pending;self.pending=None;r=self.rows[i];op=r['op'];ma=self.ma;w,c=price;W,C=line['balances_before'];a=[width(z['value']) for z in vs];refs=[z['ref'] for z in vs];natural=op in ('ADD','SUB','COMPARE') and all(type(z['value'])==int for z in vs);measured=natural and op in ('ADD','SUB');pair=op in ('TUPLE','CASE') or natural and op=='COMPARE' or op=='LENGTH' and is_tuple(vs[0]['value']);choice=dict(self.choices);req=[w,c];deficits=[max(0,w-W),max(0,c-C)];q=dict(phase='Quote',requested=[w,None] if measured else req);fr=[q];held=[];released=[];consumed=[];primitive=None;phase='Commit';terminal={};host=stop in ('before-quote','hold','commit');axis=stop if stop in ('work','construction') else None
  if op=='CALL':q['prepayment']=[self.operand(t,j,ready=True) for j,t in enumerate(args,1)]
  if op in ('TUPLE','CASE'):q.update(arity=len(args),contribution_reads=[self.contribution(t,j) for j,t in enumerate(args,1)])
  if op in ('ADD','SUB','COMPARE','GET','LENGTH'):
   headers=[]
   for j,z in enumerate(vs,1):
    h=header(z['value'],self.choices);d=dict(access='operand-header',phase='Quote',position=j,reference=z['ref'],contribution=width(z['value']),kind=h['kind'])
    if type(z['value'])==int:d['width']=width(z['value'])
    if op=='LENGTH' and is_tuple(z['value']):d['arity']=len(z['value'][1])
    headers.append(d)
   q['operand_headers']=headers
  if op in ('ADD','SUB','COMPARE'):
   primitive=dict(position_check='unreached',result_source='unreached',route='unreached')
   if natural:
    x,y=a;m=max(a);p=bits(2*(x+y+2));T=4*p
    if op in ('ADD','SUB'):q['natural_'+op.lower()+'_price']=dict(left_width=x,right_width=y,m=m,p=p,T=T,R=m+1 if op=='ADD' else x,work=w)
    else:q['b8_price']=dict(route='natural-compare',a=x,b=y,m=m,p=p,alpha=x+y,R=3,T=T,gamma=1+2*m if x==y else 1)
   else:q['b8_price' if op=='COMPARE' else 'wrong_kind_'+op.lower()+'_price']=dict(route='wrong-kind',contributions=a,alpha=sum(a),R=0,T=0,gamma=1)
  if stop=='before-quote':req=deficits=None;fr=[];primitive=None;phase='HostStop';line.setdefault('pending_primitives',[]);line['pending_loops']=[]
  else:
   check=dict(phase='PairCheck',work_affordable=w<=W,construction_affordable=c<=C) if pair else dict(phase='WorkCheck',affordable=w<=W);fr.append(check)
   if axis=='work':
    phase=check['phase']
    if measured:
     left,right=a;M=max(a)
     if op=='ADD':S=[left+1] if left==right and left>=2 else [M,M+1];kind='set'
     elif left<right:S=[1];kind='interval'
     elif left==right:S=list(range(1,max(1,left-1)+1));kind='interval'
     elif left==right+1:S=list(range(1,left+1));kind='interval'
     else:S=[left-1,left];kind='set'
     D=sorted(set(max(0,x-C) for x in S));form=lambda v:dict(kind='set',members=v) if kind=='set' else dict(kind='interval',lower=v[0],upper=v[-1]);req=[w,S[0] if len(S)==1 else None];deficits=[w-W,D[0] if len(D)==1 else None]
     check.update(size_pass='unreached',width_evidence=dict(classification='sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined',minimum=D[0],exact_width=req[1],exact_deficit=deficits[1],possible_widths=form(S),deficit_image=form(D),symbolic_deficit=dict(**site(r),visit=line['visit'],C=C,operands=refs,profile=self.m['profile'],price_row=op.lower(),expression='max(0,bits(left+right)-C)' if op=='ADD' else 'max(0,bits(max(left-right,0))-C)')))
   elif axis=='construction' and not measured:phase=check['phase']
   else:
    if measured:
     held.append([w,0]);fr.append(dict(phase='WorkHold',pair=[w,0],unreserved=[W-w,C]));reads=[]
     for k in range(max(a)):
      for j,z in enumerate(vs,1):
       if k<a[j-1]:reads.append(dict(position=j,index=k,digit=(z['value']>>k)&1,reference=z['ref']))
     fr.append(dict(phase='SizePass',construction=c,digit_reads=reads))
    if axis=='construction':phase='ConstructionCheck';fr.extend([dict(phase=phase,affordable=False,deficit=c-C),dict(phase='Release',pair=[w,0])]);released.append([w,0])
    else:
     full=dict(phase='FullHold',pair=req,unreserved=[W-w,C-c]);held.append(req)
     if measured:full['replaces']=[w,0]
     fr.append(full)
     if stop!='hold' and op=='GET' and is_tuple(vs[0]['value']) and type(vs[1]['value'])==int:
      ar=len(vs[0]['value'][1]);idx=vs[1]['value'];access=[]
      if ar>0 and bits(idx)<=bits(ar):access=[dict(access='index-value',phase='PositionCheck',position=2,reference=refs[1],value=idx)]
      fr.append(dict(phase='PositionCheck',arity=ar,tuple=refs[0],index=refs[1],in_range=idx<ar,accesses=access))
     if stop=='hold':phase='HostStop';fr.extend([dict(phase='HostStop',after='hold',cause=ma.schedule['cause'],outstanding=req),dict(phase='Release',pair=req)]);released.append(req)
     else:
      if op in ('ENTRY','CALL'):
       target=r['definition'] if op=='ENTRY' else r['callee'];params=[target+'.'+p for p in self.d['program']['definitions'][target]['parameters']];ar=[self.ctx['admitted_input']] if op=='ENTRY' else refs;stage=dict(activation=ma.activation,definition=target,bindings=[dict(binder=p,bound_by_commit=ordinal,reference=ref) for p,ref in zip(params,ar)])
      else:
       B=ma.heap.blocks[block];ref=B['name'];val=B['value'];slots=[ma.heap.blocks[s]['name'] for s in B['slots']]
       if op in ('LITERAL','LOCAL'):stage=dict(reference=ref)
       elif op in ('TUPLE','CASE'):stage=dict(header=header(val,self.choices),slots=slots,reference=ref)
       elif measured:
        stage=dict(natural=val,width=bits(val),binary_digits=bin(val)[2:],reference=ref,accesses=[dict(access='natural-payload',phase='Stage',position=j,reference=x) for j,x in enumerate(refs,1)]);primitive.update(route='natural-'+op.lower(),result_source=dict(kind='constructed-sum' if op=='ADD' else 'constructed-difference',reference=ref))
       elif op=='COMPARE' and natural:
        x,y=a;dr=[];diff=None;ow=dict(method='width',widths=a,digit_reads=[])
        if x==y:
         for k in range(x-1,-1,-1):
          ds=[(z['value']>>k)&1 for z in vs];dr.extend(dict(position=j,index=k,digit=d,reference=refs[j-1],sweep='compare') for j,d in enumerate(ds,1))
          if ds[0]!=ds[1]:diff=k;break
         ow=dict(method='digits',first_difference=diff,digit_reads=dr)
        stage=dict(header=header(val,self.choices),slots=slots,reference=ref,construction=2,payload_source=dict(kind='admitted-empty-tuple',reference=slots[0]),order_witness=ow);primitive=dict(route='natural-compare',result_source=dict(kind='order-case',reference=ref))
       elif op in ('ADD','SUB','COMPARE'):
        stage=dict(construction=0,reference=ref);primitive.update(route='wrong-kind',result_source=dict(kind='admitted-none',reference=ref))
       elif op=='LENGTH':
        if is_tuple(vs[0]['value']):stage=dict(route='tuple',result_source=dict(kind='arity',reference=ref),arity=val,width=bits(val),reference=ref,accesses=[])
        else:stage=dict(route='wrong-kind',result_source=dict(kind='admitted-none',reference=ref),reference=ref,accesses=[])
       elif op=='GET':
        z,j=vs[0]['value'],vs[1]['value'];inside=is_tuple(z) and type(j)==int and j<len(z[1]);route='in-range' if inside else 'out-of-range' if is_tuple(z) and type(j)==int else 'wrong-kind';stage=dict(route=route,result_source=dict(kind='field-slot' if inside else 'admitted-none',reference=ref),reference=ref,accesses=[dict(access='field-slot',phase='Stage',position=1,index=j,reference=refs[0],obtained_reference=ref)] if inside else [])
       else:raise Unsupported('stage '+op)
      pe=self.paid(ma.last_paid);fr.extend([dict(phase='Stage',**stage),dict(phase='Commit',debit=req,paid_event=pe,publication=stage)]);terminal['commit']=pe;consumed.append(req)
  if stop=='hold' and measured:primitive['route']='natural-'+op.lower()
  if primitive is not None:line['primitive']=primitive
  if axis:terminal['stop']=dict(**site(r),visit=line['visit'],axis=axis,phase=phase,limiting_scope=self.d['context']['scope'])
  if host:
   h=dict(**site(r),visit=line['visit'],phase='HostStop',after=stop,cause=ma.schedule['cause'],committed_prefix=ma.prefix,committed_pair=ma.spent.copy(),outstanding_at_stop=req if stop=='hold' else [0,0]);
   if stop!='before-quote':h['scheduled_stage']='after_full_hold' if stop=='hold' else 'after_commit'
   terminal['stop']=h
  real_paid='commit'in terminal;line.update(requested=req,deficits=deficits,settled=[g-s for g,s in zip(ma.grant,ma.spent)],attempted_debit=req if real_paid else None,debit_attempted=real_paid,event_debit=req if real_paid else [0,0],latest_debit=list(ma.latest),committed_prefix_after=ma.prefix,committed_pair=ma.spent.copy(),fragments=fr,holds_reached=held,holds_released=released,holds_consumed=consumed,phase=phase,terminal=terminal);self.lines.append(line)
 def structure(self,f,i,transition,**kw):
  r=self.rows[i];self.lines.append(dict(**self.base,kind='private-structure',start_context=self.ctx,transition=transition,available=[g-s for g,s in zip(self.ma.grant,self.ma.spent)],committed_prefix=self.ma.prefix,activation=f['act'],**site(r),**kw))
 def render(self,obs,end,sample):
  ma=self.ma;proj=dict(later_readable_state={},public_actions=[]);proj[end[0]]=end[1] if end[0]=='result' else {'axis':end[1]} if end[0]=='stop' else end[1]
  if end[0]=='host':proj.pop('host',None);proj['stop']={'cause':end[1]}
  if obs=='linked-exact':proj.update(selected_debit=list(sample[0]),available=list(sample[1]))
  last=dict(**self.base,kind='public-projection',observer=obs,private_projection_accesses=[dict(x,observer=obs) for x in ma.accesses],projection=proj)
  lines=[canon(dict(x,observer=obs)) for x in self.lines]+[canon(last)]
  if max(map(len,lines))>MAX_LINE:raise Unknown('a line near the runtime limit of 4,000,000 bytes')
  return b''.join(lines)
MAX=2**62-1;MAX_LINE=3_000_000
class Heap:
 def __init__(self,capacity):
  self.capacity=capacity;self.blocks={};self.tickets={};self.nextticket=0;self.next=0;self.formed=0
 def alloc(self,value,slots=(),pool=False,name=None):
  self.next+=1;b=self.next
  if not pool:self.formed+=1;name=['formed',self.formed]
  self.blocks[b]=dict(value=value,slots=tuple(slots),name=name)
  return b
 def new(self,b,holder,meta):
  if len(self.tickets)>=self.capacity:raise Unknown('ticket stage capacity')
  self.nextticket+=1;self.tickets[self.nextticket]=dict(block=b,holder=holder,**meta)
  return self.nextticket
 def get(self,t):return self.tickets[t]
 def move(self,t,src,dst):
  x=self.get(t)
  if x['holder']!=src:raise Unknown('ticket holder/source mismatch')
  x['holder']=dst
 def drop(self,t,holder):
  x=self.get(t)
  if x['holder']!=holder:raise Unknown('retire wrong holder')
  del self.tickets[t]
 def value(self,t):return self.blocks[self.get(t)['block']]['value']
 def check(self,holders):
  if len(holders)!=len(self.tickets) or len(set(holders.values()))!=len(holders):raise Unknown('ticket-owner bijection')
  for holder,t in holders.items():
   x=self.get(t);check(x['holder']==holder and x['block'] in self.blocks,'ticket holder or block invariant')
class Machine:
 def __init__(self,m,d,limit):
  self.m=m;self.d=d;self.rows=m['rows'];self.heap=Heap(m['caps'][0]);self.grant=(d['grant']['W'],d['grant']['C']);self.spent=[0,0];self.last_paid=None;self.visits=collections.Counter();self.frames=[];self.transit={};self.proj=None;self.accesses=[];self.limit=limit;self.steps=0;self.axis=None;self.sample=None;self.activation=0;self.frameid=0;self.nextpass=0;self.sets=[];self.subjects=[];self.pool={};self.latest=(0,0);self.prefix=0
  self.schedule=d['context']['schedule'];self.host=None;self.pending_after=False
  if len(d['offered'])!=1:raise Unknown('unary offered')
  self.input_label=d['admissions'][d['offered'][0]];self.sel=d.get('selection')
  def seed(k):
   if k in self.pool:return self.pool[k]
   v=d['pool'][k];slots=[]
   if type(v)==list and v[0]=='tuple':slots=[seed(x) for x in v[1]]
   elif type(v)==list and v[0]=='case':slots=[seed(v[4])]
   val=resolve(d['pool'],k);name=['canonical','natural-zero'] if val==0 else k
   b=self.heap.alloc(val,slots,True,name);self.pool[k]=b;return b
  roots={self.input_label,*d['builtin_pool'],*[r['literal'] for r in self.rows if r['literal'] is not None]}
  roots|={k for k,v in d['pool'].items() if type(v)==int or type(v)==list and v[0]=='natural'}
  for k in d['pool']:
   if k in roots:seed(k)
  self.empty=next((b for b,x in self.heap.blocks.items() if x['value']==EMPTY),None)
  if self.empty is None:self.empty=self.heap.alloc(EMPTY,(),True,['builtin','empty-tuple'])
  self.none=next((b for b,x in self.heap.blocks.items() if x['value']==NONE),None)
  if self.none is None:self.none=self.heap.alloc(NONE,(self.empty,),True,['builtin','none'])
  self.printer=Printer(self)
 def holder(self,f,c):return ('frame',f['id'],c)
 def nexttransit(self):self.nextpass+=1;return ('transit',self.nextpass)
 def inv(self):
  self.steps+=1
  if self.steps>self.limit:raise Unknown('instruction budget')
  owners={self.holder(f,c):t for f in self.frames for c,t in f['cells'].items()};owners.update(self.transit)
  if self.proj is not None:owners['projection']=self.proj
  self.heap.check(owners)
  for f in self.frames:
   for c,t in f['cells'].items():
    x=self.heap.get(t)
    if not 0<=c<f['F'] or x['act']!=f['act']:raise Unknown('frame holder/activation')
  T,S,P,Q=self.m['caps'];p=sum(len(a['positions']) for a in self.sets);q=len(self.subjects)
  if len(self.heap.tickets)>T or len(self.sets)>S or p>P or q>Q:raise Unknown('dynamic table capacity')
  if any(not 0<=a<=min(g,MAX) for a,g in zip(self.spent,self.grant)):raise Unknown('meter envelope')
  if self.activation>MAX or self.prefix>MAX or self.heap.formed>self.prefix or any(v>MAX for v in self.visits.values()):raise Unknown('counter range')
  for a in self.sets:
   if any(v is not None and not 0<v[0]<=self.prefix for v in a['positions']):raise Unknown('producer ordinal range')
 def reach(self,i):
  fr=self.m['first'][i];self.visits[fr]+=1;v=self.visits[fr];return v
 def land(self,f,i,paid):
  j=i
  while self.rows[j]['parent']:
   a=self.rows[j];p=a['parent'];r=self.rows[p]
   if r['op']=='CALL':
    s=next((s for s in reversed(self.sets) if s['owner']==f['id'] and s['row']==p),None)
    if s is None:raise Unknown('no waiting producer set')
    s['positions'][a['position']-1]=paid;return
   if r['op']=='ANALYSIS' or r['op']=='LET' and a['position']==2:j=p
   else:return
 def pay(self,f,i,price,args=()):
  self.printer.begin(f,i,price,args)
  r=self.rows[i];v=self.reach(i);op=r['op'];location=r['site'];act=f['act'] if op!='ENTRY' else 1;ordinal=self.prefix+1;paid=(ordinal,act,location,v)
  hit=isinstance(self.schedule,dict) and self.schedule['selection']==[r['definition'],r['occ'],v];after=self.schedule['after'] if hit else None
  if after=='before-quote':self.host=self.schedule['cause'];self.printer.finish(stop=after);raise Cut
  if op=='CALL':
   if not self.sets:raise Unknown('missing call set')
   s=self.sets[-1]
   if s['owner']!=f['id'] or s['row']!=i or len(args)!=len(s['positions']) or len(set(args))!=len(args):raise Unknown('call set identity')
   for t,e in zip(args,s['positions']):
    x=self.heap.get(t)
    if x['assigned'] or x['paid']!=e or e is None or e[0]<=0:raise Unknown('argument producer/assignment')
    x['assigned']=True
  axis='work' if self.spent[0]+price[0]>self.grant[0] else 'construction' if self.spent[1]+price[1]>self.grant[1] else None
  if axis:self.axis=axis;self.printer.finish(stop=axis);raise Cut
  if after=='hold':self.host=self.schedule['cause'];self.printer.finish(stop='hold');raise Cut
  if op=='CALL' and not self.current_tail and len(self.frames)>=64:raise Unknown('physical depth guard before commit')
  self.pending_after=after=='commit'
  self.prefix=ordinal;self.spent=[a+b for a,b in zip(self.spent,price)];self.latest=price;self.last_paid=paid
  if self.sel==[r['definition'],r['occ'],v]:self.sample=(price,tuple(g-s for s,g in zip(self.spent,self.grant)))
  if op in ('CALL','ENTRY'):self.activation+=1
  self.land(f,i,paid);return paid
 def meta(self,f,paid,role='temporary',origin=None,bound=0,assigned=False):return dict(act=f['act'],paid=paid,role=role,origin=origin,bound=bound,assigned=assigned,payer=None)
 def analysis_line(self,f,i,q,t,k):
  r=self.rows[i];pr=self.printer;z=pr.snap(t);ref=z['ref'];v=z['value'];_,_,visit,prefix=q;origin=pr.origin(z);access=[dict(access='subject-header',phase='AnalysisSelection',reference=ref)]
  if k is None:sel=dict(kind='Q-CaseNone',reference=self.heap.blocks[self.none]['name'])
  elif k<len(r['arms']):
   _,c,binder=r['arms'][k];bt=f['cells'][c];br=self.heap.blocks[self.heap.get(bt)['block']]['name'];binding=dict(binder=binder,reference=br,activation=f['act'],analysis_site=site(r),analysis_visit=visit,branch_position=k,bound_at_prefix=self.prefix,subject_reference=ref,subject_origin=origin);self.heap.get(bt)['branch_binding']=binding;access.append(dict(access='payload-reference',phase='AnalysisSelection',reference=ref,obtained_reference=br));sel=dict(kind='branch',position=k,binding=binding,body=site(self.rows[r['children'][k+1]]))
  else:sel=dict(kind='else',body=site(self.rows[r['children'][k+1]]))
  pr.structure(f,i,'analysis-select',visit=visit,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=prefix,accesses=access,selection=sel,subject_header=header(v,self.m['choices']),subject_origin=origin,subject_reference=ref)
 def run_body(self,name,incoming=(),call_witness=None):
  if len(self.frames)>=64:raise Unknown('physical depth guard')
  self.frameid+=1;F=self.m['bodies'][name][0];top=name=='root';f=dict(id=self.frameid,act=0 if top else self.activation,F=F,cells={},call=call_witness);self.frames.append(f);cells=f['cells'];plan=self.m['plans'][name];pc=0;pending=None;ret=None;last=[];body_start=next((i for i,(a,_) in enumerate(plan) if a=='body'),0);branches={};stack=[]
  for k,(a,i) in enumerate(plan):
   if a=='select' and self.rows[i]['arity']>1:stack.append([k,i,[]])
   elif a=='arm':stack[-1][2].append(k)
   elif a=='join':sel,ri,ar=stack.pop();branches[sel]=(ar,k)
  if stack:raise Unknown('branch plan')
  def at(c):
   if c not in cells:raise Unknown('empty cell')
   return cells[c]
  def take(c):return cells.pop(c),self.holder(f,c)
  def put(c,t,source):
   if c in cells or not 0<=c<F:raise Unknown('destination range/occupied')
   self.heap.move(t,source,self.holder(f,c));cells[c]=t
  def new(c,b,meta):
   if c in cells or not 0<=c<F:raise Unknown('fresh destination occupied/range')
   cells[c]=self.heap.new(b,self.holder(f,c),meta)
  def transfer(c):
   t,src=take(c);dst=self.nexttransit();self.heap.move(t,src,dst);self.transit[dst]=t;return dst,t
  def receive(c,z,activation):
   dst,t=z;self.transit.pop(dst);x=self.heap.get(t);x['payer']=x['act'];x['act']=activation;x['bound']=self.prefix;x['role']='parameter';put(c,t,dst)
  self.inv()
  while pc<len(plan):
   a,i=plan[pc];pc+=1;r=self.rows[i] if 0<=i<len(self.rows) else None
   if a=='open':self.sets.append(dict(owner=f['id'],row=i,positions=[None]*r['arity']))
   elif a=='receive':receive(i,incoming[i],f['act'])
   elif a=='close':
    if any(z in self.transit for z,t in incoming) or not self.sets or self.sets[-1]['row']!=call_witness[0]:raise Unknown('close transit/set')
    self.sets.pop()
   elif a=='enter':
    sv=self.reach(i);self.subjects.append((f['id'],i,sv,self.prefix));self.printer.structure(f,i,'analysis-enter',visit=sv,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=self.prefix)
   elif a=='body':pass
   elif a in ('step','tail'):
    op=r['op'];ch=r['children'];args=[at(self.rows[j]['dest']) for j in ch];vs=[self.heap.value(t) for t in args];dst=r['dest'];b=None
    if op=='ENTRY':b=self.pool[self.input_label];price=(1,0)
    elif op=='LOCAL':b=self.heap.get(at(r['binding']))['block'];price=(1,0)
    elif op=='LITERAL':b=self.pool[r['literal']];price=(1,0)
    elif op=='CALL':price=(1,0)
    else:v,price=op_value(op,vs,r,self.m['choices'])
    self.current_tail=a=='tail';paid=self.pay(f,i,price,args)
    if op=='ENTRY':f['act']=self.activation
    if op!='CALL':
     if b is None:
      if op=='GET' and is_tuple(vs[0]) and type(vs[1])==int and 0<=vs[1]<len(vs[0][1]):b=self.heap.blocks[self.heap.get(args[0])['block']]['slots'][vs[1]]
      elif price[1]==0:b=self.none
      else:
       slots=[self.heap.get(t)['block'] for t in args] if op in ('TUPLE','CASE') else [self.empty] if op=='COMPARE' else []
       b=self.heap.alloc(v,slots)
     new(dst,b,self.meta(f,paid,'parameter' if op=='ENTRY' else 'temporary',bound=self.prefix if op=='ENTRY' else 0));self.printer.finish(b,stop='commit' if self.pending_after else None)
    else:
     self.printer.finish(stop='commit' if self.pending_after else None)
     if a=='tail' and not self.pending_after:pending=[transfer(self.rows[j]['dest']) for j in ch];reserved=self.activation
    if self.pending_after:self.host=self.schedule['cause'];raise Cut
   elif a=='pass':
    witness=self.last_paid;ts=[transfer(self.rows[j]['dest']) for j in r['children']];self.inv();retz=self.run_body('definition_'+r['formals'][8:],ts,(i,witness));key,t=retz;self.transit.pop(key);x=self.heap.get(t)
    if x['assigned']:raise Unknown('assigned return ticket')
    x['act']=f['act'];x['paid']=witness;x['role']='temporary';x['origin']=None;put(r['dest'],t,key)
   elif a=='jump':
    if cells or pending is None or not self.sets or self.sets[-1]['row']!=i:raise Unknown('tail transfer')
    f['act']=reserved
    for j,z in enumerate(pending):receive(j,z,f['act'])
    self.sets.pop();pending=None;pc=body_start;last=[]
   elif a=='bind':
    c=self.rows[r['children'][0]]['dest'];t,src=take(c);x=self.heap.get(t);z=self.heap.blocks[x['block']];kw=dict(binder=r['site'],bound_at_prefix=self.prefix,let_site=site(r),reference=z['name']);
    if x['origin'] is not None:kw['initializer_origin']=self.printer.origin(self.printer.snap(t))
    else:kw['initializer_paid_event']=self.printer.paid(x['paid'])
    self.printer.structure(f,i,'let-extension',**kw);x['bound']=self.prefix;x['role']='let';put(r['binding'],t,src)
   elif a=='release':t,src=take(i);self.heap.drop(t,src)
   elif a=='select':
    if not self.subjects or self.subjects[-1][:2]!=(f['id'],i):raise Unknown('subject nesting')
    q=self.subjects.pop();c=self.rows[r['children'][0]]['dest'];t=at(c);x=self.heap.get(t);v=self.heap.value(t);ar=r['arms'];k=None
    if is_case(v) and v[1]==self.m['choices'][r['choice']][0]:
     k=next((j for j,z in enumerate(ar) if z[0]==v[2]),None)
     if k is not None:new(ar[k][1],self.heap.blocks[x['block']]['slots'][0],self.meta(f,None,'branch',q,bound=self.prefix))
     elif len(r['children'])==len(ar)+2:k=len(ar)
    if k is None:new(r['dest'],self.none,self.meta(f,x['paid'],'bare-none',q))
    self.analysis_line(f,i,q,t,k)
    self.inv();t,src=take(c);self.heap.drop(t,src)
    if pc-1 in branches:
     starts,after=branches[pc-1]
     if k is None:pc=after+1
     else:pc=starts[k]+1;last.append(after)
   elif a=='arm':
    if not last:raise Unknown('arm with no select')
    pc=last.pop()+1
   elif a=='join':
    if not last or last.pop()!=pc-1:raise Unknown('join')
   elif a in ('return','move'):
    t=at(i);x=self.heap.get(t)
    if x['assigned']:raise Unknown('return assigned ticket')
    if a=='move':t,src=take(i);self.heap.move(t,src,'projection');x['act']=0;self.proj=t
    else:ret=transfer(i)
   elif a=='project':
    self.result=self.heap.value(self.proj)
    def visit(b):
     if len(self.accesses)>MAX_LINE//87:raise Unknown('a value beyond the runtime limit of one line')
     x=self.heap.blocks[b];self.accesses.append(dict(access='natural-payload' if type(x['value'])==int else 'construction-header',reference=x['name'],phase='Projection'))
     for j,c in enumerate(x['slots'],1):self.accesses.append(dict(access='construction-slot',reference=x['name'],obtained_reference=self.heap.blocks[c]['name'],position=j,phase='Projection'));visit(c)
    visit(self.heap.get(self.proj)['block'])
   elif a=='release_projection':self.heap.drop(self.proj,'projection');self.proj=None
   elif a=='finish':
    if cells:raise Unknown('finish live frame')
    self.frames.pop();self.inv();return ret
   else:raise Unknown('instruction '+a)
   self.inv()
  raise Unknown('no finish')
 def run(self):
  try:self.run_body('root');end=('result',pub(self.result))
  except Cut:
   stop=self.printer.lines[-1]['terminal']['stop']
   for fid,i,v,prefix in reversed(self.subjects):
    f=next(f for f in self.frames if f['id']==fid);r=self.rows[i];self.printer.structure(f,i,'analysis-subject-cut',visit=v,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=prefix,stop=stop)
   self.inv()
   self.frames.clear();self.transit.clear();self.sets.clear();self.subjects.clear();self.heap.tickets.clear();self.proj=None
   end=('host',self.host) if self.host is not None else ('stop',self.axis)
  sample=self.sample or ((0,0),tuple(g-s for s,g in zip(self.spent,self.grant)))
  return end,sample,self.steps
MAX_TEXT=4_000_000
def examine(text,start,observer='ordinary',steps=400_000): # steps: about a minute
 try:
  phase='text';check(type(text) is bytes and 0<len(text)<=MAX_TEXT,'text byte limit or empty text')
  check(observer in ('ordinary','linked-exact'),'observer')
  check(isinstance(start,dict),'start object')
  m=parse(text);phase='source';bind_source(start,m);phase='body';body_check(m);phase='capacities';check_caps(m,start);phase='abstract execution'
  run=Machine(m,start,limit=steps)
  end,sample,_=run.run()
  return True,run.printer.render(observer,end,sample)
 except Exception as error:
  return False,('no at '+phase+': '+type(error).__name__+': '+str(error).replace('\n',' ')[:160]).encode('utf-8','replace')
def main():
 import sys
 getattr(sys,'set_int_max_str_digits',int)(0) # numbers of any length
 try:
  if len(sys.argv) not in (3,4):raise ValueError('usage: checker.py TEXT START [ordinary|linked-exact]')
  with open(sys.argv[1],'rb') as f:text=f.read(MAX_TEXT+1)
  with open(sys.argv[2],'rb') as f:raw=f.read(MAX_TEXT+1)
  check(len(raw)<=MAX_TEXT,'start byte limit')
  start=json.loads(raw);ok,result=examine(text,start,sys.argv[3] if len(sys.argv)==4 else 'ordinary')
  sys.stdout.buffer.write((b'yes (assuming admitted start)\n' if ok else b'')+result+(b'' if ok else b'\n'))
  return 0 if ok else 1
 except (OSError,ValueError,TypeError,MemoryError,RecursionError) as error:
  print('no: '+str(error).replace('\n',' ')[:180]);return 1
if __name__=='__main__':raise SystemExit(main())
