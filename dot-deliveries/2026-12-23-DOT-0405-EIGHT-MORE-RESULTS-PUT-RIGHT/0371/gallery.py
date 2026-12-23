"""Uniform JSON adapter for eight exact bound E3 checker families; no certificate search."""
import argparse,copy,hashlib,json,pathlib,subprocess,resource,sys,fcntl,tempfile,os
P=pathlib.Path(__file__).resolve().parent
EV_SHA='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def require(b,m='invalid shape'): 
 if not b:raise ValueError(m)
def obj(v,keys):require(type(v)is dict and set(v)==set(keys.split()),'expected keys '+keys);return v
def integer(x):require(type(x)is int,'expected integer');return x
def nat(x):require(type(x)is int and x>=0,'expected natural');return x
def vec(x,fn=nat):require(type(x)is list,'expected array');return tuple(map(fn,x))
def mat(x,fn=nat):return vec(x,lambda a:vec(a,fn))
def shape(x,m,n,fn=integer):
 y=mat(x,fn);require(len(y)==m and all(len(r)==n for r in y),'wrong matrix shape');return y
def C(name,j,v=()):return ('case',name,j,v)
def z(x):x=integer(x);return C('zrow',0,x) if x>=0 else C('zrow',1,-x-1)
def sign(x):x=integer(x);return (max(0,x),max(0,-x))
def ns(x):return nat(x) if type(x)is int else vec(x,ns)
def linked(v):
 ret=()
 for x in reversed(v):ret=(x,ret)
 return ret
def proof(p):
 if p=={'leaf':True} and type(p['leaf'])is bool:return C('pcert',0)
 obj(p,'g factors')
 def row(r):
  obj(r,'q k t proof');return nat(r['q']),nat(r['k']),nat(r['t']),proof(r['proof'])
 return C('pcert',1,(nat(p['g']),vec(p['factors'],row)))
def query(name,q):
 """Validate question alone. Return adapter and exact expected successful rendered result."""
 k=q.get('claim') if type(q)is dict else None
 if name=='prime':
  obj(q,'n claim');n=nat(q['n']);require(n>=2 and k in ('prime','composite'),'n>=2 and valid claim required')
  return name,('prime.0(⟨⟩)' if k=='prime' else 'composite.0(⟨⟩)')
 if name=='shortest':
  obj(q,'n s t edges claim'+(' distance' if k=='distance' else ''));n=nat(q['n']);s=nat(q['s']);t=nat(q['t']);require(1<=s<=n and 1<=t<=n and k in ('distance','no-path','unbounded'),'invalid vertex/claim')
  for u,v,w in mat(q['edges'],integer):require(1<=u<=n and 1<=v<=n,'edge endpoint')
  if k=='distance':
   a,b=sign(q['distance']);return name,f'shortest.0(⟨{a},{b}⟩)'
  return name,k+'.0(⟨⟩)'
 if name=='pell':
  obj(q,'d claim'+(' x y' if k!='no-minus' else ''));d=nat(q['d']);require(d>=2 and k in ('plus','minus','no-minus'),'Pell domain')
  import math
  require(math.isqrt(d)**2!=d,'square d')
  if k!='no-minus':require(nat(q['x'])>0 and nat(q['y'])>0,'positive pair required')
  return name,f'pell.{("plus","minus","no-minus").index(k)}(⟨⟩)'
 if name=='matrix':
  obj(q,'m n A claim '+('D' if k=='smith' else 'b'));m=nat(q['m']);n=nat(q['n']);shape(q['A'],m,n);require(k in ('smith','infeasible'),'unknown matrix claim')
  if k=='smith':shape(q['D'],m,n)
  else:require(len(vec(q['b'],integer))==m,'wrong b length')
  return ('smith' if k=='smith' else 'integer-obstruction'),'1'
 if name=='planarity':
  obj(q,'n edges claim');n=nat(q['n']);require(k in ('planar','K5','K33'),'bad claim')
  for u,v in mat(q['edges']):require(u<n and v<n,'edge endpoint')
  return name,f'planar.{("planar","K5","K33").index(k)}(⟨⟩)'
 if name=='polynomial':
  obj(q,'coefficients claim');f=vec(q['coefficients'],integer);require(len(f)>=2 and f[-1]==1 and k in ('factor','eisenstein','mod'),'monic nonconstant and method required')
  return name,f'answer.{("factor","eisenstein","mod").index(k)}(⟨⟩)'
 if name=='code':
  obj(q,'n G d claim');n=nat(q['n']);G=vec(q['G'],lambda r:vec(r,nat));require(all(len(r)==n and all(b in (0,1) for b in r) for r in G),'generator shape/bits')
  d=nat(q['d']);require(k in ('plain','too-large','strong','zero','extension') and (d==0 if k=='zero' else d>0),'code claim/d')
  return ('code-extension' if k=='extension' else name),f'code.{("plain","too-large","strong","zero","extension").index(k)}(⟨⟩)'
 if name=='groups':
  obj(q,'A B claim method');A,B=mat(q['A']),mat(q['B']);n=len(A)
  require(n>0 and len(B)==n and all(len(r)==n and all(x<n for x in r) for r in A+B),'group tables same positive order, entries in range')
  require(q['method'] in ('full','generators') and k in ('iso','noniso'),'group claim/method')
  return name,('isomorphic' if k=='iso' else 'nonisomorphic')+'.0(⟨⟩)'
 raise ValueError('unknown checker name')
