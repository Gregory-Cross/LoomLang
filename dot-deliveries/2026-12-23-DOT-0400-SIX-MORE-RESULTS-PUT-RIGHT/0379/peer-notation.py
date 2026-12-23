"""Two experimental E3 graph transports; not admission or a new price table."""
import re,json,hashlib,pathlib,argparse
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(s):return s if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*',s) and s not in ('else','end','rule','def','entry','orphan','root','rules') else '%'+s.encode().hex()
def dec(s):
 if s.startswith('%'):
  return bytes.fromhex(s[1:]).decode()
 if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*',s):raise ValueError('bad name '+s)
 return s
def pattern(p):
 if p[0]=='var':return 'var('+enc(p[1])+')'
 if p[0]=='con':return 'con('+enc(p[1])+','+str(p[2])+('' if not p[3] else ','+pattern(p[3][0]))+')'
 raise ValueError(p)
def child_info(n):
 k=n[0]
 if k=='local':return 'read',[n[1]],[],None
 if k=='literal':return 'lit',[n[1]],[],None
 if k=='prim':return n[1],[],n[2],None
 if k=='get':return 'get',[],n[1:],None
 if k=='length':return 'length',[],n[1:],None
 if k=='let':return 'let',[],n[1:],None
 if k=='tuple':return 'tuple',[],n[1],None
 if k=='call':return 'call',[n[1]],n[2],None
 if k=='case':return 'make',[n[1],n[2]],[n[3]],None
 if k=='case_of':return 'choose',[n[2]], [n[1]]+[x[1] for x in n[3]]+([n[4]] if n[4] is not None else []),(tuple(x[0] for x in n[3]),n[4] is not None)
 raise ValueError('unsupported '+k)
def isstruct(op):return op in ('let','choose')
def form(op,meta,children,choice=None):
 if op in ('read','lit'):return ['local' if op=='read' else 'literal',meta[0]]
 if op in ('add','sub','compare'):return ['prim',op,children]
 if op in ('let','get','length'):return [op,*children]
 if op=='tuple':return ['tuple',children]
 if op=='call':return ['call',meta[0],children]
 if op=='make':return ['case',meta[0],meta[1],children[0]]
 if op=='choose':
  js,e=choice; return ['case_of',children[0],meta[0],[[j,children[i+1]] for i,j in enumerate(js)],children[-1] if e else None]
 raise ValueError(op)
def nat(s):
 if not re.fullmatch('0|[1-9][0-9]*',s):raise ValueError('natural expected '+s)
 return int(s)
def unique(p):
 d=dict(p)
 if len(d)!=len(p):raise ValueError('repeated JSON member')
 return d
def check(g):
 """Refuse whatever the text would drop or could not write; sharing, cycles and unknown sites stay allowed."""
 def need(ok,x):
  if not ok:raise ValueError('not a program of this notation: '+repr(x)[:80])
 def members(x,*sets):need(type(x)is dict and set(x) in sets,x)
 def text(*xs):
  for x in xs:need(type(x)is str,x)
 def number(j):need(type(j)is int and j>=0,j)
 def pat(p):
  need(type(p)is list and len(p)==(2 if p[:1]==['var'] else 4) and p[0] in ('var','con'),p);text(p[1])
  if p[0]=='con':
   number(p[2]);need(type(p[3])is list and len(p[3])<2,p)
   for q in p[3]:pat(q)
 members(g,{'entry','definitions'});text(g['entry'])
 for d in g['definitions'].values():
  members(d,{'parameters','sites','root'},{'parameters','sites','rules'});text(*d['parameters'])
  if 'root'in d:text(d['root'])
  for r in d.get('rules',[]):
   members(r,{'patterns','body'});text(r['body'])
   for p in r['patterns']:pat(p)
  for n in d['sites'].values():
   k=n[0];need(len(n)=={'local':2,'literal':2,'length':2,'tuple':2,'let':3,'get':3,'call':3,'prim':3,'case':4,'case_of':5}.get(k),n)
   if k=='prim':need(n[1] in ('add','sub','compare') and len(n[2])==2,n)
   if k=='case':number(n[2])
   if k=='case_of':
    for a in n[3]:need(len(a)==2,n);number(a[0])
   text(*child_info(n)[2])
