import Shelf4.Rows.Converse
import Shelf4.Rows.Existence
namespace LoomE4.ShelfRows
open RowsMath Classical
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 20000000
theorem sat_any_iff (v:Value):
    (∃ σ k o, Runs program σ v k o ∧ o.result=.returned yesSat) ↔
    ∃ n rs w, v=question n rs 0 w ∧ Valid n rs ∧ RowsMath.Solves n rs w := by
  constructor
  · rintro ⟨σ,k,o,h,hr⟩
    obtain ⟨n,rs,mode,w,hv,hvalid,hs|hu⟩:=rowsRun σ v k o h yesSat (.inl rfl) hr
    · obtain ⟨rfl,_,hs⟩:=hs
      exact ⟨n,rs,w,hv,hvalid,hs⟩
    · simp [yesSat,yesUnsat] at hu
  · rintro ⟨n,rs,w,rfl,hv,hs⟩
    exact value_iff_run.1 ((sat_yes_iff n rs w hv hs.1).2 hs)
theorem unsat_any_iff (v:Value):
    (∃ σ k o, Runs program σ v k o ∧ o.result=.returned yesUnsat) ↔
    ∃ n rs w, v=question n rs 1 w ∧ Valid n rs ∧ w<2^rs.length ∧ combine rs w=2^n := by
  constructor
  · rintro ⟨σ,k,o,h,hr⟩
    obtain ⟨n,rs,mode,w,hv,hvalid,hs|hu⟩:=rowsRun σ v k o h yesUnsat (.inr rfl) hr
    · simp [yesSat,yesUnsat] at hs
    · obtain ⟨rfl,_,hw,_⟩:=hu
      have hh:=value_of_run h hr
      rw [hv] at hh
      exact ⟨n,rs,w,hv,hvalid,hw,(unsat_yes_iff n rs w hvalid hw).1 hh⟩
  · rintro ⟨n,rs,w,rfl,hv,hw,hc⟩
    exact value_iff_run.1 ((unsat_yes_iff n rs w hv hw).2 hc)

theorem unsat_certificate_iff (n:Nat) (rs:List Nat) (hv:Valid n rs):
    RowsMath.Inconsistent n rs ↔ ∃ w, w<2^rs.length ∧ ∃ p,Returns program (question n rs 1 w) yesUnsat p := by
  constructor
  · intro h
    obtain ⟨w,hw,hc⟩:=RowsMath.inconsistent_has_combination n rs hv h
    exact ⟨w,hw,(unsat_returns_iff n rs w hv hw).2 hc⟩
  · rintro ⟨w,hw,hp⟩
    exact contradiction_sound n rs w ((unsat_returns_iff n rs w hv hw).1 hp)

theorem sat_any_return (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n)
    {σ k o v} (h:Runs program σ (question n rs 0 w) k o) (hr:o.result=.returned v):
    v=(if RowsMath.Solves n rs w then yesSat else no) := by
  have hh:=value_of_run h hr
  change program.value 7 [question n rs 0 w]=some v at hh
  rw [sat_answer n rs w hv hw] at hh
  exact (Option.some.inj hh).symm
theorem unsat_any_return (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length)
    {σ k o v} (h:Runs program σ (question n rs 1 w) k o) (hr:o.result=.returned v):
    v=(if combine rs w=2^n then yesUnsat else no) := by
  have hh:=value_of_run h hr
  change program.value 7 [question n rs 1 w]=some v at hh
  rw [unsat_answer n rs w hv hw] at hh
  exact (Option.some.inj hh).symm

#print axioms sat_any_iff
#print axioms unsat_any_iff
#print axioms unsat_certificate_iff
#print axioms sat_any_return
#print axioms unsat_any_return
end LoomE4.ShelfRows
