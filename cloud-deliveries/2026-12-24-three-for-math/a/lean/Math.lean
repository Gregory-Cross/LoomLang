/-
Linear inequalities, without programs: what evidence is, why it is enough, and that there always is some.

A system has m rows and n unknowns; row i says a i 0 · x 0 + … + a i (n-1) · x (n-1) ≤ b i, or the same with < or =. All numbers are fractions.
-/
namespace LoomE4.Inequalities

/-- The three signs a row can have. -/
inductive Sign where
  | le | lt | eq
  deriving DecidableEq

/-- What the sign says of its two sides. -/
def Sign.says : Sign → Rat → Rat → Prop
  | .le, u, v => u ≤ v
  | .lt, u, v => u < v
  | .eq, u, v => u = v

/-- f 0 + … + f (n-1) -/
def sum (n : Nat) (f : Nat → Rat) : Rat := match n with
  | 0 => 0
  | n + 1 => sum n f + f n

/-- x solves all m rows. -/
def Solves (m n : Nat) (a : Nat → Nat → Rat) (s : Nat → Sign) (b : Nat → Rat) (x : Nat → Rat) : Prop :=
  ∀ i, i < m → (s i).says (sum n fun j => a i j * x j) (b i)

/-! ## Sums -/

theorem sum_congr {n f g} (h : ∀ j, j < n → f j = g j) : sum n f = sum n g := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sum, sum, ih fun j hj => h j (by omega), h n (by omega)]
theorem sum_add {n f g} : sum n (fun j => f j + g j) = sum n f + sum n g := by
  induction n with
  | zero => simp only [sum]; grind
  | succ n ih => simp only [sum, ih]; grind
theorem sum_mul {n f} {c : Rat} : sum n (fun j => c * f j) = c * sum n f := by
  induction n with
  | zero => simp only [sum]; grind
  | succ n ih => simp only [sum, ih]; grind
theorem sum_zero {n f} (h : ∀ j, j < n → f j = 0) : sum n f = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sum, ih fun j hj => h j (by omega), h n (by omega)]; grind
theorem sum_swap {m n} {f : Nat → Nat → Rat} : sum m (fun i => sum n fun j => f i j) = sum n fun j => sum m fun i => f i j := by
  induction m with
  | zero => simp only [sum]; exact (sum_zero fun _ _ => rfl).symm
  | succ m ih => simp only [sum, ih, sum_add]
theorem sum_one {m k} (h : k < m) {f : Nat → Rat} {c : Rat} : sum m (fun i => (if i = k then c else 0) * f i) = c * f k := by
  induction m with
  | zero => omega
  | succ m ih =>
    rw [sum]
    by_cases hk : k = m
    · subst hk; rw [sum_zero fun j hj => by rw [ite_eq_right (by omega)]; grind]; simp; grind
    · rw [ih (by omega), ite_eq_right (by omega)]; grind

/-- Rows that hold, each y times, added up: they still hold, and with < if a row with < has a y above 0. -/
theorem sum_rows {m : Nat} {s : Nat → Sign} {l r y : Nat → Rat} (h : ∀ i, i < m → (s i).says (l i) (r i)) (hy : ∀ i, i < m → s i ≠ .eq → 0 ≤ y i) :
    sum m (fun i => y i * l i) ≤ sum m (fun i => y i * r i) ∧
    ((∃ i, i < m ∧ s i = .lt ∧ 0 < y i) → sum m (fun i => y i * l i) < sum m (fun i => y i * r i)) := by
  induction m with
  | zero => exact ⟨by simp only [sum]; grind, fun ⟨_, h, _⟩ => by omega⟩
  | succ m ih =>
    have ⟨i1, i2⟩ := ih (fun i hi => h i (by omega)) fun i hi => hy i (by omega)
    have hm := h m (by omega)
    have hz := hy m (by omega)
    have one : y m * l m ≤ y m * r m := by
      cases hs : s m <;> rw [hs] at hm hz <;> simp only [Sign.says] at hm
      · exact Rat.mul_le_mul_of_nonneg_left hm (hz (by simp))
      · exact Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt hm) (hz (by simp))
      · rw [hm]; exact Rat.le_refl
    simp only [sum]
    refine ⟨by grind, fun ⟨i, hi, hs, hp⟩ => ?_⟩
    by_cases him : i = m
    · subst him; rw [hs] at hm; have := Rat.mul_lt_mul_of_pos_left hm hp; grind
    · have := i2 ⟨i, by omega, hs, hp⟩; grind

