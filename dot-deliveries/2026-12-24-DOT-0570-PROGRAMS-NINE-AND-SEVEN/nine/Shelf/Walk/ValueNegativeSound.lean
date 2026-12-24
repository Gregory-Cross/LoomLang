import Shelf.Walk.ValueNegative
import Shelf.Walk.ValueMath
namespace LoomE3.ShortestShelf
open CertifiedWalk
set_option linter.unusedSimpArgs false
theorem negativeMath (q:Input) (v:Nat) (pre cyc post:List Nat) (h:negOK q v pre cyc post) :
    ∀ B:Int, ∃ ws, Walk q.edges q.s q.t ws ∧ cost ws < B := by
  obtain ⟨hv,hn,a,b,c,d,x,y,hpre,hcyc,hpost,hneg⟩:=h
  have hp:=boundedFollow_value q pre (q.n-1) q.s
  have hc:=boundedFollow_value q cyc q.n v
  have ht:=boundedFollow_value q post (q.n-1) v
  rw [hpre] at hp; rw [hcyc] at hc; rw [hpost] at ht
  have ⟨p,_⟩:=boundedSound ({q with t:=v,ids:=pre}:Input) a b hp
  have ⟨m,mc⟩:=boundedSound ({q with n:=q.n+1,s:=v,t:=v,ids:=cyc}:Input) c d (by simpa [Input.walkArgs,Input.graph,followValue] using hc)
  have ⟨t,_⟩:=boundedSound ({q with s:=v,ids:=post}:Input) x y ht
  exact LoomE3.ShortestExist.unboundedMath p m t (by omega)
theorem negativeWholeValue (q:Input) (v:Nat) (pre cyc post:List Nat) :
    program.value program.entry [encodeCert q (negativeCert v pre cyc post)] = some unboundedResult ↔
    checkOK q=true ∧ negOK q v pre cyc post := by
  change program.value 2 [encodeCert q (negativeCert v pre cyc post)] = _ ↔ _
  rw [check_value,dispatch2_value]
  by_cases h:checkOK q=true
  · rw [if_pos h,negative_value]; simp [h]
  · simp [h,Edges.no,unboundedResult,truth,Value.empty]
theorem shelfNegativeRun (q : Input) (v : Nat) (pre cyc post : List Nat)
    {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ (encodeCert q (negativeCert v pre cyc post)) k o)
    (hy : o.result = .returned unboundedResult) :
    ∀ B : Int, ∃ ws, Walk q.edges q.s q.t ws ∧ cost ws < B := by
  exact negativeMath q v pre cyc post ((negativeWholeValue q v pre cyc post).1 (value_of_run hr hy)).2
theorem negativeReturns (q:Input) (v:Nat) (pre cyc post:List Nat) (hc:checkOK q=true) (h:negOK q v pre cyc post) :
    ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p :=
  returns_of_value ((negativeWholeValue q v pre cyc post).2 ⟨hc,h⟩)
#print axioms shelfNegativeRun
#print axioms negativeReturns
end LoomE3.ShortestShelf
