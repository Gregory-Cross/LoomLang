"""Second-round closed token reader. No emitter import or native execution.
STRUCTURAL is not a full R+ verdict. All comparisons use tuples of tokens.
"""
import re,cutter
class Outside(ValueError):pass
class Reject(ValueError):pass
D=r'(?:0|[1-9][0-9]*)'; S=r'"(?:[A-Za-z0-9_. -]|\\[0-3][0-7][0-7])*"'
def check(c,msg):
 if not c:raise Reject(msg)
def atom(xs):
 check(len(xs)==1,'one-token field');return xs[0]
def nat(x,wide=False):
 check(bool(re.fullmatch(D+('u?' if wide else ''),x)),'decimal field');n=int(x.rstrip('u'));check(n<2**64 and x.endswith('u')==(wide and n>=2**63),'integer range/suffix');return n
def whole(x):check(bool(re.fullmatch(D,x)),'choice count');return int(x) # the runtime keeps a count as a text
def string(x,nullable=False):
 if nullable and x=='NULL':return None
 check(bool(re.fullmatch(S,x)),'canonical string')
 b=re.sub(rb'\\([0-3][0-7][0-7])',lambda m:bytes([int(m[1],8)]),x[1:-1].encode());check(b'\0' not in b,'NUL');return b.decode()
def tokens(s):return cutter.values(s.encode())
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
  out=[self.take()];self.need(out[0]==a,'expected group');stack=[b]
  while stack:
   x=self.take();out.append(x)
   if x in ('{','(','['):stack.append({'{':'}','(':')','[':']'}[x])
   elif x in ('}',')',']'):self.need(stack.pop()==x,'mismatched delimiter')
  return tuple(out)
