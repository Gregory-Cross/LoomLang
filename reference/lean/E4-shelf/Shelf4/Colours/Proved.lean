import Shelf4.Colours.Scans
import Shelf4.Loops
/-
What the whole program returns, for an input of any kind: a number from 1 to 5, and 1 exactly for right evidence.
-/
namespace LoomE4.Colours
open Network (ebit lbit onOrder ev_loc ev_lit ev_let ev_call ev_prim ev_len ev_get ev_order sub_nat ebit_nat lbit_nat
  ebit_self_one ebit_one length_nat)

/-- The input: the number of points, the number of colours, the rows of the graph, the colours, the joined points. -/
def input (n k : Nat) (rows c q : List Nat) : Value := .tuple [.nat n, .nat k, nats rows, nats c, nats q]

/-- An input of this form with right evidence. -/
def Good (x : Value) : Prop := ∃ n k rows c q, x = input n k rows c q ∧ Right n k rows c q

theorem nats_inj {xs ys : List Nat} (h : nats xs = nats ys) : xs = ys := by
  simp only [nats, Value.tuple.injEq] at h
  exact (List.map_inj_right (by intro a b h; cases h; rfl)).1 h

theorem length_nats (xs : List Nat) : (lengthEvent (nats xs)).2 = .nat xs.length := by simp [nats, lengthEvent]

/-- Right evidence, as the program looks for it: place by place. -/
def Seen (n k : Nat) (rows c q : List Nat) : Prop :=
  (∀ r, r ∈ rows → r < 2 ^ n) ∧
  (∀ a, a < n → ¬ Joined rows a a ∧ ∀ b, b < a → (Joined rows a b ↔ Joined rows b a)) ∧
  (∀ r, r ∈ c → r < k) ∧ (∀ a, a < n → ∀ b, b < a → Joined rows a b → num c a ≠ num c b) ∧
  (∀ r, r ∈ q → r < n) ∧ ∀ a, a < k → ∀ b, b < a → num q b < num q a ∧ Joined rows (num q b) (num q a)

theorem num_mem {xs : List Nat} {i : Nat} (h : i < xs.length) : num xs i ∈ xs := by simp [num, h]

theorem inside_of {n : Nat} {rows : List Nat} (hr : rows.length = n) (h : ∀ r, r ∈ rows → r < 2 ^ n) (i j : Nat) (hj : Joined rows i j) :
    i < n ∧ j < n := by
  have hi : i < n := by
    refine Decidable.byContradiction fun hn => ?_
    simp [Joined, List.getElem?_eq_none (show rows.length ≤ i by omega)] at hj
  refine ⟨hi, Decidable.byContradiction fun hn => ?_⟩
  have := Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (h _ (num_mem (show i < rows.length by omega)))
    (Nat.pow_le_pow_right (by decide) (show n ≤ j by omega)))
  simp only [Joined] at hj
  simp only [num] at this
  simp [this] at hj

theorem seen_iff {n k : Nat} {rows c q : List Nat} (hr : rows.length = n) (hc : c.length = n) (hq : q.length = k) :
    Seen n k rows c q ↔ Right n k rows c q := by
  constructor
  · rintro ⟨h1, h2, h3, h4, h5, h6⟩
    have inside := inside_of hr h1
    have back : ∀ i j, Joined rows i j → Joined rows j i := by
      intro i j h
      obtain ⟨hi, hj⟩ := inside i j h
      rcases Nat.lt_trichotomy i j with hl | rfl | hl
      · exact ((h2 j hj).2 i hl).2 h
      · exact h
      · exact ((h2 i hi).2 j hl).1 h
    refine ⟨⟨hr, inside, fun i h => (h2 i (inside i i h).1).1 h, back⟩, hc,
      ⟨fun i hi => h3 _ (num_mem (by omega)), fun i j h => ?_⟩, hq, h5, ?_⟩
    · obtain ⟨hi, hj⟩ := inside i j h
      rcases Nat.lt_trichotomy i j with hl | rfl | hl
      · exact fun e => h4 j hj i hl (back i j h) e.symm
      · exact absurd h (h2 i hi).1
      · exact h4 i hi j hl h
    · rw [List.pairwise_iff_getElem]
      intro i j hi hj hl
      simpa [num, hi, hj] using h6 j (by omega) i hl
  · rintro ⟨⟨_, inside, self, back⟩, _, ⟨hk, hne⟩, _, h5, h6⟩
    refine ⟨fun r hm => ?_, fun a _ => ⟨self a, fun b _ => ⟨back a b, back b a⟩⟩, fun r hm => ?_,
      fun a _ b _ h => hne a b h, h5, fun a ha b hb => ?_⟩
    · obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.1 hm
      refine Nat.lt_pow_two_of_testBit _ fun j hj => ?_
      refine Bool.eq_false_iff.2 fun h => ?_
      have := (inside i j (by simpa [Joined, hi] using h)).2
      omega
    · obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.1 hm
      simpa [hi] using hk i (by omega)
    · simpa [num, show b < q.length by omega, show a < q.length by omega] using
        List.pairwise_iff_getElem.1 h6 b a (by omega) (by omega) hb

