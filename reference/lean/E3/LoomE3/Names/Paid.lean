import LoomE3.Allowance
import LoomE3.Names.Faithful
/-
The books of a run: which event made which value, what it paid for it, and so what the held values can have cost.
No theorem of this file needs a condition on the document.
-/
namespace LoomE3.Names

/-- The content of the top node, with names for its children. -/
def NValue.key : NValue → Key
  | .nat _ n => .nat n
  | .tuple _ vs => .tuple (vs.map NValue.name)
  | .case _ c j v => .case c j v.name

/-- The construction that the table asks for a node: its digits, or a header and its slots.
SOURCE compiler/m2/editions/E3/EDITION.md: "Stage a header and j slots, also if an equal tuple exists." -/
def Key.cost : Key → Nat
  | .nat n => bits n
  | .tuple as => as.length + 1
  | .case .. => 2

/-- The values made so far, the latest first: the key and the name that each forming event wrote. -/
def made : List NEvent → List (Key × Name)
  | [] => []
  | x :: t =>
    match x.act with
    | .formed k a => (k, a) :: made t
    | _ => made t

/-- `["formed",m]`, …, `["formed",1]`. -/
def down : Nat → List Name
  | 0 => []
  | m + 1 => .formed (m + 1) :: down m

/-- Every part of v with a number is the value that the event of that number made. -/
def Made (L : List (Key × Name)) (v : NValue) : Prop :=
  ∀ u ∈ v.parts, ∀ m, u.name = .formed m → (u.key, Name.formed m) ∈ L

/-- The books are right for the events t, the counter n and the held values vs. -/
structure Books (t : List NEvent) (n : Nat) (vs : List NValue) : Prop where
  numbered : ∃ m, n = m + 1 ∧ (made t).map (·.2) = down m
  priced : ∀ x ∈ t, ∀ k a, x.act = .formed k a → x.base.cons = k.cost
  held : ∀ v ∈ vs, Made (made t) v

/-! ## The price of a formation is the cost of what it makes -/

theorem effect_cost {D : Catalogue} {op : Op} {vs : List NValue} {q : Quote} {e : Effect} {w : Shape}
    (h : event D op vs = some (q, e)) (he : e = .form w) : q.cons = w.key.cost := by
  subst he
  unfold event at h
  split at h
  · rename_i q' c' e' hq he
    simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
    unfold Op.event at hq
    simp only [Option.map_eq_some_iff] at hq
    obtain ⟨⟨r1, r2⟩, hr, hq⟩ := hq
    simp only [Prod.mk.injEq] at hq; obtain ⟨rfl, _⟩ := hq
    unfold effect at he
    split at he <;> simp only [Option.some.injEq, reduceCtorEq, Effect.form.injEq] at he
    · subst he; simp only [Op.priced, Option.some.injEq, Prod.mk.injEq] at hr; obtain ⟨rfl, _⟩ := hr
      simp [tupleQuote, Quote.known, Shape.key, Key.cost]
    · subst he; simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr
      obtain ⟨rfl, _⟩ := hr; simp [caseQuote, Quote.known, Shape.key, Key.cost]
    · rename_i op x y
      simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr
      obtain ⟨rfl, _⟩ := hr
      cases op <;> cases x <;> cases y <;> simp [primEffect, Effect.choose] at he <;> subst he <;>
        simp [NValue.erase, primEvent, addQuote, subQuote, compareQuote, Shape.key, Key.cost]
      split <;> rfl
    · rename_i t
      simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr
      obtain ⟨rfl, _⟩ := hr
      cases t <;> simp [lengthEffect, Effect.choose] at he
      subst he; simp [NValue.erase, lengthEvent, Quote.known, Shape.key, Key.cost, eraseAll_eq]
    · rename_i t i
      cases t <;> cases i <;> simp [getEffect, Effect.choose] at he
      split at he <;> simp at he
  · simp at h

theorem plan_cost {D : Catalogue} {P : Program} {c k s q ops w k'} (h : nplan D P c k = .pay s q ops (.form w) k') :
    q.cons = w.key.cost := by
  unfold nplan at h
  split at h
  all_goals try (simp [Effect.choose] at h; done)
  · split at h <;> simp [Effect.choose] at h
  · split at h
    · rename_i he; simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; exact effect_cost he rfl
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

