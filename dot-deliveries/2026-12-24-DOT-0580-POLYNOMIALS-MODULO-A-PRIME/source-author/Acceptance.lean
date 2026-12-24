import Shelf.Poly.IrDegrees
import Shelf.Poly.Exclude
import Shelf.Poly.FactorProd
import Shelf.Poly.ResidueDischarge
import Shelf.Poly.MainExtract
import Shelf.Poly.IntListMath
namespace LoomE3.Poly12
open Generated IntList
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 8000000

def Accepted (f : Nat) (args : List Value) : Prop := program.value f args = some (.nat 1)
def PrimeList (p : Nat) : Prop := p=2 ∨ p=3 ∨ p=5 ∨ p=7

def IrGuard (p : Nat) (fs : List Nat) : Prop :=
  2 ≤ fs.length ∧ fs.getLastD 0 = 1 ∧ PolyMath.Reduced p fs ∧
  ∀ d : List Nat, 0<d.length → 2*d.length≤fs.length-1 → PolyMath.Reduced p d →
    ¬ PolyMath.Factor p fs (d++[1])

theorem resvalid_other (v p : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 28 [v,p] = some (.nat 0) := by
  rw [f_resvalid_value,body_f_resvalid];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem resvalid_pair (a t : Value) (p : Nat) :
    program.value 28 [.tuple [a,t],.nat p] =
      match a with
      | .nat n => if n<p then (program.value 28 [t,.nat p]).bind fun w => cmp w (.nat 1) (some (.nat 0)) (some (.nat 1)) (some (.nat 0)) else some (.nat 0)
      | _ => some Value.none := by
  rw [f_resvalid_value,body_f_resvalid];read
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,bridge]
  cases a <;> simp [cmp,bridge,Value.none,option]
  rename_i n
  by_cases hn:n<p <;> simp [hn,bridge,cmp_nat]

theorem cmpYes {w : Option Value} (h : (w.bind fun x => cmp x (.nat 1) (some (.nat 0)) (some (.nat 1)) (some (.nat 0)))=some (.nat 1)) :
    w=some (.nat 1) := by
  cases w with
  | none => simp at h
  | some w =>
    cases w <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases he:n=1
    · subst n; rfl
    · simp [he] at h