/-- One scan, and the rest only if the first said 1. What is asked in the end, R, includes what the scan looks for. -/
theorem Says.step {r s : Option Value} {P R : Prop} (hr : Says r P) (hP : R → P) (hs : P → Says s R) :
    Says (r.bind fun w => if ebit w (.nat 1) = 1 then s else some w) R :=
  (Says.next hr hs).same ⟨fun h => h.2, fun h => ⟨hP h, h⟩⟩

/-- What right evidence says of the five places of the input. -/
theorem good_places {v0 v1 v2 v3 v4 : Value} (h : Good (.tuple [v0, v1, v2, v3, v4])) :
    ∃ n k rows c q, v0 = .nat n ∧ v1 = .nat k ∧ v2 = nats rows ∧ v3 = nats c ∧ v4 = nats q ∧
      rows.length = n ∧ c.length = n ∧ q.length = k ∧ k ≤ n ∧ Seen n k rows c q := by
  obtain ⟨n, k, rows, c, q, e, h⟩ := h
  simp only [input, Value.tuple.injEq, List.cons.injEq, and_true] at e
  obtain ⟨rfl, rfl, rfl, rfl, rfl⟩ := e
  have hk : q.length ≤ n := clique_needs (f := fun i => i) ⟨fun i hi => hi, fun i j hj e => h.1.2.2.1 i (by simpa [e] using hj)⟩
    h.2.2.2.2.1 h.2.2.2.2.2
  exact ⟨n, k, rows, c, q, rfl, rfl, rfl, rfl, rfl, h.1.1, h.2.1, h.2.2.2.1, by have := h.2.2.2.1; omega,
    (seen_iff h.1.1 h.2.1 h.2.2.2.1).2 h⟩

theorem places_below {xs : List Nat} {n b : Nat} (hl : xs.length = n) (h : ∀ r, r ∈ xs → r < b) :
    ∀ j, j < n → ∃ r, at_ (nats xs) j = .nat r ∧ r < b := fun j hj => ⟨_, at_nats (by omega), h _ (num_mem (by omega))⟩

