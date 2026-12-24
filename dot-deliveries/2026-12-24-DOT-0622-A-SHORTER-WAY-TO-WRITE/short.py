#!/usr/bin/env python3
"""Proposed data-only Loom shorthand. No evaluator, arbitrary expression or code execution."""
from pathlib import Path
from collections import defaultdict
import argparse,json,re,sys
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
NAME=r'[A-Za-z_][A-Za-z0-9_-]*'
ID=re.compile(NAME+r'\Z')
NAT=re.compile(r'(?:0|[1-9][0-9]*)\Z')
OPS=set('add sub compare mul divmod shl shr and or xor'.split())
OLD={'add','sub','compare'}
class Refusal(ValueError):pass
def fail(l,msg):raise Refusal(f'line {l}: {msg}')
def need(ok,l,msg):
 if not ok:fail(l,msg)
def name(x,l):
 need(ID.fullmatch(x) is not None,l,'expected a name');return x
def number(x,l):
 need(NAT.fullmatch(x) is not None,l,'expected a natural numeral');return int(x)
def binder(x,l):
 a=x.split('.');need(len(a) in (2,3) and all(ID.fullmatch(y) for y in a),l,'expected full binder d.x or d.r0.x');return x
def tag(x,l):
 a=x.split('.');need(len(a)==2,l,'expected choice.ordinal');return name(a[0],l),number(a[1],l)
def raw(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode('utf-8')
def data(s,l):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,l,'duplicate JSON member');d[k]=v
  return d
 need('\\' not in s,l,'escapes not in short data')
 try:x=json.loads(s,object_pairs_hook=pairs,parse_int=lambda x:number(x,l),parse_float=lambda _:fail(l,'not a natural JSON value'),parse_constant=lambda _:fail(l,'not a natural JSON value'))
 except (ValueError,RecursionError) as e:
  if isinstance(e,Refusal):raise
  fail(l,'invalid JSON data')
 stack=[x]
 while stack:
  y=stack.pop()
  if type(y) is int:need(y>=0,l,'expected natural JSON value')
  elif type(y) is str:need(not any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in y),l,'invalid JSON text')
  elif type(y) is list:stack.extend(y)
  elif type(y) is dict:stack.extend(y.values());stack.extend(y.keys())
  else:need(y is None,l,'not a natural JSON value')
 return x
def choose(x,l):
 need(type(x) is list and all(type(q) is list and len(q)==2 and type(q[0]) is str and type(q[1]) is int and q[1]>=0 for q in x),l,'declarations must be [choice,count] pairs')
 for q in x:name(q[0],l)
 return x
def pool_value(v,l):
 if type(v) is int:return v
 need(type(v) is list and bool(v),l,'pool value must be natural, tuple, case or binary natural')
 if v[0]=='tuple':
  need(len(v)==2 and type(v[1]) is list and all(type(x) is str and ID.fullmatch(x) for x in v[1]),l,'invalid pool tuple')
 elif v[0]=='case':
  need(len(v)==5 and type(v[1]) is str and ID.fullmatch(v[1]) and type(v[2]) is int and type(v[3]) is int and type(v[4]) is str and ID.fullmatch(v[4]),l,'invalid pool case')
 elif v[0]=='natural':
  need(len(v)==3 and type(v[1]) is int and type(v[2]) is str and len(v[2])==v[1]>0 and re.fullmatch('[01]+',v[2]) and (v[1]==1 or v[2][-1]=='1'),l,'invalid binary natural')
 else:fail(l,'unknown pool value')
 return v
def pattern(x,l):
 need(type(x) is list and bool(x),l,'invalid rule pattern')
 if x[0]=='var':need(len(x)==2 and type(x[1]) is str,l,'invalid variable pattern');name(x[1],l);return [x[1]]
 need(x[0]=='con' and len(x)==4 and type(x[1]) is str and type(x[2]) is int and type(x[3]) is list and len(x[3])<=1,l,'invalid constructor pattern')
 name(x[1],l);return [v for y in x[3] for v in pattern(y,l)]
def fresh(stem,used):
 if stem not in used:used.add(stem);return stem
 i=1
 while stem+'_'+str(i) in used:i+=1
 v=stem+'_'+str(i);used.add(v);return v