def parse(raw):
 check(type(raw) is bytes and 0<len(raw)<=4_000_000 and raw.isascii() and not re.search(rb'[\0\r/]|\\\s|\?\?',raw),'outside ASCII emitted dialect')
 words,end=cutter.cut(raw);check(cutter.join(words,end)==raw,'lossless');p=Cursor(words)
 if p.peek()!='#':raise Outside('line 1: no include')
 # Fixed optional trusted defines, each must be on its own physical line.
 defines=[];levels=None
 while p.v[p.i:p.i+2]==('#','define'):
  ln=p.line();begin=p.i;p.expect('#define');name=p.take();value=p.take();p.need(all(w.line==ln for w in words[begin:p.i]),'define physical line');p.need((name,value) in [('LOOM_A1','1'),('LOOM_A2','1'),('LOOM_A3','1'),('LOOM_A4','1'),('A1_FILL','0')] and name not in defines or name=='A1_DEPTH' and bool(re.fullmatch('[1-9][0-9]{0,6}',value)) and levels is None,'build prefix')
  if name=='A1_DEPTH':levels=int(value)
  p.need(p.line()>ln,'directive line');defines.append(name)
 ln=p.line();begin=p.i;p.expect('#include "a1.h"');p.need(p.line()>ln and all(w.line==ln for w in words[begin:p.i]),'include line')
 # Metadata through image; full headers distinguished at lexical boundaries.
 tab={};header={}
 while True:
  h=[]
  while p.peek() not in ('=',';','{',''):
   h.append(p.take())
  p.need(p.peek()=='=','expected metadata declaration');p.take();data=p.group('{','}');p.expect(';')
  n=h[h.index('[')-1] if '[' in h else h[-1];p.need(n not in tab and len(data)>2 and ('nodes' not in tab or n=='program'),'table twice, empty or after nodes');tab[n]=parts(data);header[n]=tuple(h)
  if n=='program':break
 def arr(n,typ):
  p.need(n in tab and header[n]==tokens(f'{typ} {n}[]'),'array header '+n);return tab[n]
 def zarr(n,typ,k):
  if not k:p.need(n not in tab,'zero array present '+n);return
  p.need(n in tab and header[n]==tokens(f'{typ} {n}[{k}]') and tab[n]==[('0',)],'zero array '+n)
 def ints(n):return [nat(atom(a)) for a in arr(n,'static const size_t')]
 img=tab['program'];p.need(header['program']==tokens('static const image program') and len(img)==31,'image shape')
 iv=lambda i:atom(img[i])
 for i in range(31):
  if i not in (9,24):atom(img[i])
 p.need(iv(16)=='0','the program has a ground, so its image only reports: outside');p.need(iv(28)=='NULL','an analysis under an operation: screened, outside')
 p.need(img[9]==tokens('&loom_a1_projection') and img[24]==tokens('{NULL,NULL}'),'image pointers')
 subject,profile,entry,binder=map(lambda i:string(iv(i)),range(4));p.need(profile in ('a3a-pair','a3b-pair','a4-pair') and re.fullmatch('[0-9a-f]{64}',subject),'profile/digest')
 p.need(not defines or set(defines)==({'LOOM_A1','LOOM_A2','LOOM_A3','A1_FILL','A1_DEPTH'}|({'LOOM_A4'} if profile=='a4-pair' else set())),'complete edition prefix')
 N,T=nat(iv(5)),nat(iv(6));Snum,Pnum=nat(iv(12)),nat(iv(13));Q=nat(iv(27));p.need(iv(4)=='nodes' and iv(7)=='loom_a1_tickets' and iv(8)=='loom_a1_visits','image binding')
 p.need([iv(i) for i in (14,18,20,22)]==['written','declared','choices','spoiled'] and iv(16)=='0' and iv(17)==('4' if profile=='a4-pair' else '3') and iv(23)=='0' and iv(28)=='NULL' and ((iv(29)=='ruled' and nat(iv(30))>0) or (iv(29)=='NULL' and iv(30)=='0')),'outside grounds, screened or rule image')
 p.need((iv(10),iv(11),iv(26))==('loom_a1_sets' if Snum else 'NULL','loom_a1_positions' if Pnum else 'NULL','loom_a1_subjects' if Q else 'NULL'),'optional array pointers')
 zarr('loom_a1_tickets','ticket',T);zarr('loom_a1_visits','uint64_t',N);zarr('loom_a1_sets','argument_set',Snum);zarr('loom_a1_positions','producer',Pnum);zarr('loom_a1_subjects','open_subject',Q)
 p.need(header.get('loom_a1_projection')==tokens('cell loom_a1_projection') and tab['loom_a1_projection']==[('0',)],'projection storage')
 def choices(n,count):
  a=arr(n,'static const m1_choice');p.need(len(a)==count+1 and a[-1]==tokens('{NULL,NULL}'),'choice array sentinel');out=[]
  for x in a[:-1]:
   u,v=parts(x);out.append((string(atom(u)),whole(string(atom(v)))))
  return out
 decl=choices('declared',nat(iv(19)));ch=choices('choices',nat(iv(21)));p.need(ch[:3]==[('option',2),('order',3),('truth',2)] and len({x[0] for x in ch})==len(ch),'built-in choices');p.need(arr('spoiled','static const char *const')==[('NULL',)],'spoiled')
 ruled=ints('ruled') if iv(29)=='ruled' else [];p.need(len(ruled)==nat(iv(30)) and len(set(ruled))==len(ruled),'rule table count');rows=[];allowed={'loom_a1_tickets','loom_a1_visits','loom_a1_projection','program','nodes','written','declared','choices','spoiled'}|{n for n,k in [('loom_a1_sets',Snum),('loom_a1_positions',Pnum),('loom_a1_subjects',Q)] if k}|({'ruled'} if ruled else set())
 for i,x in enumerate(arr('nodes','static const node')):
  v=[atom(a) for a in parts(x)];p.need(len(v)==20,'node columns');op=v[3];p.need(op in 'ENTRY LOCAL LITERAL CALL LET ADD SUB COMPARE TUPLE GET LENGTH CASE ANALYSIS RULES MUL DIVMOD SHL SHR AND OR XOR'.split() and v[4:6]==['0','0'] and (v[19]=='NULL' if op!='RULES' else v[19]==f'heads_{i}'),'node type')
  p.need(profile=='a4-pair' or op not in 'MUL DIVMOD SHL SHR AND OR XOR'.split(),'edition operation');r=dict(occ=string(v[0]),site=string(v[1]),literal=string(v[2],True),op=op,parent=nat(v[6]),position=nat(v[7]),definition=string(v[8]),callee=string(v[9],True),arity=nat(v[10]),binding=nat(v[11]),dest=nat(v[12]),formals=v[14],binder=nat(v[15]),choice=nat(v[16],True),alt=nat(v[17],True),arms=[],children=[])
  p.need(r['site']==r['definition']+'.'+r['occ'] and (i>0 or r['occ']=='entry' and r['parent']==r['position']==r['arity']==r['binding']==0),'qualified site/entry')
  p.need((op=='LOCAL' or r['binder']==0) and (op in ('CASE','ANALYSIS','RULES') or r['choice']==r['alt']==0) and (op in ('LOCAL','LET') or r['binding']==0),'unused column')
  if v[13]!='NULL':
   n=f'args_{i}';p.need(v[13]==n,'args identity');r['children']=ints(n);allowed.add(n)
  p.need(len(r['children'])==r['arity'] and all(0<j<i for j in r['children']) and len(set(r['children']))==len(r['children']) and (v[13]=='NULL')==(r['arity']==0),'child arity/order')
  for k,j in enumerate(r['children'],1):p.need(rows[j]['parent']==i and rows[j]['position']==k and rows[j]['definition']==r['definition'],'parent/position')
  if v[18]!='NULL':
   n=f'arms_{i}';p.need(v[18]==n and op=='ANALYSIS','arm identity');allowed.add(n)
   for a in arr(n,'static const arm'):
    tag,cell,label=map(atom,parts(a));r['arms'].append((nat(tag,True),nat(cell),string(label)))
  if op=='RULES':
   p.need(i in ruled and r['occ']=='rules.' and r['alt']==r['arity'] and r['arity']>0,'rule root')
   tn=f'tags_{i}';hn=f'heads_{i}';allowed.update((tn,hn));tags=[tuple(nat(atom(z),True) for z in parts(a)) for a in arr(tn,'static const struct case_tag')];p.need(tags[-1]==(0,0),'tag sentinel');tags=tags[:-1];heads=[];off=0;hs=arr(hn,'static const pattern');p.need(len(hs)==r['choice']*r['alt']+1,'head count')
   for a in hs[:-1]:
    ptr,d,cell,bindtxt=parts(a);depth=nat(atom(d));dest=nat(atom(cell));name=string(atom(bindtxt),True);p.need(ptr==tokens(f'{tn}+{off}') and off+depth<=len(tags) and ((name is None)==(dest==0)),'head position');tt=tags[off:off+depth];p.need(all(c<len(ch) and j<ch[c][1] for c,j in tt),'head tag');heads.append((tt,dest,name));off+=depth
   p.need(off==len(tags) and hs[-1]==tokens(f'{{{tn}+{off},0,0,NULL}}'),'head sentinel');r['heads']=[heads[k:k+r['choice']] for k in range(0,len(heads),r['choice'])] if r['choice'] else [[] for _ in r['children']]
  if op=='CALL':
   n=v[14];p.need(re.fullmatch('formals_'+D,n) is not None and r['callee'] is not None and r['arity']>0,'call formals');r['formal_names']=[string(atom(z)) for z in arr(n,'static const char *const')];p.need(len(r['formal_names'])==r['arity'],'formal arity');allowed.add(n)
  else:p.need(v[14]=='NULL' and r['callee'] is None,'noncall callee')
  ar={'ENTRY':0,'LOCAL':0,'LITERAL':0,'LET':2,'ADD':2,'SUB':2,'COMPARE':2,**dict.fromkeys('MUL DIVMOD SHL SHR AND OR XOR'.split(),2),'GET':2,'LENGTH':1,'CASE':1}.get(op)
  if ar is not None:p.need(ar==r['arity'],'operation arity')
  if op=='ANALYSIS':p.need(r['alt']==len(r['arms']) and len(r['arms'])+1<=r['arity']<=len(r['arms'])+2,'analysis arity')
  p.need((r['literal']is not None)==(op=='LITERAL'),'literal identity');rows.append(r)
 p.need(len(rows)==N and N>=2 and rows[0]['op']=='ENTRY' and rows[0]['dest']==0 and rows[0]['definition']==entry and all(r['op']!='ENTRY' for r in rows[1:]),'entry/count')
 written=ints('written');p.need(written[-1:]==[0] and len(written)==nat(iv(15))+1 and all(0<i<N and rows[i]['op']=='LITERAL' for i in written[:-1]) and len(set(written))==len(written),'literal roots')
 if iv(25)=='first':
  first=ints('first');allowed.add('first');p.need(len(first)==N and all(0<=j<=i and rows[j]['site']==rows[i]['site'] for i,j in enumerate(first)),'first rows')
 else:p.need(iv(25)=='NULL' and len({r['site'] for r in rows})==N,'copy table');first=list(range(N))
 p.need(set(tab)==allowed and set(ruled)=={i for i,r in enumerate(rows) if r['op']=='RULES'},'extra metadata table / rule roots')
 roots={}
 for i,r in enumerate(rows[1:],1):
  if r['parent']==0:p.need(r['definition'] not in roots and r['position']==0,'unique root');roots[r['definition']]=i
  else:p.need(i<r['parent']<N and i in rows[r['parent']]['children'],'row coverage')
 p.need(entry in roots,'entry root')
 ids={0:entry};params={entry:1};formal={}
 for r in rows:
  if r['op']=='CALL':
   j=int(r['formals'][8:]);n=r['callee'];p.need(n in roots and ids.get(j,n)==n and params.get(n,r['arity'])==r['arity'],'target identity');ids[j]=n;params[n]=r['arity'];p.need(formal.get(n,r['formal_names'])==r['formal_names'],'formal names');formal[n]=r['formal_names']
 p.need(len(set(ids.values()))==len(ids),'definition index injective')
 # Uncalled bodies may have no named formals table: bind against source separately.
 p.expect('const image *a1_image(void) {return &program;} A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5;})')
 proto=set()
 while p.v[p.i:p.i+2]==('static','bool'):
  p.expect('static bool');n=p.take();p.need(re.fullmatch('definition_'+D,n) is not None and n not in proto,'prototype');proto.add(n);p.expect('(run *,activation *,size_t,cell *);')
 bodies={};groups={};pending=[]
 while p.peek()=='static':
  p.expect('static __attribute__((');p.expect('noinline');top=p.peek()==')'
  if not top:p.expect(',unused')
  p.expect('))');p.expect('m1_status' if top else 'bool');name=p.take()
  if name.startswith('group_'):
   p.need(profile=='a4-pair' and not top and name not in groups and not bodies,'group name or place')
   p.expect('(run *r,activation *caller,size_t call,cell *given) {cell pass[');n=nat(p.take());p.expect('];a1_carry(r,call,given,pass,');p.need(nat(p.take())==n,'group carry capacity');p.expect(');do {');dispatch={};default=False
   while p.peek() in ('if','else'):
    if p.peek()=='else':
     p.need(bool(dispatch),'driver first branch');p.expect('else')
     if p.peek()=='return':p.expect('return a1_lost(r);');default=True;break
    else:p.need(not dispatch,'driver else chain')
    p.expect('if(call==');c=nat(p.take());p.expect(') {if(!');target=p.take();p.expect('(r,caller,');same=nat(p.take());p.expect(',pass)) return false;}')
    p.need(c==same and c not in dispatch and c<N and rows[c]['op']=='CALL' and target=='definition_'+rows[c]['formals'][8:] and n>=rows[c]['arity'],'group dispatch target/call/capacity');dispatch[c]=target
   p.expect('} while((call=r->handed));return true;}');p.need(bool(dispatch) and default,'empty group or missing default');groups[name]=(n,dispatch);continue
  p.need(name not in bodies and (name=='root' if top else name in proto),'body name')
  p.expect('(run *r)' if top else '(run *r,activation *caller,size_t call,cell *pass)');p.expect('{cell frame[');F=nat(p.take());p.expect(']={0};')
  p.expect('activation f={.cells=frame};' if top else 'activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};')
  start=p.i;depth=1
  while depth:
   x=p.take();depth+=(x=='{')-(x=='}')
  bodies[name]=(F,p.v[start:p.i],words[start].line)
 p.need('root' in bodies and set(bodies)-{'root'}==proto,'prototype coverage')
 p.expect('m1_status a1_root(run *r) {A1_GUARD(stack_entry,fill();) return root(r);}')
 # Diagnostic functions exact labels/ranges, compared with data-driven shapes below.
 diagnostics=[]
 for head in ['const char *a1_empty(size_t i,bool read)','const char *a1_full(size_t i)','const char *a1_cell_name(size_t call,size_t i,bool read)','const char *a1_cell_full(size_t call,size_t i)']:
  p.expect(head);diagnostics.append(p.group('{','}'))
 p.need(not p.peek(),'extra text')
 return dict(depth=levels,rows=rows,roots=roots,ids=ids,params=params,formal=formal,bodies=bodies,entry=entry,binder=binder,profile=profile,subject=subject,decl=decl,choices=ch,first=first,written=written[:-1],caps=(T,Snum,Pnum,Q),ruled=ruled,diagnostics=diagnostics,groups=groups,words=words,end=end)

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
 """Written-source P2-2 digest and row binding; no emitter called."""
 import hashlib
 pr=doc['program'];defs=pr['definitions'];entry=pr['entry'];names=[entry,*sorted(set(defs)-{entry})];ids=dict(enumerate(names));check(all(ids.get(i)==n for i,n in m['ids'].items()),'source target indices');m['ids']=ids
 check(set(names)==set(m['roots']) and entry==m['entry'],'source definitions');m['params']={n:len(defs[n]['parameters']) for n in names}
 for n,fo in m['formal'].items():check(fo==[n+'.'+x for x in defs[n]['parameters']],'source formals')
 check(m['binder']==entry+'.'+defs[entry]['parameters'][0],'source entry binder');rows=m['rows'];literals=[];written=[];trees=[];target={n:i for i,n in enumerate(defs)}
 for n,d in defs.items():
  rule=d.get('rules');ri=m['roots'][n];rr=rows[ri];check((rule is not None)==(rr['op']=='RULES'),'rule root source')
  sites=d['sites'];idx={s:i for i,s in enumerate(sites)};srows={}
  for i,r in enumerate(rows[1:],1):
   if r['definition']==n and r['op']!='RULES':srows.setdefault(r['occ'],[]).append(i)
  check(set(srows)==set(sites) and (rows[ri]['occ']==d['root'] if rule is None else [rows[j]['occ'] for j in rr['children']]==[z['body'] for z in rule]),'source row coverage/root')
  records={};seen=set()
  def visit(s,env):
   x=sites[s];k=x[0];ch=children(x);seen.add(s);item=idx[s];op={'prim':x[1].upper() if k=='prim' else '', 'case_of':'ANALYSIS'}.get(k,k.upper())
   for i in srows[s]:
    r=rows[i];check(r['op']==op and [rows[j]['occ'] for j in r['children']]==ch,'source operation/children')
    if k=='literal':check(r['literal']==x[1],'source literal')
    if k=='call':check(r['callee']==x[1] and len(ch)==len(defs[x[1]]['parameters']),'source call')
    if k=='local':
     check(x[1] in env and len(env[x[1]])==1,'source local scope');kind,site,slot=env[x[1]][0]
     if kind=='param':check(r['binder']==0 and r['binding']==slot,'resolved formal')
     elif kind=='rule':
      child=i
      while rows[child]['parent'] and rows[child]['parent']!=ri:child=rows[child]['parent']
      check(rows[child]['parent']==ri and rows[child]['position']==site+1 and r['binder']==ri and rr['heads'][site][slot][1]==r['binding'],'resolved physical rule variable')
     else:
      child=i
      while rows[child]['parent'] and rows[child]['parent'] not in srows[site]:child=rows[child]['parent']
      parent=rows[child]['parent'];check(parent!=0 and r['binder']==parent and rows[child]['position']==(2 if kind=='let' else slot+2),'physical lexical binder')
      check(r['binding']==(rows[parent]['binding'] if kind=='let' else rows[parent]['arms'][slot][1]),'physical binding cell')
    if k=='case':
     cs={a:j for j,(a,b) in enumerate(m['choices'])};check(r['choice']==cs[x[1]] and r['alt']==x[2],'case tags')
    if k=='case_of':
     cs={a:j for j,(a,b) in enumerate(m['choices'])};check(r['choice']==cs[x[2]] and [z[0] for z in r['arms']]==[a[0] for a in x[3]] and [z[2] for z in r['arms']]==[n+'.'+s+'.b'+str(j) for j in range(len(x[3]))],'analysis tags/binder names')
   if k=='local':
    a,b,c=env[x[1]][0];rec=['local',a,c] if a=='param' else ['local','rule',b,c] if a=='rule' else ['local',a,idx[b]]+([c] if a=='arm' else [])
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
  if rule is None:
   visit(d['root'],{n+'.'+p:[('param',None,i)] for i,p in enumerate(d['parameters'])});form=['root',idx[d['root']]]
  else:
   check(len(rule)==len(rr['heads']) and len(d['parameters'])==rr['choice'],'source head arity')
   for k,z in enumerate(rule):
    check(len(z['patterns'])==rr['choice'],'rule arity');env={};cells=set()
    for j,(pattern,head) in enumerate(zip(z['patterns'],rr['heads'][k])):
     tags=[];v=pattern
     while v[0]=='con':
      tags.append((next(i for i,c in enumerate(m['choices']) if c[0]==v[1]),v[2]));v=v[3][0] if v[3] else None
      if v is None:break
     binder=None if v is None else n+'.r'+str(k)+'.'+v[1];check(head[0]==tags and head[2]==binder,'source pattern order/tag/binder')
     if binder is not None:
      check(binder not in env and head[1]>=rr['choice'] and head[1] not in cells,'pattern repeated or colliding cell');cells.add(head[1]);env[binder]=[('rule',k,j)]
    visit(z['body'],env)
   form=['rules',[[z['patterns'],idx[z['body']]] for z in rule]]
  check(seen==set(sites),'source disconnected')
  trees.append([n,d['parameters'],form,[[s,records[s]] for s in sites]])
  for s,x in sites.items():
   if x[0]=='literal':literals.append([target[n],idx[s],x[1]]);written.append(min(srows[s]))
 check(m['written']==written,'ordered literal roots')
 dec=doc['declarations'];dec=[list(a) for a in (dec.items() if isinstance(dec,dict) else dec)]
 check([tuple(x) for x in dec]==m['decl'],'source declarations')
 check(m['choices']==[('option',2),('order',3),('truth',2)]+sorted([tuple(x) for x in dec]),'choice table source')
 pool=doc['pool'];closure=set()
 def follow(k):
  if k in closure:return
  closure.add(k);v=pool[k]
  if isinstance(v,list):
   if v[0]=='tuple':
    for z in v[1]:follow(z)
   elif v[0]=='case':follow(v[4])
 for _,_,l in literals:follow(l)
 pp=[]
 for k,v in pool.items():
  if k not in closure:continue
  if type(v)==int:v=['natural',v]
  elif v[0]=='natural':v=['binary',v[2]]
  pp.append([k,v])
 c=doc['context'];check(c['descriptors']['profile']==m['profile'],'source profile')
 rec=['P2-3' if m['profile']=='a4-pair' else 'P2-2',enc([c['program'],target[entry],trees]),dec,literals,pp,m['profile'],c['build'],[list(x) for x in c['descriptors'].items()],[c['admission'],c['admission_map']],[list(x) for x in doc['admissions'].items()]]
 check(hashlib.sha256(enc(rec)).hexdigest()==m['subject'],'source digest');return m