/-- What the sum of the rows, each y times, says of a solution x, if its columns come to c. -/
theorem combined {m n : Nat} {a : Nat → Nat → Rat} {s : Nat → Sign} {b x y c : Nat → Rat} (hx : Solves m n a s b x)
    (hy : ∀ i, i < m → s i ≠ .eq → 0 ≤ y i) (hc : ∀ j, j < n → sum m (fun i => y i * a i j) = c j) :
    (sum n fun j => c j * x j) ≤ sum m (fun i => y i * b i) ∧
    ((∃ i, i < m ∧ s i = .lt ∧ 0 < y i) → (sum n fun j => c j * x j) < sum m fun i => y i * b i) := by
  have e : (sum n fun j => c j * x j) = sum m fun i => y i * sum n fun j => a i j * x j := by
    rw [sum_congr fun i _ => (sum_mul (c := y i) (f := fun j => a i j * x j)).symm, sum_swap]
    refine sum_congr fun j hj => ?_
    rw [← hc j hj, Rat.mul_comm, ← sum_mul]
    exact sum_congr fun i _ => by grind
  rw [e]; exact sum_rows hx hy

/-- Evidence that there is no solution: added up, each y times, the rows say 0 ≤ a number below 0, or 0 < 0. -/
structure Refutes (m n : Nat) (a : Nat → Nat → Rat) (s : Nat → Sign) (b y : Nat → Rat) : Prop where
  sign : ∀ i, i < m → s i ≠ .eq → 0 ≤ y i
  columns : ∀ j, j < n → sum m (fun i => y i * a i j) = 0
  right : sum m (fun i => y i * b i) < 0 ∨ sum m (fun i => y i * b i) = 0 ∧ ∃ i, i < m ∧ s i = .lt ∧ 0 < y i

theorem Refutes.none {m n a s b y} (h : Refutes m n a s b y) : ¬ ∃ x, Solves m n a s b x := by
  rintro ⟨x, hx⟩
  have ⟨h1, h2⟩ := combined (c := fun _ => 0) hx h.sign h.columns
  rw [sum_zero fun _ _ => by grind] at h1 h2
  rcases h.right with h | ⟨h, h'⟩
  · grind
  · have := h2 h'; grind

/-! ## There always is evidence: Fourier's elimination -/

section
variable (m n : Nat) (a : Nat → Nat → Rat) (s : Nat → Sign) (b : Nat → Rat)
/-- A row c · x ≤ v, or < if `strict`, that is a sum of the given ones. -/
structure Sums (c : Nat → Rat) (strict : Bool) (v : Rat) : Prop where
  by_ : ∃ y : Nat → Rat, (∀ i, i < m → s i ≠ .eq → 0 ≤ y i) ∧ (∀ j, j < n → sum m (fun i => y i * a i j) = c j) ∧ sum m (fun i => y i * b i) = v ∧
    (strict = true → ∃ i, i < m ∧ s i = .lt ∧ 0 < y i)
end

/-- A row of the elimination. -/
structure Line where
  c : Nat → Rat
  strict : Bool
  v : Rat
/-- The line holds for the first k numbers of x. -/
def Line.holds (l : Line) (k : Nat) (x : Nat → Rat) : Prop := if l.strict then (sum k fun j => l.c j * x j) < l.v else (sum k fun j => l.c j * x j) ≤ l.v
def Line.join (p q : Line) (u w : Rat) : Line := ⟨fun j => u * p.c j + w * q.c j, p.strict || q.strict, u * p.v + w * q.v⟩