def form(s,l):
 a=s.split();need(a,l,'missing site expression');op=a[0];v=a[1:]
 def argc(n):need(len(v)==n,l,f'{op} needs {n} operands')
 def refs(xs):return [name(x,l) for x in xs]
 if op in OPS:argc(2);return ['prim',op,refs(v)]
 if op=='local':argc(1);return [op,binder(v[0],l)]
 if op=='literal':argc(1);return [op,name(v[0],l)]
 if op=='tuple':return [op,refs(v)]
 if op in ('let','get'):argc(2);return [op,*refs(v)]
 if op=='length':argc(1);return [op,*refs(v)]
 if op=='case':argc(2);c,j=tag(v[0],l);return [op,c,j,name(v[1],l)]
 if op=='call':need(len(v)>=2,l,'call needs a definition and at least one operand');return [op,name(v[0],l),refs(v[1:])]
 if op=='guard':
  need(len(v)==6 and v[2]=='then' and v[4]=='else',l,'guard needs SUBJECT CHOICE.ORD then YES else NO')
  c,j=tag(v[1],l);return ['case_of',name(v[0],l),c,[[j,name(v[3],l)]],name(v[5],l)]
 if op=='if':
  need(len(v)==7 and v[1] in ('<','==','>') and v[3]=='then' and v[5]=='else',l,'if needs LEFT <|==|> RIGHT then YES else NO')
  return ['short-if',name(v[0],l),{'<':0,'==':1,'>':2}[v[1]],name(v[2],l),name(v[4],l),name(v[6],l)]
 if op=='match':
  need(len(v)>=4 and v[-2]=='else',l,'match needs SUBJECT CHOICE ... else BODY|none')
  arms=[]
  for x in v[2:-2]:
   p=x.split(':');need(len(p)==2,l,'arm needs ORD:BODY');arms.append([number(p[0],l),name(p[1],l)])
  return ['case_of',name(v[0],l),name(v[1],l),arms,None if v[-1]=='none' else name(v[-1],l)]
 fail(l,'unknown site form '+op)
def fold(kind,f,params,op,Z,ONE,SEED,l):
 need(len(params)==(1 if kind=='range' else 2),l,'wrong fold parameter count')
 need(op in OPS,l,'fold needs binary primitive')
 stems=('look test a b done step head tail dec n2 one' if kind=='range' else 'look test idx size t1 done step field t2 i2 tail t3 inc i3 one').split()
 used=set(params);rn={k:fresh(k,used) for k in stems}
 n=lambda k:rn[k];local=lambda p:['local',f+'.'+p];lit=lambda k:['literal',k]
 prim=lambda k,a,b:['prim',k,[n(a),n(b)]]
 if kind=='range':
  p=params[0]
  ss={'look':['case_of',n('test'),'order',[[1,n('done')]],n('step')], 'test':prim('compare','a','b'),'a':local(p),'b':lit(Z),'done':lit(SEED),'step':prim(op,'head','tail'),'head':local(p),'tail':['call',f,[n('dec')]],'dec':prim('sub','n2','one'),'n2':local(p),'one':lit(ONE)}
 else:
  t,i=params
  ss={'look':['case_of',n('test'),'order',[[1,n('done')]],n('step')],'test':prim('compare','idx','size'),'idx':local(i),'size':['length',n('t1')],'t1':local(t),'done':lit(SEED),'step':prim(op,'field','tail'),'field':['get',n('t2'),n('i2')],'t2':local(t),'i2':local(i),'tail':['call',f,[n('t3'),n('inc')]],'t3':local(t),'inc':prim('add','i3','one'),'i3':local(i),'one':lit(ONE)}
 return {'parameters':params,'root':n('look'),'sites':{n(k):ss[k] for k in stems}}
