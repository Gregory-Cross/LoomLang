import Shelf4.Carry
/-
Edition 4 lets a start of edition 3 in exactly if edition 3 does. Carry.lean speaks of runs alone, and a run is defined for a program and an input that
the edition refuses too. Each check of ../E3/LoomE3/Admission.lean gives the same on `on4`; edition 4 borrows the text of that file.
-/
open BothEditions
namespace LoomE3
theorem contains_on4 (cs : List Choice) (c : Choice) : (cs.map choice).contains (choice c) = cs.contains c := by
  induction cs with
  | nil => rfl
  | cons d cs ih =>
    simp only [List.map_cons, List.contains_cons, ih]
    congr 1; rw [Bool.eq_iff_iff]; simp [choice_eq]
theorem tagOk_on4 (P : Program) (c : Choice) (j : Nat) : P.on4.tagOk (choice c) j = P.tagOk c j := by
  rw [LoomE4.Program.tagOk, Program.tagOk, show P.on4.choices = P.choices.map choice from rfl, contains_on4]; rfl
mutual
theorem Value.ok_on4 (P : Program) : (v : Value) → (lift v).ok P.on4 = v.ok P
  | .nat _ => rfl
  | .tuple vs => Value.allOk_on4 P vs
  | .case c j v => by simp only [lift, LoomE4.Value.ok, Value.ok, tagOk_on4, Value.ok_on4 P v]
theorem Value.allOk_on4 (P : Program) : (vs : List Value) → LoomE4.Value.allOk P.on4 (liftList vs) = Value.allOk P vs
  | [] => rfl
  | v :: vs => by simp only [liftList, LoomE4.Value.allOk, Value.allOk, Value.ok_on4 P v, Value.allOk_on4 P vs]
end
theorem Pattern.ok_on4 (P : Program) (p : Pattern) : p.on4.ok P.on4 = p.ok P := by
  induction p with
  | var => rfl
  | con0 c j => exact tagOk_on4 P c j
  | con1 c j p ih => simp only [Pattern.on4, LoomE4.Pattern.ok, Pattern.ok, tagOk_on4, ih]
theorem Pattern.vars_on4 (p : Pattern) : p.on4.vars = p.vars := by
  induction p with
  | con1 c j p ih => exact ih
  | _ => rfl
theorem on4All_eq (es : List Expr) : Expr.on4All es = es.map Expr.on4 := by
  induction es with | nil => rfl | cons e es ih => simp [Expr.on4All, ih]
theorem on4Arms_eq (as : List (Nat × Expr)) : Expr.on4Arms as = as.map fun a => (a.1, a.2.on4) := by
  induction as with | nil => rfl | cons a as ih => simp [Expr.on4Arms, ih]
theorem on4Else_eq (d : Option Expr) : Expr.on4Else d = d.map Expr.on4 := by cases d <;> rfl
theorem callOk_on4 (P : Program) (f n : Nat) : P.on4.callOk f n = P.callOk f n := by
  simp only [LoomE4.Program.callOk, Program.callOk, Program.on4, List.getElem?_map]; cases P.defs[f]? <;> rfl
theorem covered_on4 (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) :
    LoomE4.covered (choice c) (Expr.on4Arms as) (Expr.on4Else d) = covered c as d := by
  simp only [LoomE4.covered, covered, findArm_on4, Option.isSome_map]; cases d <;> rfl
theorem distinct_on4 (ns : List Nat) : LoomE4.distinct ns = distinct ns := by
  induction ns with | nil => rfl | cons n ns ih => simp only [LoomE4.distinct, distinct, ih]
mutual
theorem Expr.ok_on4 (P : Program) (n : Nat) : (e : Expr) → e.on4.ok P.on4 n = e.ok P n
  | .loc _ _ => rfl
  | .lit _ v => Value.ok_on4 P v
  | .letIn _ a b => by simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, Expr.ok_on4 P n a, Expr.ok_on4 P (n + 1) b]
  | .call _ f es => by simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, callOk_on4, Expr.allOk_on4 P n es]; rw [on4All_eq, List.length_map]
  | .tup _ es => Expr.allOk_on4 P n es
  | .cas _ c j e => by simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, tagOk_on4, Expr.ok_on4 P n e]
  | .caseOf _ e c as d => by
    simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, covered_on4, distinct_on4, Expr.ok_on4 P n e, Expr.armsOk_on4 P (n + 1) as, Expr.elseOk_on4 P n d,
      show P.on4.choices = P.choices.map choice from rfl, contains_on4]
    simp only [on4Arms_eq, List.all_map, List.map_map]; rfl
  | .prim _ _ l r => by simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, Expr.ok_on4 P n l, Expr.ok_on4 P n r]
  | .len _ t => Expr.ok_on4 P n t
  | .get _ t i => by simp only [Expr.on4, LoomE4.Expr.ok, Expr.ok, Expr.ok_on4 P n t, Expr.ok_on4 P n i]