theorem Sums.join {m n a s b} {p q : Line} {u w : Rat} (hu : 0 < u) (hw : 0 < w) (hp : Sums m n a s b p.c p.strict p.v) (hq : Sums m n a s b q.c q.strict q.v) :
    Sums m n a s b (p.join q u w).c (p.join q u w).strict (p.join q u w).v := by
  obtain ⟨y, h1, h2, h3, h4⟩ := hp
  obtain ⟨z, g1, g2, g3, g4⟩ := hq
  have e (f : Nat → Rat) : sum m (fun i => (u * y i + w * z i) * f i) = u * sum m (fun i => y i * f i) + w * sum m (fun i => z i * f i) := by
    rw [← sum_mul, ← sum_mul, ← sum_add]; exact sum_congr fun _ _ => by grind
  have pos {c d : Rat} (hc : 0 < c) (hd : 0 ≤ d) : 0 ≤ c * d := Rat.mul_nonneg (Rat.le_of_lt hc) hd
  refine ⟨fun i => u * y i + w * z i, fun i hi hs => ?_, fun j hj => by rw [e, h2 j hj, g2 j hj]; rfl, by rw [e, h3, g3]; rfl, fun h => ?_⟩
  · have := pos hu (h1 i hi hs); have := pos hw (g1 i hi hs); grind
  · simp only [Line.join, Bool.or_eq_true] at h
    rcases h with h | h
    · obtain ⟨i, hi, hs, hy⟩ := h4 h
      have := Rat.mul_pos hu hy; have := pos hw (g1 i hi (by simp [hs])); exact ⟨i, hi, hs, by grind⟩
    · obtain ⟨i, hi, hs, hy⟩ := g4 h
      have := Rat.mul_pos hw hy; have := pos hu (h1 i hi (by simp [hs])); exact ⟨i, hi, hs, by grind⟩

/-- A bound with its strictness: t is below it, or above it. -/
def below (t : Rat) (u : Bool × Rat) : Prop := if u.1 then t < u.2 else t ≤ u.2
def above (t : Rat) (l : Bool × Rat) : Prop := if l.1 then l.2 < t else l.2 ≤ t
def apart (l u : Bool × Rat) : Prop := if l.1 || u.1 then l.2 < u.2 else l.2 ≤ u.2

/-- The lowest of several upper bounds: a number just below it is below all. -/
theorem lowest (U : List (Bool × Rat)) : U = [] ∨ ∃ u, u ∈ U ∧ ∀ t, below t u → ∀ v, v ∈ U → below t v := by
  induction U with
  | nil => exact .inl rfl
  | cons u U ih =>
    refine .inr ?_
    rcases ih with rfl | ⟨w, hw, h⟩
    · exact ⟨u, by simp, fun t ht v hv => by simp at hv; exact hv ▸ ht⟩
    · by_cases hu : u.2 < w.2 ∨ u.2 = w.2 ∧ u.1 = true
      · refine ⟨u, by simp, fun t ht v hv => ?_⟩
        rcases List.mem_cons.1 hv with rfl | hv
        · exact ht
        · refine h t ?_ v hv; revert ht; unfold below; grind
      · refine ⟨w, by simp [hw], fun t ht v hv => ?_⟩
        rcases List.mem_cons.1 hv with rfl | hv
        · revert ht; unfold below; grind
        · exact h t ht v hv
theorem highest (L : List (Bool × Rat)) : L = [] ∨ ∃ l, l ∈ L ∧ ∀ t, above t l → ∀ v, v ∈ L → above t v := by
  rcases lowest (L.map fun l => (l.1, -l.2)) with h | ⟨u, hu, h⟩
  · exact .inl (by simpa using h)
  · obtain ⟨l, hl, rfl⟩ := List.mem_map.1 hu
    refine .inr ⟨l, hl, fun t ht v hv => ?_⟩
    have := h (-t) (by revert ht; unfold above below; grind) _ (List.mem_map.2 ⟨v, hv, rfl⟩)
    revert this; unfold above below; grind

/-- There is a number between lower and upper bounds that are apart, two by two. -/
theorem between {L U : List (Bool × Rat)} (h : ∀ l, l ∈ L → ∀ u, u ∈ U → apart l u) : ∃ t, (∀ l, l ∈ L → above t l) ∧ ∀ u, u ∈ U → below t u := by
  rcases highest L with rfl | ⟨l, hl, hL⟩ <;> rcases lowest U with rfl | ⟨u, hu, hU⟩
  · exact ⟨0, by simp, by simp⟩
  · exact ⟨u.2 - 1, by simp, hU _ (by unfold below; grind)⟩
  · exact ⟨l.2 + 1, hL _ (by unfold above; grind), by simp⟩
  · have := h l hl u hu
    refine ⟨(l.2 + u.2) / 2, hL _ ?_, hU _ ?_⟩ <;> revert this <;> unfold apart <;> first | unfold above | unfold below
    all_goals grind

