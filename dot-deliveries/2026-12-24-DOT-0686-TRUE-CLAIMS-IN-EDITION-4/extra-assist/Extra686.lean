import OldBack686
import Shelf.Double
namespace TrueClaims686
open BothEditions

def doubleProgram : LoomE4.Program := OldBridge686.program LoomE3.ShelfDouble.program

theorem double_plain686 : OldBridge686.Plain LoomE3.ShelfDouble.program := by
  intro d hd
  simp [LoomE3.ShelfDouble.program] at hd
  subst d
  exact ⟨_,rfl⟩

/-- For every true claim n=q+q, the old-operations graph in E4 gives yes
at some exact logical allowance. The evidence is the proposed half q. -/
theorem double_true_e4 (n q:Nat)(h:n=q+q) :
    ∃ p,LoomE4.Returns doubleProgram
      (lift (LoomE3.ShelfDouble.input n q [])) (lift LoomE3.ShelfDouble.yes) p := by
  have he:LoomE3.ShelfDouble.program.value 0 [LoomE3.ShelfDouble.input n q []]=
      some LoomE3.ShelfDouble.yes := by
    rw [LoomE3.ShelfDouble.value]
    simp [LoomE3.ShelfDouble.answer,LoomE3.ShelfDouble.input,h]
  have hv:=OldBridge686.old_value_lift double_plain686 he
  exact LoomE4.returns_of_value hv

/-- Every even natural has such evidence, with no assumption about finding
it by a search or about any pre-selected allowance. -/
theorem even_true_e4 (n:Nat)(h:∃ q,n=q+q):
    ∃ q p,LoomE4.Returns doubleProgram
      (lift (LoomE3.ShelfDouble.input n q [])) (lift LoomE3.ShelfDouble.yes) p := by
  obtain ⟨q,hq⟩:=h
  obtain ⟨p,hp⟩:=double_true_e4 n q hq
  exact ⟨q,p,hp⟩

/-- Any returned yes from the old graph, under any E4 grant or schedule,
implies the actual input presents two naturals with n=q+q. -/
theorem double_sound_e4 {σ x k o}
    (h : LoomE4.Runs doubleProgram σ x k o)
    (hy : o.result = .returned (lift LoomE3.ShelfDouble.yes)) :
    ∃ n q more, x=lift (LoomE3.ShelfDouble.input n q more) ∧ n=q+q := by
  have hv:=LoomE4.value_of_run h hy
  have hv':(OldBridge686.program LoomE3.ShelfDouble.program).value 0 [lift (lower x)]=some (lift LoomE3.ShelfDouble.yes):=by
    rw [lift_lower]; exact hv
  have he:=OldBridge686.old_value_back double_plain686 (vs:=[lower x]) hv'
  rw [lower_lift,LoomE3.ShelfDouble.value] at he
  obtain ⟨n,q,more,hm,hn⟩:=(LoomE3.ShelfDouble.yes_iff (lower x)).mp (Option.some.inj he)
  exact ⟨n,q,more,by rw [←hm,lift_lower],hn⟩

#print axioms double_true_e4
#print axioms even_true_e4
#print axioms double_sound_e4
end TrueClaims686
