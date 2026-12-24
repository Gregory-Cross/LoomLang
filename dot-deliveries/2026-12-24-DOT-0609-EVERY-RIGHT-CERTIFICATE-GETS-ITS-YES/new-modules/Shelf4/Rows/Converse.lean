import Shelf4.Rows.Main
namespace LoomE4.ShelfRows
open RowsMath Classical
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem le_ask {m n:Nat}:ask 1 1 0 (.nat m) (.nat n)=some (if m≤n then tr 1 else tr 0) := by
  by_cases h:m<n
  · simp [ask,cmp_nat,h,Nat.le_of_lt h]
  · by_cases he:m=n
    · subst n;simp [ask,cmp_nat]
    · have hn:¬m≤n:=by omega
      simp [ask,cmp_nat,h,he,hn]
theorem validation (rs:List Nat) (n i:Nat) (_hi:i≤rs.length) (hv:Valid n rs):
    program.value 3 [nrows rs,.nat rs.length,.nat i,.nat (2^(n+1))]=some (tr 1) := by
  pbody rowsValid_value body_rowsValid
  by_cases h:i<rs.length
  · have hr:=hv rs[i] (List.getElem_mem h)
    simp [lt_ask,h,onCase,tr,get_nrows rs i h,hr,add_nat]
    exact validation rs n (i+1) (by omega) hv
  · simp [lt_ask,h,onCase,tr]
termination_by rs.length-i
decreasing_by omega

theorem sat_accepts_from (rs:List Nat) (n x i:Nat) (hi:i≤rs.length) (hs:RowsMath.Solves n rs x):
    program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat i]=some yesSat := by
  by_cases hl:i<rs.length
  · rw [sat_step rs n x i hl hs.1,ite_eq_left (hs.2 rs[i] (List.getElem_mem hl))]
    exact sat_accepts_from rs n x (i+1) (by omega) hs
  · have he:i=rs.length:=by omega
    subst i
    exact sat_end rs n x
termination_by rs.length-i
decreasing_by omega

theorem unsat_accepts_from (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length)
    (hs:(a^^^combine (rs.drop i) y)=2^n):
    program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a]=some yesUnsat := by
  by_cases hlt:i<rs.length
  · rw [unsat_step rs n y i a hlt]
    apply unsat_accepts_from rs n _ (i+1) _ (by omega)
    rw [List.drop_eq_getElem_cons hlt,combine_step] at hs
    cases hb:y.testBit 0 <;> simpa [hb] using hs
  · have he:i=rs.length:=by omega
    subst i
    rw [unsat_end]
    simp [List.drop_length,combine] at hs
    simp [hs]
termination_by rs.length-i
decreasing_by omega

theorem entry_sat (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n):
    program.value 7 [question n rs 0 w]=program.value 5 [nrows rs,.nat rs.length,.nat n,.nat w,.nat 0] := by
  have hval:=validation rs n 0 (Nat.zero_le _) hv
  unfold nrows at hval
  rw [frame_eq,mainFrame]
  simp [question,nrows,lengthEvent,getEvent,eq_sem,le_sem,lt_sem,eq_ask,le_ask,lt_ask,add_nat,shl_nat,shl_one,onCase,tr,hval,hw]

theorem entry_unsat (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length):
    program.value 7 [question n rs 1 w]=program.value 6 [nrows rs,.nat rs.length,.nat n,.nat w,.nat 0,.nat 0] := by
  have hval:=validation rs n 0 (Nat.zero_le _) hv
  unfold nrows at hval
  rw [frame_eq,mainFrame]
  simp [question,nrows,lengthEvent,getEvent,eq_sem,le_sem,lt_sem,eq_ask,le_ask,lt_ask,add_nat,shl_nat,shl_one,onCase,tr,hval,hw]

theorem sat_yes_iff (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n):
    program.value 7 [question n rs 0 w]=some yesSat ↔ RowsMath.Solves n rs w := by
  rw [entry_sat n rs w hv hw]
  exact ⟨fun h=>sat_sound h hw, fun h=>sat_accepts_from rs n w 0 (Nat.zero_le _) h⟩

theorem unsat_yes_iff (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length):
    program.value 7 [question n rs 1 w]=some yesUnsat ↔ combine rs w=2^n := by
  rw [entry_unsat n rs w hv hw]
  exact ⟨fun h=>by simpa using unsat_from (Nat.zero_le _) h,
    fun h=>unsat_accepts_from rs n w 0 0 (Nat.zero_le _) (by simpa using h)⟩

theorem sat_answer (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n):
    program.value 7 [question n rs 0 w]=some (if RowsMath.Solves n rs w then yesSat else no) := by
  classical
  rw [entry_sat n rs w hv hw]
  by_cases h:RowsMath.Solves n rs w
  · simpa [h] using sat_accepts_from rs n w 0 (Nat.zero_le _) h
  · rcases sat_outputs rs n w 0 (Nat.zero_le _) hw with hy|hn
    · exact False.elim (h (sat_sound hy hw))
    · simpa [h] using hn

theorem unsat_answer (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length):
    program.value 7 [question n rs 1 w]=some (if combine rs w=2^n then yesUnsat else no) := by
  rw [entry_unsat n rs w hv hw]
  by_cases h:combine rs w=2^n
  · simpa [h] using unsat_accepts_from rs n w 0 0 (Nat.zero_le _) (by simpa using h)
  · rcases unsat_outputs rs n w 0 0 (Nat.zero_le _) with hy|hn
    · exact False.elim (h (by simpa using unsat_from (Nat.zero_le _) hy))
    · simpa [h] using hn

theorem sat_returns_iff (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n):
    (∃ p,Returns program (question n rs 0 w) yesSat p) ↔ RowsMath.Solves n rs w := by
  constructor
  · rintro ⟨p,h⟩
    obtain ⟨o,hr,_,hout,_⟩:=h p
    exact (sat_yes_iff n rs w hv hw).1 (value_of_run hr (hout ⟨Nat.le_refl _,Nat.le_refl _⟩).1)
  · intro h
    exact returns_of_value ((sat_yes_iff n rs w hv hw).2 h)

theorem unsat_returns_iff (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length):
    (∃ p,Returns program (question n rs 1 w) yesUnsat p) ↔ combine rs w=2^n := by
  constructor
  · rintro ⟨p,h⟩
    obtain ⟨o,hr,_,hout,_⟩:=h p
    exact (unsat_yes_iff n rs w hv hw).1 (value_of_run hr (hout ⟨Nat.le_refl _,Nat.le_refl _⟩).1)
  · intro h
    exact returns_of_value ((unsat_yes_iff n rs w hv hw).2 h)
#print axioms sat_yes_iff
#print axioms unsat_yes_iff
#print axioms sat_answer
#print axioms unsat_answer
#print axioms sat_returns_iff
#print axioms unsat_returns_iff
end LoomE4.ShelfRows
