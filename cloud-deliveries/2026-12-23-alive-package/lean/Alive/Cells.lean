import LoomE3.Names.Paid
/-
PROPOSED, an addition: the shallow size of a value, and that a formation pays just this.

The third limit counts a formed value by its share of the construction paid. `Key.cost` in `Names/Paid.lean`
already says it of a key. Here it is said of the value itself and of the effect of an event, together with the
other half: an event that forms nothing pays no construction. No older file is changed.
-/
namespace LoomE3.Names

/-- The shallow size: a natural its digits, a tuple 1 and 1 for each field, a case 2. The parts don't count. -/
def NValue.cells : NValue → Nat
  | .nat _ n => bits n
  | .tuple _ vs => 1 + vs.length
  | .case _ _ _ _ => 2

/-- The same of what a formation makes, before it has a name. -/
def Shape.cells : Shape → Nat
  | .nat n => bits n
  | .tuple vs => 1 + vs.length
  | .case _ _ _ => 2

/-- What an event forms, in cells: 0 if it only selects or enters. -/
def Effect.cells : Effect → Nat
  | .form w => w.cells
  | .go _ _ => 0

theorem bits_pos (n : Nat) : 1 ≤ bits n := by unfold bits; split <;> omega

theorem Shape.cells_pos (w : Shape) : 1 ≤ w.cells := by
  cases w <;> simp only [Shape.cells]
  · exact bits_pos _
  · omega
  · omega

/-- The size here is the cost that `Names/Paid.lean` gives to the key. -/
theorem NValue.cells_eq_cost (v : NValue) : v.cells = v.key.cost := by
  cases v <;> simp [NValue.cells, NValue.key, Key.cost, Nat.add_comm]

theorem Shape.cells_eq_cost (w : Shape) : w.cells = w.key.cost := by
  cases w <;> simp [Shape.cells, Shape.key, Key.cost, Nat.add_comm]

/-- The name that a value gets doesn't matter. -/
theorem Shape.cells_named (a : Name) (w : Shape) : (w.named a).cells = w.cells := by cases w <;> rfl

/-- An operation that only selects a value, or enters a body, asks for no construction. -/
theorem effect_free {D : Catalogue} {op : Op} {vs : List NValue} {q : Quote} {a : Act} {c : NControl}
    (h : event D op vs = some (q, .go a c)) : q.cons = 0 := by
  unfold event at h
  split at h
  · rename_i q' c' e' hq he
    simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
    unfold Op.event at hq
    simp only [Option.map_eq_some_iff] at hq
    obtain ⟨⟨r1, r2⟩, hr, hq⟩ := hq
    simp only [Prod.mk.injEq] at hq; obtain ⟨rfl, _⟩ := hq
    unfold effect at he
    split at he <;> simp only [Option.some.injEq, reduceCtorEq] at he <;>
      simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr <;>
      obtain ⟨rfl, -⟩ := hr
    · rfl
    · rename_i op x y
      cases op <;> cases x <;> cases y <;> simp [primEffect] at he <;>
        simp [NValue.erase, primEvent, wrongQuote, Quote.known]
    · rename_i t
      cases t <;> simp [lengthEffect] at he <;> simp [NValue.erase, lengthEvent, Quote.known]
    · rename_i t i
      unfold getEvent; split
      · split <;> rfl
      · rfl
  · simp at h

/-- THEOREM (a formation pays the shallow size of what it forms, and nothing else pays construction). For every
event that a state comes to, on every row: the construction asked for is the size of the value that it forms, and
0 if it forms none. -/
theorem plan_cells {D : Catalogue} {P : Program} {c k s q ops e k'} (h : nplan D P c k = .pay s q ops e k') :
    q.cons = e.cells := by
  cases e with
  | form w => rw [plan_cost h, Effect.cells, Shape.cells_eq_cost]
  | go a c' =>
    simp only [Effect.cells]
    unfold nplan at h
    split at h
    all_goals try (simp at h; done)
    all_goals try (simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _⟩ := h; rfl)
    · split at h
      · simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _⟩ := h; rfl
      · simp at h
    · split at h
      · rename_i he; simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; exact effect_free he
      · simp at h
    · split at h
      · simp at h
      · split at h
        · simp at h
        · split at h <;> simp at h
    · split at h <;> simp at h

/-- So construction is asked for exactly by the seven forming rows. -/
theorem plan_cells_pos {D : Catalogue} {P : Program} {c k s q ops e k'} (h : nplan D P c k = .pay s q ops e k') :
    0 < q.cons ↔ forms q.row = true := by
  rw [plan_cells h, plan_forms h]
  cases e with
  | form w => simp only [Effect.cells, Effect.isForm, iff_true]; exact w.cells_pos
  | go a c => simp [Effect.cells, Effect.isForm]

/-- The same of the committed events of a whole run: the k-th forming one makes value k and pays its size. -/
theorem kth_forming_cells (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (e : NEvent)
    (h : ((newRun D P σ x k).trace.reverse.filter fun e => forms e.base.row)[i]? = some e) :
    ∃ key, e.act = .formed key (.formed (i + 1)) ∧
      ∀ w : Shape, w.key = key → e.base.cons = (w.named (.formed (i + 1))).cells := by
  obtain ⟨key, h1, h2⟩ := kth_forming_event D P σ x k i e h
  exact ⟨key, h1, fun w hw => by rw [Shape.cells_named, Shape.cells_eq_cost, hw, h2]⟩

end LoomE3.Names