def body_check(m):
 rows=m['rows'];names=m['ids'];bodies=m['bodies'];plans={}
 expected_bodies={'root'}|{f'definition_{i}' for i in names if i!=0 or f'definition_{i}' in bodies};check(set(bodies)==expected_bodies,'definition body coverage')
 for name,(F,actual,ln) in bodies.items():
  top=name=='root';f=0 if top else int(name[11:]);owner=names[f];root=m['roots'][owner];n=m['params'][owner];bad='M1_INVALID' if top else 'false'
  own=[i for i,r in enumerate(rows) if r['definition']==owner and i];check(all(rows[i]['dest']<F and rows[i]['binding']<F and all(c<F for _,c,_ in rows[i]['arms']) and all(c<F for hr in rows[i].get('heads',[]) for _,c,_ in hr) for i in own),'frame range')
  again=set();hand=set();silent=set()
  def tails(i):
   r=rows[i]
   if r['op'] in ('LET','ANALYSIS','RULES'):
    for j in r['children'][0 if r['op']=='RULES' else 1:]:tails(j)
   elif r['op']=='CALL' and r['callee']==owner:again.add(i)
   elif m['profile']=='a4-pair' and not top and r['op']=='CALL':hand.add(i)
  tails(root)
  for i in again|hand:
   silent.add(i)
   while rows[i]['parent'] and rows[rows[i]['parent']]['op']=='LET' and rows[i]['position']==2:i=rows[i]['parent'];silent.add(i)
  if rows[root]['op']=='RULES' and set(rows[root]['children'])<=silent:silent.add(root)
  has_branch=any(rows[i]['op'] in ('ANALYSIS','RULES') for i in own);plan=[];out=[]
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
   if op=='RULES':
    add(f'b=a1_match(r,&f,{i}); if(b<0) goto stop;');plan.append(('match',i))
    for k,j in enumerate(ch):
     add('if(b==0) {' if k==0 else f'}} else if(b=={k}) {{');plan.append(('arm',k));walk(j)
     if j not in silent:
      for _,c,b in reversed(r['heads'][k]):
       if b is not None:release(c)
    add('}');plan.append(('join',i));return
   if op=='ANALYSIS':
    step('enter',i);walk(ch[0]);add(f'b=a1_select(r,&f,{i}); if(b<0) goto stop;');plan.append(('select',i))
    for k,j in enumerate(ch[1:]):
     add('if(b==0) {' if k==0 else f'}} else if(b=={k}) {{');plan.append(('arm',k));walk(j)
     if j not in silent and k<len(r['arms']):release(r['arms'][k][1])
    if len(ch)>1:add('}');plan.append(('join',i))
    return
   if op=='CALL':step('open',i)
   for j in ch:walk(j)
   if i in again|hand:
    step('tail',i);j=i
    while rows[j]['parent']:
     z=rows[rows[j]['parent']]
     if z['op']=='LET':release(z['binding'])
     elif z['op']=='ANALYSIS' and rows[j]['position']-2<len(z['arms']):release(z['arms'][rows[j]['position']-2][1])
     elif z['op']=='RULES':
      for _,c,b in reversed(z['heads'][rows[j]['position']-1]):
       if b is not None:release(c)
     j=rows[j]['parent']
    for j in reversed(range(n)):release(j)
    if i in hand:add(f'if(!a1_hand(r,&f,{i},pass)) goto stop;return true;');plan.append(('hand',i))
    else:step('jump',i);add('goto body;')
    return
   step('step',i)
   if op=='CALL':
    cs=[f'frame[{rows[j]["dest"]}]' for j in ch];spare=int(has_branch);add(f'{{cell pass[{len(cs)+spare}]={{{",".join(cs)}{",{NULL,0,0}" if spare else ""}}};')
    for c in cs:add(c+(f'=pass[{len(cs)}];' if spare else '=(cell){0};'))
    dest=m.get('call_target',{}).get(r['callee'],f'definition_{int(r["formals"][8:])}')
    add(f'A1_GUARD(stack_call,fill();) if(!{dest}(r,&f,{i},pass)) goto stop;}}');plan.append(('pass',i))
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
 # Diagnostics closed token grammar, actual string labels constrained (not arbitrary C).
 def match_diag(x,kind):
  # each quoted token must be expected diagnostic family; exact punctuation via decoded templates.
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
  if x[p:p+5]==tokens('if(i==SIZE_MAX'):
   expect(f'if(i==SIZE_MAX) return a1_{kind}(i'+(',read' if kind=='empty' else '')+'); switch(call){')
   seen=set()
   while p<len(x) and x[p]=='case':
    while x[p:p+1]==('case',):expect('case');j=nat(word());check(j not in seen and j<len(rows) and rows[j]['op']=='CALL','diagnostic call');seen.add(j);expect(':')
    cases();expect('break;')
   expect(f'}} return a1_{kind}(i'+(',read' if kind=='empty' else '')+');')
  else:cases();ret()
  expect('}');check(p==len(x),'extra diagnostic tokens')
 for x,k in zip(m['diagnostics'],('empty','full','empty','full')):match_diag(x,k)
 groupcalls=[i for _,disp in m.get('groups',{}).values() for i in disp];check(len(groupcalls)==len(set(groupcalls)),'duplicate group call');check(all(i in groupcalls for plan in plans.values() for action,i in plan if action=='hand'),'handover omitted from group driver');m['plans']=plans;return m

def read(raw,doc):return body_check(bind_source(doc,parse(raw)))