def expand(text):
 need(len(text.encode('utf-8'))<=8000000,1,'source exceeds 8,000,000 bytes')
 defs={};pool={};decl=[];built=[];meta={};maps=defaultdict(list);loc={};costs=[];macro=[];cur=None;entry=None;single=set()
 def mapline(l,*paths):maps[str(l)].extend(paths)
 def once(k,l):need(k not in single,l,'repeated '+k);single.add(k)
 def adddef(f,d,l):
  need(f not in defs,l,'duplicate definition '+f);defs[f]=d;loc[f]=l;mapline(l,'/program/definitions/'+f)
 def params(s,l):
  p=[] if s=='' else [name(x.strip(),l) for x in s.split(',')]
  need(len(p)==len(set(p)) and 'entry' not in p,l,'duplicate or reserved parameter');return p
 for l,line in enumerate(text.splitlines(),1):
  s=line.strip()
  if not s or s.startswith('#'):continue
  if cur is not None:
   d=defs[cur]
   if s=='end':cur=None;continue
   if s.startswith('rule '):
    need('rules'in d,l,'rule outside ruled definition')
    a=s[5:].rsplit(' => ',1);need(len(a)==2,l,'rule needs patterns => body');p=data(a[0],l);need(type(p) is list,l,'rule needs patterns list')
    for x in p:pattern(x,l)
    need(len(p)==len(d['parameters']),l,'rule head arity mismatch')
    d['rules'].append({'patterns':p,'body':name(a[1],l)});mapline(l,f'/program/definitions/{cur}/rules/{len(d["rules"])-1}');continue
   a=s.split(' = ',1);need(len(a)==2,l,'site needs NAME = expression or end');k=name(a[0],l)
   need(k!='entry' and k not in d['parameters'],l,'site clashes with parameter or entry')
   need(k not in d['sites'],l,'duplicate site '+k);d['sites'][k]=form(a[1],l);loc[cur,k]=l;mapline(l,f'/program/definitions/{cur}/sites/{k}');continue
  m=re.fullmatch(r'def ('+NAME+r')\(([^)]*)\) (?:(?:= ('+NAME+r'))|(rules))',s)
  if m:
   f,p,r,rr=m.groups();dd={'parameters':params(p,l)}
   dd.update({'rules':[]} if rr else {'root':r});dd['sites']={};adddef(f,dd,l);cur=f;continue
  m=re.fullmatch(r'fold-(range|tuple) ('+NAME+r')\(([^)]*)\) ('+NAME+r') ('+NAME+r') ('+NAME+r') ('+NAME+r')',s)
  if m:
   k,f,p,op,z,u,seed=m.groups();dd=fold(k,f,params(p,l),op,z,u,seed,l);adddef(f,dd,l);macro.append((f,z,u,seed,l))
   for site in dd['sites']:loc[f,site]=l;mapline(l,f'/program/definitions/{f}/sites/{site}')
   costs.append((l,f,k,op));continue
  a=s.split(maxsplit=1);k=a[0];v=a[1] if len(a)>1 else ''
  if k=='entry':once(k,l);entry=name(v,l);entry_line=l;mapline(l,'/program/entry')
  elif k=='pool':
   z=v.split(maxsplit=1);need(len(z)==2,l,'pool needs name and data');key=name(z[0],l);need(key not in pool,l,'duplicate pool name '+key);pool[key]=pool_value(data(z[1],l),l);mapline(l,'/pool/'+key)
  elif k=='declarations':once(k,l);decl=choose(data(v,l),l);mapline(l,'/declarations')
  elif k=='builtin':
   once(k,l);built=data(v,l);need(type(built) is list and all(type(x) is str and ID.fullmatch(x) for x in built),l,'builtin needs label list');mapline(l,'/builtin_pool')
  elif k in ('start','profile','grant','input','select'):
   once(k,l);z=v.split()
   if k=='start':need(len(z)==2,l,'start needs batch and name');meta[k]=[name(x,l) for x in z];mapline(l,'/batch','/start','/context')
   elif k=='profile':need(len(z)==1 and z[0] in ('a3a-pair','a3b-pair','a4-pair'),l,'unknown edition profile');meta[k]=z[0];mapline(l,'/context/descriptors/profile')
   elif k=='grant':need(len(z)==2,l,'grant needs W C');meta[k]={'W':number(z[0],l),'C':number(z[1],l)};mapline(l,'/grant')
   elif k=='input':need(len(z)==1,l,'input needs label');meta[k]=name(z[0],l);mapline(l,'/admissions','/offered')
   else:
    need(len(z)==2,l,'select needs definition.site and visit');p=z[0].split('.');need(len(p)==2,l,'select needs definition.site');meta[k]=[name(p[0],l),name(p[1],l),number(z[1],l)];mapline(l,'/selection')
  else:fail(l,'unknown directive '+k)
 need(cur is None,len(text.splitlines()) or 1,'missing end')
 need(entry in defs,1,'entry definition missing')
 need('root'in defs[entry] and len(defs[entry]['parameters'])==1,loc[entry],'entry must be unary root')
 need(not meta or set(meta)=={'start','profile','grant','input','select'},1,'incomplete start header')
 for f,z,u,seed,l in macro:need(type(pool.get(z)) is int and pool[z]==0 and type(pool.get(u)) is int and pool[u]==1 and seed in pool,l,'fold requires zero=0, one=1, and seed label')
 # Expand conditionals only now: all explicit site names known, deterministic suffix.
 for f,d in defs.items():
  used=set(d['sites'])|set(d['parameters']);ss={}
  for k,v in d['sites'].items():
   if v[0]=='short-if':
    t=fresh(k+'_guard',used);ss[k]=['case_of',t,'order',[[v[2],v[4]]],v[5]];ss[t]=['prim','compare',[v[1],v[3]]];l=loc[f,k];loc[f,t]=l;mapline(l,f'/program/definitions/{f}/sites/{t}')
   else:ss[k]=v
  d['sites']=ss
 # Pool label closure and cycles; content/admission rules remain evaluator.
 for label,v in pool.items():
  refs=(v[1] if type(v) is list and v[0]=='tuple' else [v[4]] if type(v) is list and v[0]=='case' else [])
  for ref in refs:need(ref in pool,1,'unknown pool label '+ref)
 edges={label:(v[1] if type(v) is list and v[0]=='tuple' else [v[4]] if type(v) is list and v[0]=='case' else []) for label,v in pool.items()}
 state={}
 for label in pool:
  todo=[(label,False)]
  while todo:
   k,done=todo.pop()
   if done:state[k]=2;continue
   need(state.get(k)!=1,1,'cyclic pool reference '+k)
   if state.get(k)==2:continue
   state[k]=1;todo.append((k,True));todo.extend((x,False) for x in reversed(edges[k]))
 for b in built:need(b in pool,1,'unknown builtin pool label '+b)
 if meta:need(meta['input'] in pool,1,'unknown input pool label')
 # Per-definition tree, lexical scope, and arity. Use explicit stack and binder multiplicity.
 for f,d in defs.items():
  sites=d['sites'];seen=set()
  roots=[(d['root'],{f+'.'+p:1 for p in d['parameters']})] if 'root'in d else [
     (r['body'],{f+'.r'+str(i)+'.'+p:1 for pat in r['patterns'] for p in pattern(pat,loc[f])}) for i,r in enumerate(d['rules'])]
  stack=roots[::-1]
  def push_b(env,k):return {**env,k:env.get(k,0)+1}
  while stack:
   k,env=stack.pop();l=loc.get((f,k),loc[f]);need(k in sites,l,'unknown site '+k);need(k not in seen,l,'site reused or cyclic '+k);seen.add(k)
   v=sites[k];op=v[0];children=[]
   if op=='local':need(env.get(v[1],0)==1,l,'unresolved or ambiguous binder '+v[1])
   elif op=='literal':need(v[1] in pool,l,'unknown pool label '+v[1])
   elif op=='let':children=[(v[1],env),(v[2],push_b(env,f+'.'+k))]
   elif op=='case_of':
    children=[(v[1],env)]+[(a[1],push_b(env,f+'.'+k+'.b'+str(i))) for i,a in enumerate(v[3])]
    if v[4] is not None:children.append((v[4],env))
   elif op=='prim':
    need(not meta or meta['profile']=='a4-pair' or v[1] in OLD,l,'primitive belongs to edition 4')
    children=[(x,env) for x in dict.fromkeys(v[2])]
   elif op=='call':
    need(v[1] in defs,l,'unknown definition '+v[1]);need(len(v[2])==len(defs[v[1]]['parameters']),l,'call arity mismatch');children=[(x,env) for x in v[2]]
   elif op=='tuple':children=[(x,env) for x in v[1]]
   elif op=='case':children=[(v[3],env)]
   else:children=[(x,env) for x in v[1:]]
   stack.extend(reversed(children))
  need(seen==set(sites),loc[f],'unreachable site '+next(iter(set(sites)-seen),''))
 pr={'entry':entry,'definitions':defs} if entry_line<min(loc[f] for f in defs) else {'definitions':defs,'entry':entry}
 if not meta:doc={'program':pr,'declarations':decl,'builtin_pool':built,'pool':pool}
 else:
  a,b=meta['start']
  doc={'batch':a,'start':b,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':meta['profile']},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':meta['input']},'offered':['input'],'grant':meta['grant'],'declarations':decl,'program':pr,'selection':meta['select'],'builtin_pool':built}
 return doc,dict(maps),costs
def cost_line(f,k,op):
 if k=='range':
  return f'{f}: continuation W=6+W(compare)+W(sub)+W({op}), C=2+C(sub)+C({op}); terminal W=3+W(compare), C=2. Reads/call explicit, OP after recursive return; entry/external call extra; actual row widths govern.'
 return f'{f}: continuation W=8+W(length)+W(compare)+W(get)+W(add)+W({op}), C=C(length)+2+C(add)+C({op}); terminal W=3+W(length)+W(compare), C=C(length)+2. Reads/call explicit, OP after recursive return; entry/external call extra; actual row widths govern.'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--map',type=Path);a=ap.parse_args()
 try:
  need(a.source.stat().st_size<=8000000,1,'source exceeds 8,000,000 bytes')
  doc,m,c=expand(a.source.read_text(encoding='utf-8'))
  with a.output.open('xb') as f:f.write(raw(doc)+b'\n')
  if a.map:
   with a.map.open('xb') as f:f.write(raw(m)+b'\n')
  for _,f,k,op in c:print(cost_line(f,k,op))
 except (Refusal,OSError,UnicodeError) as e:print('refused: '+str(e),file=sys.stderr);return 2
 return 0
if __name__=='__main__':sys.exit(main())
