import LoomE4.Edition3.Same
/-
The checks before entry say of a program of edition 3 what they said before.
-/
namespace LoomE4.Edition3

mutual
theorem valueOk_up (P : Program) : (v : Value) → LoomE4.Value.ok P.up v = Value.ok P v
  | .nat _ => rfl
  | .tuple vs => by simp only [LoomE4.Value.ok, Value.ok]; exact valuesOk_up P vs
  | .case c j v => by simp only [LoomE4.Value.ok, Value.ok, valueOk_up P v]; rfl
theorem valuesOk_up (P : Program) : (vs : List Value) → LoomE4.Value.allOk P.up vs = Value.allOk P vs
  | [] => rfl
  | v :: vs => by simp only [LoomE4.Value.allOk, Value.allOk, valueOk_up P v, valuesOk_up P vs]
end

theorem patternOk_up (P : Program) : (p : Pattern) → LoomE4.Pattern.ok P.up p = Pattern.ok P p
  | .var => rfl
  | .con0 _ _ => rfl
  | .con1 c j p => by simp only [LoomE4.Pattern.ok, Pattern.ok, patternOk_up P p]; rfl

theorem callOk_up (P : Program) (f n : Nat) : P.up.callOk f n = P.callOk f n := by
  simp only [LoomE4.Program.callOk, Program.callOk, Program.up, List.getElem?_map]
  cases P.defs[f]? <;> rfl

theorem covered_up (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) :
    LoomE4.covered c (Expr.upArms as) (Expr.upElse d) = covered c as d := by
  simp only [LoomE4.covered, covered, findArm_up, Option.isSome_map]
  cases d <;> rfl

theorem length_up (es : List Expr) : (Expr.upAll es).length = es.length := by
  induction es with
  | nil => rfl
  | cons e es ih => simp only [Expr.upAll, List.length_cons, ih]

theorem numbers_up (as : List (Nat × Expr)) : (Expr.upArms as).map Prod.fst = as.map Prod.fst := by
  induction as with
  | nil => rfl
  | cons a as ih => simp only [Expr.upArms, List.map_cons, ih]

theorem armsAll_up (f : Nat → Bool) (as : List (Nat × Expr)) :
    (Expr.upArms as).all (fun a => f a.1) = as.all fun a => f a.1 := by
  induction as with
  | nil => rfl
  | cons a as ih => simp only [Expr.upArms, List.all_cons, ih]

mutual
theorem exprOk_up (P : Program) (n : Nat) : (e : Expr) → e.up.ok P.up n = e.ok P n
  | .loc _ _ => rfl
  | .lit _ v => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, valueOk_up]
  | .letIn _ a b => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n a, exprOk_up P (n + 1) b]
  | .call _ f es => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, callOk_up, length_up, allOk_up P n es]
  | .tup _ es => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, allOk_up P n es]
  | .cas _ c j e => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n e]; rfl
  | .caseOf _ e c as d => by
    simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n e, covered_up, numbers_up, armsOk_up P (n + 1) as, elseOk_up P n d]
    rw [armsAll_up fun j => decide (j < c.count)]; rfl
  | .prim _ _ l r => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n l, exprOk_up P n r]
  | .len _ t => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n t]
  | .get _ t i => by simp only [Expr.up, LoomE4.Expr.ok, Expr.ok, exprOk_up P n t, exprOk_up P n i]
theorem allOk_up (P : Program) (n : Nat) : (es : List Expr) → LoomE4.Expr.allOk P.up n (Expr.upAll es) = Expr.allOk P n es
  | [] => rfl
  | e :: es => by simp only [Expr.upAll, LoomE4.Expr.allOk, Expr.allOk, exprOk_up P n e, allOk_up P n es]
theorem armsOk_up (P : Program) (n : Nat) : (as : List (Nat × Expr)) → LoomE4.Expr.armsOk P.up n (Expr.upArms as) = Expr.armsOk P n as
  | [] => rfl
  | (_, e) :: as => by simp only [Expr.upArms, LoomE4.Expr.armsOk, Expr.armsOk, exprOk_up P n e, armsOk_up P n as]