theorem eliminate {m n a s b} (k : Nat) (hk : k ≤ n) (L : List Line) (hs : ∀ l, l ∈ L → Sums m n a s b l.c l.strict l.v ∧ ∀ j, k ≤ j → j < n → l.c j = 0) :
    (∃ x, ∀ l, l ∈ L → l.holds k x) ∨ ∃ y, Refutes m n a s b y := by
  induction k generalizing L with
  | zero =>
    by_cases h : ∀ l, l ∈ L → l.holds 0 fun _ => 0
    · exact .inl ⟨_, h⟩
    · simp only [Classical.not_forall] at h
      obtain ⟨l, hl, h⟩ := h
      obtain ⟨⟨y, h1, h2, h3, h4⟩, h0⟩ := hs l hl
      refine .inr ⟨y, h1, fun j hj => by rw [h2 j hj, h0 j (by omega) hj], ?_⟩
      rw [h3]
      simp only [Line.holds, sum] at h
      split at h
      · by_cases hv : l.v < 0
        · exact .inl hv
        · exact .inr ⟨by grind, h4 (by assumption)⟩
      · exact .inl (by grind)
  | succ k ih =>
    let Z := L.filter fun l => l.c k = 0
    let P := L.filter fun l => 0 < l.c k
    let N := L.filter fun l => l.c k < 0
    have mP {l} : l ∈ P ↔ l ∈ L ∧ 0 < l.c k := by simp [P]
    have mN {l} : l ∈ N ↔ l ∈ L ∧ l.c k < 0 := by simp [N]
    have mZ {l} : l ∈ Z ↔ l ∈ L ∧ l.c k = 0 := by simp [Z]
    have side : ∀ l, l ∈ Z ++ (P.flatMap fun p => N.map fun q => p.join q (-q.c k) (p.c k)) → Sums m n a s b l.c l.strict l.v ∧ ∀ j, k ≤ j → j < n → l.c j = 0 := by
      intro l hl
      rcases List.mem_append.1 hl with hl | hl
      · have ⟨hl, h0⟩ := mZ.1 hl
        exact ⟨(hs l hl).1, fun j hj hn => if h : j = k then h ▸ h0 else (hs l hl).2 j (by omega) hn⟩
      · obtain ⟨p, hp, hl⟩ := List.mem_flatMap.1 hl
        obtain ⟨q, hq, rfl⟩ := List.mem_map.1 hl
        have ⟨hp, hp'⟩ := mP.1 hp; have ⟨hq, hq'⟩ := mN.1 hq
        refine ⟨.join (by grind) hp' (hs p hp).1 (hs q hq).1, fun j hj hn => ?_⟩
        simp only [Line.join]
        by_cases h : j = k
        · subst h; grind
        · rw [(hs p hp).2 j (by omega) hn, (hs q hq).2 j (by omega) hn]; grind
    rcases ih (by omega) _ side with ⟨x, hx⟩ | h
    · refine .inl ?_
      let rest (l : Line) := l.v - sum k fun j => l.c j * x j
      obtain ⟨t, hl, hu⟩ := between (L := N.map fun q => (q.strict, rest q / q.c k)) (U := P.map fun p => (p.strict, rest p / p.c k)) (by
        intro l hl u hu
        obtain ⟨q, hq, rfl⟩ := List.mem_map.1 hl
        obtain ⟨p, hp, rfl⟩ := List.mem_map.1 hu
        have h := hx (p.join q (-q.c k) (p.c k)) (List.mem_append.2 (.inr (List.mem_flatMap.2 ⟨p, hp, List.mem_map.2 ⟨q, hq, rfl⟩⟩)))
        have hp := (mP.1 hp).2; have hq := (mN.1 hq).2
        have e : (sum k fun j => (p.join q (-q.c k) (p.c k)).c j * x j) = -q.c k * sum k (fun j => p.c j * x j) + p.c k * sum k fun j => q.c j * x j := by
          rw [← sum_mul, ← sum_mul, ← sum_add]; exact sum_congr fun _ _ => by simp only [Line.join]; grind
        have cross : (rest q / q.c k < rest p / p.c k ↔ -q.c k * (sum k fun j => p.c j * x j) + p.c k * (sum k fun j => q.c j * x j) < -q.c k * p.v + p.c k * q.v) ∧
            (rest q / q.c k ≤ rest p / p.c k ↔ -q.c k * (sum k fun j => p.c j * x j) + p.c k * (sum k fun j => q.c j * x j) ≤ -q.c k * p.v + p.c k * q.v) := by
          have h1 : rest q / q.c k * q.c k = rest q := Rat.div_mul_cancel (by grind)
          have h2 : rest p / p.c k * p.c k = rest p := Rat.div_mul_cancel (by grind)
          generalize rest q / q.c k = X at *; generalize rest p / p.c k = Y at *
          have hpos : 0 < -q.c k * p.c k := Rat.mul_pos (by grind) hp
          have e1 : -q.c k * p.v + p.c k * q.v - (-q.c k * (sum k fun j => p.c j * x j) + p.c k * sum k fun j => q.c j * x j) = (-q.c k * p.c k) * (Y - X) := by
            simp only [rest] at h1 h2; grind
          constructor <;> constructor <;> intro h'
          · have := Rat.mul_pos hpos (show 0 < Y - X by grind); grind
          · refine Rat.not_le.1 fun hn => ?_; have := Rat.mul_nonneg (Rat.le_of_lt hpos) (show 0 ≤ X - Y by grind); grind
          · have := Rat.mul_nonneg (Rat.le_of_lt hpos) (show 0 ≤ Y - X by grind); grind
          · refine Rat.not_lt.1 fun hn => ?_; have := Rat.mul_pos hpos (show 0 < X - Y by grind); grind
        simp only [Line.holds, e] at h
        simp only [apart]; simp only [Line.join] at h; rw [Bool.or_comm]
        cases hh : p.strict || q.strict <;> simp only [hh, Bool.false_eq_true, ite_false, ite_true] at h ⊢
        · exact cross.2.2 h
        · exact cross.1.2 h)
      refine ⟨fun j => if j = k then t else x j, fun l hm => ?_⟩
      have e : (sum (k + 1) fun j => l.c j * if j = k then t else x j) = (sum k fun j => l.c j * x j) + l.c k * t := by
        rw [sum, ite_eq_left rfl]; congr 1; exact sum_congr fun j hj => by rw [ite_eq_right (by omega)]
      rw [Line.holds, e]
      have hr : l.c k ≠ 0 → rest l / l.c k * l.c k = rest l := Rat.div_mul_cancel
      rcases (show l.c k < 0 ∨ l.c k = 0 ∨ 0 < l.c k by grind) with hc | hc | hc
      · have := hl _ (List.mem_map.2 ⟨l, mN.2 ⟨hm, hc⟩, rfl⟩)
        have hr := hr (by grind)
        simp only [above] at this
        generalize rest l / l.c k = X at *
        simp only [rest] at hr
        split at this
        · rw [ite_eq_left (by assumption)]; have := Rat.mul_pos (show 0 < -l.c k by grind) (show 0 < t - X by grind); grind
        · rw [ite_eq_right (by assumption)]; have := Rat.mul_nonneg (show 0 ≤ -l.c k by grind) (show 0 ≤ t - X by grind); grind
      · have := hx l (List.mem_append.2 (.inl (mZ.2 ⟨hm, hc⟩)))
        simp only [Line.holds] at this
        split at this
        · rw [ite_eq_left (by assumption)]; grind
        · rw [ite_eq_right (by assumption)]; grind
      · have := hu _ (List.mem_map.2 ⟨l, mP.2 ⟨hm, hc⟩, rfl⟩)
        have hr := hr (by grind)
        simp only [below] at this
        generalize rest l / l.c k = X at *
        simp only [rest] at hr
        split at this
        · rw [ite_eq_left (by assumption)]; have := Rat.mul_pos hc (show 0 < X - t by grind); grind
        · rw [ite_eq_right (by assumption)]; have := Rat.mul_nonneg (Rat.le_of_lt hc) (show 0 ≤ X - t by grind); grind
    · exact .inr h