def payload(name,q,e):
 k=q['claim']
 if name=='prime':
  if k=='prime':obj(e,'proof');p=C('claim',0,proof(e['proof']))
  else:obj(e,'factors');p=C('claim',1,vec(e['factors']))
  return nat(q['n']),p
 if name=='shortest':
  if k=='distance':
   obj(e,'S T P path');c=(0,vec(e['S']),vec(e['T']),vec(e['P'],sign),vec(e['path']))
  elif k=='no-path':obj(e,'S');c=(1,vec(e['S']))
  else:obj(e,'v prefix cycle suffix');c=(2,nat(e['v']),vec(e['prefix']),vec(e['cycle']),vec(e['suffix']))
  return (q['n'],q['s'],q['t'],tuple((u,v,sign(w)) for u,v,w in q['edges']),c)
 if name=='pell':
  obj(e,'a0 period');return (q['d'],q.get('x',0),q.get('y',0),('plus','minus','no-minus').index(k),nat(e['a0']),mat(e['period']))
 if name=='matrix':
  a=(q['m'],q['n'],mat(q['A'],z))
  if k=='smith':
   obj(e,'U Ui V Vi B q');return a+(mat(q['D'],z),*(mat(e[t],z) for t in ('U','Ui','V','Vi','B')),vec(e['q'],z))
  obj(e,'y g q t r');return a+(vec(q['b'],z),vec(e['y'],z),z(e['g']),vec(e['q'],z),z(e['t']),z(e['r']))
 if name=='planarity':
  if k=='planar':obj(e,'rotations darts faces forest');c=tuple(ns(e[t]) for t in ('rotations','darts','faces','forest'))
  else:obj(e,'branches paths owners');c=tuple(ns(e[t]) for t in ('branches','paths','owners'))
  return q['n'],mat(q['edges']),('planar','K5','K33').index(k),c
 if name=='polynomial':
  f=linked(vec(q['coefficients'],z))
  if k=='factor':obj(e,'a b');c=(linked(vec(e['a'],z)),linked(vec(e['b'],z)))
  elif k=='eisenstein':obj(e,'prime shift');c=(nat(e['prime']),nat(e['shift']))
  else:
   obj(e,'rows')
   def rr(x):obj(x,'prime factors');return nat(x['prime']),linked(vec(x['factors'],lambda f:linked(vec(f))))
   c=linked(vec(e['rows'],rr))
  return f,C('claim',('factor','eisenstein','mod').index(k),c)
 if name=='code':
  obj(e,'witness lower')
  return q['n'],mat(q['G']),q['d'],('plain','too-large','strong','zero','extension').index(k),ns(e['witness']),ns(e['lower'])
 if name=='groups':
  obj(e,'A B certificate')
  def group(t,ev):obj(ev,'inverse generators words');return mat(t),vec(ev['inverse']),vec(ev['generators']),mat(ev['words'])
  return group(q['A'],e['A']),group(q['B'],e['B']),int(q['method']=='generators'),C('claim',int(k=='noniso'),vec(e['certificate']))
 raise ValueError('unknown checker')
