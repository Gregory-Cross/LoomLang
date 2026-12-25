import Shelf4.Cost.Checked
/-
A table of proved bounds for the calls of a body.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Classical
set_option maxHeartbeats 2000000
theorem Big.gives {P env e v p} (h:Big P env e v p) : Gives P (.eval env e) v := by
  obtain ⟨t,hr⟩ := h.sound [] ⟨0,0⟩ []
  have hh: Answer P (.ret v) [] v := ⟨v,.ret,rfl⟩
  obtain ⟨w,hw,he⟩ := back_reach hr hh
  change w=v at he
  exact he ▸ hw
theorem Bounded.gives {P env e v B} (h:Bounded P env e v B) : Gives P (.eval env e) v := by
  obtain ⟨p,hp,_⟩:=h
  exact hp.gives
theorem Bounded.value {P f vs d e v B} (hd:P.defs[f]?=some d) (hb:d.body=.plain e) (h:Bounded P vs e v B) :
    P.value f vs=some v :=
  value_iff.2 (.plain hd hb h.gives)
noncomputable def boundedOracle (P:Program) (L:Limits) : Orac := fun f vs =>
  if h:∃ v d e,P.defs[f]?=some d ∧ d.body=.plain e ∧ Bounded P vs e v (L.call f)
  then some h.choose else none
theorem oracle_sound (P:Program) (L:Limits) : CallsSound P L (boundedOracle P L) := by
  intro f vs v h
  unfold boundedOracle at h
  split at h
  · rename_i hh
    exact (Option.some.inj h) ▸ hh.choose_spec
  · cases h
theorem oracle_yes {P L f vs d e v} (hd:P.defs[f]?=some d) (hb:d.body=.plain e) (h:Bounded P vs e v (L.call f)) :
    boundedOracle P L f vs=some v := by
  unfold boundedOracle
  split
  · rename_i hh
    obtain ⟨d',e',hd',hb',hp⟩:=hh.choose_spec
    have h₁:=hp.value hd' hb'
    have h₂:=h.value hd hb
    exact h₁.symm.trans h₂
  · rename_i hn
    exact False.elim (hn ⟨v,d,e,hd,hb,h⟩)
end LoomE4.Cost