/-- Every system has a solution or a refutation (T. S. Motzkin's theorem of the alternative; with ≤ alone, J. Farkas' lemma). -/
theorem one_of_two (m n : Nat) (a : Nat → Nat → Rat) (s : Nat → Sign) (b : Nat → Rat) : (∃ x, Solves m n a s b x) ∨ ∃ y, Refutes m n a s b y := by
  let row (i : Nat) : List Line := match s i with
    | .le => [⟨a i, false, b i⟩]
    | .lt => [⟨a i, true, b i⟩]
    | .eq => [⟨a i, false, b i⟩, ⟨fun j => -1 * a i j, false, -1 * b i⟩]
  have side : ∀ l, l ∈ (List.range m).flatMap row → Sums m n a s b l.c l.strict l.v ∧ ∀ j, n ≤ j → j < n → l.c j = 0 := by
    intro l hl
    obtain ⟨i, hi, hl⟩ := List.mem_flatMap.1 hl
    have hi := List.mem_range.1 hi
    refine ⟨?_, fun j h h' => by omega⟩
    have unit (c : Rat) (hc : s i ≠ .eq → 0 ≤ c) (strict : Bool) (h : strict = true → s i = .lt ∧ 0 < c) :
        Sums m n a s b (fun j => c * a i j) strict (c * b i) :=
      ⟨fun r => if r = i then c else 0, fun r _ hs => by show 0 ≤ if r = i then c else 0; split <;> simp_all, fun j _ => sum_one hi, sum_one hi,
        fun hh => ⟨i, hi, (h hh).1, by simp [(h hh).2]⟩⟩
    have e : (fun j => 1 * a i j) = a i := funext fun _ => by grind
    simp only [row] at hl
    cases hs : s i <;> simp only [hs, List.mem_cons, List.not_mem_nil, or_false] at hl
    · subst hl; simpa only [e, Rat.one_mul] using unit 1 (fun _ => by decide) false (by simp)
    · subst hl; simpa only [e, Rat.one_mul] using unit 1 (fun _ => by decide) true (fun _ => ⟨hs, by decide⟩)
    · rcases hl with rfl | rfl
      · simpa only [e, Rat.one_mul] using unit 1 (fun _ => by decide) false (by simp)
      · exact unit (-1) (fun h => absurd hs h) false (by simp)
  rcases eliminate n (Nat.le_refl n) _ side with ⟨x, hx⟩ | h
  · refine .inl ⟨x, fun i hi => ?_⟩
    have hx : ∀ l, l ∈ row i → l.holds n x := fun l hl => hx l (List.mem_flatMap.2 ⟨i, List.mem_range.2 hi, hl⟩)
    simp only [row] at hx
    cases hs : s i <;> simp only [hs] at hx
    · have := hx _ (List.mem_cons_self ..); simpa [Line.holds, Sign.says] using this
    · have := hx _ (List.mem_cons_self ..); simpa [Line.holds, Sign.says] using this
    · have h1 := hx _ (List.mem_cons_self ..)
      have h2 := hx _ (List.mem_cons_of_mem _ (List.mem_cons_self ..))
      have e : (sum n fun j => -1 * a i j * x j) = -1 * sum n fun j => a i j * x j := by rw [← sum_mul]; exact sum_congr fun _ _ => by grind
      simp only [Line.holds, e] at h1 h2
      simp only [Sign.says]; simp at h1 h2; grind
  · exact .inr h