/-- The six scans, once the shape is right. -/
theorem scans_say (n k : Nat) (gs cs qs : List Value) (hg : gs.length = n) (hc : cs.length = n) (hq : qs.length = k) (hk : ¬ n < k) :
    Says (program.value 12 [.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]])
      (Good (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs])) := by
  have places := fun h => good_places (v0 := .nat n) (v1 := .nat k) (v2 := .tuple gs) (v3 := .tuple cs) (v4 := .tuple qs) h
  body val_main body_main
  have g0 : (getEvent (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]) (.nat 0)).2 = .nat n := rfl
  have g1 : (getEvent (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]) (.nat 1)).2 = .nat k := rfl
  have g2 : (getEvent (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]) (.nat 2)).2 = .tuple gs := rfl
  have g3 : (getEvent (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]) (.nat 3)).2 = .tuple cs := rfl
  have g4 : (getEvent (.tuple [.nat n, .nat k, .tuple gs, .tuple cs, .tuple qs]) (.nat 4)).2 = .tuple qs := rfl
  simp only [g0, g1, g2, g3, g4, lengthEvent, List.length_cons, List.length_nil, hg, hc, hq, ebit_nat, lbit_nat, hk, ite_true, ite_false]
  refine Says.step (rows_says _ n n) (fun h => ?_) fun h3 => ?_
  · obtain ⟨_, _, rows, _, _, e0, _, e2, _, _, l, _, _, _, s⟩ := places h
    cases e0; rw [e2]; exact places_below l s.1
  obtain ⟨rows, e, lr, br⟩ := nats_of (by rw [hg]; exact h3)
  rw [hg] at lr
  rw [e] at places ⊢
  refine Says.step (graph_says n (by omega)) (fun h => ?_) fun h5 => ?_
  · obtain ⟨_, _, _, _, _, e0, _, e2, _, _, _, _, _, _, s⟩ := places h
    cases e0; cases nats_inj e2; exact s.2.1
  refine Says.step (colours_says _ k n) (fun h => ?_) fun h6 => ?_
  · obtain ⟨_, _, _, c, _, e0, e1, _, e3, _, _, l, _, _, s⟩ := places h
    cases e0; cases e1; rw [e3]; exact places_below l s.2.2.1
  obtain ⟨c, e, lc, bc⟩ := nats_of (by rw [hc]; exact h6)
  rw [hc] at lc
  rw [e] at places ⊢
  refine Says.step (colouring_says (by omega) n (by omega)) (fun h => ?_) fun h8 => ?_
  · obtain ⟨_, _, _, _, _, e0, _, e2, e3, _, _, _, _, _, s⟩ := places h
    cases e0; cases nats_inj e2; cases nats_inj e3; exact s.2.2.2.1
  refine Says.step (members_says _ n k) (fun h => ?_) fun h9 => ?_
  · obtain ⟨_, _, _, _, q, e0, e1, _, _, e4, _, _, l, _, s⟩ := places h
    cases e0; cases e1; rw [e4]; exact places_below l s.2.2.2.2.1
  obtain ⟨q, e, lq, bq⟩ := nats_of (by rw [hq]; exact h9)
  rw [hq] at lq
  rw [e] at places ⊢
  refine (clique_says (by rw [lr]; exact bq) k (by omega)).same ⟨fun h11 => ?_, fun h => ?_⟩
  · exact ⟨n, k, rows, c, q, rfl, (seen_iff lr lc lq).1 ⟨br, h5, bc, h8, bq, h11⟩⟩
  · obtain ⟨_, _, _, _, _, e0, e1, e2, _, e4, _, _, _, _, s⟩ := places h
    cases e0; cases e1; cases nats_inj e2; cases nats_inj e4; exact s.2.2.2.2.2

