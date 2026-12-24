import PackedProof
namespace LoomE4.Rows592
open RowsMath
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

theorem sat_end (rs:List Nat) (n x:Nat) :
    program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat rs.length]=some yesSat := by
  pbody sat_value body_sat
  simp [lt_ask,onCase,tr,yesSat]
theorem sat_outputs (rs:List Nat) (n x i:Nat) (hi:i≤rs.length) :
    program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat i]=some yesSat ∨
      program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat i]=some no := by
  by_cases hh:i<rs.length
  · rw [sat_step rs n x i hh]
    split
    · exact sat_outputs rs n x (i+1) (by omega)
    · exact Or.inr rfl
  · have he:i=rs.length:=by omega
    subst i
    exact Or.inl (sat_end rs n x)
termination_by rs.length-i
decreasing_by omega

theorem unsat_outputs (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length) :
    program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a]=some yesUnsat ∨
      program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a]=some no := by
  by_cases hh:i<rs.length
  · rw [unsat_step rs n y i a hh]
    exact unsat_outputs rs n (y>>>1) (i+1) _ (by omega)
  · have he:i=rs.length:=by omega
    subst i
    rw [unsat_end]
    split
    · exact Or.inl rfl
    · exact Or.inr rfl
termination_by rs.length-i
decreasing_by omega

theorem main_sound (v o:Value) (ho:o=yesSat∨o=yesUnsat)
    (h:program.value 7 [v]=some o) :
    ∃ n rs mode w, v=question n rs mode w ∧ Valid n rs ∧
      ((mode=0 ∧ o=yesSat ∧ RowsMath.Solves n rs w) ∨
       (mode=1 ∧ o=yesUnsat ∧ w<2^rs.length ∧ RowsMath.Inconsistent n rs)) := by
  have hNone:¬(Value.none=o):=by rcases ho with rfl|rfl <;> simp [Value.none,option,yesSat,yesUnsat]
  have hNo:∀ p,¬(Value.case ⟨"truth",2⟩ 0 p=o):=by intro p;rcases ho with rfl|rfl <;> simp [yesSat,yesUnsat]
  have hh:Is (·=o) (program.value 7 [v]):=⟨_,h,rfl⟩
  revert hh
  pbody main_value body_main
  simp only [is_if (S:=(·=o)) hNone,is_bind,is_some,hNo,and_false,false_or,or_false,eq_yes,le_yes,lt_yes,eq_no,
    length_nat,Value.nat.injEq,Option.bind_some,Nat.zero_le,true_and]
  rintro ⟨⟨_,⟨vs,rfl,hlen⟩,h4⟩,⟨_,n,_,hn,_⟩,⟨_,m,_,⟨Gvs,hG,hm⟩,_⟩,
    ⟨_,w,_,hw,_⟩,hrows,hr⟩
  cases h4
  obtain ⟨a,b,c,d,rfl⟩:∃ a b c d,vs=[a,b,c,d] := by
    rcases vs with _|⟨a,_|⟨b,_|⟨c,_|⟨d,_|⟨e,rest⟩⟩⟩⟩⟩ <;> simp at hlen ⊢
  simp only [getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ] at hn hG hw hrows hr
  subst a b d
  subst m
  simp only [lengthEvent,add_nat,shl_nat,shl_one] at hrows
  obtain ⟨rs,hGr,hm,hvr⟩:=rows_extract (G:=.tuple Gvs) (m:=Gvs.length) (lim:=2^(n+1)) rfl hrows
  rw [hGr] at hr ⊢
  simp only [nrows,lengthEvent,List.length_map,shl_nat,shl_one,Value.nat.injEq] at hr
  rcases hr with ⟨_,⟨mode,hmode,hm1⟩,⟨w',lim,hw',hl,hlt⟩,⟨out,hres,he⟩⟩|
      ⟨⟨mode,hmode,hm0⟩,⟨w',lim,hw',hl,hlt⟩,⟨out,hres,he⟩⟩
  · subst out mode w' lim
    change program.value 6 [nrows rs,.nat rs.length,.nat n,.nat w,.nat 0,.nat 0]=some o at hres
    have hop:o=yesUnsat:=by
      rcases unsat_outputs rs n w 0 0 (Nat.zero_le _) with hy|hn
      · rw [hres] at hy;exact Option.some.inj hy
      · rw [hres] at hn;exact False.elim (hNo _ (Option.some.inj hn).symm)
    subst o
    refine ⟨n,rs,1,w,?_,hvr,Or.inr ⟨rfl,rfl,hlt,unsat_sound hres⟩⟩
    simp [question,nrows,hmode]
  · subst out mode w' lim
    change program.value 5 [nrows rs,.nat rs.length,.nat n,.nat w,.nat 0]=some o at hres
    have hop:o=yesSat:=by
      rcases sat_outputs rs n w 0 (Nat.zero_le _) with hy|hn
      · rw [hres] at hy;exact Option.some.inj hy
      · rw [hres] at hn;exact False.elim (hNo _ (Option.some.inj hn).symm)
    subst o
    refine ⟨n,rs,0,w,?_,hvr,Or.inl ⟨rfl,rfl,sat_sound hres hlt⟩⟩
    simp [question,nrows,hmode]

theorem packed_run_sound (σ:Schedule) (v:Value) (k:Pair) (out:Outcome) (h:Runs program σ v k out)
    (o:Value) (ho:o=yesSat∨o=yesUnsat) (hr:out.result=.returned o) :
    ∃ n rs mode w, v=question n rs mode w ∧ Valid n rs ∧
      ((mode=0 ∧ o=yesSat ∧ RowsMath.Solves n rs w) ∨
       (mode=1 ∧ o=yesUnsat ∧ w<2^rs.length ∧ RowsMath.Inconsistent n rs)) :=
  main_sound v o ho (value_of_run h hr)

theorem admitted592 : program.admitted = true := by decide +kernel
theorem screened592 : program.screened = true := by decide +kernel
#print axioms main_sound
#print axioms packed_run_sound
#print axioms admitted592
#print axioms screened592
end LoomE4.Rows592
