import Shelf4.Rows.Converse
import Shelf4.Rows.ParityCost
namespace LoomE4.ShelfRows.Price
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
open LoomE4 RowsMath
def ug (m i:Nat):Pair:=rd+rd+call+scalarPrice i m
def ue (n a:Nat):Pair:=rd+(lit+rd+cp .shl 1 n)+call+scalarPrice a (2^n)+lit
def ux (rs:List Nat) (i y a:Nat):Pair:=(rd+lit+cp .band y 1)+lit+call+scalarPrice (y&&&1) 1+
  if h:i<rs.length then if y.testBit 0 then rd+(rd+rd+(getEvent (nrows rs) (.nat i)).1.price)+cp .bxor a rs[i] else rd
  else rd
def ur (i y:Nat):Pair:=rd+rd+rd+(rd+lit+cp .shr y 1)+(rd+lit+cp .add i 1)+rd+call
def unsatPrice (rs:List Nat) (n y i a:Nat):Pair:=
 if h:i<rs.length then ug rs.length i+ux rs i y a+ur i y+
    unsatPrice rs n (y>>>1) (i+1) (if y.testBit 0 then a^^^rs[i] else a)
 else ug rs.length i+ue n a
termination_by rs.length-i
decreasing_by omega

theorem unsatCompute (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length):
    Computes program [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a] body_unsat
      (if (a^^^combine (rs.drop i) y)=2^n then yesUnsat else no) (unsatPrice rs n y i a) := by
  rw [body_unsat,unsatPrice]
  let env:List Value := [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a]
  have h2:=computes_loc (P:=program) (env:=env) (s:=⟨"unsat","s2"⟩) (i:=4) rfl
  have h3:=computes_loc (P:=program) (env:=env) (s:=⟨"unsat","s3"⟩) (i:=1) rfl
  have g:=computes_call (s:=⟨"unsat","s1"⟩) (f:=2) (obtains_two h2 h3) (d:=def_lt) rfl rfl (ltCompute i rs.length)
  let e1:=Value.tuple []::env
  by_cases h:i<rs.length
  · simp only [h,dite_eq_left,ite_true] at g ⊢
    let e2:=Value.tuple []::e1
    have h16:=computes_loc (P:=program) (env:=e1) (s:=⟨"unsat","s16"⟩) (i:=4) rfl
    have h17:=computes_lit (P:=program) (env:=e1) (s:=⟨"unsat","s17"⟩) (v:=.nat 1)
    have h15:=computes_and (s:=⟨"unsat","s15"⟩) h16 h17
    have h18:=computes_lit (P:=program) (env:=e1) (s:=⟨"unsat","s18"⟩) (v:=.nat 1)
    have gg:=computes_call (s:=⟨"unsat","s14"⟩) (f:=0) (obtains_two h15 h18) (d:=def_eq) rfl rfl (eqCompute (y&&&1) 1)
    let a' := if y.testBit 0 then a^^^rs[i] else a
    let ex:Expr := .caseOf ⟨"unsat","s13"⟩ (.call ⟨"unsat","s14"⟩ 0 [(.prim ⟨"unsat","s15"⟩ .band (.loc ⟨"unsat","s16"⟩ 4) (.lit ⟨"unsat","s17"⟩ (.nat 1))),.lit ⟨"unsat","s18"⟩ (.nat 1)]) ⟨"truth",2⟩ [(0,.loc ⟨"unsat","s19"⟩ 7),(1,.prim ⟨"unsat","s20"⟩ .bxor (.loc ⟨"unsat","s21"⟩ 7) (.get ⟨"unsat","s22"⟩ (.loc ⟨"unsat","s23"⟩ 2) (.loc ⟨"unsat","s24"⟩ 6)))] none
    have au:Computes program e1 ex (.nat a') (ux rs i y a) := by
      cases hb:y.testBit 0
      · have he:(y&&&1)≠1:=by rw [←bitNat_low,hb];decide
        rw [ite_eq_right he] at gg
        have h19:=computes_loc (P:=program) (env:=e2) (s:=⟨"unsat","s19"⟩) (i:=7) rfl
        unfold ex
        simp only [a',hb,ite_false,ux,h,dite_eq_left]
        exact computes_caseOf gg rfl h19
      · have he:(y&&&1)=1:=by rw [←bitNat_low,hb];rfl
        rw [ite_eq_left he] at gg
        have h21:=computes_loc (P:=program) (env:=e2) (s:=⟨"unsat","s21"⟩) (i:=7) rfl
        have h23:=computes_loc (P:=program) (env:=e2) (s:=⟨"unsat","s23"⟩) (i:=2) rfl
        have h24:=computes_loc (P:=program) (env:=e2) (s:=⟨"unsat","s24"⟩) (i:=6) rfl
        have h22:=computes_get (s:=⟨"unsat","s22"⟩) h23 h24
        change Computes program e2 _ (getEvent (nrows rs) (.nat i)).2 _ at h22
        rw [get_nrows rs i h] at h22
        have h20:=computes_xor (s:=⟨"unsat","s20"⟩) h21 h22
        unfold ex
        simp only [a',hb,ite_true,ux,h,dite_eq_left]
        exact computes_caseOf gg rfl h20
    let e3:=Value.nat a'::e1
    have h26:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s26"⟩) (i:=2) rfl
    have h27:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s27"⟩) (i:=3) rfl
    have h28:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s28"⟩) (i:=4) rfl
    have h30:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s30"⟩) (i:=5) rfl
    have h31:=computes_lit (P:=program) (env:=e3) (s:=⟨"unsat","s31"⟩) (v:=.nat 1)
    have h29:=computes_shr (s:=⟨"unsat","s29"⟩) h30 h31
    have h33:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s33"⟩) (i:=6) rfl
    have h34:=computes_lit (P:=program) (env:=e3) (s:=⟨"unsat","s34"⟩) (v:=.nat 1)
    have h32:=computes_add (s:=⟨"unsat","s32"⟩) h33 h34
    have h35:=computes_loc (P:=program) (env:=e3) (s:=⟨"unsat","s35"⟩) (i:=0) rfl
    have ih:=unsatCompute rs n (y>>>1) (i+1) a' (by omega)
    have hh:(a^^^combine (rs.drop i) y)=(a'^^^combine (rs.drop (i+1)) (y>>>1)):=by
      rw [List.drop_eq_getElem_cons h,combine_step]
      cases hb:y.testBit 0 <;> simp [hb,a']
    rw [hh]
    have hc:=computes_call (s:=⟨"unsat","s25"⟩) (f:=6) (obtains_cons h26 (obtains_cons h27 (obtains_cons h28 (obtains_cons h29 (obtains_two h32 h35))))) (d:=def_unsat) rfl rfl ih
    refine Computes.cast (computes_caseOf g rfl (computes_let au hc)) ?_
    apply Pair.ext' <;> simp [ug,ur,rd,lit,call,cp,primEvent,a',Nat.add_assoc] <;> omega
  · have he:i=rs.length:=by omega
    subst i
    simp only [Nat.lt_irrefl,dite_eq_right,ite_false,List.drop_length,combine,Nat.xor_zero] at g ⊢
    have h6:=computes_loc (P:=program) (env:=e1) (s:=⟨"unsat","s6"⟩) (i:=6) rfl
    have h8:=computes_lit (P:=program) (env:=e1) (s:=⟨"unsat","s8"⟩) (v:=.nat 1)
    have h9:=computes_loc (P:=program) (env:=e1) (s:=⟨"unsat","s9"⟩) (i:=3) rfl
    have h7:=computes_shl (s:=⟨"unsat","s7"⟩) h8 h9
    rw [shl_one] at h7
    have g2:=computes_call (s:=⟨"unsat","s5"⟩) (f:=0) (obtains_two h6 h7) (d:=def_eq) rfl rfl (eqCompute a (2^n))
    by_cases hEq:a=2^n
    · rw [ite_eq_left hEq] at g2 ⊢
      exact computes_caseOf g rfl (computes_caseOf g2 rfl computes_lit)
    · rw [ite_eq_right hEq] at g2 ⊢
      exact computes_caseOf g rfl (computes_caseOf g2 rfl computes_lit)
termination_by rs.length-i
decreasing_by omega
#print axioms unsatCompute
end LoomE4.ShelfRows.Price