def emit_nested(g):
 check(g)
 lines=['entry '+enc(g['entry'])]
 for dn,d in g['definitions'].items():
  lines.append('def '+enc(dn)+'('+','.join(map(enc,d['parameters']))+') '+('root' if 'root'in d else 'rules'))
  seen=set()
  def go(s):
   if s in seen or s not in d['sites']:return '&'+enc(s)
   seen.add(s);op,meta,children,choice=child_info(d['sites'][s]);xs=[go(c) for c in children]
   if op=='choose':
    js,e=choice;args=[enc(meta[0]),xs[0]]+[str(j)+':'+x for j,x in zip(js,xs[1:])]+['else:'+ (xs[-1] if e else '-')]
   else:args=[enc(x) if type(x)==str else str(x) for x in meta]+xs
   prefix='@'+enc(s)+('~' if isstruct(op) else '!')+op+'('
   single=prefix+', '.join(args)+')'
   if len(single)<=96 and '\n' not in single:return single
   return prefix+'\n  '+',\n  '.join(x.replace('\n','\n  ') for x in args)+'\n)'
  if 'root'in d:lines.append('  '+go(d['root']).replace('\n','\n  '))
  else:
   for r in d['rules']:lines.append('  rule '+','.join(map(pattern,r['patterns']))+' -> '+go(r['body']).replace('\n','\n  '))
  for s in d['sites']:
   if s not in seen:lines.append('  orphan '+go(s).replace('\n','\n  '))
  lines.append('end')
 return '\n'.join(lines)+'\n'
codes={'read':'r','lit':'v','add':'+','sub':'-','compare':'?','get':'g','length':'n','let':'b','tuple':'t','call':'f','make':'c','choose':'s'}
rev={v:k for k,v in codes.items()}
def emit_compact(g):
 check(g)
 lines=['entry '+enc(g['entry'])]
 for dn,d in g['definitions'].items():
  lines.append('def '+enc(dn)+'('+','.join(map(enc,d['parameters']))+') '+('root' if 'root'in d else 'rules'))
  seen=set()
  def go(s):
   if s in seen or s not in d['sites']:return ['&'+enc(s)]
   seen.add(s);op,meta,ch,choice=child_info(d['sites'][s]);xs=[]
   for c in ch:xs.extend(go(c))
   parts=[('~' if isstruct(op) else '!')+enc(s),codes[op]]
   parts.extend(enc(x) if type(x)==str else str(x) for x in meta)
   if op in ('tuple','call'):parts.append(str(len(ch)))
   if op=='choose':
    js,e=choice;parts.extend([','.join(map(str,js)) or '-',str(int(e))])
   xs.append(':'.join(parts));return xs
  if 'root'in d:lines.append('  '+' '.join(go(d['root'])))
  else:
   for r in d['rules']:lines.append('  rule '+','.join(map(pattern,r['patterns']))+' -> '+' '.join(go(r['body'])))
  for s in d['sites']:
   if s not in seen:lines.append('  orphan '+' '.join(go(s)))
  lines.append('end')
 return '\n'.join(lines)+'\n'
rx=re.compile(r'->|[@!~&]?[A-Za-z0-9_.%+-]+|[(),:]|\s+')
def lex(text):
 out=[];i=0
 while i<len(text):
  m=rx.match(text,i)
  if not m:raise ValueError('invalid character at '+str(i))
  x=m.group();i=m.end()
  if not x.isspace():out.append(x)
 return out
