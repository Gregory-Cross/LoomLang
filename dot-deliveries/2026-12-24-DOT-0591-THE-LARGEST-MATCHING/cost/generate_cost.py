"""Generate proof terms and exact cost expressions from the exact matching source graph."""
import json
from pathlib import Path
from dataclasses import dataclass
p=Path('q0591/delivery/shelf/program.json');doc=json.loads(p.read_text());defs=doc['program']['definitions'];pool=doc['pool'];indices={name:i for i,name in enumerate(defs)}
@dataclass
class R:
 v:str;p:str='rd';h:str='';n:str|None=None;t:str|None=None;b:str|None=None;els:list|None=None
def nat(n,p='rd',h=''):return R(f'(.nat ({n}))',p,h,n=n)
def tup(xs,p='rd',h=''):return R(f'(.tuple ({xs}))',p,h,t=xs)
def flag(b,p='rd',h=''):return R(f'(flag ({b}))',p,h,b=b)
def pair(args):
 if len(args)==1:return args[0].p
 return f'({args[0].p} + {pair(args[1:])})'
def obtain(args):
 if len(args)==1:return f'(obtains_one {args[0].h})'
 return f'(obtains_cons {args[0].h} {obtain(args[1:])})'
def setp(r,p,h):r.p=p;r.h=h;return r
def n(x):assert x.n is not None,x;return f'({x.n})'
def ls(x):assert x.t is not None,x;return f'({x.t})'
def boolval(r):
 if r.b is not None:return r.b
 if r.n in ('0','1'):return 'false' if r.n=='0' else 'true'
 raise ValueError(r)
def call_sem(name,arr):
 a=[x.v for x in arr]
 if name in ('eq','lt'):b=f'{name}B {a[0]} {a[1]}';args=' '.join(a);price=f'scalarCost .compare {args}';return flag(b),price, args
 if name=='edgeOK':sem=f'edgeOK {a[0]} {a[1]} {a[2]}';args=' '.join(a)
 elif name=='edgeEq':sem=f'pairEq {a[0]} {a[1]}';args=' '.join(a)
 elif name=='edgeSeparate':sem=f'pairSeparate {a[0]} {a[1]}';args=' '.join(a)
 elif name=='allEdges':sem=f'allN (fun i=>edgeOK (get {a[0]} i) {a[2]} {a[3]}) {n(arr[1])}';args=f'{a[0]} {a[2]} {a[3]} {n(arr[1])}'
 elif name in ('allRange','hasEdge','separate','hasNat'):
  fun={'allRange':'ltB','hasEdge':'pairEq','separate':'pairSeparate','hasNat':'eqB'}[name]
  quant='anyN' if name in ('hasEdge','hasNat') else 'allN'
  sem=f'{quant} (fun i=>{fun} (get {a[0]} i) {a[2]}) {n(arr[1])}';args=f'{a[0]} {a[2]} {n(arr[1])}'
 elif name=='matching':sem=f'matchN {a[0]} {a[1]} ({ls(arr[0])}.length) {n(arr[2])}';args=f'{ls(arr[0])} {a[1]} {n(arr[2])}'
 elif name=='covered':sem=f'coverN {a[0]} {a[2]} {a[3]} ({ls(arr[2])}.length) ({ls(arr[3])}.length) {n(arr[1])}';args=f'{a[0]} {ls(arr[2])} {ls(arr[3])} {n(arr[1])}'
 elif name=='verify':sem=f'validB {a[0]} {a[1]} '+ ' '.join(ls(x) for x in arr[2:]);args=f'{a[0]} {a[1]} '+ ' '.join(ls(x) for x in arr[2:])
 else:raise ValueError(name)
 return flag(sem),f'{name}Price {args}',args
