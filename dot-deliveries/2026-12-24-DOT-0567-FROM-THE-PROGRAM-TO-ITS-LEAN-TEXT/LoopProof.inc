namespace Generated
def bad : Control → Prop
  | .transfer _ _ => True
  | .eval _ (.call _ _ _) => True
  | .obtain _ _ (.call _) _ _ => True
  | _ => False

theorem noReturn {c v} (h : Gives program c v) : ¬ bad c := by
  induction h <;> simp [bad] at *
  case child env s op done e es w v h h' ih' ih =>
    cases op <;> simp_all [bad]
  case event env s op done q c v h hv ih =>
    cases op <;> simp [bad] at *
    simp [Op.event, Op.priced] at h
    rw [← h.2] at ih
    simp [bad] at ih
  case plain f vs d e v hd hb h ih =>
    have he : d = «definition_main» := by
      cases f <;> simp [program] at hd
      exact hd.symm
    subst d
    simp [«definition_main»] at hb
    subst e
    simp [«body_main»,bad] at ih
  case ruled f vs d rs bs e v hd hb hm h ih =>
    have he : d = «definition_main» := by
      cases f <;> simp [program] at hd
      exact hd.symm
    subst d
    simp [«definition_main»] at hb

theorem loop_none (x : Value) : program.value 0 [x] = none := by
  cases h : program.value 0 [x] with
  | none => rfl
  | some v => exact False.elim (noReturn (value_iff.mp h) (by trivial))

#print axioms loop_none
end Generated