theorem elseOk_up (P : Program) (n : Nat) : (d : Option Expr) → LoomE4.Expr.elseOk P.up n (Expr.upElse d) = Expr.elseOk P n d
  | none => rfl
  | some e => by simp only [Expr.upElse, LoomE4.Expr.elseOk, Expr.elseOk, exprOk_up P n e]
end

theorem ruleOk_up (P : Program) (n : Nat) (r : Rule) : r.up.ok P.up n = r.ok P n := by
  simp only [LoomE4.Rule.ok, Rule.ok, Rule.up, exprOk_up]
  rw [show LoomE4.Pattern.ok P.up = Pattern.ok P from funext (patternOk_up P)]
  rfl

theorem defOk_up (P : Program) (d : Def) : d.up.ok P.up = d.ok P := by
  obtain ⟨n, a, b⟩ := d
  cases b with
  | plain e => exact exprOk_up P a e
  | ruled rs =>
    simp only [LoomE4.Def.ok, Def.ok, Def.up, Body.up, List.isEmpty_map, List.all_map]
    congr 2; exact funext fun r => ruleOk_up P a r

theorem admitted_up (P : Program) : P.up.admitted = P.admitted := by
  have h : (List.map Def.up P.defs).all (LoomE4.Def.ok P.up) = P.defs.all (Def.ok P) := by
    rw [List.all_map]; congr 1; exact funext (defOk_up P)
  have he : (match P.up.defs[P.up.entry]? with | some ⟨_, 1, .plain _⟩ => true | _ => false) =
      (match P.defs[P.entry]? with | some ⟨_, 1, .plain _⟩ => true | _ => false) := by
    simp only [Program.up, List.getElem?_map]
    cases P.defs[P.entry]? with
    | none => rfl
    | some d => obtain ⟨n, a, b⟩ := d; cases b <;> match a with
      | 0 | 1 | _ + 2 => rfl
  unfold LoomE4.Program.admitted Program.admitted
  exact congr (congrArg and (congrArg (and _) h)) he

/-! ## The screen of the operands -/

mutual
theorem parts_up : (e : Expr) → e.up.parts = e.parts.map Expr.up
  | .loc _ _ | .lit _ _ => rfl
  | .letIn _ a b => by simp only [Expr.up, LoomE4.Expr.parts, Expr.parts, parts_up a, parts_up b, List.map_cons, List.map_append]
  | .call _ _ es | .tup _ es => by simp only [Expr.up, LoomE4.Expr.parts, Expr.parts, allParts_up es, List.map_cons]
  | .cas _ _ _ e | .len _ e => by simp only [Expr.up, LoomE4.Expr.parts, Expr.parts, parts_up e, List.map_cons]
  | .caseOf _ e _ as d => by
    simp only [Expr.up, LoomE4.Expr.parts, Expr.parts, parts_up e, armsParts_up as, elseParts_up d, List.map_cons, List.map_append]
  | .prim _ _ a b | .get _ a b => by
    simp only [Expr.up, LoomE4.Expr.parts, Expr.parts, parts_up a, parts_up b, List.map_cons, List.map_append]
theorem allParts_up : (es : List Expr) → LoomE4.Expr.allParts (Expr.upAll es) = (Expr.allParts es).map Expr.up
  | [] => rfl
  | e :: es => by simp only [Expr.upAll, LoomE4.Expr.allParts, Expr.allParts, parts_up e, allParts_up es, List.map_append]
theorem armsParts_up : (as : List (Nat × Expr)) → LoomE4.Expr.armsParts (Expr.upArms as) = (Expr.armsParts as).map Expr.up
  | [] => rfl
  | (_, e) :: as => by simp only [Expr.upArms, LoomE4.Expr.armsParts, Expr.armsParts, parts_up e, armsParts_up as, List.map_append]
theorem elseParts_up : (d : Option Expr) → LoomE4.Expr.elseParts (Expr.upElse d) = (Expr.elseParts d).map Expr.up
  | none => rfl
  | some e => by simp only [Expr.upElse, LoomE4.Expr.elseParts, Expr.elseParts, parts_up e]
end

theorem bodies_up (d : Def) : d.up.bodies = d.bodies.map Expr.up := by
  obtain ⟨n, a, b⟩ := d
  cases b with
  | plain e => rfl
  | ruled rs => simp only [LoomE4.Def.bodies, Def.bodies, Def.up, Body.up, List.map_map]; rfl