/-- What a run of the program can answer, whatever the input: a number from 1 to 5, and 1 exactly for right evidence. -/
theorem value_says (x : Value) : Says (program.value 12 [x]) (Good x) := by
  by_cases h5 : ∃ v0 v1 v2 v3 v4, x = .tuple [v0, v1, v2, v3, v4]
  · obtain ⟨v0, v1, v2, v3, v4, rfl⟩ := h5
    by_cases hs : ∃ n k gs cs qs, v0 = .nat n ∧ v1 = .nat k ∧ v2 = .tuple gs ∧ v3 = .tuple cs ∧ v4 = .tuple qs ∧
        gs.length = n ∧ cs.length = n ∧ qs.length = k ∧ ¬ n < k
    · obtain ⟨n, k, gs, cs, qs, rfl, rfl, rfl, rfl, rfl, hg, hc, hq, hk⟩ := hs
      exact scans_say n k gs cs qs hg hc hq hk
    · have bad : ¬ Good (.tuple [v0, v1, v2, v3, v4]) := by
        intro h
        obtain ⟨n, k, rows, c, q, e0, e1, e2, e3, e4, l1, l2, l3, hk, _⟩ := good_places h
        exact hs ⟨n, k, _, _, _, e0, e1, e2, e3, e4, by simpa using l1, by simpa using l2, by simpa using l3, by omega⟩
      body val_main body_main
      have g0 : (getEvent (.tuple [v0, v1, v2, v3, v4]) (.nat 0)).2 = v0 := rfl
      have g1 : (getEvent (.tuple [v0, v1, v2, v3, v4]) (.nat 1)).2 = v1 := rfl
      have g2 : (getEvent (.tuple [v0, v1, v2, v3, v4]) (.nat 2)).2 = v2 := rfl
      have g3 : (getEvent (.tuple [v0, v1, v2, v3, v4]) (.nat 3)).2 = v3 := rfl
      have g4 : (getEvent (.tuple [v0, v1, v2, v3, v4]) (.nat 4)).2 = v4 := rfl
      simp only [g0, g1, g2, g3, g4]
      have two : ∀ {p : Prop} [Decidable p] {a : Option Value}, (p → Says a (Good (.tuple [v0, v1, v2, v3, v4]))) →
          Says (if p then a else some (.nat 2)) (Good (.tuple [v0, v1, v2, v3, v4])) := by
        intro p _ a h
        by_cases hp : p
        · simpa only [hp, ite_true] using h hp
        · simp only [hp, ite_false]; exact .no bad (by omega) (by omega)
      refine two fun _ => two fun h0 => two fun h1 => two fun h2 => two fun h3 => two fun h4 => two fun h6 => ?_
      obtain ⟨n, rfl⟩ := (ebit_self_one _).1 h0
      obtain ⟨k, rfl⟩ := (ebit_self_one _).1 h1
      obtain ⟨_, _, a2, b2, c2⟩ := (ebit_one _ _).1 h2
      obtain ⟨_, _, a3, b3, c3⟩ := (ebit_one _ _).1 h3
      obtain ⟨_, _, a4, b4, c4⟩ := (ebit_one _ _).1 h4
      cases b2; cases b3; cases b4
      obtain ⟨gs, rfl, l2⟩ := length_nat.1 a2
      obtain ⟨cs, rfl, l3⟩ := length_nat.1 a3
      obtain ⟨qs, rfl, l4⟩ := length_nat.1 a4
      refine absurd ⟨n, k, gs, cs, qs, rfl, rfl, rfl, rfl, rfl, by omega, by omega, by omega, fun hk => ?_⟩ hs
      simp [ebit_nat, lbit_nat, hk] at h6
  · have bad : ¬ Good x := by
      rintro ⟨n, k, rows, c, q, rfl, _⟩
      exact h5 ⟨_, _, _, _, _, rfl⟩
    body val_main body_main
    have hl : ebit (lengthEvent x).2 (.nat 5) ≠ 1 := by
      intro h
      obtain ⟨m, _, hm, e, he⟩ := (ebit_one _ _).1 h
      cases e; subst he
      obtain ⟨vs, rfl, hv⟩ := length_nat.1 hm
      rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, _ | ⟨e, _ | ⟨f, vs⟩⟩⟩⟩⟩⟩ <;> simp at hv
      exact h5 ⟨_, _, _, _, _, rfl⟩
    simp only [hl, ite_false]
    exact .no bad (by omega) (by omega)

/-! ## The theorems about runs -/

/-- **Whoever gets a 1 can trust it.** For every input, allowance and interruption: if a run returns 1, then the input is n, k, a graph on n points
and evidence, and k is the least number of colours with which joined points get different ones. -/
theorem coloursRun {σ : Schedule} {x : Value} {a : Pair} {o : Outcome} (h : Runs program σ x a o) (hr : o.result = .returned (.nat 1)) :
    ∃ n k rows c q, x = input n k rows c q ∧ Right n k rows c q ∧ Graph n rows ∧ Least n rows k := by
  obtain ⟨c, e, _, _, hc⟩ := value_says x
  have hv := value_of_run h hr
  have : c = 1 := by
    have := e.symm.trans hv
    simpa using this
  obtain ⟨n, k, rows, c, q, hx, h⟩ := hc.1 this
  exact ⟨n, k, rows, c, q, hx, h, h.1, right_least h⟩

/-- Exactly the inputs with right evidence can get a 1. -/
theorem yes_iff_good (x : Value) : (∃ σ a o, Runs program σ x a o ∧ o.result = .returned (.nat 1)) ↔ Good x := by
  constructor
  · rintro ⟨_, _, _, h, hr⟩
    obtain ⟨n, k, rows, c, q, hx, h, _⟩ := coloursRun h hr
    exact ⟨n, k, rows, c, q, hx, h⟩
  · intro h
    obtain ⟨c, e, _, _, hc⟩ := value_says x
    obtain rfl := hc.2 h
    exact value_iff_run.1 (show program.value program.entry [x] = some (.nat 1) from e)

/-- Every input has a price from which on a run that nobody interrupts returns a number from 1 to 5: 1 for right evidence, else 2 to 5. -/
theorem returns (x : Value) : ∃ c p, Returns program x (.nat c) p ∧ 1 ≤ c ∧ c ≤ 5 ∧ (c = 1 ↔ Good x) := by
  obtain ⟨c, e, h1, h5, hc⟩ := value_says x
  obtain ⟨p, hp⟩ := returns_of_value (P := program) (show program.value program.entry [x] = some (.nat c) from e)
  exact ⟨c, p, hp, h1, h5, hc⟩

