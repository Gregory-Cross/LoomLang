import Checker705
namespace Refute705

def Truth (a : Nat → Bool) (l : Lit) : Prop := a l.var = l.pos
def Sat (a : Nat → Bool) (c : Clause) : Prop := ∃ l ∈ c, Truth a l
def AllSat (a : Nat → Bool) (db : List Clause) : Prop := ∀ c ∈ db, Sat a c
def FalseSet (a : Nat → Bool) (fs : Clause) : Prop := ∀ l ∈ fs, ¬Truth a l

theorem neg_false {a : Nat → Bool} {l : Lit} (h:Truth a l) : ¬Truth a l.neg := by
  unfold Truth Lit.neg at *
  rw [h]
  change ¬ l.pos = !l.pos
  cases l.pos <;> decide

theorem mem_dedup (l : Lit) (c : Clause) : l ∈ dedup c ↔ l ∈ c := by
  induction c with
  | nil => simp [dedup]
  | cons x xs ih =>
    by_cases h:x∈xs
    · rw [dedup,if_pos h,ih,List.mem_cons]
      exact ⟨Or.inr,fun hl=>hl.elim (fun he=>he ▸ h) id⟩
    · simp [dedup,h,ih]

theorem sat_dedup (a : Nat → Bool) (c : Clause) : Sat a (dedup c) ↔ Sat a c := by
  unfold Sat
  simp only [mem_dedup]

theorem residual_true {a : Nat → Bool}{fs c : Clause}(hf : FalseSet a fs)(hc : Sat a c) : Sat a (residual fs c) := by
  obtain ⟨l,hl,ht⟩:=hc
  have hn:l∉fs:=fun h=>hf l h ht
  exact ⟨l,by simp [residual,hl,hn],ht⟩

theorem follow_sound (db : List Clause) (a : Nat → Bool) (hd : AllSat a db)
  (fs : Clause) (hs : List Nat) (hf : FalseSet a fs) (hy : (follow db fs hs).1=true) : False := by
  induction hs generalizing fs with
  | nil => simp [follow] at hy
  | cons i hs ih =>
    cases hg: db[i]? with
    | none => simp [follow,hg] at hy
    | some c =>
      have hc := residual_true hf (hd c (List.mem_of_getElem? hg))
      cases hr:residual fs c with
      | nil => rw [hr] at hc; simp [Sat] at hc
      | cons l ls =>
        cases ls with
        | nil =>
          rw [hr] at hc
          have ht:Truth a l:=by simpa [Sat] using hc
          have hf' : FalseSet a (l.neg::fs):=by
            intro x hx
            simp only [List.mem_cons] at hx
            rcases hx with rfl|hx
            · exact neg_false ht
            · exact hf x hx
          apply ih (l.neg::fs) hf'
          simpa [follow,hg,hr] using hy
        | cons l' ls => simp [follow,hg,hr] at hy

theorem derives {db : List Clause} {a : Nat → Bool} {s : Step}
  (hd : AllSat a db) (hy : (follow db s.clause s.hints).1=true) : Sat a s.clause := by
  apply Classical.byContradiction
  intro hc
  apply follow_sound db a hd s.clause s.hints _ hy
  exact fun l hl ht=>hc ⟨l,hl,ht⟩

theorem steps_sound (db : List Clause) (ss : List Step) (a : Nat → Bool)
  (hd : AllSat a db) (hy : (checkSteps db ss).1=Result.yes) : False := by
  induction ss generalizing db with
  | nil => simp [checkSteps] at hy
  | cons s ss ih =>
    by_cases h : (follow db s.clause s.hints).1=true
    · have hc:=derives hd h
      cases he:s.clause with
      | nil => rw [he] at hc; simp [Sat] at hc
      | cons l ls =>
        have hd' : AllSat a (db++[s.clause]):=by
          intro c hm
          simp only [List.mem_append,List.mem_singleton] at hm
          rcases hm with hm|rfl
          · exact hd c hm
          · exact hc
        apply ih (db++[s.clause]) hd'
        simp only [checkSteps,he,List.isEmpty_cons,Bool.false_eq_true,ite_false] at hy
        rw [he] at h ⊢
        rw [if_pos h] at hy
        exact hy
    · have hf:(follow db s.clause s.hints).1=false:=Bool.eq_false_iff.mpr h
      simp [checkSteps,hf] at hy

theorem checker_sound (x : Input) (hy : (check x).1=Result.yes) : ¬∃ a, AllSat a x.initial := by
  intro h; obtain ⟨a,ha⟩:=h
  let y:=normalize x
  have hn : AllSat a y.initial:=by
    intro c hc
    have hm: c∈x.initial.map dedup:=hc
    obtain ⟨d,hd,rfl⟩:=List.mem_map.mp hm
    exact (sat_dedup a d).2 (ha d hd)
  change (if y.initial.all (fun c=> !c.isEmpty) then ((checkSteps y.initial y.steps).1,prepCharge x+y.initial.length+1+(checkSteps y.initial y.steps).2) else (Result.initialBad,prepCharge x+y.initial.length+1)).1=Result.yes at hy
  by_cases hz : y.initial.all (fun c=> !c.isEmpty)=true
  · rw [if_pos hz] at hy
    exact steps_sound y.initial y.steps a hn hy
  · rw [if_neg hz] at hy
    cases hy

#print axioms checker_sound
end Refute705