theorem resvalid_extract (v : Value) (p : Nat) (h : Accepted 28 [v,.nat p]) :
    ∃ fs : List Nat, v=nl fs ∧ PolyMath.Reduced p fs := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp [PolyMath.Reduced]⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    unfold Accepted at h
    rw [resvalid_pair] at h
    cases a with
    | nat n =>
      by_cases hn:n<p
      · simp only [hn,ite_true] at h
        obtain ⟨fs,rfl,hf⟩ := resvalid_extract t p (cmpYes h)
        exact ⟨n::fs,rfl,by simpa [PolyMath.Reduced,hn] using hf⟩
      · simp [hn] at h
    | case c j w => simp [Value.none] at h
    | tuple vs => simp [Value.none] at h
  · unfold Accepted at h
    rw [resvalid_other v (.nat p) h0 (by intro a t hh;exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem irred_typed (p : Nat) (fs : List Nat) (h : Accepted 40 [nl fs,.nat p]) : IrGuard p fs := by
  unfold Accepted at h
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases fs with
  | nil => simp [nl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at h
  | cons a as =>
    cases as with
    | nil => simp [nl,Value.empty,lengthEvent,getEvent,qNE20,qNE00,cmp_nat,bridge] at h
    | cons b bs =>
      have hlast := lastNat a (b::bs)
      have hres := resValid (a::b::bs) p
      have hlen := nl_len (a::b::bs)
      by_cases hr : PolyMath.Reduced p (a::b::bs)
      · have hv : program.value 28 [nl (a::b::bs),.nat p] = some (.nat 1) := by
          change (∀ x ∈ a::b::bs,x<p) at hr
          rw [hres, if_pos hr]
        by_cases ht : (a::b::bs).getLastD 0=1
        · rw [ht] at hlast
          simp only [nl] at hlast hv hlen
          simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hlast,hv,hlen,sub_nat] at h
          refine ⟨by simp,ht,hr,?_⟩
          exact noSmallMonicDivisor p (by have hh := hr 1 (ht ▸ lastMem a (b::bs));omega) (a::b::bs) hr ((a::b::bs).length-1) (by simpa [nl] using h)
        · simp only [nl] at hlast hv hlen
          have ht' : (b::bs).getLast?.getD 0 ≠ 1 := by simpa [List.getLastD_eq_getLast?] using ht
          simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hlast,hv,hlen,sub_nat,ht'] at h
      · have hv : program.value 28 [nl (a::b::bs),.nat p] = some (.nat 0) := by
          change ¬ (∀ x ∈ a::b::bs,x<p) at hr
          rw [hres, if_neg hr]
        simp only [nl] at hv
        simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hv] at h

theorem cmpGate {a b : Option Value}
    (h : (a.bind fun w => cmp w (.nat 1) (some (.nat 0)) b (some (.nat 0))) = some (.nat 1)) :
    a=some (.nat 1) ∧ b=some (.nat 1) := by
  cases a with
  | none => simp at h
  | some v =>
    cases v <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases hn:n=1
    · subst n; simpa using h
    · simp [hn] at h

theorem irred_resvalid (v p : Value) (h : Accepted 40 [v,p]) : Accepted 28 [v,p] := by
  unfold Accepted at *
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  exact (cmpGate (cmpGate (cmpGate h).2).2).1

theorem irred_nonempty (v p : Value) (h : Accepted 40 [v,p]) : v ≠ .tuple [] := by
  intro hz
  subst v
  unfold Accepted at h
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp [lengthEvent,qNE00,cmp_nat,bridge] at h

theorem resvalid_nonempty_nat (v p : Value) (h : Accepted 28 [v,p]) (hne : v ≠ .tuple []) : ∃ n,p=.nat n := by
  by_cases hp:∃ n,p=.nat n
  · exact hp
  · by_cases hv:∃ a t,v=.tuple [a,t]
    · obtain ⟨a,t,rfl⟩ := hv
      unfold Accepted at h
      rw [f_resvalid_value,body_f_resvalid] at h
      simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
      simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,bridge] at h
      cases p with
      | nat n => exact ⟨n,rfl⟩
      | case c j w => cases a <;> simp [cmp,Value.none,bridge] at h
      | tuple vs => cases a <;> simp [cmp,Value.none,bridge] at h
    · unfold Accepted at h
      rw [resvalid_other v p hne (by intro a t he; exact hv ⟨a,t,he⟩)] at h
      cases h

theorem irred_extract (v p : Value) (h : Accepted 40 [v,p]) :
    ∃ n fs,p=.nat n ∧ v=nl fs ∧ IrGuard n fs := by
  have hr := irred_resvalid v p h
  obtain ⟨n,rfl⟩ := resvalid_nonempty_nat v p hr (irred_nonempty v p h)
  obtain ⟨fs,rfl,_⟩ := resvalid_extract v n hr
  exact ⟨n,fs,rfl,rfl,irred_typed n fs h⟩

