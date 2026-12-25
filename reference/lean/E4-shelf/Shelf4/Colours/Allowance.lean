import Shelf4.Colours.Price.ColourAllowance
import Shelf4.Colours.Proved
/-
An allowance that is always enough for program 21 if the evidence is right. The way there is in the folder `Price`.
-/
namespace LoomE4.Colours

/-- Work and construction for n points and k colours. bits x is the number of binary digits of x. -/
def allowance (n k : Nat) : Pair :=
  let a := n * (n - 1) / 2
  let b := k * (k - 1) / 2
  let r := max 1 n
  let l := bits (max 5 n)
  let p := 4 * bits (4 * l + 4)
  let get := 5 + 5 * n + k + 5 * a + 3 * b
  let cmp := 31 + 21 * n + 9 * k + 9 * a + 5 * b
  let sub := 4 * n + 2 * k + 2 * a + b
  let shr := 2 * n + 3 * a + b
  let band := n + 3 * a + b
  ⟨115 + 105 * n + 42 * k + 66 * a + 33 * b + get * (2 + l) + 4 * (1 + l) + cmp * (4 * l + 4 + p) + n * (4 * r + 4 + 4 * bits (4 * r + 4))
      + sub * (5 * l + 2 + p) + shr * (3 * r + 2 * l + 4 * bits (2 * (r + 2))) + band * (r + 4 + 4 * bits (2 * (r + 3))),
    4 * l + 2 * cmp + 2 * n + sub * l + shr * r + band⟩

theorem allowance_eq (n k : Nat) : allowance n k = ColourPrice631.nKGrant n k := by
  apply Pair.ext' <;> simp [allowance, ColourPrice631.nKGrant, ColourPrice631.allowanceSum, ColourPrice631.scaleBill, ColourPrice631.nKCounts, ColourPrice631.nKTariffs,
    ColourPrice631.cmpBound, ColourPrice631.subBound, ColourPrice631.shrBound, ColourPrice631.andBound] <;> grind

theorem same_program : PackedColour.program = program := rfl

theorem evidence_of_right {n k : Nat} {rows c q : List Nat} (h : Right n k rows c q) : Colour631.Evidence n k rows c q := by
  obtain ⟨⟨hr, hin, hself, hsym⟩, hc, ⟨hcol, hdiff⟩, hq, hqn, hp⟩ := h
  have hbit : ∀ i j, Colour631Graph.bit rows i j = true ↔ Joined rows i j := by
    intro i j; simp [Colour631Graph.bit, Joined, List.getD_eq_getElem?_getD]
  refine ⟨hr, hc, hq, ?_, ?_, ?_, ?_, ?_, ?_, hqn, ?_⟩
  · -- the k joined points are different, so there are at most n of them
    have := clique_needs (l := n) (f := id) (rows := rows) ⟨fun _ h => h, fun i j hj e => hself i (by simp only [id] at e; exact e ▸ hj)⟩ hqn hp
    omega
  · intro r hm
    obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.1 hm
    refine Nat.lt_pow_two_of_testBit _ fun j hj => ?_
    cases hb : rows[i].testBit j with
    | false => rfl
    | true => exact absurd (hin i j (by simp [Joined, hi, hb])).2 (by omega)
  · intro i _
    cases hb : Colour631Graph.bit rows i i with
    | false => rfl
    | true => exact absurd ((hbit i i).1 hb) (hself i)
  · intro i j _ _
    exact Bool.eq_iff_iff.2 ((hbit i j).trans ⟨fun h => (hbit j i).2 (hsym i j h), fun h => hsym j i ((hbit j i).1 h)⟩)
  · intro x hm
    obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.1 hm
    have := hcol i (by omega)
    simpa [hi] using this
  · intro i j _ _ hb
    have := hdiff i j ((hbit i j).1 hb)
    simpa [List.getD_eq_getElem?_getD] using this
  · exact hp.imp fun h => ⟨h.1, (hbit _ _).2 h.2⟩

/-- With right evidence and at least this allowance, a run that nobody interrupts answers 1, and pays no more than the allowance says. -/
theorem enough {n k : Nat} {rows c q : List Nat} (h : Right n k rows c q) {a : Pair} (ha : allowance n k ≤ a) :
    ∃ o, Runs program none (input n k rows c q) a o ∧ o.result = .returned (.nat 1) ∧ total o.trace ≤ allowance n k := by
  obtain ⟨p, hp, hb⟩ := ColourBound639.evidenceBound n k rows c q (evidence_of_right h)
  rw [← allowance_eq] at hb
  obtain ⟨o, ho, _, hgood, _⟩ := ColourPrice631.priced_returns hp a
  obtain ⟨hr, hp', _⟩ := hgood ⟨Nat.le_trans hb.1 ha.1, Nat.le_trans hb.2 ha.2⟩
  exact ⟨o, ho, hr, by rw [hp']; exact hb⟩

/-- So whoever allows this much and gets anything but 1, also "stopped", learns that the evidence is not right. -/
theorem otherwise_wrong {n k : Nat} {rows c q : List Nat} {a : Pair} {o : Outcome} (ha : allowance n k ≤ a)
    (h : Runs program none (input n k rows c q) a o) (hr : o.result ≠ .returned (.nat 1)) : ¬ Right n k rows c q := by
  intro hg
  obtain ⟨o', ho', hr', _⟩ := enough hg ha
  exact hr (runs_unique h ho' ▸ hr')

/-- The numbers on the shelf's page. -/
theorem allowance_page : allowance 6 4 = ⟨22951, 1379⟩ ∧ allowance 10 4 = ⟨56013, 3797⟩ ∧ allowance 20 4 = ⟨231702, 19800⟩ ∧ allowance 50 5 = ⟨1899811, 233531⟩ := by decide +kernel

end LoomE4.Colours
