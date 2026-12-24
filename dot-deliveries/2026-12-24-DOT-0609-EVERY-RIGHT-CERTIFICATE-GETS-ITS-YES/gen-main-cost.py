import json,sys
from pathlib import Path
D=json.load(open(sys.argv[1]));sites=D['program']['definitions']['main']['sites']
defs={'eq':0,'le':1,'lt':2,'rowsValid':3,'sat':5,'unsat':6}
litv={'zero':0,'one':1,'two':2,'three':3,'four':4}
def site(k):return '⟨"main","'+k+'"⟩'
def V(x):return f'(.nat ({x}))'
def origv(s):return V(str(litv[s])) if s in litv else '(.case ⟨"truth",2⟩ 0 (.tuple []))'
def ast(k,env):
 s=sites[k];op=s[0];z=site(k)
 if op=='loc' or op=='local':return f'(.loc {z} {env.index(s[1])})'
 if op=='literal':return f'(.lit {z} {origv(s[1])})'
 if op=='length':return f'(.len {z} {ast(s[1],env)})'
 if op=='get':return f'(.get {z} {ast(s[1],env)} {ast(s[2],env)})'
 if op=='prim':return f'(.prim {z} .{s[1]} {ast(s[2][0],env)} {ast(s[2][1],env)})'
 if op=='call':return f'(.call {z} {defs[s[1]]} ['+','.join(ast(t,env) for t in s[2])+'])'
 if op=='let':return f'(.letIn {z} {ast(s[1],env)} {ast(s[2],["main."+k]+env)})'
 if op=='case_of':
  arms=','.join(f'({i},{ast(t,["arm"+k]+env)})' for i,t in s[3])
  return f'(.caseOf {z} {ast(s[1],env)} ⟨"truth",2⟩ [{arms}] none)'
 raise ValueError(s)
def plus(a,b):return f'({a}+{b})'
def sums(xs):
 if len(xs)==1:return xs[0]
 return plus(xs[0],sums(xs[1:]))
def obtains(ts):
 if len(ts)==1:return f'(obtains_one h{ts[0]})'
 if len(ts)==2:return f'(obtains_two h{ts[0]} h{ts[1]})'
 return f'(obtains_cons h{ts[0]} {obtains(ts[1:])})'