class Builder:
 def __init__(self,name,env,paramnames,indent='  ',recur=False):
  self.name=name;self.env=env;self.map=dict(zip(paramnames,range(len(paramnames))));self.lines=[];self.indent=indent;self.recur=recur
 def line(self,l):self.lines.append(self.indent+l)
 def visit(self,s):
  d=defs[self.name]['sites'][s];op=d[0];h=f'h_{s}';st=f'⟨"{self.name}","{s}"⟩';env='['+','.join(x.v for x in self.env)+']'
  if op=='local':
   i=self.map[d[1]];a=self.env[i];self.line(f'have {h} := computes_loc (P:=program) (env:={env}) (s:={st}) (i:={i}) rfl');return R(a.v,'rd',h,a.n,a.t,a.b,a.els)
  if op=='literal':
   a=nat(str(pool[d[1]]),'lit',h);self.line(f'have {h} := computes_lit (P:=program) (env:={env}) (s:={st}) (v:={a.v})');return a
  if op=='get':
   a,b=self.visit(d[1]),self.visit(d[2]);self.line(f'have {h} := computes_get (s:={st}) {a.h} {b.h}')
   r=R(f'(get {a.v} {n(b)})') if b.n is not None else R(f'(getEvent {a.v} {b.v}).2')
   if a.els is not None and b.n is not None and b.n.isdigit():r=R(**vars(a.els[int(b.n)]))
   return setp(r,f'({a.p} + {b.p} + (getEvent {a.v} {b.v}).1.price)',h)
  if op=='length':
   a=self.visit(d[1]);self.line(f'have {h} := computes_len (s:={st}) {a.h}')
   r=nat(f'{ls(a)}.length') if a.t is not None else R(f'(size {a.v})')
   if a.els is not None:r=nat(str(len(a.els)))
   return setp(r,f'({a.p} + (lengthEvent {a.v}).1.price)',h)
  if op=='prim':
   a,b=map(self.visit,d[2]);tag={'and':'band','or':'bor','xor':'bxor'}.get(d[1],d[1]);self.line(f'have {h} := computes_prim (s:={st}) (op:=.{tag}) {a.h} {b.h}')
   r=R(f'(primEvent .{tag} {a.v} {b.v}).2')
   if tag in ('band','bor') and a.b is not None and b.b is not None:
    r=flag(f'({a.b}) '+('&&' if tag=='band' else '||')+f' ({b.b})');self.line(f'rw [{tag}_flag] at {h}')
   elif tag=='bxor' and a.b is not None and b.n=='1':
    r=flag(f'!({a.b})');self.line(f'rw [bxor_flag] at {h}')
   elif tag=='sub' and a.n=='n+1' and b.n=='1':
    r=nat('n');self.line(f'rw [sub_one_succ] at {h}')
   elif tag=='add' and a.n is not None and b.n is not None:r=nat(f'{n(a)} + {n(b)}')
   return setp(r,f'({a.p} + {b.p} + cp .{tag} {a.v} {b.v})',h)
  if op=='call':
   t=d[1];arr=[self.visit(i) for i in d[2]];val,price,args=call_sem(t,arr)
   if t in ('eq','lt'):
    self.line(f'have {h} := {t}Call (s:={st}) {arr[0].h} {arr[1].h}')
   else:
    arg='ih' if t==self.name and self.recur else f'({t}Compute {args})'
    self.line(f'have {h} := computes_call (s:={st}) (f:={indices[t]}) {obtain(arr)} (d:=definition_{t}) rfl rfl {arg}')
   return setp(val,f'({pair(arr)} + call + {price})',h)
  raise ValueError((self.name,s,d))
def params(name):
 return [name+'.'+s for s in defs[name]['parameters']]