def unique(pairs):
 d={}
 for k,v in pairs:require(k not in d,'duplicate JSON member');d[k]=v
 return d
def load(b):
 require(len(b)<=8_000_000,'JSON too large');return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('bad number')))
# Anchor template catalog in executable (generated below; checked against exact graph source at assembly).
CAT_SHA='1c1a73768de85e3974b5d41d08a60539d354491307cf02904530d2073a86615c'
def make_start(name,d,w,c):
 obj(d,'question evidence');q=d['question'];ev=d['evidence'];template,expect=query(name,q)
 v=payload(name,q,ev)
 cat=(P/'TEMPLATES.json').read_bytes();require(sha(cat)==CAT_SHA,'template catalog changed')
 row=next(x for x in load(cat) if x['name']==template)
 tb=(P/row['template']).read_bytes();require(sha(tb)==row['sha256'],'template changed');t=load(tb);pool=t['pool'].copy()
 counts=dict(t['declarations']);counts.update(truth=2,order=3,option=2)
 def decode(k):
  x=pool[k]
  if type(x)is int:return x
  if x[0]=='tuple':return tuple(map(decode,x[1]))
  return C(x[1],x[3],decode(x[4]))
 by={decode(k):k for k in pool}
 def install(x):
  if x in by:return by[x]
  if type(x)is int:val=nat(x)
  elif len(x)==4 and x[0]=='case':val=['case',x[1],counts[x[1]],x[2],install(x[3])]
  else:val=['tuple',[install(a) for a in x]]
  k='input_'+str(len(pool));require(k not in pool,'pool label collision');pool[k]=val;by[x]=k;return k
 label=install(v)
 # Bind the exact canonical human question+evidence and exact graph/template and grant.
 bind=sha(raw([name,d,row['sha256'],w,c]));entry=t['program']['entry']
 doc={'batch':'GALLERY0371','start':bind,'context':{'admission':'gallery','admission_map':'map','build':'linux-dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':template+'-'+bind,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':nat(w),'C':nat(c)},'declarations':t['declarations'],'program':t['program'],'selection':[entry,'entry',1],'builtin_pool':t['builtin_pool']}
 return doc,expect
def validate_record(data,doc,expected):
 """Complete record only; verify binding and paid pair/prefix; no independent semantic oracle."""
 require(data.endswith(b'\n'),'incomplete record')
 rows=[load(l) for l in data.splitlines()]
 require(rows and all(type(r)is dict and (r.get('batch'),r.get('start'),r.get('observer'))==(doc['batch'],doc['start'],'ordinary') for r in rows),'record identity mismatch')
 require(len(rows)>1 and rows[-1].get('kind')=='public-projection','no full return record')
 p=rows[-1]['projection']; require(type(p)is dict and sum(k in p for k in ('result','stop','failure'))==1,'bad terminal')
 require('available' not in p and 'selected_debit' not in p,'observer mismatch')
 require(p.get('public_actions')==[] and p.get('later_readable_state')=={},'unexpected effect')
 W,C=doc['grant']['W'],doc['grant']['C'];initial=[W,C];left=initial[:];prefix=0;stopped=False;ctx=None;paid_pair=[0,0];formed={};last_ref=None
 for r in rows[:-1]:
  require(r['kind'] in ('private-event','private-structure'),'invalid body line')
  c=r['start_context']
  if ctx is None:
   ctx=c
   require(c['program']==doc['context']['program'] and c['grant']==doc['grant'] and c['entry']==doc['program']['entry'] and c['descriptors']==doc['context']['descriptors'] and c['admitted_input']==doc['admissions']['input'] and c['selection']==doc['selection'],'context binding mismatch')
  require(c==ctx,'context changed')
  if r['kind']=='private-structure':
   require(r['available']==left and r['committed_prefix']==prefix,'structure balance')
   # A stop inside the subject of a case_of is followed by one cut line for each open subject.
   require(not stopped or r.get('transition')=='analysis-subject-cut','structure after stop')
   continue
  require(not stopped and r['initial']==initial and r['balances_before']==left and r['committed_prefix_before']==prefix,'balance/prefix mismatch')
  d=r['event_debit'];require(type(d)is list and len(d)==2 and all(type(v)is int and v>=0 for v in d),'bad debit')
  term=r['terminal'];require(type(term)is dict and set(term) in ({'commit'},{'stop'},{'commit','stop'}),'bad event terminal')
  paid='commit' in term;commits=[f for f in r['fragments'] if f['phase']=='Commit'];require(len(commits)==int(paid),'commit count')
  if paid:
   prefix+=1;require(d[0]>0 and r['requested']==d and commits[0]['debit']==d and commits[0]['paid_event']==term['commit'] and term['commit']['commit_ordinal']==prefix,'commit mismatch')
   pub=commits[0]['publication'];last_ref=pub.get('reference')
   if isinstance(last_ref,list) and len(last_ref)==2 and last_ref[0]=='formed' and pub.get('interned') is False:
    require(type(last_ref[1]) is int and last_ref[1]==len(formed)+1,'formation name order');formed[last_ref[1]]=pub
  else:require(d==[0,0],'unpaid charge')
  stopped='stop' in term
  left=[left[i]-d[i] for i in (0,1)];paid_pair=[paid_pair[i]+d[i] for i in (0,1)]
  require(min(left)>=0 and r['settled']==left and r['committed_prefix_after']==prefix and r['committed_pair']==paid_pair,'settled mismatch')
 require(stopped==('stop' in p),'stop mismatch')
 if 'stop' in p or 'failure' in p:return ('UNKNOWN',paid_pair,prefix,'run stopped or failed')
 require(prefix>0 and rows[0]['event']=='entry','empty successful prefix')
 val=p['result']
 # Natural output in matrix can be JSON number; other results use literal rendered tag.
 if type(val)is int:val=str(val)
 if val==expected:
  accesses=rows[-1]['private_projection_accesses']
  require(accesses and last_ref==accesses[0]['reference'],'projection not bound to last result reference')
  # Only successful output carrier subset, decode the recorded reference, not a solver.
  def render(ref,active=()):
   k=raw(ref);require(k not in active,'cyclic result');active=active+(k,)
   if ref==['canonical','natural-zero']:return '0'
   if ref==['builtin','empty-tuple']:return '⟨⟩'
   if ref==['builtin','none']:return 'option.0(⟨⟩)'
   if type(ref)is str:
    v=doc['pool'][ref]
    if type(v)is int:return str(v)
    if v[0]=='tuple':return '⟨'+','.join(render(x,active) for x in v[1])+'⟩'
    require(v[0]=='case','unknown pool carrier')
    return f'{v[1]}.{v[3]}('+render(v[4],active)+')'
   require(isinstance(ref,list) and len(ref)==2 and ref[0]=='formed','unknown result reference')
   v=formed[ref[1]]
   if 'natural' in v:return str(v['natural'])
   h=v['header'];slots=v['slots']
   if h['kind']=='tuple':return '⟨'+','.join(render(x,active) for x in slots)+'⟩'
   require(h['kind']=='case' and len(slots)==1,'unknown formed carrier')
   return f'{h["choice"]}.{h["alternative"]}('+render(slots[0],active)+')'
  require(render(last_ref)==expected,'projected result not supported by recorded result value')
  return ('SHOWN',paid_pair,prefix,'the specified claim is shown')
 if val in ('truth.0(⟨⟩)','option.0(⟨⟩)','unknown.0(⟨⟩)','0'):return ('NOT_SHOWN',paid_pair,prefix,'this evidence shows nothing')
 return ('UNKNOWN',paid_pair,prefix,'unexpected returned value; not the requested claim')
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20))
def run(name,d,evaluator,lock,w=1000000,c=1000000,record=None,start=None,expected_sha=EV_SHA):
 try:
  require(type(d)is dict and set(d)<= {'question','evidence'} and 'question' in d,'bad envelope')
  query(name,d['question'])
 except (ValueError,TypeError,KeyError,IndexError,RecursionError) as ex:return dict(status='NOT_A_QUESTION',message=str(ex))
 if d.get('evidence') is None:return dict(status='NOT_SHOWN',message='no evidence supplied')
 try:payload(name,d['question'],d['evidence'])
 except (ValueError,TypeError,KeyError,IndexError,RecursionError) as ex:return dict(status='NOT_SHOWN',message='evidence syntax: '+str(ex))
 try:
  doc,expected=make_start(name,d,w,c);require(sha(pathlib.Path(evaluator).read_bytes())==expected_sha,'wrong evaluator binary')
  b=raw(doc);require(len(b)<=8_000_000,'start too large');key=doc['batch']+'/'+doc['start']
  if start is not None:
   with pathlib.Path(start).open('xb') as dst:dst.write(b)
  with tempfile.TemporaryDirectory() as t:
   f=pathlib.Path(t)/'stdout';err=pathlib.Path(t)/'stderr'
   with open(lock,'a') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX)
    try:
     # The wait may have been long and the lock is the one builds hold: hash again what will be run.
     image=pathlib.Path(evaluator).read_bytes()
     require(sha(image)==expected_sha,'evaluator changed while waiting for the lock')
     # Run the exact checked bytes from a private executable; no path substitution after hash.
     exe=pathlib.Path(t)/'checked-evaluator';exe.write_bytes(image);exe.chmod(0o700)
     with f.open('wb') as o,err.open('wb') as e:
      try:r=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=5,preexec_fn=cap);rc=r.returncode
      except subprocess.TimeoutExpired:rc='timeout'
    finally:fcntl.flock(lk,fcntl.LOCK_UN)
   data=f.read_bytes();error=err.read_bytes()
   if record is not None:
    with pathlib.Path(record).open('xb') as dst:dst.write(data)
   if rc!=0 or error:
    reason='wall timeout' if rc=='timeout' else 'stream cap reached' if len(data)==64*2**20 or len(error)==64*2**20 else 'nonzero exit/stderr'
    return dict(status='UNKNOWN',message='no completed bound claim: '+reason,exit=rc,bytes=len(data),stderr_bytes=len(error),record_sha256=sha(data),input_sha256=sha(b))
   result,pair,E,msg=validate_record(data,doc,expected)
   return dict(status=result,message=msg,price=pair,paid_events=E,expected=expected,input_sha256=sha(b),record_sha256=sha(data),bytes=len(data))
 except (ValueError,TypeError,KeyError,IndexError,RecursionError,OSError,subprocess.SubprocessError,MemoryError,StopIteration) as ex:
  return dict(status='UNKNOWN',message='no completed bound claim: '+type(ex).__name__+': '+str(ex))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('checker');a.add_argument('file');a.add_argument('--evaluator',required=True);a.add_argument('--lock',required=True);a.add_argument('--work',type=int,default=1000000);a.add_argument('--construction',type=int,default=1000000);a.add_argument('--record');a.add_argument('--start');a.add_argument('--binding');args=a.parse_args()
 try:
  expected_sha=EV_SHA
  if args.binding:
   from bind_gallery import verify_receipt
   try:expected_sha=verify_receipt(args.binding,args.evaluator)
   except (ValueError,TypeError,KeyError,OSError) as ex:
    print(json.dumps(dict(status='UNKNOWN',message='invalid machine binding: '+str(ex))))
    print('UNKNOWN: invalid machine binding');sys.exit(1)
  d=load(pathlib.Path(args.file).read_bytes());r=run(args.checker,d,args.evaluator,args.lock,args.work,args.construction,args.record,args.start,expected_sha)
 except (ValueError,TypeError,OSError,RecursionError) as ex:r=dict(status='NOT_A_QUESTION',message=str(ex))
 print(json.dumps(r,ensure_ascii=False))
 print(r['status']+': '+r['message']+(f" (work {r['price'][0]}, construction {r['price'][1]})" if 'price' in r else ' (no completed price)'))
 sys.exit(0 if r['status']=='SHOWN' else 1)
