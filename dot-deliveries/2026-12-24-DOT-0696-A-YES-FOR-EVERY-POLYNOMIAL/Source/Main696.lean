import HeightValue692
import Transport696
import Final692
import Facts696
namespace LoomE4.Poly692Candidate
open LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards LoomE4.Poly682.Subsets LoomE4.Poly682.Main LoomE4.Poly682.Height692
open LoomE4.Transport696
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
/-- The actual positive source return has the five integer fields naturally typed.
The factor list's tuple shape and all subsequent checks are handled separately. -/
theorem mainShape696 (x : Value) (h:program.value 18 [x]=some (.nat 1)) :
    ∃ n p a Fp Fm : Nat, ∃ fs:Value,
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fs] := by
  rw [value_plain (d:=def_main) rfl rfl,body_main,ev_branch] at h
  simp only [rlen,rloc,rlit,List.getElem?_cons_zero,Option.bind_some] at h
  obtain ⟨xs,hx,hl,hh⟩ := (len_guard _ _ _).mp h
  subst x
  rcases xs with _|⟨x1,xs⟩
  · simp at hl
  rcases xs with _|⟨x2,xs⟩
  · simp at hl
  rcases xs with _|⟨x3,xs⟩
  · simp at hl
  rcases xs with _|⟨x4,xs⟩
  · simp at hl
  rcases xs with _|⟨x5,xs⟩
  · simp at hl
  rcases xs with _|⟨x6,xs⟩
  · simp at hl
  have he : xs=[] := by simpa using hl
  subst xs
  simp only [rlet,rget,rloc,rlit,ev_branch,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,getEvent,
    self_guard] at hh
  obtain ⟨⟨n,rfl⟩,⟨p,rfl⟩,⟨a,rfl⟩,⟨Fp,rfl⟩,⟨Fm,rfl⟩,_⟩:=hh
  exact ⟨n,p,a,Fp,Fm,x6,rfl⟩

def mainFacts696 (n p a Fp Fm:Nat)(fs:List Value):Prop :=
  LoomE4.Poly682.Appearance696.Facts696 n p a Fp Fm
    (coarseNat (LoomE4.Poly682.Final.sourceA n p a Fp Fm) n) fs

theorem mainTyped696 (n p a Fp Fm : Nat) (fs:List Value)
  (h:program.value 18 [.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,.tuple fs]]=some (.nat 1)) :
  mainFacts696 n p a Fp Fm fs := by
  rw [value_plain (d:=def_main) rfl rfl] at h
  simpa [mainFacts696,LoomE4.Poly682.Appearance696.Facts696,LoomE4.Poly682.Appearance696.B696,LoomE4.Poly682.Appearance696.D696,LoomE4.Poly682.Final.sourceA,LoomE4.Poly682.Final.sourceT,LoomE4.Poly682.Final.sourceM,body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,
    primEvent,divmodOf,getEvent,lengthEvent,powerValue,digitsValue,maxDigValue,evaluateValue,subModValue,
    guard_value,if_yes_zero,if_zero_yes,az,oneIndex,Nat.pos_iff_ne_zero,helpers_value,height_value,coarseNat,List.length_pos_iff] using h

theorem mainFsShape696 (n p a Fp Fm:Nat)(fs:Value)
    (h:program.value 18 [.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fs]]=some (.nat 1)) :
    ∃ xs, fs=.tuple xs := by
  cases fs with
  | tuple xs => exact ⟨xs,rfl⟩
  | nat v =>
    rw [value_plain (d:=def_main) rfl rfl] at h
    simp [body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,primEvent,divmodOf,getEvent,lengthEvent,
      guard_value,if_yes_zero,if_zero_yes,az,branch,Value.none,option] at h
    exact False.elim (impossiblePrimeTail _ h.2.2.2)
  | case c j v =>
    rw [value_plain (d:=def_main) rfl rfl] at h
    simp [body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,primEvent,divmodOf,getEvent,lengthEvent,
      guard_value,if_yes_zero,if_zero_yes,az,branch,Value.none,option] at h
    exact False.elim (impossiblePrimeTail _ h.2.2.2)

/-- Actual returning positive main run yields all derived numeric checks and both actual validation/subset calls.
Their deeper verified meanings are separate theorems. -/
theorem mainRunsFacts696 (x:Value) {σ:Schedule}{k:Pair}{o:Outcome}
    (hr:Runs program σ x k o) (hy:o.result=.returned (.nat 1)) :
    ∃ n p a Fp Fm:Nat, ∃ fs:List Value,
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,.tuple fs] ∧ mainFacts696 n p a Fp Fm fs := by
  have hv:=value_of_run hr hy
  change program.value 18 [x]=some (.nat 1) at hv
  obtain ⟨n,p,a,Fp,Fm,fs,rfl⟩:=mainShape696 x hv
  obtain ⟨xs,rfl⟩:=mainFsShape696 n p a Fp Fm fs hv
  exact ⟨n,p,a,Fp,Fm,xs,rfl,mainTyped696 n p a Fp Fm xs hv⟩
#print axioms mainShape696
#print axioms mainTyped696
#print axioms mainRunsFacts696
end LoomE4.Poly692Candidate
