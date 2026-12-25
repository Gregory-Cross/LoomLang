import Shelf4.Pell.Cap.Helpers
namespace LoomE4.PellPair
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open PellGrant LoomE4.PellBody LoomE4.PellShape LoomE4.PellRoute LoomE4.PellQuote LoomE4.PellHelpers
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def no : Value:=.case truth 0 .empty
def yes : Value:=.case ⟨"pell",3⟩ 0 .empty
def alt : Value:=.case ⟨"pell",3⟩ 1 .empty
def cp (x y:Nat):Pair:=localQuote.price+localQuote.price+(compareQuote x y).price
def lp (x:Nat):Pair:=localQuote.price+literalQuote.price+(compareQuote x 0).price
def doneP:Pair:=literalQuote.price+(caseQuote Value.empty).price

def pairModel (x y p q mode:Nat):Value×Pair:=
 if x=p then
   if y=q then ((if mode=0 then yes else alt),cp x p+(cp y q+(lp mode+doneP)))
   else (no,cp x p+(cp y q+doneP))
 else (no,cp x p+doneP)

theorem pair_exact (k x y p q mode:Nat):close prog 100 (k+1) 2 [.nat x,.nat y,.nat p,.nat q,.nat mode]=some (pairModel x y p q mode):=by
  change eval (close prog 100 k) [.nat x,.nat y,.nat p,.nat q,.nat mode] 100 PellGenerated.body_pair=some _
  by_cases hx:x=p <;> by_cases hy:y=q <;> by_cases hm:mode=0 <;> by_cases hxl:x<p <;> by_cases hyl:y<q
  all_goals try omega
  all_goals simp [PellGenerated.body_pair,eval,analyse,findArm,primEvent,orderOf,order,Value.empty,hx,hy,hm,hxl,hyl,Nat.not_lt_zero,pairModel,cp,lp,doneP,no,yes,alt,truth]

def cmpShape : Shape:=.seq (.seq (.event 0) (.event 0)) (.event 3)
def doneShape:Shape:=.seq (.event 0) (.event 6)
def branches (a b c:Shape):Shape:=.branch (.branch a (.branch b (.branch c .empty))) .empty
def pairShape:Shape:=.seq cmpShape (branches doneShape (.seq cmpShape (branches doneShape (.seq cmpShape (branches doneShape doneShape doneShape)) doneShape)) doneShape)
theorem pair_shape (k:Nat):bodyShape (calls k) 100 2=pairShape:=rfl
theorem cp_route {H:Size}{x y}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H):Routed H cmpShape (cp x y):=by
  exact seq_route (seq_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩) (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩)) (event_route (cmp_cap hx hy))
theorem lp_route {H:Size}{x}(hx:LoomE4.bits x≤H)(hH:1≤H.wide):Routed H cmpShape (lp x):=by
  exact seq_route (seq_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩) (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩)) (event_route (cmp_cap hx (by simpa [LoomE4.bits] using hH)))
theorem done_route {H:Size}(hH:1≤H.wide):Routed H doneShape doneP:=by
  exact seq_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩) (event_route (case_cap (by simpa [Value.empty,Value.h] using hH)))
theorem branch0 {H:Size}{a b c p}(h:Routed H a p):Routed H (branches a b c) p:=left_route (left_route h)
theorem branch1 {H:Size}{a b c p}(h:Routed H b p):Routed H (branches a b c) p:=left_route (right_route (left_route h))
theorem branch2 {H:Size}{a b c p}(h:Routed H c p):Routed H (branches a b c) p:=left_route (right_route (right_route (left_route h)))
theorem pair_route {H:Size}{x y p q mode:Nat}(hH:1≤H.wide)(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)(hp:LoomE4.bits p≤H)(hq:LoomE4.bits q≤H)(hm:LoomE4.bits mode≤H)(k:Nat):Routed H (bodyShape (calls k) 100 2) (pairModel x y p q mode).2:=by
  rw [pair_shape]
  by_cases h1:x=p
  · by_cases h2:y=q
    · simp only [pairModel,h1,h2,ite_true]
      exact seq_route (cp_route hp hp) (branch1 (seq_route (cp_route hq hq) (branch1 (seq_route (lp_route hm hH) (branch1 (done_route hH))))))
    · simp only [pairModel,h1,h2,ite_true,ite_false]
      exact seq_route (cp_route hp hp) (branch1 (seq_route (cp_route hy hq) (branch0 (done_route hH))))
  · simp only [pairModel,h1,ite_false]
    exact seq_route (cp_route hx hp) (branch0 (done_route hH))
end LoomE4.PellPair
