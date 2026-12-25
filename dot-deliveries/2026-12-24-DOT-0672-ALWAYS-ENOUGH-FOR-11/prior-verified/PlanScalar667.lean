import Common646
import Tariff11
import Shelf.Planar.Program
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 25000000
set_option linter.unusedSimpArgs false
def times (n:Nat) (p:Pair):Pair := ⟨n*p.W,n*p.C⟩
def P (B n:Nat):Pair:=times n (cap B)
def tariff (B:Nat):Tariff:=fun _ _=>cap B
def yes:Value:=.case truth 1 .empty
def no:Value:=.case truth 0 .empty
def flag (b:Bool):Value:=if b then yes else no
theorem from_eval {env e v b t o fuel} {a:Out}(h:eval t o env fuel e=some a)
 (hc:Checks program a.asks)(hv:a.v=v)(hb:a.b≤b):BExpr program env e v b:=by
 subst v;exact (eval_sound program t o env fuel e a h hc).weaken hb
theorem from_call {f vs v b e}(hd:program.defs[f]?.map Def.body=some (.plain e))(h:BExpr program vs e v b):BCall program f vs v b:=by
 cases he:program.defs[f]? with
 | none=>simp [he] at hd
 | some d=>simp [he] at hd;exact ⟨d,e,vs,he,Or.inl ⟨hd,rfl⟩,h⟩
theorem loc_cap (B:Nat):localQuote.price≤cap B:=by simp [localQuote,cap,Quote.price,Quote.known,Pair.le_def]
theorem lit_cap (B:Nat):literalQuote.price≤cap B:=by simp [literalQuote,cap,Quote.price,Quote.known,Pair.le_def]
theorem call_cap (B:Nat):callQuote.price≤cap B:=by simp [callQuote,cap,Quote.price,Quote.known,Pair.le_def]
theorem eq_call {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 BCall program 9 [.nat x,.nat y] (flag (decide (x=y))) (P B 4):=by
 apply from_call (e:=eqBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [eqBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨loc_cap _,loc_cap _,(by first | exact compares hB hx hy | exact compares hB hy hy | exact compares hB hx hx),lit_cap _,trivial⟩
  · simp [flag,hlt,heq,yes,no,truth,Value.empty] <;> rfl
  · simp [P,times,Pair.le_def,Nat.mul_succ] <;> omega
theorem le_call {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 BCall program 20 [.nat x,.nat y] (flag (decide (x≤y))) (P B 4):=by
 apply from_call (e:=leBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> by_cases hle:x≤y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [leBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨loc_cap _,loc_cap _,(by first | exact compares hB hx hy | exact compares hB hy hy | exact compares hB hx hx),lit_cap _,trivial⟩
  · simp [flag,hlt,heq,hle,yes,no,truth,Value.empty] <;> rfl
  · simp [P,times,Pair.le_def,Nat.mul_succ] <;> omega
theorem lt_call {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 BCall program 21 [.nat x,.nat y] (flag (decide (x<y))) (P B 4):=by
 apply from_call (e:=ltBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [ltBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨loc_cap _,loc_cap _,(by first | exact compares hB hx hy | exact compares hB hy hy | exact compares hB hx hx),lit_cap _,trivial⟩
  · simp [flag,hlt,heq,yes,no,truth,Value.empty] <;> rfl
  · simp [P,times,Pair.le_def,Nat.mul_succ] <;> omega
#print axioms eq_call
#print axioms le_call
#print axioms lt_call
end LoomE3.Plan667