def generate(mode):
 result='(if ∀ r∈rs,dot n r w=r.testBit n then yesSat else no)' if mode==0 else '(if combine rs w=2^n then yesUnsat else no)'
 vars={'n':'n','m':'rs.length','w':'w'};vals={'main.p':(f'(question n rs {mode} w)',None)}
 lines=[]
 chosen={ 's0':1,'s25':1,'s30':1,'s35':1,'s40':1,'s51':1 if mode==0 else 0,'s55':1,'s60':1,'s74':1}
 def walk(k,env,ev):
  s=sites[k];op=s[0];e=ast(k,env);en='['+','.join(ev[x][0] for x in env)+']'
  ty=None;p=None;na=None;z=site(k);proof=None
  def w(t):return walk(t,env,ev)
  if op=='local':
   v,na=ev[s[1]];p='rd';proof='computes_loc rfl'
  elif op=='literal':
   v=origv(s[1]);na=str(litv[s[1]]) if s[1] in litv else None;p='lit';proof='computes_lit'
  elif op=='length':
   a,_,p1=w(s[1]);na='4' if k=='s2' else 'rs.length';v=V(na);p=plus(p1,f'(lengthEvent {a}).1.price');proof=f'computes_len h{s[1]}' if k=="s2" else f'by simpa only [nrows,lengthEvent,List.length_map] using computes_len (s:={z}) h{s[1]}'
  elif op=='get':
   a,_,p1=w(s[1]);b,bb,p2=w(s[2]);na={'s7':'n','s11':None,'s15':str(mode),'s19':'w'}[k];v=V(na) if na is not None else '(nrows rs)'
   p=plus(plus(p1,p2),f'(getEvent {a} {b}).1.price');proof=f'computes_get h{s[1]} h{s[2]}'
  elif op=='prim':
   a,aa,p1=w(s[2][0]);b,bb,p2=w(s[2][1]);na=f'{aa}+{bb}' if s[1]=='add' else f'2^({bb})';v=V(na);p=plus(plus(p1,p2),f'(cp .{s[1]} ({aa}) ({bb}))');proof=f'computes_{s[1]} h{s[2][0]} h{s[2][1]}' if s[1]=='add' else f'by simpa only [shl_one,cp,primEvent] using computes_shl (s:={z}) h{s[2][0]} h{s[2][1]}'
  elif op=='call':
   arg=[w(t) for t in s[2]];ps=[p for _,_,p in arg];aa=[a for _,a,_ in arg];f=s[1]
   if f in ['eq','le','lt']:
    chosen1={'s1':1,'s26':1,'s31':1,'s36':1,'s52':1 if mode==0 else 0,'s56':1,'s61':1,'s75':1}[k]
    v=f'(tr {chosen1})';q=f'(scalarPrice ({aa[0]}) ({aa[1]}))'
    helper=f'({f}Compute ({aa[0]}) ({aa[1]}))'
    proof=f'by simpa [hw,call] using computes_call (s:={z}) (f:={defs[f]}) {obtains(s[2])} (d:=def_{f}) rfl rfl {helper}'
   elif f=='rowsValid':
    v='(tr 1)';q='(rowsPrice rs (2^(n+1)) 0)';helper='(rowsCompute rs n 0 (Nat.zero_le _) hv)';proof=f'computes_call {obtains(s[2])} (d:=def_{f}) rfl rfl {helper}'
   else:
    v=result;q='(satPrice rs n w 0)' if mode==0 else '(unsatPrice rs n w 0 0)'
    helper='(satCompute rs n w 0 (Nat.zero_le _) hw)' if mode==0 else '(unsatCompute rs n w 0 0 (Nat.zero_le _))'
    proof=f'by simpa [call] using computes_call (s:={z}) (f:={defs[f]}) {obtains(s[2])} (d:=def_{f}) rfl rfl {helper}'
   p=plus(plus(sums(ps),'call'),q)
  elif op=='let':
   a,aa,p1=w(s[1]);env2=['main.'+k]+env;ev2={**ev,'main.'+k:(a,aa)}
   v,na,p2=walk(s[2],env2,ev2);p=plus(p1,p2);proof=f'computes_let h{s[1]} h{s[2]}'
  elif op=='case_of':
   a,_,p1=w(s[1]);arm=dict(s[3])[chosen[k]]
   env2=['arm'+k]+env;ev2={**ev,'arm'+k:('(.tuple [])',None)}
   v,na,p2=walk(arm,env2,ev2);p=plus(p1,p2);proof=f'computes_caseOf h{s[1]} rfl h{arm}'
  else:raise ValueError(s)
  lines.append(f'  have h{k} : Computes program {en} {e} {v} {p} := {proof}')
  return v,na,p
 v,_,p=walk('s0',['main.p'],vals)
 name='Sat' if mode==0 else 'Unsat'
 s='''import Shelf4.Rows.RowCost
import Shelf4.Rows.SatCost
import Shelf4.Rows.UnsatCost
namespace LoomE4.ShelfRows.Price
open RowsMath Classical
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
'''
 s+=f'def main{name}Price (n:Nat) (rs:List Nat) (w:Nat):Pair:={p}\n'
 s+=f'theorem main{name}Compute (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^'+('n' if mode==0 else 'rs.length')+f'):\n    Computes program [question n rs {mode} w] body_main {result} (main{name}Price n rs w) := by\n'
 s+='  rw [body_main,main'+name+'Price]\n'+'\n'.join(lines)+'\n  exact hs0\n'
 s+=f'theorem main{name}Returns (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^'+('n' if mode==0 else 'rs.length')+f'):\n Returns program (question n rs {mode} w) {result} (entryQuote.price+main{name}Price n rs w) :=\n program_returns_whole (d:=def_main) rfl rfl (main{name}Compute n rs w hv hw)\n'
 s+=f'#print axioms main{name}Returns\nend LoomE4.ShelfRows.Price\n'
 return name,s
out=Path(sys.argv[2])
for mode in (0,1):
 name,s=generate(mode); (out/('Main'+name+'Cost.lean')).write_text(s)
