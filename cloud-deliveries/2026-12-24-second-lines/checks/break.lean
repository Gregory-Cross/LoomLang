import Shelf4
/- lake env lean break.lean, in reference/lean/E4-shelf after a build: three tries to break the step from edition 3 to edition 4. -/
open LoomE4
def s (o : String) : Site := ⟨"d", o⟩
/-- 1. Operations that edition 3 doesn't know. No program with one of the seven is `P.on4`, at whatever depth: the step says nothing about it. -/
def isOld : Expr → Bool
  | .prim _ .add _ _ | .prim _ .sub _ _ | .prim _ .compare _ _ => true
  | .prim .. => false
  | _ => true
theorem only_old (P : LoomE3.Program) : (P.on4.defs.flatMap fun d => d.bodies.flatMap Expr.parts).all isOld = true := by
  simp only [List.all_eq_true, List.mem_flatMap, LoomE3.Program.on4, List.mem_map]
  rintro e ⟨_, ⟨d, _, rfl⟩, b, hb, he⟩
  rw [LoomE3.bodies_on4, List.mem_map] at hb; obtain ⟨b, _, rfl⟩ := hb
  rw [LoomE3.Expr.parts_on4, List.mem_map] at he; obtain ⟨e, _, rfl⟩ := he
  cases e with
  | prim _ op _ _ => cases op <;> rfl
  | _ => rfl
/-- A product is none of them. -/
def times : Program := ⟨[], [⟨"d", 1, .plain (.prim (s "n") .mul (.loc (s "a") 0) (.loc (s "b") 0))⟩], 0⟩
example (P : LoomE3.Program) : P.on4 ≠ times := fun h => by have := only_old P; rw [h] at this; simp [times, LoomE4.Def.bodies, Expr.parts, isOld] at this
/-- 2. A call in last place, two definitions that hand over to each other: the same run with any allowance (here 40 and 0, cut in the middle). -/
def e3 (o : String) : LoomE3.Site := ⟨"d", o⟩
def pingpong : LoomE3.Program := ⟨[], [⟨"d", 1, .plain (.call (e3 "c") 1 [.loc (e3 "x") 0])⟩, ⟨"f", 1, .plain (.call ⟨"f", "c"⟩ 0 [.loc ⟨"f", "x"⟩ 0])⟩], 0⟩
example (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs pingpong none (.nat 5) k o) : Runs pingpong.on4 none (.nat 5) k.on4 o.on4 := LoomE3.same_runs h
/-- 3. Different programs, inputs or schedules of edition 3 stay different: nothing is folded together on the way. -/
example {i j : LoomE3.Interrupt} (h : i.on4 = j.on4) : i = j := by
  obtain ⟨s, n, a, c⟩ := i; obtain ⟨t, m, b, d⟩ := j
  simp only [LoomE3.Interrupt.on4, LoomE4.Interrupt.mk.injEq, LoomE3.site_eq] at h
  obtain ⟨rfl, rfl, h, rfl⟩ := h; cases a <;> cases b <;> first | rfl | cases h
example {v w : LoomE3.Value} (h : BothEditions.lift v = BothEditions.lift w) : v = w := BothEditions.lift_inj h
#print axioms only_old