/-! ## The books stay right -/

theorem made_dress (D : Catalogue) (L : List (Key × Name)) (v : Value) : Made L (D.dress v) := by
  intro u hu m hm
  have : ∀ {v : NValue}, u ∈ v.parts → u.name ∈ v.names := by
    intro v hu
    exact parts_names v u hu
  obtain ⟨d, hd⟩ := D.names_dress v _ (this hu)
  rw [hm] at hd; cases hd
where
  parts_names : (v u : NValue) → u ∈ v.parts → u.name ∈ v.names
    | .nat _ _, u, h => by simp [NValue.parts] at h; subst h; simp [NValue.name, NValue.names]
    | .tuple a vs, u, h => by
        simp only [NValue.parts, List.mem_cons] at h
        rcases h with rfl | h
        · simp [NValue.name, NValue.names]
        · simp only [NValue.names, List.mem_cons]; exact .inr (parts_namesAll vs u h)
    | .case a c j v, u, h => by
        simp only [NValue.parts, List.mem_cons] at h
        rcases h with rfl | h
        · simp [NValue.name, NValue.names]
        · simp only [NValue.names, List.mem_cons]; exact .inr (parts_names v u h)
  parts_namesAll : (vs : List NValue) → (u : NValue) → u ∈ partsAll vs → u.name ∈ namesAll vs
    | [], u, h => by simp [partsAll] at h
    | v :: vs, u, h => by
        simp only [partsAll, List.mem_append] at h
        simp only [namesAll, List.mem_append]
        exact h.imp (parts_names v u) (parts_namesAll vs u)

theorem made_closed (D : Catalogue) (L : List (Key × Name)) : Closed D (Made L) where
  tuple := fun h v hv u hu => h u (by simp only [NValue.parts, List.mem_cons]; exact .inr (mem_partsAll.2 ⟨v, hv, hu⟩))
  case := fun h u hu => h u (by simp only [NValue.parts, List.mem_cons]; exact .inr hu)
  empty := made_dress D L _
  none := made_dress D L _

theorem Made.mono {L M : List (Key × Name)} (h : ∀ x ∈ L, x ∈ M) {v : NValue} (hv : Made L v) : Made M v :=
  fun u hu m hm => h _ (hv u hu m hm)

theorem made_named {L : List (Key × Name)} {w : Shape} {n : Nat} (hw : ∀ v ∈ w.children, Made L v) :
    Made ((w.key, .formed n) :: L) (w.named (.formed n)) := by
  intro u hu m hm
  cases w with
  | nat k =>
    simp only [Shape.named, NValue.parts, List.mem_singleton] at hu; subst hu
    simp only [NValue.name, Name.formed.injEq] at hm; subst hm; exact List.mem_cons_self ..
  | tuple vs =>
    simp only [Shape.named, NValue.parts, List.mem_cons] at hu
    rcases hu with rfl | hu
    · simp only [NValue.name, Name.formed.injEq] at hm; subst hm; exact List.mem_cons_self ..
    · obtain ⟨v, hv, hu⟩ := mem_partsAll.1 hu; exact List.mem_cons_of_mem _ (hw v hv u hu m hm)
  | case c j v =>
    simp only [Shape.named, NValue.parts, List.mem_cons] at hu
    rcases hu with rfl | hu
    · simp only [NValue.name, Name.formed.injEq] at hm; subst hm; exact List.mem_cons_self ..
    · exact List.mem_cons_of_mem _ (hw v (by simp [Shape.children]) u hu m hm)

theorem Books.ok {D : Catalogue} {c : NConfig Nat} (h : Books c.trace c.names c.holders) : c.OK D (Made (made c.trace)) :=
  ⟨⟨fun v hv => h.held v (by simp [NConfig.holders, hv]), fun v _ => made_dress D _ v⟩,
    fun f hf => ⟨fun v hv => h.held v (List.mem_append_right _ (List.mem_flatMap.2 ⟨f, hf, hv⟩)),
      fun v _ => made_dress D _ v⟩⟩

def NNext.Books : NNext Nat → Prop
  | .go c => Names.Books c.trace c.names c.holders
  | .stop o => Names.Books o.trace o.names o.result.holders

