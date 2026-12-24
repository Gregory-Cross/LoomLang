import Shelf4.Rows.Converse
import Shelf4.Rows.ParityCost
namespace LoomE4.ShelfRows.Price
open RowsMath Classical
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def sg (m i:Nat):Pair:=rd+rd+call+scalarPrice i m
def sc (rs:List Nat) (n x i r:Nat):Pair:=
  rd+rd+(getEvent (nrows rs) (.nat i)).1.price+
    ((rd+lit+(rd+rd+cp .band r x)+call+parityPrice n 1 (r&&&x))+
      (rd+rd+cp .shr r n+lit+cp .band (r>>>n) 1)+call+
      scalarPrice (bitNat (dot n r x)) (bitNat (r.testBit n)))
def sr (i:Nat):Pair:=rd+rd+rd+rd+(rd+lit+cp .add i 1)+call
def satPrice (rs:List Nat) (n x i:Nat):Pair:=
 if h:i<rs.length then sg rs.length i+sc rs n x i rs[i]+
    (if dot n rs[i] x=rs[i].testBit n then sr i+satPrice rs n x (i+1) else lit)
 else sg rs.length i+lit
termination_by rs.length-i
decreasing_by omega
theorem satCompute (rs:List Nat) (n x i:Nat) (hi:i≤rs.length) (hx:x<2^n):
    Computes program [nrows rs,.nat rs.length,.nat n,.nat x,.nat i] body_sat
      (if ∀ r∈rs.drop i,dot n r x=r.testBit n then yesSat else no) (satPrice rs n x i) := by
  rw [body_sat,satPrice]
  let env:List Value := [nrows rs,.nat rs.length,.nat n,.nat x,.nat i]
  have h2:=computes_loc (P:=program) (env:=env) (s:=⟨"sat","s2"⟩) (i:=4) rfl
  have h3:=computes_loc (P:=program) (env:=env) (s:=⟨"sat","s3"⟩) (i:=1) rfl
  have g:=computes_call (s:=⟨"sat","s1"⟩) (f:=2) (obtains_two h2 h3) (d:=def_lt) rfl rfl (ltCompute i rs.length)
  let e1:=Value.tuple []::env
  by_cases h:i<rs.length
  · simp only [h,dite_eq_left,ite_true] at g ⊢
    have h7:=computes_loc (P:=program) (env:=e1) (s:=⟨"sat","s7"⟩) (i:=1) rfl
    have h8:=computes_loc (P:=program) (env:=e1) (s:=⟨"sat","s8"⟩) (i:=5) rfl
    have h6:=computes_get (s:=⟨"sat","s6"⟩) h7 h8
    change Computes program e1 _ (getEvent (nrows rs) (.nat i)).2 _ at h6
    rw [get_nrows rs i h] at h6
    let r:=rs[i]
    let e2:=Value.nat r::e1
    have h12:=computes_loc (P:=program) (env:=e2) (s:=⟨"sat","s12"⟩) (i:=4) rfl
    have h13:=computes_lit (P:=program) (env:=e2) (s:=⟨"sat","s13"⟩) (v:=.nat 1)
    have h15:=computes_loc (P:=program) (env:=e2) (s:=⟨"sat","s15"⟩) (i:=0) rfl
    have h16:=computes_loc (P:=program) (env:=e2) (s:=⟨"sat","s16"⟩) (i:=5) rfl
    have h14:=computes_and (s:=⟨"sat","s14"⟩) h15 h16
    have hp:=parityCompute n 1 (r&&&x) (r&&&x) (by decide) (blocks_initial _) (Nat.and_lt_two_pow _ hx)
    rw [←dot_parity] at hp
    have h11:=computes_call (s:=⟨"sat","s11"⟩) (f:=4) (obtains_cons h12 (obtains_two h13 h14)) (d:=def_parityLoop) rfl rfl hp
    have h19:=computes_loc (P:=program) (env:=e2) (s:=⟨"sat","s19"⟩) (i:=0) rfl
    have h20:=computes_loc (P:=program) (env:=e2) (s:=⟨"sat","s20"⟩) (i:=4) rfl
    have h18:=computes_shr (s:=⟨"sat","s18"⟩) h19 h20
    have h21:=computes_lit (P:=program) (env:=e2) (s:=⟨"sat","s21"⟩) (v:=.nat 1)
    have h17:=computes_and (s:=⟨"sat","s17"⟩) h18 h21
    rw [←bitNat_rhs] at h17
    have g2:=computes_call (s:=⟨"sat","s10"⟩) (f:=0) (obtains_two h11 h17) (d:=def_eq) rfl rfl (eqCompute (bitNat (dot n r x)) (bitNat (r.testBit n)))
    have he: (bitNat (dot n r x)=bitNat (r.testBit n)) ↔ dot n r x=r.testBit n :=
      ⟨bitNat_inj,fun h=>congrArg bitNat h⟩
    rw [List.drop_eq_getElem_cons h]
    simp only [List.mem_cons,forall_eq_or_imp]
    by_cases hEq:dot n r x=r.testBit n
    · have hEq':dot n rs[i] x=rs[i].testBit n:=hEq
      rw [ite_eq_left (he.2 hEq)] at g2
      simp only [hEq',true_and,ite_true]
      let e3:=Value.tuple []::e2
      have h24:=computes_loc (P:=program) (env:=e3) (s:=⟨"sat","s24"⟩) (i:=3) rfl
      have h25:=computes_loc (P:=program) (env:=e3) (s:=⟨"sat","s25"⟩) (i:=4) rfl
      have h26:=computes_loc (P:=program) (env:=e3) (s:=⟨"sat","s26"⟩) (i:=5) rfl
      have h27:=computes_loc (P:=program) (env:=e3) (s:=⟨"sat","s27"⟩) (i:=6) rfl
      have h29:=computes_loc (P:=program) (env:=e3) (s:=⟨"sat","s29"⟩) (i:=7) rfl
      have h30:=computes_lit (P:=program) (env:=e3) (s:=⟨"sat","s30"⟩) (v:=.nat 1)
      have h28:=computes_add (s:=⟨"sat","s28"⟩) h29 h30
      have recp:=satCompute rs n x (i+1) (by omega) hx
      have hc:=computes_call (s:=⟨"sat","s23"⟩) (f:=5) (obtains_cons h24 (obtains_cons h25 (obtains_cons h26 (obtains_two h27 h28)))) (d:=def_sat) rfl rfl recp
      refine Computes.cast (computes_caseOf g rfl (computes_let h6 (computes_caseOf g2 rfl hc))) ?_
      apply Pair.ext' <;> simp [sg,sc,sr,rd,lit,call,cp,primEvent,r,Nat.add_assoc] <;> omega
    · have hEq':¬dot n rs[i] x=rs[i].testBit n:=hEq
      rw [ite_eq_right (fun hh=>hEq (he.1 hh))] at g2
      simp only [hEq',false_and,ite_false]
      refine Computes.cast (computes_caseOf g rfl (computes_let h6 (computes_caseOf g2 rfl computes_lit))) ?_
      apply Pair.ext' <;> simp [sg,sc,rd,lit,call,cp,primEvent,r,Nat.add_assoc] <;> omega
  · have he:i=rs.length:=by omega
    subst i
    simp [Nat.lt_irrefl,List.drop_length] at g ⊢
    exact computes_caseOf g rfl computes_lit
termination_by rs.length-i
decreasing_by omega
#print axioms satCompute
end LoomE4.ShelfRows.Price
