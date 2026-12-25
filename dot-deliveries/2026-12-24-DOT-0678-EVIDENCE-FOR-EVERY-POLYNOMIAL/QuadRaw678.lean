import QuadProof678
import QuadMath678
namespace LoomE4.Poly678
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
theorem checkExtract (v1 v2 v3 v4 v5 : Value)
    (h : program.value 1 [v1,v2,v3,v4,v5] = some (.nat 1)) :
    ∃ a b c d r : Nat, v1=.nat a ∧ v2=.nat b ∧ v3=.nat c ∧ v4=.nat d ∧ v5=.nat r ∧ good a b c d r := by
  rw [value_plain (d:=checkDef) rfl rfl] at h
  cases v1 <;> simp [checkBody,ev,evs,evArms,evElse,primEvent,orderOf,order,option,Value.none,Value.empty] at h
  rename_i a
  cases v2 <;> simp [ev,evs,evArms,evElse,primEvent,orderOf,order,option,Value.none,Value.empty] at h
  rename_i b
  cases v3 <;> simp [ev,evs,evArms,evElse,primEvent,orderOf,order,option,Value.none,Value.empty] at h
  rename_i c
  cases v4 <;> simp [ev,evs,evArms,evElse,primEvent,orderOf,order,option,Value.none,Value.empty] at h
  rename_i d
  cases v5 <;> simp [ev,evs,evArms,evElse,primEvent,orderOf,order,option,Value.none,Value.empty] at h
  rename_i r
  rw [calcEquation] at h
  have hg : good a b c d r := by
    by_cases hh : good a b c d r
    · exact hh
    · simp [hh] at h
  exact ⟨a,b,c,d,r,rfl,rfl,rfl,rfl,rfl,hg⟩

theorem mainExtract (x:Value) (h : program.value 2 [x] = some (.nat 1)) :
    ∃ a b c d r : Nat, x=.tuple [.nat a,.nat b,.nat c,.nat d,.nat r] ∧ good a b c d r := by
  rw [value_plain (d:=mainDef) rfl rfl] at h
  cases x with
  | nat k => simp [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,orderOf,order,option,Value.none,Value.empty] at h
  | case c j z => simp [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,orderOf,order,option,Value.none,Value.empty] at h
  | tuple xs =>
    have hlen : xs.length = 5 := by
      by_cases h0:xs.length<5
      · simp [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,orderOf,order,Value.empty,h0] at h
      · by_cases h1:xs.length=5
        · exact h1
        · simp [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,orderOf,order,Value.empty,h0,h1] at h
    rcases xs with _|⟨v1,xs⟩
    · simp at hlen
    rcases xs with _|⟨v2,xs⟩
    · simp at hlen
    rcases xs with _|⟨v3,xs⟩
    · simp at hlen
    rcases xs with _|⟨v4,xs⟩
    · simp at hlen
    rcases xs with _|⟨v5,xs⟩
    · simp at hlen
    have hx : xs = [] := by simpa using hlen
    subst xs
    have hc : program.value 1 [v1,v2,v3,v4,v5] = some (.nat 1) := by
      simpa [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,getEvent,orderOf,order,Value.empty] using h
    obtain ⟨a,b,c,d,r,h1,h2,h3,h4,h5,hg⟩ := checkExtract _ _ _ _ _ hc
    exact ⟨a,b,c,d,r,by simp [h1,h2,h3,h4,h5],hg⟩
theorem yesRight (x : Value) {σ : Schedule} {k : Pair} {o : Outcome}
    (h:Runs program σ x k o) (hy:o.result=.returned (.nat 1)) :
    ∃ a b c d r : Nat, x=.tuple [.nat a,.nat b,.nat c,.nat d,.nat r] ∧
      ∀ num:Int, ∀ den:Nat, 0<den → Nat.Coprime den num.natAbs →
        num*num+((a:Int)-b)*num*den+((c:Int)-d)*den*den ≠ 0 := by
  obtain ⟨a,b,c,d,r,hx,hg⟩ := mainExtract x (value_of_run h hy)
  refine ⟨a,b,c,d,r,hx,?_⟩
  intro num den hd hc
  exact Quadratic678.noReducedRationalRoot a b c d r hg num den hd hc
#print axioms checkExtract
#print axioms mainExtract
#print axioms yesRight
end LoomE4.Poly678