theorem books_step {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig Nat}
    (h : Books c.trace c.names c.holders) : (nstep newRule D P σ c).Books := by
  have hok := plan_ok (P := P) (made_closed D (made c.trace)) (fun v _ => made_dress D _ v) (h.ok (D := D)).1 (h.ok (D := D)).2
  unfold nstep
  cases hp : nplan D P c.control c.stack with
  | move c' k =>
    rw [hp] at hok
    exact ⟨h.numbered, h.priced, NConfig.OK.held (c := (⟨c', k, c.bal, c.trace, c.names⟩ : NConfig Nat)) hok⟩
  | halt e => rw [hp] at hok; exact ⟨h.numbered, h.priced, hok⟩
  | pay s q ops e k =>
    rw [hp] at hok
    have hx : ∀ b : Pair, NNext.Books (.go ⟨(e.commit newRule c.names).2.1, k, b,
        ⟨⟨s, visitOf s (c.trace.map NEvent.base), q.row, q.work, q.cons⟩, ops, (e.commit newRule c.names).1⟩ :: c.trace,
        (e.commit newRule c.names).2.2⟩) := by
      intro b
      cases e with
      | go a c1 =>
        have ha : ∀ x, made (⟨x, ops, a⟩ :: c.trace) = made c.trace := by
          intro x
          cases a with
          | formed key y => exact absurd rfl (plan_go hp key y)
          | _ => rfl
        refine ⟨?_, ?_, ?_⟩
        · simp only [Effect.commit, ha]; exact h.numbered
        · intro x hx key y hf
          rcases List.mem_cons.1 hx with rfl | hx
          · exact absurd hf (plan_go hp key y)
          · exact h.priced x hx key y hf
        · simp only [Effect.commit, ha]
          exact NConfig.OK.held (c := (⟨c1, k, b, c.trace, c.names⟩ : NConfig Nat)) hok
      | form w =>
        have hm : ∀ x ∈ made c.trace, x ∈ (w.key, Name.formed c.names) :: made c.trace :=
          fun x hx => List.mem_cons_of_mem _ hx
        refine ⟨?_, ?_, ?_⟩
        · obtain ⟨m, h1, h2⟩ := h.numbered
          exact ⟨m + 1, by simp [Effect.commit, newRule, h1], by simp [Effect.commit, newRule, made, h2, down, h1]⟩
        · intro x hx key y hf
          rcases List.mem_cons.1 hx with rfl | hx
          · simp only [Effect.commit, Act.formed.injEq] at hf; obtain ⟨rfl, _⟩ := hf; exact plan_cost hp
          · exact h.priced x hx key y hf
        · simp only [Effect.commit, newRule, made, NConfig.holders, NControl.holders]
          intro v hv
          rcases List.mem_append.1 hv with hv | hv
          · simp only [List.mem_singleton] at hv; subst hv; exact made_named hok.1
          · obtain ⟨f, hf, hv⟩ := List.mem_flatMap.1 hv; exact ((hok.2 f hf).1 v hv).mono hm
    have hx' := hx ⟨0, 0⟩
    unfold npay
    cases σ <;> dsimp only <;> (repeat' split) <;>
      first
        | exact hx _
        | exact ⟨h.numbered, h.priced, by simp [NEnd.holders]⟩
        | exact ⟨hx'.numbered, hx'.priced, by simp [NEnd.holders]⟩

theorem books_start (D : Catalogue) (x : Value) (k : Pair) :
    Books (nstart D 1 x k).trace (nstart D 1 x k).names (nstart D 1 x k).holders :=
  ⟨⟨0, rfl, rfl⟩, by simp [nstart], by
    simp only [nstart, NConfig.holders, NControl.holders, List.flatMap_nil, List.append_nil, List.mem_singleton]
    rintro v rfl; exact made_dress D _ x⟩

theorem books_run {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig Nat}
    (h : Books c.trace c.names c.holders) :
    Books (nrun newRule D P σ c).trace (nrun newRule D P σ c).names (nrun newRule D P σ c).result.holders := by
  have hs := books_step (D := D) (P := P) (σ := σ) h
  match hn : nstep newRule D P σ c with
  | .stop o => rw [nrun_stop hn]; rw [hn] at hs; exact hs
  | .go c' => rw [nrun_go hn]; rw [hn] at hs; exact books_run hs
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-- The books are right after any number of steps. -/
theorem books_after {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {n : Nat} {c : NConfig Nat}
    (h : after newRule D P σ n (nstart D 1 x k) = some c) : Books c.trace c.names c.holders :=
  after_keeps (q := fun c => Books c.trace c.names c.holders)
    (fun _ _ h1 h2 => by have := books_step (D := D) (P := P) (σ := σ) h1; rw [h2] at this; exact this) (books_start D x k) h

/-- The books are right at the end. -/
theorem books_end (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let o := newRun D P σ x k
    Books o.trace o.names o.result.holders := books_run (books_start D x k)

/-! ## What the books say -/

/-- The construction paid by the events t. -/
def paidC (t : List NEvent) : Nat := (total (t.map NEvent.base)).C

theorem made_cost {t : List NEvent} (h : ∀ x ∈ t, ∀ k a, x.act = .formed k a → x.base.cons = k.cost) :
    ((made t).map fun e => e.1.cost).sum ≤ paidC t := by
  induction t with
  | nil => exact Nat.zero_le _
  | cons x t ih =>
    have ih := ih fun y hy => h y (List.mem_cons_of_mem _ hy)
    have hx := h x (List.mem_cons_self ..)
    simp only [paidC, List.map_cons, total] at *
    unfold made
    split
    · rename_i k a ha; simp only [List.map_cons, List.sum_cons, hx k a ha]; omega
    · omega

theorem mem_down {m k : Nat} : Name.formed k ∈ down m ↔ 1 ≤ k ∧ k ≤ m := by
  induction m with
  | zero => simp [down]; omega
  | succ m ih => simp only [down, List.mem_cons, Name.formed.injEq, ih]; omega

theorem down_get {m i : Nat} (h : i < m) : (down m).reverse[i]? = some (.formed (i + 1)) := by
  induction m with
  | zero => omega
  | succ m ih =>
    have hl : ∀ m, (down m).length = m := fun m => by induction m <;> simp [down, *]
    simp only [down, List.reverse_cons]
    by_cases hi : i < m
    · rw [List.getElem?_append_left (by simpa [hl] using hi)]; exact ih hi
    · obtain rfl : i = m := by omega
      rw [List.getElem?_append_right (by simp [hl])]; simp [hl]

/-- A list without repetition, all of it in l, sums to no more than l. -/
theorem sum_le_of_subset {α : Type} [DecidableEq α] (f : α → Nat) {s l : List α} (hs : s.Nodup) (h : ∀ x ∈ s, x ∈ l) :
    (s.map f).sum ≤ (l.map f).sum := by
  induction s generalizing l with
  | nil => exact Nat.zero_le _
  | cons a s ih =>
    have ha := h a (List.mem_cons_self ..)
    rw [List.nodup_cons] at hs
    have := ih (l := l.erase a) hs.2 fun x hx =>
      (List.mem_erase_of_ne (fun he => hs.1 (by subst he; exact hx))).2 (h x (List.mem_cons_of_mem _ hx))
    have hp := ((List.perm_cons_erase ha).map f).sum_nat
    simp only [List.map_cons, List.sum_cons] at *; omega

/-- Values with numbers of their own, taken from anywhere inside the held ones, cost together no more
construction than was paid. -/
theorem Books.cost {t : List NEvent} {n : Nat} {vs us : List NValue} (h : Books t n vs)
    (hu : ∀ u ∈ us, (∃ v ∈ vs, u ∈ v.parts) ∧ ∃ m, u.name = .formed m) (hd : (us.map NValue.name).Nodup) :
    (us.map fun u => u.key.cost).sum ≤ paidC t := by
  refine Nat.le_trans ?_ (made_cost h.priced)
  have := sum_le_of_subset (fun e : Key × Name => e.1.cost) (s := us.map fun u => (u.key, u.name)) (l := made t) ?_ ?_
  · simpa [Function.comp_def] using this
  · have h2 : ((us.map fun u => (u.key, u.name)).map Prod.snd).Nodup := by simpa [Function.comp_def] using hd
    exact List.Pairwise.of_map _ (fun _ _ hab he => hab (congrArg _ he)) h2
  · intro e he
    obtain ⟨u, hu', rfl⟩ := List.mem_map.1 he
    obtain ⟨⟨v, hv, huv⟩, m, hm⟩ := hu u hu'
    simp only [hm]; exact h.held v hv u huv m hm

/-- For the books: a natural n with a number, anywhere inside a held value, was
made by an event that paid exactly bits n, so n has no more binary digits than construction was paid. -/
theorem Books.number {t : List NEvent} {i : Nat} {vs : List NValue} (h : Books t i vs) {v : NValue} (hv : v ∈ vs)
    {m n : Nat} (hu : NValue.nat (.formed m) n ∈ v.parts) :
    (∃ x ∈ t, x.act = .formed (.nat n) (.formed m) ∧ x.base.cons = bits n) ∧ bits n ≤ paidC t := by
  constructor
  · have hmem := h.held v hv _ hu m rfl
    have : ∀ {t : List NEvent} {e : Key × Name}, e ∈ made t → ∃ x ∈ t, x.act = .formed e.1 e.2 := by
      intro t e he
      induction t with
      | nil => simp [made] at he
      | cons x t ih =>
        unfold made at he
        split at he
        · rename_i k a ha
          rcases List.mem_cons.1 he with rfl | he
          · exact ⟨x, List.mem_cons_self .., ha⟩
          · obtain ⟨y, hy, h⟩ := ih he; exact ⟨y, List.mem_cons_of_mem _ hy, h⟩
        · obtain ⟨y, hy, h⟩ := ih he; exact ⟨y, List.mem_cons_of_mem _ hy, h⟩
    obtain ⟨x, hx, ha⟩ := this hmem
    exact ⟨x, hx, ha, h.priced x hx _ _ ha⟩
  · have := h.cost (us := [.nat (.formed m) n]) (by simpa [NValue.name] using ⟨v, hv, hu⟩) (by simp)
    simpa [NValue.key, Key.cost] using this

/-! ## The theorems -/

theorem paidC_state {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {n : Nat} {c : NConfig Nat}
    (h : after newRule D P σ n (nstart D 1 x k) = some c) : paidC c.trace + c.bal.C = k.C := by
  have hs : ∀ {n : Nat} {c c' : NConfig Nat}, after newRule D P σ n c = some c' →
      Reach P σ c.erase c'.erase := by
    intro n
    induction n with
    | zero => intro c c' h; cases h; exact .refl _
    | succ n ih =>
      intro c c' h; simp only [after] at h
      split at h
      · rename_i hg; exact .step (nstep_go hg) (ih h)
      · simp at h
  have h1 := congrArg Pair.C (reach_account (hs h))
  simp only [NConfig.erase, nstart, List.map_nil, total, Pair.add_C] at h1
  simp only [paidC]; omega

theorem paidC_end (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    paidC (newRun D P σ x k).trace + (newRun D P σ x k).bal.C = k.C := by
  have h1 := (account (runs_iff.2 (newRun_erase D P σ x k).symm)).2
  simp only [NOutcome.erase] at h1
  simp only [paidC]; omega

theorem Moment.books {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs : List NValue} (h : Moment D P σ x k t vs) : (∃ n, Books t n vs) ∧ paidC t ≤ k.C := by
  rcases h with ⟨n, c, h, rfl, rfl⟩ | ⟨rfl, rfl⟩
  · have := paidC_state h; exact ⟨⟨_, books_after h⟩, by omega⟩
  · have := paidC_end D P σ x k; exact ⟨⟨_, books_end D P σ x k⟩, by omega⟩

theorem Books.kth {t : List NEvent} {n : Nat} {vs : List NValue} (hb : Books t n vs)
    (hc : ∀ x ∈ t, x.act.isFormed = forms x.base.row) {i : Nat} {e : NEvent}
    (h : (t.reverse.filter fun e => forms e.base.row)[i]? = some e) :
    ∃ key, e.act = .formed key (.formed (i + 1)) ∧ e.base.cons = key.cost := by
  obtain ⟨m, _, hm⟩ := hb.numbered
  -- what was made, the first first, are the acts of the forming events
  have hf : ∀ t : List NEvent, (∀ x ∈ t, x.act.isFormed = forms x.base.row) →
      ((t.reverse.filter fun e => forms e.base.row).map fun e => e.act) =
        (made t).reverse.map fun y => Act.formed y.1 y.2 := by
    intro t
    induction t with
    | nil => intro _; rfl
    | cons y t ih =>
      intro hy
      have h1 := ih fun z hz => hy z (List.mem_cons_of_mem _ hz)
      have h2 := hy y (List.mem_cons_self ..)
      simp only [List.reverse_cons, List.filter_append, List.map_append, h1]
      cases ha : y.act with
      | formed key a => rw [ha] at h2; simp [← h2, Act.isFormed, ha, made]
      | _ => rw [ha] at h2; simp [← h2, Act.isFormed, ha, made]
  have h1 := congrArg (fun l => l[i]?) (hf t hc)
  simp only [List.getElem?_map, h, Option.map_some] at h1
  cases hg : (made t).reverse[i]? with
  | none => rw [hg] at h1; simp at h1
  | some y =>
    rw [hg] at h1; simp only [Option.map_some, Option.some.injEq] at h1
    have h3 : ((made t).map (·.2)).reverse[i]? = some y.2 := by rw [← List.map_reverse, List.getElem?_map, hg]; rfl
    rw [hm] at h3
    have hi : i < m := by
      have := (List.getElem?_eq_some_iff.1 h3).1
      have hl : ∀ m, (down m).length = m := fun m => by induction m <;> simp [down, *]
      simpa [hl] using this
    rw [down_get hi] at h3
    simp only [Option.some.injEq] at h3
    have hmem : e ∈ t := List.mem_reverse.1 (List.mem_filter.1 (List.mem_of_getElem? h)).1
    exact ⟨y.1, by rw [h1, ← h3], hb.priced e hmem _ _ (by rw [h1])⟩

/-- THEOREM (the k-th value formed is value k). List the committed events of the seven forming rows from the
first one on. The one at place i, counted from zero, makes the value `["formed",i+1]`, and pays its cost. -/
theorem kth_forming_event (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (e : NEvent)
    (h : ((newRun D P σ x k).trace.reverse.filter fun e => forms e.base.row)[i]? = some e) :
    ∃ key, e.act = .formed key (.formed (i + 1)) ∧ e.base.cons = key.cost :=
  (books_end D P σ x k).kth (counted_run (c := nstart D 1 x k) ⟨rfl, by simp [nstart]⟩).2 h

/-- THEOREM (numbers are paid for). At every moment of a run, its end included: a natural that the run made,
wherever it stands inside a held value, has no more binary digits than the construction paid so far, and so no
more than the allowance. One event paid exactly its digits. -/
theorem made_number_paid {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs : List NValue} (h : Moment D P σ x k t vs) {m n : Nat} (hu : ∃ v ∈ vs, NValue.nat (.formed m) n ∈ v.parts) :
    (∃ e ∈ t, e.act = .formed (.nat n) (.formed m) ∧ e.base.cons = bits n) ∧ bits n ≤ paidC t ∧ bits n ≤ k.C := by
  obtain ⟨⟨_, hb⟩, hk⟩ := h.books
  obtain ⟨v, hv, hu⟩ := hu
  have := hb.number hv hu
  exact ⟨this.1, this.2, Nat.le_trans this.2 hk⟩

/-- THEOREM (what is held was paid for). At every moment of a run, its end included: take formed values from
anywhere inside the held ones, each name once. What the table asks for them, bits for a natural, header and
slots for a tuple, 2 for a case, is together no more than the construction paid so far. -/
theorem held_cost_paid {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs us : List NValue} (h : Moment D P σ x k t vs)
    (hu : ∀ u ∈ us, (∃ v ∈ vs, u ∈ v.parts) ∧ ∃ m, u.name = .formed m) (hd : (us.map NValue.name).Nodup) :
    (us.map fun u => u.key.cost).sum ≤ paidC t ∧ (us.map fun u => u.key.cost).sum ≤ k.C := by
  obtain ⟨⟨_, hb⟩, hk⟩ := h.books
  exact ⟨hb.cost hu hd, Nat.le_trans (hb.cost hu hd) hk⟩

end LoomE3.Names
