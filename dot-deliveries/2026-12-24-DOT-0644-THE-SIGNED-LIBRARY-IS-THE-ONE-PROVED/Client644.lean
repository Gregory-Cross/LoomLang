import Prefix4
import SignedPrices
namespace LoomE4.Signed644
open SignedGraph644
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def user_wrap_body : Expr :=
 .call ⟨"user_wrap","s0"⟩ 0 [.loc ⟨"user_wrap","s1"⟩ 0]
def user_main_body : Expr :=
 .call ⟨"user_main","s0"⟩ 10 [.loc ⟨"user_main","s1"⟩ 0]
def user_wrap : Def := ⟨"user_wrap",1,.plain user_wrap_body⟩
def user_main : Def := ⟨"user_main",1,.plain user_main_body⟩
def appended : Program := Prefix635.extend program [user_wrap,user_main]
def clientProgram : Program := {appended with entry:=11}

-- Every original written target is inside the original list of ten definitions.
theorem libraryClosed : Prefix635.Closed program := by
 refine ⟨by decide,?_⟩
 intro d hd
 change d∈[def_fromNat,def_negative,def_negate,def_abs,def_difference,def_add,def_subtract,def_multiply,def_compare,def_dividePositive] at hd
 simp only [List.mem_cons,List.mem_nil_iff,or_false] at hd
 rcases hd with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
 all_goals decide

-- This is exactly the earlier prefix theorem: same entry and complete outcomes.
theorem oldRuns (σ:Schedule)(x:Value)(k:Pair)(o:Outcome):
 Runs appended σ x k o ↔ Runs program σ x k o :=
 Prefix635.prefix_runs program [user_wrap,user_main] libraryClosed σ x k o

-- Generic use of an old body underneath an old-closed waiting stack.
-- Unrestricted Computes quantifies even over stacks calling new definitions;
-- the prefix reach theorem itself requires this explicit closure premise.
theorem oldBodyPrefix {env:List Value}{e:Expr}{v:Value}{p:Pair}
 (h:Computes program env e v p)(he:Prefix635.closed program.defs.length e=true)
 (k:List Frame)(b:Pair)(t:List Event)(hk:Prefix635.stackClosed program.defs.length k=true):
 ∃ t',Reach appended none ⟨.eval env e,k,b+p,t⟩ ⟨.ret v,k,b,t'⟩ := by
 obtain ⟨t',ht⟩ := h k b t
 exact ⟨t',(Prefix635.prefix_reach program [user_wrap,user_main] libraryClosed none ht ⟨he,hk⟩).1⟩

-- Original exact full-entry price for the library's fromNat.
def originalPrice (n:Nat):Pair:=entryQuote.price+fromCost n
theorem originalReturns (n:Nat):
 Returns program (.nat n) (enc (Signed641.fromNat n)) (originalPrice n) :=
 program_returns_whole (d:=def_fromNat) rfl rfl (from_body n)

-- Reuses existing result, paid trace and cut proof at every grant after adding two defs.
theorem appendedReturns (n:Nat):
 Returns appended (.nat n) (enc (Signed641.fromNat n)) (originalPrice n) := by
 intro k
 obtain ⟨o,ho,hu,hp,hc⟩:=originalReturns n k
 exact ⟨o,(oldRuns none (.nat n) k o).2 ho,
   fun o' ho'=>hu o' ((oldRuns none (.nat n) k o').1 ho'),hp,hc⟩

-- Actual adequate-grant existence, exact paid pair and remainder; no host claim.
theorem originalFunded (n:Nat)(k:Pair)(h:originalPrice n≤k):
 ∃ o,Runs program none (.nat n) k o ∧
 o.result=.returned (enc (Signed641.fromNat n)) ∧ total o.trace=originalPrice n ∧ k=originalPrice n+o.bal := by
 obtain ⟨o,ho,_,hp,_⟩:=originalReturns n k
 exact ⟨o,ho,hp h⟩
theorem appendedFunded (n:Nat)(k:Pair)(h:originalPrice n≤k):
 ∃ o,Runs appended none (.nat n) k o ∧
 o.result=.returned (enc (Signed641.fromNat n)) ∧ total o.trace=originalPrice n ∧ k=originalPrice n+o.bal := by
 obtain ⟨o,ho,_,hp,_⟩:=appendedReturns n k
 exact ⟨o,ho,hp h⟩

-- Changing the entry is NOT a consequence of oldRuns. Use the local
-- construction and two real call rules of the new entry instead.
theorem clientFrom (n:Nat):
 Computes clientProgram [.nat n] body_fromNat (enc (Signed641.fromNat n)) (fromCost n) := by
 unfold body_fromNat Signed641.fromNat enc
 refine Computes.cast (computes_cas (computes_loc rfl)) ?_
 price_eq
theorem clientWrap (n:Nat):
 Computes clientProgram [.nat n] user_wrap_body (enc (Signed641.fromNat n)) (U 2+fromCost n) := by
 unfold user_wrap_body
 refine Computes.cast (computes_call (obtains_one (computes_loc rfl)) (d:=def_fromNat) rfl rfl (clientFrom n)) ?_
 price_eq
theorem clientMain (n:Nat):
 Computes clientProgram [.nat n] user_main_body (enc (Signed641.fromNat n)) (U 4+fromCost n) := by
 unfold user_main_body
 refine Computes.cast (computes_call (obtains_one (computes_loc rfl)) (d:=user_wrap) rfl rfl (clientWrap n)) ?_
 price_eq
def clientPrice (n:Nat):Pair:=entryQuote.price+(U 4+fromCost n)
theorem clientReturns (n:Nat):
 Returns clientProgram (.nat n) (enc (Signed641.fromNat n)) (clientPrice n) :=
 program_returns_whole (d:=user_main) rfl rfl (clientMain n)
theorem clientFunded (n:Nat)(k:Pair)(h:clientPrice n≤k):
 ∃ o,Runs clientProgram none (.nat n) k o ∧
 o.result=.returned (enc (Signed641.fromNat n)) ∧ total o.trace=clientPrice n ∧ k=clientPrice n+o.bal := by
 obtain ⟨o,ho,_,hp,_⟩:=clientReturns n k
 exact ⟨o,ho,hp h⟩

theorem extraClientPrice (n:Nat):clientPrice n=U 5+fromCost n := by
 unfold clientPrice
 apply Pair.ext' <;> simp [entryQuote,Quote.price,Quote.known,U,Pair.add_W,Pair.add_C] <;> omega
#eval fromCost 0
#eval originalPrice 0
#eval clientPrice 0
#print axioms libraryClosed
#print axioms oldRuns
#print axioms oldBodyPrefix
#print axioms appendedReturns
#print axioms originalFunded
#print axioms appendedFunded
#print axioms clientReturns
#print axioms clientFunded
#print axioms extraClientPrice
end LoomE4.Signed644