/-- Fractions become whole numbers, all by the same number above 0. -/
theorem whole_numbers (m : Nat) (y : Nat → Rat) : ∃ d : Nat, 0 < d ∧ ∃ z : Nat → Int, ∀ i, i < m → (z i : Rat) = d * y i := by
  induction m with
  | zero => exact ⟨1, by omega, fun _ => 0, fun _ h => by omega⟩
  | succ m ih =>
    obtain ⟨d, hd, z, h⟩ := ih
    refine ⟨d * (y m).den, Nat.mul_pos hd (y m).den_pos, fun i => if i = m then d * (y m).num else z i * (y m).den, fun i hi => ?_⟩
    have hm : ((y m).den : Rat) * y m = (y m).num := by
      have h0 : ((y m).den : Rat) ≠ 0 := by simpa using (y m).den_nz
      have h1 : ((y m).num : Rat) / ((y m).den : Rat) = y m := by rw [← Rat.mkRat_eq_div]; exact Rat.mkRat_self _
      rw [Rat.mul_comm, ← Rat.div_mul_cancel (a := ((y m).num : Rat)) h0, h1]
    by_cases him : i = m
    · subst him; simp only [ite_true, Rat.intCast_mul, Rat.natCast_mul, Rat.intCast_natCast]; grind
    · simp only [ite_eq_right him, Rat.intCast_mul, Rat.natCast_mul, Rat.intCast_natCast]; rw [h i (by omega)]; grind
end LoomE4.Inequalities
