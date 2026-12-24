import Borrow
import LoomE4.Allowance
import LoomE4.Names.Faithful
borrow "E3/LoomE3/Names/Paid.lean" until made

/-- The values made so far, the latest first: the key and the name of each, as the events wrote them. -/
def made : List NEvent → List (Key × Name)
  | [] => []
  | x :: t => x.act.made.reverse ++ made t

borrow "E3/LoomE3/Names/Paid.lean" from down until Books

/-- The books are right for the events t, the counter n and the held values vs. -/
structure Books (t : List NEvent) (n : Nat) (vs : List NValue) : Prop where
  numbered : ∃ m, n = m + 1 ∧ (made t).map (·.2) = down m
  priced : ∀ x ∈ t, x.base.cons = (x.act.made.map fun e => e.1.cost).sum
  held : ∀ v ∈ vs, Made (made t) v

/-! ## The price of a formation is the cost of what it makes -/

/-- What the table asks for all that an effect forms. For a division: the digits of both numbers and 3 for their tuple. -/
def Effect.cost : Effect → Nat
  | .go .. => 0
  | .form w => w.key.cost
  | .divide q r => bits q + bits r + 3

theorem division_cost (D : Catalogue) (a b : Name) (x y : Nat) :
    (divmodQuote x y).cons = (primEffect D .divmod (.nat a x) (.nat b y)).cost := by
  rw [divmod_cons]
  simp only [primEffect]
  split
  · rfl
  · simp only [Effect.cost]; omega

theorem prim_cost (D : Catalogue) (op : PrimOp) (x y : NValue) :
    (primEvent op x.erase y.erase).1.cons = (primEffect D op x y).cost := by
  cases op <;> cases x <;> cases y <;> try rfl
  · simp only [NValue.erase, primEvent, compareQuote]; split <;> rfl
  · exact shl_cons ..
  · exact (shr_width ..).symm
  · exact division_cost ..

theorem length_cost (D : Catalogue) (t : NValue) : (lengthEvent t.erase).1.cons = (lengthEffect D t).cost := by
  cases t <;> simp [lengthEffect, Effect.choose, Effect.cost, NValue.erase, lengthEvent, Quote.known, Shape.key, Key.cost, eraseAll_eq]

theorem get_cost (D : Catalogue) (t i : NValue) : (getEvent t.erase i.erase).1.cons = (getEffect D t i).cost := by
  cases t <;> cases i <;> try rfl
  rename_i a vs b n
  simp only [getEffect, NValue.erase, getEvent, eraseAll_eq, List.getElem?_map]
  cases vs[n]? <;> rfl

theorem effect_cost {D : Catalogue} {op : Op} {vs : List NValue} {q : Quote} {e : Effect}
    (h : event D op vs = some (q, e)) : q.cons = e.cost := by
  unfold event at h
  split at h
  · rename_i q' c' e' hq he
    simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
    unfold Op.event at hq
    simp only [Option.map_eq_some_iff] at hq
    obtain ⟨⟨r1, r2⟩, hr, hq⟩ := hq
    simp only [Prod.mk.injEq] at hq; obtain ⟨rfl, _⟩ := hq
    unfold effect at he
    split at he <;> simp only [Option.some.injEq, reduceCtorEq] at he <;> subst he <;>
      simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr <;> obtain ⟨rfl, _⟩ := hr
    · rfl
    · simp [tupleQuote, Quote.known, Effect.cost, Shape.key, Key.cost]
    · rfl
    · exact prim_cost ..
    · exact length_cost ..
    · exact get_cost ..
  · simp at h

/-- The construction of every event is the cost of what it forms; one that forms nothing constructs nothing. -/
theorem plan_cost {D : Catalogue} {P : Program} {c k s q ops e k'} (h : nplan D P c k = .pay s q ops e k') :
    q.cons = e.cost := by
  unfold nplan at h
  split at h
  all_goals try (simp at h; done)
  all_goals try (simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; rfl)
  · split at h
    · simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; rfl
    · simp at h
  · split at h
    · rename_i he; simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; exact effect_cost he
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

