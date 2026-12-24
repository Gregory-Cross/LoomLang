"""Emit exact E4 Computes proof terms from the generated Proth wrapper sites."""
from dataclasses import dataclass
from pathlib import Path
import json,sys
doc=json.loads(Path(sys.argv[1]).read_text());defs=doc['program']['definitions'];pool=doc['pool'];idx={k:i for i,k in enumerate(defs)}
@dataclass
class R:
 v:str;p:str='rd';h:str='';n:str|None=None;b:str|None=None;xs:list|None=None
def nat(n,p='rd',h=''):return R(f'(.nat ({n}))',p,h,n=n)
def flag(b,p='rd',h=''):return R(f'(flag ({b}))',p,h,b=b)
def n(x):assert x.n is not None,x;return '('+x.n+')'
def pair(a):return a[0].p if len(a)==1 else f'({a[0].p}+{pair(a[1:])})'
def obtain(a):return f'(obtains_one {a[0].h})' if len(a)==1 else f'(obtains_cons {a[0].h} {obtain(a[1:])})'
class Build:
 def __init__(self,name,env):
  self.name=name;self.env=env;self.map={name+'.'+p:i for i,p in enumerate(defs[name]['parameters'])};self.lines=[]
 def line(self,s):self.lines.append('  '+s)
 def visit(self,s):
  d=defs[self.name]['sites'][s];k=d[0];h='h_'+s;st=f'⟨"{self.name}","{s}"⟩';env='['+','.join(x.v for x in self.env)+']'
  if k=='local':
   i=self.map[d[1]];r=self.env[i];self.line(f'have {h} := computes_loc (P:=program) (env:={env}) (s:={st}) (i:={i}) rfl');return R(r.v,'rd',h,r.n,r.b,r.xs)
  if k=='literal':
   r=nat(str(pool[d[1]]),'lit',h);self.line(f'have {h} := computes_lit (P:=program) (env:={env}) (s:={st}) (v:={r.v})');return r
  if k=='length':
   a=self.visit(d[1]);self.line(f'have {h} := computes_len (s:={st}) {a.h}')
   r=nat(str(len(a.xs))) if a.xs is not None else R(f'(size {a.v})')
   r.p=f'({a.p}+(lengthEvent {a.v}).1.price)';r.h=h;return r
  if k=='get':
   a,b=self.visit(d[1]),self.visit(d[2]);self.line(f'have {h} := computes_get (s:={st}) {a.h} {b.h}')
   r=R(f'(get {a.v} {n(b)})') if a.xs is None else R(**vars(a.xs[int(b.n)]))
   r.p=f'({a.p}+{b.p}+(getEvent {a.v} {b.v}).1.price)';r.h=h;return r
  if k=='prim':
   a,b=map(self.visit,d[2]);op={'and':'band','or':'bor','xor':'bxor'}.get(d[1],d[1])
   self.line(f'have {h} := computes_prim (s:={st}) (op:=.{op}) {a.h} {b.h}')
   r=R(f'(primEvent .{op} {a.v} {b.v}).2')
   if op=='band' and a.b is not None and b.b is not None:
    r=flag(f'({a.b}) && ({b.b})');self.line(f'rw [band_flag] at {h}')
   elif op=='band' and a.n is not None and b.n=='1':
    r=nat(f'{n(a)}%2');self.line(f'rw [and_nat,Nat.and_one_is_mod] at {h}')
   elif op=='shl' and a.n=='1':
    r=nat(f'2^{n(b)}');self.line(f'rw [shl_nat,Nat.shiftLeft_eq,Nat.one_mul] at {h}')
   elif op=='shr' and b.n=='1':
    r=nat(f'{n(a)}/2');self.line(f'rw [shr_nat,Nat.shiftRight_eq_div_pow,Nat.pow_one] at {h}')
   elif op in ('sub','add','mul') and a.n is not None and b.n is not None:
    r=nat(f'{n(a)}'+{'sub':'-','add':'+','mul':'*'}[op]+n(b));self.line(f'rw [{op}_nat] at {h}')
   r.p=f'({a.p}+{b.p}+cp .{op} {a.v} {b.v})';r.h=h;return r
  if k=='call':
   fn=d[1];a=[self.visit(i) for i in d[2]]
   if fn in ('eq','lt'):
    self.line(f'have {h} := {fn}Call (s:={st}) {a[0].h} {a[1].h}');r=flag(f'{fn}B {a[0].v} {a[1].v}')
    pc=f'scalarCost {a[0].v} {a[1].v}'
   else:
    args=' '.join(map(n,a))
    if fn=='pow':
     r=nat(f'{n(a[0])}^{n(a[1])}%{n(a[2])}');pc='powPrice '+args;hyp=' ha hn'
    elif fn=='strong':
     r=flag(f'witnessOK {args}');pc='strongPrice '+args;hyp=' hn ha'
    elif fn=='gate':
     r=flag(f'if gateOK {args} then witnessOK {n(a[0])} {n(a[3])} else false');pc='gatePrice '+args;hyp=''
    elif fn=='verify':
     r=flag(f'if gateOK {args} (2^{n(a[2])}) then witnessOK {n(a[0])} {n(a[3])} else false');pc='verifyPrice '+args;hyp=''
    else:raise ValueError(fn)
    self.line(f'have {h} := computes_call (s:={st}) (f:={idx[fn]}) {obtain(a)} (d:=definition_{fn}) rfl rfl ({fn}Compute {args}{hyp})')
   r.p=f'({pair(a)}+call+{pc})';r.h=h;return r
  raise ValueError(d)
