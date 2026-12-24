import CodeSafe
import Witness13
namespace LoomE3.ShelfCode
open Invert CodeMath
set_option maxRecDepth 30000
set_option maxHeartbeats 0

def OrdinaryMeaning (v:Value) : Prop :=
 ∃ n G d wit lower, v=.tuple [.nat n,encMat G,.nat d,.nat 0,wit,lower] ∧
  0<d ∧ (∀ r∈G,Good n r) ∧ (∃ w,rowSpan n G w ∧ weight w=d) ∧
  (∀ w,rowSpan n G w→0<weight w→d≤weight w)

theorem checkInv13 (v:Value) (h:Eval program [v] checkBody yes) : OrdinaryMeaning v := by
  have hf:=yesNotFalse
  have hn:=yesNotNone
  obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h hf hn
  obtain ⟨vs,hvs,hvl⟩ := lengthNatural ha
  have hv := knownLoc hvs rfl
  subst v
  have hb' := Value.nat.inj (litInv hb)
  have hlen:vs.length=6 := by omega
  rcases vs with _|⟨nv,vs⟩
  · simp at hlen
  rcases vs with _|⟨gv,vs⟩
  · simp at hlen
  rcases vs with _|⟨dv,vs⟩
  · simp at hlen
  rcases vs with _|⟨modev,vs⟩
  · simp at hlen
  rcases vs with _|⟨wit,vs⟩
  · simp at hlen
  rcases vs with _|⟨lower,vs⟩
  · simp at hlen
  have ht:vs=[] := List.length_eq_zero_iff.mp (by change vs.length+1+1+1+1+1+1=6 at hlen; omega)
  subst vs
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  obtain ⟨mv,hmv,h⟩ := letInv h
  obtain ⟨a,b,ha,hb,he,h⟩ := leGuard h hf hn
  have hnv := knownLoc hb rfl
  subst nv
  obtain ⟨a',m,ha',hb',he',h⟩ := leGuard h hf hn
  have hmn := knownLoc hb' rfl
  subst mv
  obtain ⟨a'',d,ha'',hb'',he'',h⟩ := leGuard h hf hn
  have hdv:=knownLoc hb'' rfl
  subst dv
  obtain ⟨mode,b',ha',hb',he',h⟩ := leGuard h hf hn
  have hmode:=knownLoc ha' rfl
  subst modev
  obtain ⟨p,hmat,h⟩ := guardInv h hf hn
  have hmcall := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))) (d:=matrixDef) rfl rfl hmat
  obtain ⟨G,hgv,hm,hrows,hp⟩ := matrixInv gv m b p hmcall
  subst gv; subst p
  have hbmode : mode≠3 := by
    intro he
    have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 3)) (by simp [he,analyse,tv,truth,Value.empty,findArm] <;> rfl)
    exact tagAvoids safe_check_s117 h
  have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 3)) (by simp [hbmode,analyse,tv,truth,Value.empty,findArm] <;> rfl)
  obtain ⟨hd,h⟩ := ltGuardKnown h hf hn .lit (.loc rfl)
  obtain ⟨wv,hwv,h⟩ := letInv h
  obtain ⟨a,w,ha,hb,hwpos,h⟩ := ltGuard h hf hn
  have hw := knownLoc hb rfl
  subst wv
  have hwcall := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))) (d:=wordProofDef) rfl rfl hwv
  obtain ⟨word,hspan,hweight⟩ := wordProofInv G m b w wit hm hrows hwcall
  have hnot1:mode≠1 := by
    intro he
    have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 1)) (by simp [he,analyse,tv,truth,Value.empty,findArm] <;> rfl)
    exact tagAvoids safe_check_s104 h
  have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 1)) (by simp [hnot1,analyse,tv,truth,Value.empty,findArm] <;> rfl)
  obtain ⟨hwEq,h⟩ := eqGuardKnown h hf hn (.loc rfl) (.loc rfl)
  have hmode0 : mode=0 := by
    apply Classical.byContradiction
    intro hn0
    have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 0)) (by simp [hn0,analyse,tv,truth,Value.empty,findArm] <;> rfl)
    have hs := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))))) (d:=strongDef) rfl rfl h
    exact tagAvoids safe_strong_s0 hs
  have h := branchKnown h (callEval (.cons (.loc rfl) (.cons .lit .nil)) (d:=eqDef) rfl rfl (eqVal mode 0)) (by simp [hmode0,analyse,tv,truth,Value.empty,findArm] <;> rfl)
  have hp := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))))) (d:=plainDef) rfl rfl h
  have hlow := ShelfCode.plainInv G b m d lower hm hrows hp
  refine ⟨b,G,d,wit,lower,by rw [hmode0],hd,hrows,⟨word,hspan,by omega⟩,?_⟩
  intro word hspan hw
  unfold rowSpan at hspan
  rw [hm] at hspan
  exact hlow word hspan hw

theorem code13_sound {v:Value} {σ:Schedule} {grant:Pair} {o:Outcome}
    (h:Runs program σ v grant o) (hr:o.result=.returned yes) : OrdinaryMeaning v := by
  apply checkInv13 v
  have hv := runsVal h hr
  cases hv with
  | enter ht => exact Invert.plainInv (d:=checkDef) rfl rfl ht

#print axioms checkInv13
#print axioms code13_sound
end LoomE3.ShelfCode