theorem Expr.allOk_on4 (P : Program) (n : Nat) : (es : List Expr) → LoomE4.Expr.allOk P.on4 n (Expr.on4All es) = Expr.allOk P n es
  | [] => rfl
  | e :: es => by simp only [Expr.on4All, LoomE4.Expr.allOk, Expr.allOk, Expr.ok_on4 P n e, Expr.allOk_on4 P n es]
theorem Expr.armsOk_on4 (P : Program) (n : Nat) : (as : List (Nat × Expr)) → LoomE4.Expr.armsOk P.on4 n (Expr.on4Arms as) = Expr.armsOk P n as
  | [] => rfl
  | (_, e) :: as => by simp only [Expr.on4Arms, LoomE4.Expr.armsOk, Expr.armsOk, Expr.ok_on4 P n e, Expr.armsOk_on4 P n as]
theorem Expr.elseOk_on4 (P : Program) (n : Nat) : (d : Option Expr) → LoomE4.Expr.elseOk P.on4 n (Expr.on4Else d) = Expr.elseOk P n d
  | none => rfl
  | some e => Expr.ok_on4 P n e
end
theorem Def.ok_on4 (P : Program) (d : Def) : d.on4.ok P.on4 = d.ok P := by
  obtain ⟨_, a, b⟩ := d
  cases b with
  | plain e => exact Expr.ok_on4 P a e
  | ruled rs =>
    simp only [Def.on4, Body.on4, LoomE4.Def.ok, Def.ok, List.isEmpty_map, List.all_map]
    congr 2; funext r
    simp only [Function.comp, Rule.on4, LoomE4.Rule.ok, Rule.ok, List.length_map, List.all_map, List.map_map, Expr.ok_on4,
      show LoomE4.Pattern.ok P.on4 ∘ Pattern.on4 = Pattern.ok P from funext (Pattern.ok_on4 P), show LoomE4.Pattern.vars ∘ Pattern.on4 = Pattern.vars from funext Pattern.vars_on4]
theorem admitted_on4 (P : Program) : P.on4.admitted = P.admitted := by
  simp only [LoomE4.Program.admitted, Program.admitted, show P.on4.choices = P.choices.map choice from rfl, List.map_map,
    show LoomE4.Choice.name ∘ choice = Choice.name from rfl]
  simp only [show P.on4.defs = P.defs.map Def.on4 from rfl, List.all_map, show LoomE4.Def.ok P.on4 ∘ Def.on4 = Def.ok P from funext (Def.ok_on4 P),
    show P.on4.entry = P.entry from rfl, List.getElem?_map]
  congr 1
  cases P.defs[P.entry]? with
  | none => rfl
  | some d => obtain ⟨_, a, b⟩ := d; cases b <;> (rcases a with _ | _ | a) <;> rfl
mutual
theorem Expr.parts_on4 : (e : Expr) → e.on4.parts = e.parts.map Expr.on4
  | .loc _ _ | .lit _ _ => rfl
  | .letIn _ a b => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 a, Expr.parts_on4 b]
  | .call _ _ es | .tup _ es => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.allParts_on4 es]
  | .cas _ _ _ e => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 e]
  | .caseOf _ e _ as d => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 e, Expr.armsParts_on4 as, Expr.elseParts_on4 d]
  | .prim _ _ l r => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 l, Expr.parts_on4 r]
  | .len _ t => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 t]
  | .get _ t i => by simp [Expr.on4, LoomE4.Expr.parts, Expr.parts, Expr.parts_on4 t, Expr.parts_on4 i]
theorem Expr.allParts_on4 : (es : List Expr) → LoomE4.Expr.allParts (Expr.on4All es) = (Expr.allParts es).map Expr.on4
  | [] => rfl
  | e :: es => by simp [Expr.on4All, LoomE4.Expr.allParts, Expr.allParts, Expr.parts_on4 e, Expr.allParts_on4 es]
theorem Expr.armsParts_on4 : (as : List (Nat × Expr)) → LoomE4.Expr.armsParts (Expr.on4Arms as) = (Expr.armsParts as).map Expr.on4
  | [] => rfl
  | (_, e) :: as => by simp [Expr.on4Arms, LoomE4.Expr.armsParts, Expr.armsParts, Expr.parts_on4 e, Expr.armsParts_on4 as]
theorem Expr.elseParts_on4 : (d : Option Expr) → LoomE4.Expr.elseParts (Expr.on4Else d) = (Expr.elseParts d).map Expr.on4
  | none => rfl
  | some e => Expr.parts_on4 e