def envstr(a):return '['+','.join(x.v for x in a)+']'
out=''
a=[nat('n'),nat('a')];b=Build('strong',a);res=b.visit('s0')
out+=f'''def strongPrice (n a:Nat):Pair := {res.p}
theorem strongCompute (n a:Nat)(hn:1<n)(ha:a<n) :
  Computes program {envstr(a)} body_strong (flag (witnessOK n a)) (strongPrice n a) := by
  rw [body_strong,strongPrice]
'''+ '\n'.join(b.lines)+f'\n  exact {res.h}\n\n'
# Gate guard and either branch
a=list(map(nat,['n','k','e','a','F']));b=Build('gate',a);root=defs['gate']['sites']['s0'];sub=b.visit(root[1]);guardlines='\n'.join(b.lines)
b.lines=[];b.env=[R('Value.empty')]+a;b.map={k:i+1 for k,i in b.map.items()};yes=b.visit(root[3][0][1]);yeslines='\n'.join(b.lines)
b.lines=[];b.env=a;b.map={k:i-1 for k,i in b.map.items()};no=b.visit(root[4]);nolines='\n'.join(b.lines)
out+=f'''def gatePrice (n k e a F:Nat):Pair :=
  {sub.p} + (if gateOK n k e a F then {yes.p} else {no.p})
theorem gateCompute (n k e a F:Nat) :
  Computes program {envstr(a)} body_gate (flag (if gateOK n k e a F then witnessOK n a else false)) (gatePrice n k e a F) := by
  rw [body_gate,gatePrice]
{guardlines}
  cases h:gateOK n k e a F with
  | false =>
    simp only [Bool.false_eq_true,ite_false]
'''+ '\n'.join('  '+x for x in nolines.splitlines())+f'''
    exact computes_caseOf {sub.h} (by simp [gateOK] at h; simp [flag,primEvent,orderOf,order,analyse,findArm,eqB,ltB,h]) {no.h}
  | true =>
    simp only [ite_true]
    have hh:=h
    simp [gateOK,Bool.and_eq_true] at hh
    have hpos:0<k*F:=Nat.mul_pos hh.2.1 (by omega)
    have hn:1<n:=by omega
    have ha:a<n:=hh.2.2.2.2.2.2
'''+ '\n'.join('  '+x for x in yeslines.splitlines())+f'''
    exact computes_caseOf {sub.h} (by simp [gateOK] at h; simp [flag,primEvent,orderOf,order,analyse,findArm,eqB,ltB,h]) {yes.h}

'''
a=list(map(nat,['n','k','e','a']));b=Build('verify',a);r=b.visit('s0')
out+=f'''def verifyPrice (n k e a:Nat):Pair := {r.p}
theorem verifyCompute (n k e a:Nat) :
  Computes program {envstr(a)} body_verify (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) (verifyPrice n k e a) := by
  rw [body_verify,verifyPrice]
'''+ '\n'.join(b.lines)+f'\n  exact {r.h}\n\n'
# typed shape guard and chosen branch
xs=list(map(nat,['n','k','e','a']));x=R('(input n k e a)',xs=xs);b=Build('check',[x]);root=defs['check']['sites']['s0'];sub=b.visit(root[1]);b.env=[R('Value.empty'),x];b.map={k:i+1 for k,i in b.map.items()};yes=b.visit(root[3][0][1])
out+=f'''def checkPrice (n k e a:Nat):Pair := {sub.p}+{yes.p}
theorem checkCompute (n k e a:Nat) :
  Computes program [input n k e a] body_check (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) (checkPrice n k e a) := by
  rw [body_check,checkPrice]
'''+ '\n'.join(b.lines)+f'\n  exact computes_caseOf {sub.h} (by simp [input,eqB,flag,primEvent,orderOf,order,analyse,findArm,lengthEvent,getEvent]) {yes.h}\n\n'
Path(sys.argv[2]).write_text(out)
# A malformed outer shape never reaches verify; price exact guard + false literal.
b=Build('check',[R('x')]);root=defs['check']['sites']['s0'];sub=b.visit(root[1]);no=b.visit(root[4])
out=f'''def malformedPrice (x:Value):Pair := {sub.p}+{no.p}
theorem badShapeCompute (x:Value)(hs:shape x=false) :
  Computes program [x] body_check (.nat 0) (malformedPrice x) := by
  rw [body_check,malformedPrice]
'''+ '\n'.join(b.lines)+f'''
  have hg : (eqB (size x) (.nat 4) && (eqB (get x 0) (get x 0) &&
    (eqB (get x 1) (get x 1) && (eqB (get x 2) (get x 2) && eqB (get x 3) (get x 3))))) = shape x := rfl
  rw [hg] at {sub.h}
  exact computes_caseOf {sub.h} (by simp [hs,flag,primEvent,orderOf,order,analyse,findArm]) {no.h}

'''
Path(sys.argv[2]).with_suffix('.malformed.inc').write_text(out)