class Tokens:
 def __init__(self,t):self.t=t;self.i=0
 def pop(self):
  if self.i>=len(self.t):raise ValueError('unexpected end')
  x=self.t[self.i];self.i+=1;return x
 def peek(self):return self.t[self.i] if self.i<len(self.t) else None
 def eat(self,x):
  if self.pop()!=x:raise ValueError('expected '+x)
 def name(self):return dec(self.pop())
 def num(self):
  x=self.pop()
  return nat(x)
 def finish(self):
  if self.peek() is not None:raise ValueError('extra token '+self.peek())
def pat(t):
 op=t.pop();t.eat('(');n=t.name()
 if op=='var':t.eat(')');return ['var',n]
 if op!='con':raise ValueError('pattern')
 t.eat(',');j=t.num();ps=[]
 if t.peek()==',':t.pop();ps=[pat(t)]
 t.eat(')');return ['con',n,j,ps]
def pats(t):
 if t.peek()=='->':return []
 a=[pat(t)]
 while t.peek()==',':t.pop();a.append(pat(t))
 return a
def header(line):
 t=Tokens(lex(line));t.eat('def');d=t.name();t.eat('(');pp=[]
 if t.peek()!=')':
  pp.append(t.name())
  while t.peek()==',':t.pop();pp.append(t.name())
 t.eat(')');kind=t.pop();t.finish()
 if kind not in ('root','rules'):raise ValueError('def shape')
 return d,pp,kind
def blocks(text,mode):
 lines=[x.strip() for x in text.splitlines() if x.strip()]
 t=Tokens(lex(lines.pop(0)));t.eat('entry');entry=t.name();t.finish()
 defs={};i=0
 while i<len(lines):
  dn,pp,kind=header(lines[i]);i+=1;body=[]
  while i<len(lines) and lines[i]!='end':body.append(lines[i]);i+=1
  if i>=len(lines):raise ValueError('missing end')
  i+=1
  if dn in defs:raise ValueError('duplicate definition '+dn)
  defs[dn]=parse_block(pp,kind,body,mode)
 return {'entry':entry,'definitions':defs}
class Names:
 def __init__(self,reserved):self.res=set(reserved);self.used=set();self.i=0
 def take(self,s):
  if s is None:
   while 'u'+str(self.i) in self.res or 'u'+str(self.i) in self.used:self.i+=1
   s='u'+str(self.i);self.i+=1
  if s in self.used:raise ValueError('duplicate site '+s)
  self.used.add(s);return s