theorem factors_other (v p : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 41 [v,p] = some (.nat 0) := by
  rw [f_factorsok_value,body_f_factorsok];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem factors_pair (a t p : Value) (h : Accepted 41 [.tuple [a,t],p]) :
    Accepted 40 [a,p] ∧ Accepted 41 [t,p] := by
  unfold Accepted at *
  rw [f_factorsok_value,body_f_factorsok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  exact cmpGate h

theorem factors_extract (v p : Value) (h : Accepted 41 [v,p]) :
    ∃ fs : List (List Nat),v=fl fs ∧ ∀ f∈fs, ∃ n,p=.nat n ∧ IrGuard n f := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨ha,ht⟩ := factors_pair a t p h
    obtain ⟨n,f,hp,rfl,hf⟩ := irred_extract a p ha
    obtain ⟨fs,rfl,hs⟩ := factors_extract t p ht
    refine ⟨f::fs,rfl,?_⟩
    intro g hg
    simp only [List.mem_cons] at hg
    rcases hg with rfl|hg
    · exact ⟨n,hp,hf⟩
    · exact hs g hg
  · unfold Accepted at h
    rw [factors_other v p h0 (by intro a t hh; exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem prime_extract (v : Value) (h : Accepted 22 [v]) : ∃ n, v=.nat n ∧ PrimeList n := by
  cases v with
  | nat n =>
    unfold Accepted at h
    rw [primeVal] at h
    refine ⟨n,rfl,?_⟩
    unfold PrimeList
    split at h
    · assumption
    · cases h
  | tuple vs =>
    unfold Accepted at h
    rw [f_prime_value,body_f_prime] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    simp [cmp,bridge,Value.none] at h
  | case c j w =>
    unfold Accepted at h
    rw [f_prime_value,body_f_prime] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    simp [cmp,bridge,Value.none] at h

def RowGood (as : List Int) (r : Nat × List (List Nat)) : Prop :=
  PrimeList r.1 ∧ r.2 ≠ [] ∧ (∀ f∈r.2,IrGuard r.1 f) ∧
  as.map (fun a => intRes a r.1) = (factorProd r.2).map (fun a => intRes a r.1)

theorem row_shape (f r : Value) (h : Accepted 43 [f,r]) : ∃ p fs,r=.tuple [p,fs] := by
  by_cases hr:∃ p fs,r=.tuple [p,fs]
  · exact hr
  · unfold Accepted at h
    rw [f_rowok_value,body_f_rowok] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    cases r with
    | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none] at h
    | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none] at h
    | tuple rs =>
      cases rs with
      | nil => simp [lengthEvent,qNatEq,cmp_nat] at h
      | cons a as =>
        cases as with
        | nil => simp [lengthEvent,qNatEq,cmp_nat] at h
        | cons b bs =>
          cases bs with
          | nil => exact False.elim (hr ⟨a,b,rfl⟩)
          | cons c cs =>
            have hn : (a::b::c::cs).length ≠ 2 := by simp
            simp [lengthEvent,qNatEq,cmp_nat,hn] at h

theorem row_pair (as : List Int) (p fs : Value) (h : Accepted 43 [pl as,.tuple [p,fs]]) :
    ∃ n gs,p=.nat n ∧ fs=fl gs ∧ RowGood as (n,gs) := by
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
  have hg : ∀ f∈gs, IrGuard n f := by
    intro f hf
    obtain ⟨m,hm,hi⟩ := hguard f hf
    cases hm
    exact hi
  have hnpos : 0<n := by unfold PrimeList at hn; omega
  have hprod := actualFactorProd gs
  change program.value 42 [fl gs] = _ at hprod
  simp only [actualRes as n hnpos,hprod,actualRes (factorProd gs) n hnpos,Option.bind_some] at h
  have heq := cmpYes h
  rw [nlistEq] at heq
  split at heq
  · exact ⟨n,gs,rfl,rfl,hn,hne,hg,by assumption⟩
  · cases heq

theorem row_extract (as : List Int) (r : Value) (h : Accepted 43 [pl as,r]) :
    ∃ p fs,r=.tuple [.nat p,fl fs] ∧ RowGood as (p,fs) := by
  obtain ⟨p,fs,rfl⟩ := row_shape (pl as) r h
  obtain ⟨n,gs,rfl,rfl,hg⟩ := row_pair as p fs h
  exact ⟨n,gs,rfl,hg⟩

theorem rows_other (v f : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 44 [f,v] = some (.nat 0) := by
  rw [f_rowsok_value,body_f_rowsok];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem rows_pair (a t f : Value) (h : Accepted 44 [f,.tuple [a,t]]) :
    Accepted 43 [f,a] ∧ Accepted 44 [f,t] := by
  unfold Accepted at *
  rw [f_rowsok_value,body_f_rowsok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  exact cmpGate h

theorem rows_extract (as : List Int) (v : Value) (h : Accepted 44 [pl as,v]) :
    ∃ rs : List (Nat × List (List Nat)),v=rl rs ∧ ∀ r∈rs,RowGood as r := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨ha,ht⟩ := rows_pair a t (pl as) h
    obtain ⟨p,fs,rfl,hg⟩ := row_extract as a ha
    obtain ⟨rs,rfl,hs⟩ := rows_extract as t ht
    refine ⟨(p,fs)::rs,rfl,?_⟩
    intro r hr
    simp only [List.mem_cons] at hr
    rcases hr with rfl|hr
    · exact hg
    · exact hs r hr
  · unfold Accepted at h
    rw [rows_other v (pl as) h0 (by intro a t hh; exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem pl_len (as : List Int) : program.value 13 [pl as] = some (.nat as.length) := by
  -- pl is vl mapped z; inspect its definition.
  unfold pl
  simpa using lenVal (as.map IntList.z)

theorem mod_extract (as : List Int) (v : Value) (h : Accepted 48 [pl as,v]) :
    ∃ rs : List (Nat × List (List Nat)),v=rl rs ∧ rs≠[] ∧ as.length<8 ∧
      (∀ r∈rs,RowGood as r) ∧ ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false := by
  unfold Accepted at h
  rw [f_mod_value,body_f_mod] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  obtain ⟨hlen,h⟩ := cmpGate h
  obtain ⟨hempty,h⟩ := cmpGate h
  obtain ⟨hrows,h⟩ := cmpGate h
  obtain ⟨rs,rfl,hg⟩ := rows_extract as v hrows
  have hne : rs ≠ [] := by intro he;subst rs;simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at hempty
  have hlt : as.length<8 := by
    by_cases hn : as.length < 8
    · exact hn
    · exfalso
      by_cases he:as.length=8 <;> simp [pl_len,add_nat,cmp_nat,bridge,hn,he] at hlen
  have hex : excludeDegree rs (as.length-1) 1=true := by
    simp only [pl_len,sub_nat,Option.bind_some,excludeVal] at h
    cases he : excludeDegree rs (as.length-1) 1 <;> simp [he,natBool] at h ⊢
  exact ⟨rs,rfl,hne,hlt,hg, (exclude_iff rs (as.length-1) 1).1 hex⟩

theorem cmpGateResult {a b : Option Value} {r : Value}
    (hn : r ≠ .nat 0) (hno : r ≠ Value.none)
    (h : (a.bind fun w => cmp w (.nat 1) (some (.nat 0)) b (some (.nat 0))) = some r) :
    a=some (.nat 1) ∧ b=some r := by
  cases a with
  | none => simp at h
  | some v =>
    cases v <;> simp [cmp,Value.none] at h
    all_goals try exact False.elim (hno (by rw [← h];rfl))
    rename_i n
    by_cases he:n=1
    · subst n; simpa using h
    · simp [he] at h
      exact False.elim (hn h.symm)

theorem claim2_extract (as : List Int) (cert : Value)
    (h : program.value 49 [pl as,cert] = some (ans 2)) :
    ∃ v, cert=.case ⟨"claim",3⟩ 2 v ∧ Accepted 48 [pl as,v] := by
  rw [f_claim_value,body_f_claim] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_cas,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases cert with
  | nat n => simp [onCase,Value.none,ans,option] at h
  | tuple vs => simp [onCase,Value.none,ans,option] at h
  | case c j v =>
    by_cases hc : c=⟨"claim",3⟩
    · subst c
      simp only [onCase,ite_true] at h
      have hn : ans 2 ≠ Value.nat 0 := by simp [ans]
      have hno : ans 2 ≠ Value.none := by simp [ans,Value.none,option]
      by_cases h0 : 0=j
      · subst j
        simp only [ite_true] at h
        have h' := (cmpGateResult hn hno (cmpGateResult hn hno h).2).2
        simp [ans] at h'
      · simp only [h0,ite_false] at h
        by_cases h1:1=j
        · subst j
          simp only [ite_true] at h
          have h' := (cmpGateResult hn hno (cmpGateResult hn hno h).2).2
          simp [ans] at h'
        · simp only [h1,ite_false] at h
          by_cases h2:2=j
          · subst j
            simp only [ite_true] at h
            exact ⟨v,rfl,(cmpGateResult hn hno h).1⟩
          · simp [h2] at h
    · simp [onCase,hc,Value.none,ans,option] at h

theorem runAnswerTwo_extract {x σ k o} (h : Runs program σ x k o) (hr : o.result=.returned (ans 2)) :
    ∃ as : List Int,∃ rs : List (Nat × List (List Nat)),
    x=.tuple [pl as,.case ⟨"claim",3⟩ 2 (rl rs)] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
    rs≠[] ∧ as.length<8 ∧ (∀ r∈rs,RowGood as r) ∧
    ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false := by
  obtain ⟨as,cert,hx,hl,ht,hc⟩ := run_monic h hr
  obtain ⟨v,rfl,hm⟩ := claim2_extract as cert hc
  obtain ⟨rs,rfl,hn,hlen,hg,he⟩ := mod_extract as v hm
  exact ⟨as,rs,hx,hl,ht,hn,hlen,hg,he⟩

def imod (p : Nat) (as : List Int) : List Nat := as.map fun a => intRes a p

theorem intRes_cast (a : Int) (p : Nat) (hp : 0<p) :
    (intRes a p : Int) = a % (p:Int) := by
  unfold intRes
  simp only [Int.ofNat_eq_natCast]
  exact Int.toNat_of_nonneg (Int.emod_nonneg _ (Int.natCast_ne_zero.mpr (by omega)))

theorem imod_reduced (p : Nat) (hp : 0<p) (as : List Int) : PolyMath.Reduced p (imod p as) := by
  intro n hn
  obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hn
  unfold intRes
  simp only [Int.ofNat_eq_natCast]
  exact (Int.toNat_lt (Int.emod_nonneg _ (Int.natCast_ne_zero.mpr (by omega)))).2 (Int.emod_lt_of_pos _ (Int.natCast_pos.mpr hp))

theorem coeff_imod (p : Nat) (hp : 0<p) (as : List Int) (i : Nat) :
    (PolyMath.coeff (imod p as) i : Int) = coeffZ as i % (p:Int) := by
  induction as generalizing i with
  | nil => simp [imod,PolyMath.coeff,coeffZ]
  | cons a as ih =>
    cases i with
    | zero => exact intRes_cast a p hp
    | succ i => exact ih i

theorem conv_imod (p : Nat) (hp : 0<p) (a b : List Int) (i : Nat) :
    (PolyMath.coeff (PolyMath.mul (imod p a) (imod p b)) i : Int) % (p:Int) =
      convZ a b i % (p:Int) := by
  induction a generalizing i with
  | nil => simp [imod,PolyMath.mul,PolyMath.coeff,convZ]
  | cons c cs ih =>
    change (PolyMath.coeff (PolyMath.mul (intRes c p :: imod p cs) (imod p b)) i : Int) % (p:Int) = _
    rw [PolyMath.coeff_mul_cons]
    cases i with
    | zero =>
      simp only [PolyMath.coeff, Nat.add_zero,convZ,Int.natCast_mul,intRes_cast c p hp,coeff_imod p hp b 0]
      exact (Int.mul_emod c (coeffZ b 0) (p:Int)).symm
    | succ i =>
      simp only [PolyMath.coeff,convZ,Int.natCast_add,Int.natCast_mul,intRes_cast c p hp,coeff_imod p hp b (i+1)]
      rw [Int.add_emod,ih,← Int.mul_emod]
      exact (Int.add_emod _ _ _).symm

theorem imod_mul (p : Nat) (hp : 0<p) (a b : List Int) :
    PolyMath.Congruent p (imod p (mulP a b)) (PolyMath.mul (imod p a) (imod p b)) := by
  intro i
  apply Int.ofNat_inj.mp
  rw [Int.natCast_emod,Int.natCast_emod,coeff_imod p hp,coeff_mulP,Int.emod_emod,conv_imod p hp]

theorem imod_monic (p : Nat) (hp : 1<p) (as : List Int) (ha : as.getLastD 0=1) :
    (imod p as).getLastD 0=1 ∧ (imod p as).length=as.length := by
  unfold imod
  have hz : intRes 0 p=0 := by simp [intRes]
  have h1 : intRes 1 p=1 := by
    unfold intRes
    simp only [Int.ofNat_eq_natCast]
    have hh : (1:Int) < (p:Int) := by omega
    rw [Int.emod_eq_of_lt (a:=1) (by decide) hh]
    rfl
  rw [← hz,List.getLastD_map,ha,h1,List.length_map]
  exact ⟨rfl,rfl⟩

/-- The remaining pure finite-field bridge is explicit, independent of the runtime.
Every prime row has sum-of-listed-positions degree for each monic integer divisor. -/
def RowDivisorDegree : Prop :=
  ∀ as g h : List Int, ∀ r : Nat × List (List Nat),
  as.getLastD 0=1 → 2≤as.length → g.getLastD 0=1 → 2≤g.length →
  h.getLastD 0=1 → 2≤h.length → as=mulP g h → RowGood as r →
  allowDegree r.2 (g.length-1)=true

/-- Gauss + choose smaller monic integer factor, the single premise from 0579.
QReducible denotes existence of a proper factorization over Q[X]. -/
def RationalTransfer (QReducible : List Int → Prop) : Prop :=
  ∀ as, as.getLastD 0=1 → 2≤as.length → QReducible as →
  ∃ g h : List Int,g.getLastD 0=1 ∧ 2≤g.length ∧ h.getLastD 0=1 ∧ 2≤h.length ∧
    as=mulP g h ∧ 2*(g.length-1)≤as.length-1

theorem modRowsSound (H : RowDivisorDegree) (QReducible : List Int → Prop)
    (G : RationalTransfer QReducible)
    {as : List Int} {rs : List (Nat × List (List Nat))}
    (hmono : as.getLastD 0=1) (hlen : 2≤as.length)
    (hrows : ∀ r∈rs, RowGood as r)
    (hex : ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false) :
    ¬ QReducible as := by
  intro hq
  obtain ⟨g,h,hgm,hgl,hhm,hhl,hprod,hsmall⟩ := G as hmono hlen hq
  have ha : allDegree rs (g.length-1)=true := by
    unfold allDegree
    apply List.all_eq_true.mpr
    intro r hr
    exact H as g h r hmono hlen hgm hgl hhm hhl hprod (hrows r hr)
  rw [hex (g.length-1) (by omega) hsmall] at ha
  cases ha

/-- Actual arbitrary run; both mathematical premises are explicit. -/
theorem runAnswerTwo_sound (H : RowDivisorDegree) (QReducible : List Int → Prop)
    (G : RationalTransfer QReducible)
    {x σ k o} (h : Runs program σ x k o) (hr : o.result=.returned (ans 2)) :
    ∃ as : List Int,∃ rs : List (Nat × List (List Nat)),
    x=.tuple [pl as,.case ⟨"claim",3⟩ 2 (rl rs)] ∧
    2≤as.length ∧ as.getLastD 0=1 ∧ ¬ QReducible as := by
  obtain ⟨as,rs,hx,hl,ht,_,_,hg,he⟩ := runAnswerTwo_extract h hr
  exact ⟨as,rs,hx,hl,ht,modRowsSound H QReducible G ht hl hg he⟩

def polyProduct : List (List Nat) → List Nat
  | [] => [1]
  | f::fs => PolyMath.mul f (polyProduct fs)

theorem congruentRight {p : Nat} (a : List Nat) {b c : List Nat} (h : PolyMath.Congruent p b c) :
    PolyMath.Congruent p (PolyMath.mul a b) (PolyMath.mul a c) := by
  induction a with
  | nil => exact PolyMath.congruent_refl p _
  | cons x xs ih =>
    intro i
    rw [PolyMath.coeff_mul_cons,PolyMath.coeff_mul_cons]
    apply PolyMath.mod_add_congr
    · rw [Nat.mul_mod x (PolyMath.coeff b i),Nat.mul_mod x (PolyMath.coeff c i),h i]
    · cases i with
      | zero => rfl
      | succ i => exact ih i

theorem imod_lift (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f) :
    imod p (liftN f) = f := by
  induction f with
  | nil => rfl
  | cons a as ih =>
    have ha : a<p := hf a (by simp)
    have ht : PolyMath.Reduced p as := fun x hx => hf x (List.mem_cons_of_mem a hx)
    have he : intRes (Int.ofNat a) p=a := by
      apply Int.ofNat_inj.mp
      rw [intRes_cast (Int.ofNat a) p hp]
      simp only [Int.ofNat_eq_natCast]
      exact Int.emod_eq_of_lt (by omega) (Int.ofNat_lt.mpr ha)
    change intRes (Int.ofNat a) p :: imod p (liftN as) = a::as
    rw [he,ih ht]

theorem imod_factorProd (p : Nat) (hp : 1<p) (fs : List (List Nat))
    (hred : ∀ f∈fs,PolyMath.Reduced p f) :
    PolyMath.Congruent p (imod p (factorProd fs)) (polyProduct fs) := by
  induction fs with
  | nil =>
    have he : intRes 1 p=1 := by
      unfold intRes
      simp only [Int.ofNat_eq_natCast]
      have hh : (1:Int) < (p:Int) := by omega
      rw [Int.emod_eq_of_lt (a:=1) (by decide) hh]
      rfl
    simp [imod,factorProd,polyProduct,he,PolyMath.congruent_refl]
  | cons f fs ih =>
    have hf := hred f (by simp)
    have ht := ih (fun g hg => hred g (List.mem_cons_of_mem f hg))
    have h := imod_mul p (by omega) (liftN f) (factorProd fs)
    rw [imod_lift p (by omega) f hf] at h
    exact PolyMath.congruent_trans h (congruentRight f ht)

theorem row_product_congruent (as : List Int) (r : Nat × List (List Nat)) (h : RowGood as r) :
    PolyMath.Congruent r.1 (imod r.1 as) (polyProduct r.2) := by
  have hp : 1<r.1 := by have hh:=h.1;unfold PrimeList at hh;omega
  have he : imod r.1 as = imod r.1 (factorProd r.2) := h.2.2.2
  rw [he]
  exact imod_factorProd r.1 hp r.2 (fun f hf => (h.2.2.1 f hf).2.2.1)

#print axioms row_product_congruent
#print axioms runAnswerTwo_sound
#print axioms imod_mul
#print axioms imod_monic
#print axioms runAnswerTwo_extract
#print axioms claim2_extract
#print axioms irred_extract
#print axioms resvalid_extract
#print axioms mod_extract
#print axioms row_extract
#print axioms rows_extract
#print axioms factors_extract
#print axioms prime_extract
#print axioms irred_typed
end LoomE3.Poly12