theorem liveRules_up (rs : List Rule) : LoomE4.liveRules (rs.map Rule.up) = (liveRules rs).map Rule.up := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    show (if (r.patterns.all fun p => p matches .var) = true then [r.up] else r.up :: LoomE4.liveRules (rs.map Rule.up)) =
      List.map Rule.up (if (r.patterns.all fun p => p matches .var) = true then [r] else r :: liveRules rs)
    rw [ih]; split <;> rfl

theorem live_up (d : Def) : d.up.live = d.live.map Expr.up := by
  obtain ⟨n, a, b⟩ := d
  cases b with
  | plain e => exact parts_up e
  | ruled rs =>
    simp only [LoomE4.Def.live, Def.live, Def.up, Body.up, liveRules_up, List.flatMap_map, List.map_flatMap, Rule.up, parts_up]

theorem endsInAnalysis_up : (e : Expr) → e.up.endsInAnalysis = e.endsInAnalysis
  | .letIn _ _ b => by simp only [Expr.up, LoomE4.Expr.endsInAnalysis, Expr.endsInAnalysis, endsInAnalysis_up b]
  | .loc .. | .lit .. | .call .. | .tup .. | .cas .. | .caseOf .. | .prim .. | .len .. | .get .. => rfl

theorem operandsOk_up (e : Expr) : e.up.operandsOk = e.operandsOk := by
  cases e <;> simp only [Expr.up, LoomE4.Expr.operandsOk, Expr.operandsOk, endsInAnalysis_up]

theorem liveAt_up (P : Program) (f : Nat) :
    ((P.up.defs[f]?).map LoomE4.Def.live).getD [] = (((P.defs[f]?).map Def.live).getD []).map Expr.up := by
  simp only [Program.up, List.getElem?_map]
  cases P.defs[f]? with
  | none => rfl
  | some d => exact live_up d

theorem reached_up (P : Program) : P.up.reached = P.reached := by
  unfold LoomE4.Program.reached Program.reached
  have hl : P.up.defs.length = P.defs.length := List.length_map _
  simp only [liveAt_up, hl, List.filterMap_map]
  congr 1
  funext fs
  congr 2
  refine congrArg (List.flatMap · fs) (funext fun f => ?_)
  congr 1
  funext e
  cases e <;> rfl

theorem screened_up (P : Program) : P.up.screened = P.screened := by
  unfold LoomE4.Program.screened Program.screened
  simp only [reached_up, liveAt_up, List.all_map]
  congr 1
  funext f
  congr 1
  exact funext operandsOk_up

theorem priced_up (e : Expr) : e.up.priced? = e.priced? := by cases e <;> rfl

theorem scheduleOk_up (P : Program) (σ : Schedule) : P.up.scheduleOk σ = P.scheduleOk σ := by
  cases σ with
  | none => rfl
  | some i =>
    simp only [LoomE4.Program.scheduleOk, Program.scheduleOk, entrySite_up]
    congr 3
    simp only [Program.up, List.flatMap_map, bodies_up, parts_up, List.filterMap_map]
    congr 1; funext d; congr 1; funext e; congr 1; exact funext priced_up

/-- THEOREM (the door has not moved). The checks before entry let a program of edition 3 in with an input and a schedule exactly if
they did so before, and the profile without analyses and rules has the same programs. -/
theorem same_entry (P : Program) (σ : Schedule) (x : Value) :
    P.up.enters σ x = P.enters σ x ∧ P.up.inA3a = P.inA3a := by
  constructor
  · simp only [LoomE4.Program.enters, Program.enters, admitted_up, valueOk_up, screened_up, scheduleOk_up]
  · simp only [LoomE4.Program.inA3a, Program.inA3a, Program.up, List.all_map]
    congr 1; funext d
    simp only [Function.comp, bodies_up, List.all_map]
    have h : (fun e : Expr => (e.up.parts).all fun e => !(e matches .caseOf ..)) = fun e => e.parts.all fun e => !(e matches .caseOf ..) := by
      funext e; rw [parts_up, List.all_map]; congr 1; funext e; cases e <;> rfl
    congr 1
    · obtain ⟨n, a, b⟩ := d; cases b <;> rfl
    · exact congrArg (List.all d.bodies) h

end LoomE4.Edition3
