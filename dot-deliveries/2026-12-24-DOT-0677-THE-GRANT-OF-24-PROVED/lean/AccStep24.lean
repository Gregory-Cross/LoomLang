import Program24
import ExactBody20
import Tariff24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 50000
set_option maxHeartbeats 25000000
set_option linter.unusedSimpArgs false
def snV (x:Bool×Nat):Value:=.case ⟨"signed",2⟩ (if x.1 then 1 else 0) (.nat x.2)
def snListV (xs:List (Bool×Nat)):Value:=.tuple (xs.map snV)
def snRowsV (xs:List (List (Bool×Nat))):Value:=.tuple (xs.map snListV)
def accV (P N:Nat):Value:=.tuple [.nat P,.nat N]
def posNext (P:Nat)(x y:Bool×Nat):Nat:=if x.1=y.1 then P+x.2*y.2 else P
def negNext (N:Nat)(x y:Bool×Nat):Nat:=if x.1=y.1 then N else N+x.2*y.2
def insideGetPrice (i:Nat):Pair:=(.known .getInside (2+bits i) 0:Quote).price
theorem get_sn {xs:List (Bool×Nat)}{i:Nat}{x:Bool×Nat}(h:xs[i]?=some x):
 getEvent (snListV xs) (.nat i)=(.known .getInside (2+bits i) 0,snV x):=by
 simp [snListV,getEvent,h]
theorem get_snRow {xs:List (List (Bool×Nat))}{i:Nat}{r:List (Bool×Nat)}(h:xs[i]?=some r):
 getEvent (snRowsV xs) (.nat i)=(.known .getInside (2+bits i) 0,snListV r):=by
 simp [snRowsV,getEvent,h]
noncomputable def oneOracle (f:Nat)(vs:List Value)(v:Value)(p:Pair):Oracle:=by
 classical
 exact fun g ws=>if g=f ∧ ws=vs then some (v,p) else none
theorem oneOracle_ok {f vs v p}(h:Call program f vs v p):OracleOK program (oneOracle f vs v p):=by
 classical
 intro g ws w q h'
 unfold oneOracle at h'
 split at h'
 · rename_i he; obtain ⟨rfl,rfl⟩:=he;cases h';exact h
 · cases h'
def accAdd (P N:Nat)(x y:Bool×Nat):Pair :=
 (addQuote (if x.1=y.1 then P else N) (x.2*y.2)).price
def alongStepPrice (k P N:Nat)(x y:Bool×Nat):Pair:=
 ⟨16,0⟩ + (compareQuote k 0).price + (subQuote k 1).price + insideGetPrice (k-1) + insideGetPrice (k-1) + (mulQuote x.2 y.2).price + accAdd P N x y
def downStepPrice (col k P N:Nat)(x y:Bool×Nat):Pair:=
 ⟨18,0⟩ + (compareQuote k 0).price + (subQuote k 1).price + insideGetPrice (k-1) + insideGetPrice col + insideGetPrice (k-1) + (mulQuote x.2 y.2).price + accAdd P N x y
def accBasePrice (P N:Nat):Pair:=⟨4,0⟩+(compareQuote 0 0).price+(tupleQuote [.nat P,.nat N]).price
theorem along_base (L R:List (Bool×Nat))(P N:Nat):
 Call program 1 [snListV L,snListV R,.nat 0,.nat P,.nat N] (accV P N) (accBasePrice P N):=by
 refine ⟨alongDef,alongBody,rfl,rfl,eval_sound (o:=fun _ _=>none) (fun _ _ _ _ h=>by cases h) _ 256 _ _ _ ?_⟩
 simp [eval,args,alongBody,accV,accBasePrice,primEvent,analyse,findArm,orderOf,order]
 apply Pair.ext' <;>simp [localQuote,literalQuote,Quote.price,Quote.known] <;>omega
theorem down_base (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(col P N:Nat):
 Call program 2 [snRowsV A,snListV Y,.nat col,.nat 0,.nat P,.nat N] (accV P N) (accBasePrice P N):=by
 refine ⟨downDef,downBody,rfl,rfl,eval_sound (o:=fun _ _=>none) (fun _ _ _ _ h=>by cases h) _ 256 _ _ _ ?_⟩
 simp [eval,args,downBody,accV,accBasePrice,primEvent,analyse,findArm,orderOf,order]
 apply Pair.ext' <;>simp [localQuote,literalQuote,Quote.price,Quote.known] <;>omega
theorem along_step (L R:List (Bool×Nat))(k P N:Nat)(x y:Bool×Nat)(w:Value)(p:Pair)
 (hk:0<k)(hx:L[k-1]?=some x)(hy:R[k-1]?=some y)
 (hrec:Call program 1 [snListV L,snListV R,.nat (k-1),.nat (posNext P x y),.nat (negNext N x y)] w p):
 Call program 1 [snListV L,snListV R,.nat k,.nat P,.nat N] w (alongStepPrice k P N x y+p):=by
 let o:=oneOracle 1 [snListV L,snListV R,.nat (k-1),.nat (posNext P x y),.nat (negNext N x y)] w p
 refine ⟨alongDef,alongBody,rfl,rfl,eval_sound (oneOracle_ok hrec) _ 256 _ _ _ ?_⟩
 obtain ⟨sx,a⟩:=x;obtain ⟨sy,b⟩:=y
 have gx:=get_sn hx
 have gy:=get_sn hy
 have hkn:k≠0:=by omega
 classical
 cases sx <;>cases sy <;>
   simp [eval,args,alongBody,gx,gy,snV,posNext,negNext,oneOracle,primEvent,analyse,findArm,orderOf,order,hk,hkn,alongStepPrice,insideGetPrice,accAdd] <;>
   apply Pair.ext' <;>simp [localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;>omega
theorem down_step (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(col k P N:Nat)
 (row:List (Bool×Nat))(x y:Bool×Nat)(w:Value)(p:Pair)
 (hk:0<k)(hr:A[k-1]?=some row)(hx:row[col]?=some x)(hy:Y[k-1]?=some y)
 (hrec:Call program 2 [snRowsV A,snListV Y,.nat col,.nat (k-1),.nat (posNext P x y),.nat (negNext N x y)] w p):
 Call program 2 [snRowsV A,snListV Y,.nat col,.nat k,.nat P,.nat N] w (downStepPrice col k P N x y+p):=by
 let o:=oneOracle 2 [snRowsV A,snListV Y,.nat col,.nat (k-1),.nat (posNext P x y),.nat (negNext N x y)] w p
 refine ⟨downDef,downBody,rfl,rfl,eval_sound (oneOracle_ok hrec) _ 256 _ _ _ ?_⟩
 obtain ⟨sx,a⟩:=x;obtain ⟨sy,b⟩:=y
 have gr:=get_snRow hr
 have gx:=get_sn hx
 have gy:=get_sn hy
 have hkn:k≠0:=by omega
 classical
 cases sx <;>cases sy <;>
   simp [eval,args,downBody,gr,gx,gy,snV,posNext,negNext,oneOracle,primEvent,analyse,findArm,orderOf,order,hk,hkn,downStepPrice,insideGetPrice,accAdd] <;>
   apply Pair.ext' <;>simp [localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;>omega
#print axioms along_base
#print axioms down_base
#print axioms along_step
#print axioms down_step
end LoomE4.Inequalities