theorem commit_cost {e : Effect} (n : Nat) (hg : ∀ a c, e = .go a c → a.made = []) :
    ((e.commit newRule n).1.made.map fun x => x.1.cost).sum = e.cost := by
  cases e with
  | go a c => simp [Effect.commit, hg a c rfl, Effect.cost]
  | form w => simp [Effect.commit, Act.made, Effect.cost]
  | divide q r => simp [Effect.commit, Act.made, Effect.cost, Key.cost]; omega

/-! ## The books stay right -/

borrow "E3/LoomE3/Names/Paid.lean" from made_dress until books_step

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
    have hpaid : ∀ b : Event, b.cons = q.cons → ∀ x ∈ (⟨b, ops, (e.commit newRule c.names).1⟩ :: c.trace : List NEvent),
        x.base.cons = (x.act.made.map fun e => e.1.cost).sum := by
      intro b hb x hx
      rcases List.mem_cons.1 hx with rfl | hx
      · rw [commit_cost _ fun a c' ha => plan_go (ha ▸ hp)]; exact hb.trans (plan_cost hp)
      · exact h.priced x hx
    have hx : ∀ b : Pair, NNext.Books (.go ⟨(e.commit newRule c.names).2.1, k, b,
        ⟨⟨s, visitOf s (c.trace.map NEvent.base), q.row, q.work, q.cons⟩, ops, (e.commit newRule c.names).1⟩ :: c.trace,
        (e.commit newRule c.names).2.2⟩) := by
      intro b
      cases e with
      | go a c1 =>
        have ha : ∀ x, made (⟨x, ops, a⟩ :: c.trace) = made c.trace := fun x => by simp [made, plan_go hp]
        refine ⟨?_, hpaid _ rfl, ?_⟩
        · simp only [Effect.commit, ha]; exact h.numbered
        · simp only [Effect.commit, ha]
          exact NConfig.OK.held (c := (⟨c1, k, b, c.trace, c.names⟩ : NConfig Nat)) hok
      | form w =>
        have hm : ∀ x ∈ made c.trace, x ∈ (w.key, Name.formed c.names) :: made c.trace :=
          fun x hx => List.mem_cons_of_mem _ hx
        refine ⟨?_, hpaid _ rfl, ?_⟩
        · obtain ⟨m, h1, h2⟩ := h.numbered
          exact ⟨m + 1, by simp [Effect.commit, newRule, h1], by simp [Effect.commit, newRule, made, Act.made, h2, down, h1]⟩
        · simp only [Effect.commit, newRule, made, Act.made, List.reverse_cons, List.reverse_nil, List.nil_append, List.singleton_append,
            NConfig.holders, NControl.holders]
          intro v hv
          rcases List.mem_cons.1 hv with hv | hv
          · subst hv; exact made_named hok.1
          · obtain ⟨f, hf, hv⟩ := List.mem_flatMap.1 hv; exact ((hok.2 f hf).1 v hv).mono hm
      | divide q' r =>
        let l : List (Key × Name) := (.tuple [.formed c.names, .formed (c.names + 1)], .formed (c.names + 1 + 1)) ::
          (.nat r, .formed (c.names + 1)) :: (.nat q', .formed c.names) :: made c.trace
        have hm : ∀ x ∈ made c.trace, x ∈ l := fun x hx => by simp only [l, List.mem_cons]; exact .inr (.inr (.inr hx))
        refine ⟨?_, hpaid _ rfl, ?_⟩
        · obtain ⟨m, h1, h2⟩ := h.numbered
          exact ⟨m + 1 + 1 + 1, by simp [Effect.commit, newRule, h1], by simp [Effect.commit, newRule, made, Act.made, h2, down, h1]⟩
        · show ∀ v ∈ [NValue.tuple _ _] ++ _, Made l v
          intro v hv
          rcases List.mem_append.1 hv with hv | hv
          · simp only [List.mem_singleton] at hv; subst hv
            intro u hu m hu'
            simp only [NValue.parts, partsAll, List.append_nil, List.cons_append, List.nil_append, List.mem_cons, List.not_mem_nil,
              or_false] at hu
            rcases hu with rfl | rfl | rfl <;> simp only [NValue.name] at hu' <;> rw [← hu'] <;>
              simp [NValue.key, NValue.name, l, newRule]
          · obtain ⟨f, hf, hv⟩ := List.mem_flatMap.1 hv; exact ((hok.2 f hf).1 v hv).mono hm
    have hx' := hx ⟨0, 0⟩
    unfold npay
    cases σ <;> dsimp only <;> (repeat' split) <;>
      first
        | exact hx _
        | exact ⟨h.numbered, h.priced, by simp [NEnd.holders]⟩
        | exact ⟨hx'.numbered, hx'.priced, by simp [NEnd.holders]⟩

borrow "E3/LoomE3/Names/Paid.lean" from books_start until made_cost

/-- The construction paid by the events is exactly the cost of all that they made. -/
theorem made_cost {t : List NEvent} (h : ∀ x ∈ t, x.base.cons = (x.act.made.map fun e => e.1.cost).sum) :
    ((made t).map fun e => e.1.cost).sum = paidC t := by
  induction t with
  | nil => rfl
  | cons x t ih =>
    have ih := ih fun y hy => h y (List.mem_cons_of_mem _ hy)
    have hx := h x (List.mem_cons_self ..)
    simp only [paidC, List.map_cons, total] at *
    rw [made, List.map_append, List.sum_append, ih, List.map_reverse, List.sum_reverse, hx]; omega

theorem mem_made {t : List NEvent} {e : Key × Name} : e ∈ made t ↔ ∃ x ∈ t, e ∈ x.act.made := by
  induction t with
  | nil => simp [made]
  | cons x t ih => simp [made, ih]

/-- All values formed, the first one first: event by event, and within an event in the order in which they took their numbers. -/
theorem made_reverse (t : List NEvent) : (made t).reverse = t.reverse.flatMap fun e => e.act.made := by
  induction t with
  | nil => rfl
  | cons x t ih => simp [made, ih]

borrow "E3/LoomE3/Names/Paid.lean" from mem_down until Books.cost

/-- Values with numbers of their own, taken from anywhere inside the held ones, cost together no more
construction than was paid. -/
theorem Books.cost {t : List NEvent} {n : Nat} {vs us : List NValue} (h : Books t n vs)
    (hu : ∀ u ∈ us, (∃ v ∈ vs, u ∈ v.parts) ∧ ∃ m, u.name = .formed m) (hd : (us.map NValue.name).Nodup) :
    (us.map fun u => u.key.cost).sum ≤ paidC t := by
  refine Nat.le_trans ?_ (Nat.le_of_eq (made_cost h.priced))
  have := sum_le_of_subset (fun e : Key × Name => e.1.cost) (s := us.map fun u => (u.key, u.name)) (l := made t) ?_ ?_
  · simpa [Function.comp_def] using this
  · have h2 : ((us.map fun u => (u.key, u.name)).map Prod.snd).Nodup := by simpa [Function.comp_def] using hd
    exact List.Pairwise.of_map _ (fun _ _ hab he => hab (congrArg _ he)) h2
  · intro e he
    obtain ⟨u, hu', rfl⟩ := List.mem_map.1 he
    obtain ⟨⟨v, hv, huv⟩, m, hm⟩ := hu u hu'
    simp only [hm]; exact h.held v hv u huv m hm

/-- For the books: a natural n with a number, anywhere inside a held value, was made by an event, and n has no more binary digits
than construction was paid. -/
theorem Books.number {t : List NEvent} {i : Nat} {vs : List NValue} (h : Books t i vs) {v : NValue} (hv : v ∈ vs)
    {m n : Nat} (hu : NValue.nat (.formed m) n ∈ v.parts) :
    (∃ x ∈ t, (.nat n, .formed m) ∈ x.act.made ∧ x.base.cons = (x.act.made.map fun e => e.1.cost).sum) ∧ bits n ≤ paidC t := by
  constructor
  · obtain ⟨x, hx, ha⟩ := mem_made.1 (h.held v hv _ hu m rfl)
    exact ⟨x, hx, ha, h.priced x hx⟩
  · have := h.cost (us := [.nat (.formed m) n]) (by simpa [NValue.name] using ⟨v, hv, hu⟩) (by simp)
    simpa [NValue.key, Key.cost] using this

/-! ## The theorems -/

borrow "E3/LoomE3/Names/Paid.lean" from paidC_state until Books.kth

theorem Books.kth {t : List NEvent} {n : Nat} {vs : List NValue} (hb : Books t n vs) {i : Nat} {key : Key} {a : Name}
    (h : (t.reverse.flatMap fun e => e.act.made)[i]? = some (key, a)) : a = .formed (i + 1) := by
  obtain ⟨m, _, hm⟩ := hb.numbered
  rw [← made_reverse] at h
  have h3 : ((made t).map (·.2)).reverse[i]? = some a := by rw [← List.map_reverse, List.getElem?_map, h]; rfl
  rw [hm] at h3
  have hi : i < m := by
    have := (List.getElem?_eq_some_iff.1 h3).1
    have hl : ∀ m, (down m).length = m := fun m => by induction m <;> simp [down, *]
    simpa [hl] using this
  rw [down_get hi] at h3
  exact (Option.some.inj h3).symm

/-- THEOREM (the k-th value formed is value k). List the values that a run formed: event by event, and within a division quotient,
remainder, tuple. The one at place i, counted from zero, has the name `["formed",i+1]`. -/
theorem kth_value_formed (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (key : Key) (a : Name)
    (h : ((newRun D P σ x k).trace.reverse.flatMap fun e => e.act.made)[i]? = some (key, a)) : a = .formed (i + 1) :=
  (books_end D P σ x k).kth h

/-- THEOREM (a construction pays for what it makes). Each committed event pays as construction exactly the sum of the costs of the
values it forms, nothing if it forms none. So the construction of a run is the cost of all the values that it formed. -/
theorem construction_is_cost (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let t := (newRun D P σ x k).trace
    (∀ e ∈ t, e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧
      ((t.reverse.flatMap fun e => e.act.made).map fun v => v.1.cost).sum = paidC t := by
  have hb := (books_end D P σ x k).priced
  exact ⟨hb, by rw [← made_reverse, List.map_reverse, List.sum_reverse]; exact made_cost hb⟩

/-- THEOREM (which event gives which number). Take an event of a run and what the events before it formed. If they formed m values, then
the values that this event forms take the numbers m + 1, m + 2 and so on, in the order in which it lists them. -/
theorem event_numbers (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) {later earlier : List NEvent} {e : NEvent}
    (h : (newRun D P σ x k).trace = later ++ e :: earlier) {j : Nat} {key : Key} {a : Name} (hj : e.act.made[j]? = some (key, a)) :
    a = .formed ((earlier.reverse.flatMap fun e => e.act.made).length + j + 1) := by
  refine kth_value_formed D P σ x k _ key a ?_
  rw [h, List.reverse_append, List.reverse_cons, List.flatMap_append, List.flatMap_append, List.append_assoc,
    List.getElem?_append_right (Nat.le_add_right ..), Nat.add_sub_cancel_left,
    List.getElem?_append_left (by simpa using (List.getElem?_eq_some_iff.1 hj).1)]
  simpa using hj

/-- THEOREM (a division, whole). A committed event of a row with three values, after m values: its quotient has the number m + 1, its
remainder m + 2, their tuple m + 3, and it paid 3 and the digits of both numbers. -/
theorem division_event (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) {later earlier : List NEvent} {e : NEvent}
    (h : (newRun D P σ x k).trace = later ++ e :: earlier) (h3 : formedBy e.base.row = 3) :
    let m := (earlier.reverse.flatMap fun e => e.act.made).length
    ∃ q r, e.act = .divided q r (.formed (m + 1)) (.formed (m + 2)) (.formed (m + 3)) ∧ e.base.cons = 3 + bits q + bits r := by
  have he : e ∈ (newRun D P σ x k).trace := by rw [h]; simp
  have hl := event_forms_its_row D P σ x k e he
  have hc := (construction_is_cost D P σ x k).1 e he
  have hn := fun {j key a} => event_numbers D P σ x k h (j := j) (key := key) (a := a)
  rw [h3] at hl
  cases ha : e.act with
  | divided q r a b c =>
    rw [ha] at hn hc
    obtain rfl := hn (j := 0) rfl
    obtain rfl := hn (j := 1) rfl
    obtain rfl := hn (j := 2) rfl
    exact ⟨q, r, rfl, by rw [hc]; simp [Act.made, Key.cost]; omega⟩
  | _ => rw [ha] at hl; simp [Act.made] at hl

/-- The sentence of edition 3, for a run in which no event forms three values: of the committed events of a forming row the one at
place i, counted from zero, makes the value `["formed",i+1]`, and pays its cost. -/
theorem kth_forming_event (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (e : NEvent)
    (h1 : ∀ e ∈ (newRun D P σ x k).trace, formedBy e.base.row ≤ 1)
    (h : ((newRun D P σ x k).trace.reverse.filter fun e => forms e.base.row)[i]? = some e) :
    ∃ key, e.act = .formed key (.formed (i + 1)) ∧ e.base.cons = key.cost := by
  have hn := event_forms_its_row D P σ x k
  have hk := kth_value_formed D P σ x k i
  have hc := (construction_is_cost D P σ x k).1
  generalize (newRun D P σ x k).trace = t at *
  have one : ∀ y ∈ t, (forms y.base.row = true → ∃ key a, y.act = .formed key a) ∧ (forms y.base.row = false → y.act.made = []) := by
    intro y hy
    have a := h1 y hy; have b := hn y hy
    constructor
    · intro f
      have : formedBy y.base.row ≠ 0 := by simpa [forms] using f
      cases hx : y.act with
      | formed key a => exact ⟨_, _, rfl⟩
      | _ => rw [hx] at b; simp only [Act.made, List.length_cons, List.length_nil] at b; omega
    · intro f
      have : formedBy y.base.row = 0 := by simpa [forms] using f
      exact List.eq_nil_of_length_eq_zero (b.trans this)
  have list : ∀ l : List NEvent, (∀ y ∈ l, y ∈ t) →
      (l.filter fun e => forms e.base.row).map NEvent.act = (l.flatMap fun e => e.act.made).map fun v => Act.formed v.1 v.2 := by
    intro l
    induction l with
    | nil => intro _; rfl
    | cons y l ih =>
      intro hl
      have hi := ih fun z hz => hl z (List.mem_cons_of_mem _ hz)
      have o := one y (hl y (List.mem_cons_self ..))
      cases f : forms y.base.row with
      | true =>
        obtain ⟨key, a, hy⟩ := o.1 f
        rw [List.filter_cons, ite_eq_left f, List.map_cons, List.flatMap_cons, List.map_append, hi, hy]; rfl
      | false => rw [List.filter_cons, ite_eq_right (by simp [f]), List.flatMap_cons, o.2 f, hi]; rfl
  have hl := congrArg (fun l => l[i]?) (list t.reverse fun y hy => List.mem_reverse.1 hy)
  simp only [List.getElem?_map, h, Option.map_some] at hl
  cases hg : (t.reverse.flatMap fun e => e.act.made)[i]? with
  | none => rw [hg] at hl; simp at hl
  | some v =>
    rw [hg] at hl; simp only [Option.map_some, Option.some.injEq] at hl
    have hmem : e ∈ t := List.mem_reverse.1 (List.mem_filter.1 (List.mem_of_getElem? h)).1
    have ha := hk v.1 v.2 hg
    exact ⟨v.1, by rw [hl, ha], by rw [hc e hmem, hl]; simp [Act.made]⟩

/-- THEOREM (numbers are paid for). At every moment of a run, its end included: a natural that the run made,
wherever it stands inside a held value, has no more binary digits than the construction paid so far, and so no
more than the allowance. One event made it, and paid exactly the costs of all that it made, the digits of this number among them. -/
theorem made_number_paid {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs : List NValue} (h : Moment D P σ x k t vs) {m n : Nat} (hu : ∃ v ∈ vs, NValue.nat (.formed m) n ∈ v.parts) :
    (∃ e ∈ t, (.nat n, .formed m) ∈ e.act.made ∧ e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧
      bits n ≤ paidC t ∧ bits n ≤ k.C := by
  obtain ⟨⟨_, hb⟩, hk⟩ := h.books
  obtain ⟨v, hv, hu⟩ := hu
  have := hb.number hv hu
  exact ⟨this.1, this.2, Nat.le_trans this.2 hk⟩

borrow "E3/LoomE3/Names/Paid.lean" from held_cost_paid
