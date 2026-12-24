import Refutation660

namespace Refutation660

def nth (c : Clause) (i : Nat) : Nat := c.getD i 0

def scanCode (c : Clause) : Nat → Nat → Nat → Nat → Nat × Nat
  | 0, _, k, u => (k,u)
  | i+1, m, k, u =>
    let l := nth c i
    if m.testBit l then (2,0)
    else if m.testBit (l ^^^ 1) then scanCode c i m k u
    else if k = 0 then scanCode c i m 1 l
    else (2,0)

def ScanSpec (c : Clause) (i m k u : Nat) (r : Nat × Nat) : Prop :=
  (r.1 = 0 → k=0 ∧ ∀ j, j<i → m.testBit (nth c j ^^^ 1)=true) ∧
  (r.1 = 1 →
    (k=0 ∨ r.2=u) ∧
    (k=1 ∨ ∃ j, j<i ∧ nth c j=r.2) ∧
    ∀ j, j<i → nth c j ≠ r.2 → m.testBit (nth c j ^^^ 1)=true)

theorem scan_sound (c : Clause) (i m k u : Nat) (hk : k≤1) :
    ScanSpec c i m k u (scanCode c i m k u) := by
  induction i generalizing k u with
  | zero =>
    constructor
    · intro h
      exact ⟨h,fun j hj => by omega⟩
    · intro h
      exact ⟨Or.inr rfl,Or.inl h,fun j hj => by omega⟩
  | succ i ih =>
    simp only [scanCode]
    split
    · constructor <;> intro h <;> contradiction
    · split
      · rename_i hf
        obtain ⟨h0,h1⟩ := ih k u hk
        constructor
        · intro h
          obtain ⟨hk0,ha⟩ := h0 h
          refine ⟨hk0,?_⟩
          intro j hj
          by_cases he : j=i
          · subst j; exact hf
          · exact ha j (by omega)
        · intro h
          obtain ⟨ha,hb,hc⟩ := h1 h
          refine ⟨ha,?_,?_⟩
          · rcases hb with hb | ⟨j,hj,he⟩
            · exact Or.inl hb
            · exact Or.inr ⟨j,by omega,he⟩
          · intro j hj hne
            by_cases he : j=i
            · subst j; exact hf
            · exact hc j (by omega) hne
      · split
        · rename_i hk0
          obtain ⟨h0,h1⟩ := ih 1 (nth c i) (by omega)
          constructor
          · intro h
            exact False.elim (by simpa using (h0 h).1)
          · intro h
            obtain ⟨ha,hb,hc⟩ := h1 h
            have hu : (scanCode c i m 1 (nth c i)).2 = nth c i := by
              rcases ha with ha | ha
              · omega
              · exact ha
            refine ⟨Or.inl hk0,Or.inr ⟨i,by omega,hu.symm⟩,?_⟩
            intro j hj hne
            by_cases he : j=i
            · subst j; exact False.elim (hne hu.symm)
            · exact hc j (by omega) hne
        · constructor <;> intro h <;> contradiction

theorem nth_mem {c : Clause} {i : Nat} (hi : i<c.length) : nth c i ∈ c := by
  have he : c[i]? = some (c[i]'hi) := List.getElem?_eq_some_iff.mpr ⟨hi,rfl⟩
  rw [nth,List.getD_eq_getElem?_getD,he]
  exact List.getElem_mem hi

theorem mem_nth {c : Clause} {l : Nat} (hl : l∈c) :
    ∃ i, i<c.length ∧ nth c i=l := by
  obtain ⟨i,hi,he⟩ := List.mem_iff_getElem.mp hl
  refine ⟨i,hi,?_⟩
  have hh : c[i]? = some l := List.getElem?_eq_some_iff.mpr ⟨hi,he⟩
  rw [nth,List.getD_eq_getElem?_getD,hh]
  rfl

theorem scan_conflict {c : Clause} {m u : Nat}
    (h : (scanCode c c.length m 0 u).1=0) : FalseUnder m c := by
  have hh := (scan_sound c c.length m 0 u (by omega)).1 h
  intro l hl
  obtain ⟨j,hj,he⟩ := mem_nth hl
  simpa [he] using hh.2 j hj

theorem scan_unit {c : Clause} {m u : Nat}
    (h : (scanCode c c.length m 0 u).1=1) :
    UnitUnder m c (scanCode c c.length m 0 u).2 := by
  have hh := (scan_sound c c.length m 0 u (by omega)).2 h
  rcases hh.2.1 with hn | ⟨j,hj,he⟩
  · omega
  · constructor
    · rw [← he]; exact nth_mem hj
    · intro l hl hne
      obtain ⟨k,hk,he'⟩ := mem_nth hl
      simpa [he'] using hh.2.2 k hk (by simpa [he'] using hne)

#print axioms scan_sound
#print axioms scan_conflict
#print axioms scan_unit
end Refutation660