/-- The limit of this kind of evidence. The map of Nevada and its neighbours needs four colours, and no evidence can show it here: no four of
these states all have common borders. -/
theorem nevada_least : Graph 6 nevada ∧ Least 6 nevada 4 ∧ ∀ c q, ¬ Right 6 4 nevada c q := by
  have inside := inside_of (n := 6) (rows := nevada) rfl (by decide)
  refine ⟨⟨rfl, inside, fun i h => ?_, fun i j h => ?_⟩, ⟨⟨num [3, 0, 1, 0, 1, 2], fun i hi => ?_, fun i j h => ?_⟩, ?_⟩, ?_⟩
  · have hi := (inside i i h).1
    revert h; revert i; decide
  · obtain ⟨hi, hj⟩ := inside i j h
    have : ∀ i, i < 6 → ∀ j, j < 6 → Joined nevada i j → Joined nevada j i := by decide
    exact this i hi j hj h
  · revert i; decide
  · obtain ⟨hi, hj⟩ := inside i j h
    have : ∀ i, i < 6 → ∀ j, j < 6 → Joined nevada i j → num [3, 0, 1, 0, 1, 2] i ≠ num [3, 0, 1, 0, 1, 2] j := by decide
    exact this i hi j hj h
  · rintro l hl ⟨f, hf, hd⟩
    have a0 := hf 0 (by omega); have a1 := hf 1 (by omega); have a2 := hf 2 (by omega); have a3 := hf 3 (by omega)
    have a4 := hf 4 (by omega); have a5 := hf 5 (by omega)
    have n1 := hd 0 1 (by decide); have n2 := hd 0 2 (by decide); have n3 := hd 0 3 (by decide); have n4 := hd 0 4 (by decide)
    have n5 := hd 0 5 (by decide)
    have r1 := hd 1 2 (by decide); have r2 := hd 2 3 (by decide); have r3 := hd 3 4 (by decide); have r4 := hd 4 5 (by decide)
    have r5 := hd 5 1 (by decide)
    omega
  · rintro c q ⟨_, _, _, hl, hq, hp⟩
    rcases q with _ | ⟨a, _ | ⟨b, _ | ⟨d, _ | ⟨e, _ | ⟨f, q⟩⟩⟩⟩⟩ <;> simp at hl
    have ha := hq a (by simp); have hb := hq b (by simp); have hd := hq d (by simp); have he := hq e (by simp)
    simp only [List.pairwise_cons, List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq] at hp
    -- without Nevada, which is 0, no three of them have common borders; and only the first of four rising numbers can be 0
    have three : ∀ b, b < 5 → ∀ d, d < 5 → ∀ e, e < 5 →
        ¬ (Joined nevada (b + 1) (d + 1) ∧ Joined nevada (b + 1) (e + 1) ∧ Joined nevada (d + 1) (e + 1)) := by decide
    have l1 := hp.1.1.1; have l2 := hp.1.2.1.1; have l3 := hp.1.2.2.1
    obtain ⟨b, rfl⟩ : ∃ m, b = m + 1 := ⟨b - 1, by omega⟩
    obtain ⟨d, rfl⟩ : ∃ m, d = m + 1 := ⟨d - 1, by omega⟩
    obtain ⟨e, rfl⟩ : ∃ m, e = m + 1 := ⟨e - 1, by omega⟩
    exact three b (by omega) d (by omega) e (by omega) ⟨hp.2.1.1.2, hp.2.1.2.2, hp.2.2.1.2⟩

theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel

theorem ok_nats (xs : List Nat) : Value.ok program (nats xs) = true := by
  simp only [nats, Value.ok]
  rw [Value.allOk_iff]
  intro v hv
  obtain ⟨r, _, rfl⟩ := List.mem_map.1 hv
  rfl

/-- The edition lets every input of this form in, with right evidence or wrong. -/
theorem enters (n k : Nat) (rows c q : List Nat) : program.enters none (input n k rows c q) = true := by
  have h := ok_nats
  simp [Program.enters, admitted, screened, Program.scheduleOk, input, Value.ok, Value.allOk, h]

end LoomE4.Colours