def parse_block(pp,kind,body,mode):
 sites={};d={'parameters':pp,'sites':sites}
 if mode=='nested':
  ts=lex(' '.join(body));names=Names([dec(x[1:]) for x in ts if x.startswith('@')]);t=Tokens(ts)
  def ex():
   x=t.pop()
   if x.startswith('&'):return dec(x[1:])
   name=None
   if x.startswith('@'):name=dec(x[1:]);x=t.pop()
   if not x.startswith(('!','~')):raise ValueError('operation marker expected')
   op=x[1:]
   if x[0]!=('~' if isstruct(op) else '!'):raise ValueError('wrong cost marker')
   s=names.take(name);t.eat('(');meta=[];choice=None;ch=[]
   def comma():t.eat(',')
   if op in ('read','lit'):meta=[t.name()]
   elif op in ('add','sub','compare','get','let'):ch=[ex()];comma();ch.append(ex())
   elif op=='length':ch=[ex()]
   elif op=='tuple':
    if t.peek()!=')':
     ch=[ex()]
     while t.peek()==',':t.pop();ch.append(ex())
   elif op=='call':
    meta=[t.name()]
    while t.peek()==',':t.pop();ch.append(ex())
   elif op=='make':meta=[t.name()];comma();meta.append(t.num());comma();ch=[ex()]
   elif op=='choose':
    meta=[t.name()];comma();ch=[ex()];js=[];e=False
    while t.peek()==',':
     t.pop()
     if t.peek()=='else':
      t.pop();t.eat(':')
      if t.peek()=='-':t.pop()
      else:ch.append(ex());e=True
      break
     js.append(t.num());t.eat(':');ch.append(ex())
    else:raise ValueError('missing else')
    choice=(js,e)
   else:raise ValueError('unknown operation '+op)
   t.eat(')');sites[s]=form(op,meta,ch,choice);return s
  if kind=='root':d['root']=ex()
  else:
   d['rules']=[]
   while t.peek()=='rule':
    t.pop();p=pats(t);t.eat('->');d['rules'].append({'patterns':p,'body':ex()})
  while t.peek()=='orphan':t.pop();ex()
  t.finish()
 else:
  tokens=' '.join(body).split();names=Names([dec(x.split(':')[0][1:]) for x in tokens if x.startswith(('!','~')) and len(x.split(':')[0])>1])
  def ex(seq):
   stack=[]
   for tok in seq.split():
    if tok.startswith('&'):stack.append(dec(tok[1:]));continue
    a=tok.split(':')
    if len(a)<2 or not a[0].startswith(('!','~')):raise ValueError('invalid postfix token '+tok)
    s=names.take(dec(a[0][1:]) if len(a[0])>1 else None);op=rev[a[1]]
    if a[0][0]!=('~' if isstruct(op) else '!'):raise ValueError('wrong cost marker')
    meta=[];choice=None
    if op in ('read','lit'):arity=0;meta=[dec(a[2])];expected=3
    elif op in ('add','sub','compare','get','let'):arity=2;expected=2
    elif op=='length':arity=1;expected=2
    elif op=='tuple':arity=nat(a[2]);expected=3
    elif op=='call':arity=nat(a[3]);meta=[dec(a[2])];expected=4
    elif op=='make':arity=1;meta=[dec(a[2]),nat(a[3])];expected=4
    elif op=='choose':
     meta=[dec(a[2])];js=[] if a[3]=='-' else list(map(nat,a[3].split(',')));e=['0','1'].index(a[4]);choice=(js,bool(e));arity=1+len(js)+e;expected=5
    if len(a)!=expected or arity<0 or len(stack)<arity:raise ValueError('arity/stack error '+tok)
    ch=stack[-arity:] if arity else []
    if arity:del stack[-arity:]
    sites[s]=form(op,meta,ch,choice);stack.append(s)
   if len(stack)!=1:raise ValueError('one expression expected')
   return stack[0]
  i=0
  if kind=='root':d['root']=ex(body[i]);i+=1
  else:
   d['rules']=[]
   while i<len(body) and body[i].startswith('rule '):
    left,right=body[i].split('->',1);t=Tokens(lex(left));t.eat('rule')
    p=[]
    if t.peek():
     p=[pat(t)]
     while t.peek()==',':t.pop();p.append(pat(t))
    t.finish();d['rules'].append({'patterns':p,'body':ex(right)});i+=1
  while i<len(body):
   if not body[i].startswith('orphan '):raise ValueError('extra body')
   ex(body[i].removeprefix('orphan '));i+=1
 return d
def parse_nested(text):return blocks(text,'nested')
def parse_compact(text):return blocks(text,'compact')
def main():
 a=argparse.ArgumentParser();a.add_argument('way',choices=['encode','decode']);a.add_argument('notation',choices=['nested','compact']);a.add_argument('input');a.add_argument('output');x=a.parse_args();p=pathlib.Path(x.input);q=pathlib.Path(x.output)
 if x.way=='encode':
  g=json.loads(p.read_bytes(),object_pairs_hook=unique);g=g.get('program',g);q.write_text((emit_nested if x.notation=='nested' else emit_compact)(g))
 else:q.write_bytes(canon((parse_nested if x.notation=='nested' else parse_compact)(p.read_text())))
if __name__=='__main__':main()