end
theorem ends_on4 : (e : Expr) → e.on4.endsInAnalysis = e.endsInAnalysis
  | .letIn _ _ b => ends_on4 b
  | .loc .. | .lit .. | .call .. | .tup .. | .cas .. | .caseOf .. | .prim .. | .len .. | .get .. => rfl
theorem operandsOk_on4 (e : Expr) : e.on4.operandsOk = e.operandsOk := by
  cases e <;> simp only [Expr.on4, LoomE4.Expr.operandsOk, Expr.operandsOk, ends_on4]
theorem liveRules_on4 (rs : List Rule) : LoomE4.liveRules (rs.map Rule.on4) = (liveRules rs).map Rule.on4 := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    have h : (r.on4.patterns.all fun p => p matches .var) = r.patterns.all fun p => p matches .var := by
      simp only [Rule.on4, List.all_map]; congr 1; funext p; cases p <;> rfl
    simp only [List.map_cons, LoomE4.liveRules, liveRules, ih]
    split <;> rename_i h₁ <;> split <;> rename_i h₂
    · rfl
    · exact absurd (h.symm.trans h₁) h₂
    · exact absurd (h.trans h₂) h₁
    · rfl
theorem live_on4 (d : Def) : d.on4.live = d.live.map Expr.on4 := by
  obtain ⟨_, _, b⟩ := d
  cases b with
  | plain e => exact Expr.parts_on4 e
  | ruled rs => simp [Def.on4, Body.on4, LoomE4.Def.live, Def.live, liveRules_on4, List.flatMap_map, List.map_flatMap, Rule.on4, Expr.parts_on4]
theorem liveAt_on4 (P : Program) (f : Nat) : ((P.on4.defs[f]?).map LoomE4.Def.live).getD [] = (((P.defs[f]?).map Def.live).getD []).map Expr.on4 := by
  simp only [Program.on4, List.getElem?_map]; cases P.defs[f]? <;> simp [live_on4]
theorem reached_on4 (P : Program) : P.on4.reached = P.reached := by
  simp only [LoomE4.Program.reached, Program.reached, liveAt_on4]
  simp only [show P.on4.defs.length = P.defs.length from List.length_map .., show P.on4.entry = P.entry from rfl]
  congr 1; funext fs; congr 2
  congr 1; funext f; rw [List.filterMap_map]; congr 1; funext e; cases e <;> rfl
theorem screened_on4 (P : Program) : P.on4.screened = P.screened := by
  simp only [LoomE4.Program.screened, Program.screened, reached_on4, liveAt_on4, List.all_map]
  congr 1; funext f; congr 1; funext e; exact operandsOk_on4 e
theorem priced?_on4 (e : Expr) : e.on4.priced? = e.priced?.map Site.on4 := by cases e <;> rfl
theorem bodies_on4 (d : Def) : d.on4.bodies = d.bodies.map Expr.on4 := by
  obtain ⟨_, _, b⟩ := d; cases b <;> simp [Def.on4, Body.on4, LoomE4.Def.bodies, Def.bodies, Rule.on4]
theorem scheduleOk_on4 (P : Program) (σ : Schedule) : P.on4.scheduleOk (σ.map Interrupt.on4) = P.scheduleOk σ := by
  cases σ with
  | none => rfl
  | some i =>
    have he : P.on4.entrySite = P.entrySite.on4 := by
      simp only [LoomE4.Program.entrySite, Program.entrySite, Program.on4, List.getElem?_map]; cases P.defs[P.entry]? <;> rfl
    have hs : (P.on4.entrySite :: P.on4.defs.flatMap fun d => d.bodies.flatMap fun e => e.parts.filterMap LoomE4.Expr.priced?) =
        (P.entrySite :: P.defs.flatMap fun d => d.bodies.flatMap fun e => e.parts.filterMap Expr.priced?).map Site.on4 := by
      simp only [he, List.map_cons, show P.on4.defs = P.defs.map Def.on4 from rfl, List.flatMap_map, bodies_on4, Expr.parts_on4, List.filterMap_map, List.map_flatMap, List.map_filterMap]
      congr 3; funext d; congr 1; funext e; congr 1; funext e; exact priced?_on4 e
    simp only [Option.map, LoomE4.Program.scheduleOk, Program.scheduleOk, hs]
    congr 1
    rw [Bool.eq_iff_iff]; simp [Interrupt.on4, site_eq]
/-- **Edition 4 lets a start in exactly if edition 3 does**: the program, the input and the schedule. -/
theorem enters_on4 (P : Program) (σ : Schedule) (x : Value) : P.on4.enters (σ.map Interrupt.on4) (lift x) = P.enters σ x := by
  simp only [LoomE4.Program.enters, Program.enters, admitted_on4, Value.ok_on4, screened_on4, scheduleOk_on4]
end LoomE3