def gen_helper(name,vs,signature,sem):
 b=Builder(name,vs,params(name));res=b.visit(defs[name]['root']);env='['+','.join(x.v for x in b.env)+']'
 return f'''def {name}Price {signature} : Pair := {res.p}
theorem {name}Compute {signature} :
  Computes program {env} body_{name} (flag ({sem})) ({name}Price {' '.join(signature[1:signature.index(':')].strip().split())}) := by
  rw [body_{name},{name}Price]
'''+ '\n'.join(b.lines)+ f'\n  simpa only [{name if name=="edgeOK" else "pairEq" if name=="edgeEq" else "pairSeparate"},Bool.and_assoc,rd,lit,cp,get,size] using {res.h}\n\n'
out=''
out+=gen_helper('edgeOK',[R('e'),R('l'),R('r')],'(e l r:Value)','edgeOK e l r')
out+=gen_helper('edgeEq',[R('e'),R('f')],'(e f:Value)','pairEq e f')
out+=gen_helper('edgeSeparate',[R('e'),R('f')],'(e f:Value)','pairSeparate e f')
Path('q0591/cost-author/GeneratedHelpers.inc').write_text(out)
def gen_loop(name,vs,sig,args,semantic,simpname):
 # vs uses placeholder n as R.n; replace with 0 or n+1 as needed.
 outres=[]
 for case in ('zero','succ'):
  inp=[nat('0' if case=='zero' else 'n+1') if r.n=='n' else r for r in vs]
  b=Builder(name,inp,params(name),indent='    ',recur=case=='succ')
  root=defs[name]['sites']['s0']
  subj=b.visit(root[1])
  if case=='zero':
   b.env=[R('Value.empty')]+inp;b.map={k:i+1 for k,i in b.map.items()}
   res=b.visit(root[3][0][1]);arg='rfl'
  else:
   res=b.visit(root[4]);arg='(by simp [analyse,findArm,cmp_zero_succ,order])'
  b.line(f'exact computes_caseOf {subj.h} {arg} {res.h}')
  outres.append((subj.p+' + '+res.p,'\n'.join(b.lines)))
 # theorem parameters n at end
 env='['+','.join(x.v for x in vs)+']'
 return f'''def {name}Price {sig} : Nat → Pair
  | 0 => {outres[0][0]}
  | n+1 => {outres[1][0]}
theorem {name}Compute {sig} (n:Nat) :
  Computes program {env} body_{name} (flag ({semantic})) ({name}Price {args} n) := by
  induction n with
  | zero =>
    rw [body_{name},{name}Price]
{outres[0][1]}
  | succ n ih =>
    rw [body_{name},{name}Price]
{outres[1][1]}

'''
out=''
out+=gen_loop('allEdges',[R('x'),nat('n'),R('l'),R('r')],'(x l r:Value)','x l r','allN (fun i=>edgeOK (get x i) l r) n','allN')
out+=gen_loop('allRange',[R('x'),nat('n'),R('a')],'(x a:Value)','x a','allN (fun i=>ltB (get x i) a) n','allN')
out+=gen_loop('hasEdge',[R('x'),nat('n'),R('a')],'(x a:Value)','x a','anyN (fun i=>pairEq (get x i) a) n','anyN')
out+=gen_loop('separate',[R('x'),nat('n'),R('a')],'(x a:Value)','x a','allN (fun i=>pairSeparate (get x i) a) n','allN')
out+=gen_loop('matching',[tup('gs'),R('m'),nat('n')],'(gs:List Value)(m:Value)','gs m','matchN (.tuple gs) m gs.length n','matchN')
out+=gen_loop('covered',[R('g'),nat('n'),tup('ls'),tup('rs')],'(g:Value)(ls rs:List Value)','g ls rs','coverN g (.tuple ls) (.tuple rs) ls.length rs.length n','coverN')
Path('q0591/cost-author/GeneratedLoops.inc').write_text(out)
b=Builder('verify',[R('l'),R('r'),tup('g'),tup('m'),tup('ls'),tup('rs')],params('verify'))
res=b.visit(defs['verify']['root']);env='['+','.join(x.v for x in b.env)+']'
out=f'''def verifyPrice (l r:Value)(g m ls rs:List Value) : Pair := {res.p}
theorem verifyCompute (l r:Value)(g m ls rs:List Value) :
  Computes program {env} body_verify (flag (validB l r g m ls rs)) (verifyPrice l r g m ls rs) := by
  rw [body_verify,verifyPrice]
'''+ '\n'.join(b.lines)+f'\n  exact {res.h}\n\n'
# main: canonical six fields; shape true, successful case arms receives empty binder.
xs=[nat('l'),nat('r'),tup('g'),tup('m'),tup('ls'),tup('rs')]
x=tup('['+','.join(r.v for r in xs)+']');x.els=xs
b=Builder('main',[x],params('main'));root=defs['main']['sites']['s0'];subj=b.visit(root[1])
b.env=[R('Value.empty'),x];b.map={k:i+1 for k,i in b.map.items()}
res=b.visit(root[3][0][1]);env='['+x.v+']'
out+=f'''def mainPrice (l r:Nat)(g m ls rs:List Value) : Pair := {subj.p} + {res.p}
theorem mainCompute (l r:Nat)(g m ls rs:List Value) :
  Computes program {env} body_main (flag (validB (.nat l) (.nat r) g m ls rs)) (mainPrice l r g m ls rs) := by
  rw [body_main,mainPrice]
'''+ '\n'.join(b.lines)+f'\n  exact computes_caseOf {subj.h} (by simp [analyse,findArm,eqB,flag,primEvent,orderOf,order,lengthEvent,getEvent]) {res.h}\n\n'
Path('q0591/cost-author/GeneratedWhole.inc').write_text(out)
