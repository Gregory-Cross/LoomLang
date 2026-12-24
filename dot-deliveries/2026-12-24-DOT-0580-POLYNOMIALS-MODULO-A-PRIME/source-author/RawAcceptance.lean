import Acceptance
namespace LoomE3.Poly12
open Generated IntList
set_option maxHeartbeats 8000000
set_option linter.unusedSimpArgs false

/-- Direct helper guard for arbitrary value f: do not assume it is a canonical polynomial.
The exact raw residue calculation must return v and pass f_nlist_eq against the factor product. -/
def RawRowGood (f : Value) (r : Nat × List (List Nat)) : Prop :=
  PrimeList r.1 ∧ r.2≠[] ∧ (∀ g∈r.2,IrGuard r.1 g) ∧
  ∃ v, program.value 26 [f,.nat r.1]=some v ∧
    Accepted 27 [v,nl ((factorProd r.2).map fun a=>intRes a r.1)]

theorem row_raw_pair (f p fs : Value) (h : Accepted 43 [f,.tuple [p,fs]]) :
    ∃ n gs,p=.nat n ∧ fs=fl gs ∧ RawRowGood f (n,gs) := by
  unfold Accepted at h
  rw [f_rowok_value,body_f_rowok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  obtain ⟨hp,h⟩ := cmpGate h
  obtain ⟨hempty,h⟩ := cmpGate h
  obtain ⟨hfs,h⟩ := cmpGate h
  obtain ⟨n,rfl,hn⟩ := prime_extract p hp
  obtain ⟨gs,rfl,hguard⟩ := factors_extract fs (.nat n) hfs
  have hne : gs ≠ [] := by
    intro he; subst gs
    simp [fl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at hempty
  have hg : ∀ g∈gs, IrGuard n g := by
    intro g hf
    obtain ⟨m,hm,hi⟩ := hguard g hf
    cases hm
    exact hi
  have hnpos : 0<n := by unfold PrimeList at hn; omega
  have hprod := actualFactorProd gs
  change program.value 42 [fl gs] = _ at hprod
  simp only [hprod,actualRes (factorProd gs) n hnpos,Option.bind_some] at h
  cases hv : program.value 26 [f,.nat n] with
  | none => simp [hv] at h
  | some v =>
    simp only [hv,Option.bind_some] at h
    exact ⟨n,gs,rfl,rfl,hn,hne,hg,v,hv,cmpYes h⟩

theorem row_raw_extract (f r : Value) (h : Accepted 43 [f,r]) :
    ∃ p fs,r=.tuple [.nat p,fl fs] ∧ RawRowGood f (p,fs) := by
  obtain ⟨p,fs,rfl⟩ := row_shape f r h
  obtain ⟨n,gs,rfl,rfl,hg⟩ := row_raw_pair f p fs h
  exact ⟨n,gs,rfl,hg⟩

theorem rows_raw_extract (f v : Value) (h : Accepted 44 [f,v]) :
    ∃ rs : List (Nat × List (List Nat)),v=rl rs ∧ ∀ r∈rs,RawRowGood f r := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨ha,ht⟩ := rows_pair a t f h
    obtain ⟨p,fs,rfl,hg⟩ := row_raw_extract f a ha
    obtain ⟨rs,rfl,hs⟩ := rows_raw_extract f t ht
    refine ⟨(p,fs)::rs,rfl,?_⟩
    intro r hr
    simp only [List.mem_cons] at hr
    rcases hr with rfl|hr
    · exact hg
    · exact hs r hr
  · unfold Accepted at h
    rw [rows_other v f h0 (by intro a t hh; exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem mod_raw_extract (f v : Value) (h : Accepted 48 [f,v]) :
    ∃ n : Nat, ∃ rs : List (Nat × List (List Nat)), program.value 13 [f]=some (.nat n) ∧ n<8 ∧
      v=rl rs ∧ rs≠[] ∧ (∀ r∈rs,RawRowGood f r) ∧
      ∀ j,1≤j → 2*j≤n-1 → allDegree rs j=false := by
  unfold Accepted at h
  rw [f_mod_value,body_f_mod] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  obtain ⟨hlen,h⟩ := cmpGate h
  obtain ⟨hempty,h⟩ := cmpGate h
  obtain ⟨hrows,h⟩ := cmpGate h
  obtain ⟨rs,rfl,hg⟩ := rows_raw_extract f v hrows
  have hne : rs≠[] := by intro he;subst rs;simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at hempty
  cases hn : program.value 13 [f] with
  | none => simp [hn] at hlen
  | some w =>
    rw [hn] at hlen h
    cases w with
    | nat n =>
      have hlt : n<8 := by
        by_cases hh:n<8
        · exact hh
        · exfalso
          by_cases he:n=8 <;> simp [add_nat,cmp_nat,bridge,hh,he] at hlen
      have hex : excludeDegree rs (n-1) 1=true := by
        simp only [sub_nat,Option.bind_some,excludeVal] at h
        cases he : excludeDegree rs (n-1) 1 <;> simp [he,natBool] at h ⊢
      exact ⟨n,rs,rfl,hlt,rfl,hne,hg,(exclude_iff rs (n-1) 1).1 hex⟩
    | case c j w => simp [cmp,Value.none,bridge] at hlen
    | tuple vs => simp [cmp,Value.none,bridge] at hlen

#print axioms row_raw_extract
#print axioms rows_raw_extract
#print axioms mod_raw_extract
end LoomE3.Poly12
