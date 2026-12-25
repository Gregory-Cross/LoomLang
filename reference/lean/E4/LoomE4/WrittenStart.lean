import LoomE4.WrittenRight
/-
From expressions to the whole document: patterns, rules, definitions, the pool, the start. The theorem is `right` at the end.
-/
namespace LoomE4.Written
open Decode

/-! ## Members -/

theorem closed_right {what allowed} {t : J} {l : List (String × J)} (h : t.closed what allowed = .ok l) : t = .obj l := by
  unfold J.closed at h
  replace h := bind_ok h; obtain ⟨l', h1, h2⟩ := h
  cases t <;> try cases h1
  split at h2
  · cases h2
  · cases h2; rfl
theorem get_right {what} {l : List (String × J)} {k : String} {v : J} (h : Decode.get what l k = .ok v) : Has (.obj l) k v := by
  unfold Decode.get at h
  split at h
  · cases h; exact has_obj.2 ‹_›
  · cases h
theorem string_right {what} {t : J} {s : String} (h : t.string what = .ok s) : t = .str s := by cases t <;> cases h; rfl
theorem nat_right {what} {t : J} {n : Nat} (h : t.nat what = .ok n) : t = .num n := by cases t <;> cases h; rfl
theorem list_right {what} {t : J} {l : List J} (h : t.list what = .ok l) : t = .arr l := by cases t <;> cases h; rfl
theorem members_right {what} {t : J} {l : List (String × J)} (h : t.members what = .ok l) : t = .obj l := by cases t <;> cases h; rfl
theorem strings_right {what} {ts : List J} {ss : List String} (h : ts.mapM (J.string what) = (.ok ss : R _)) : ts = ss.map .str := by
  induction ts generalizing ss with
  | nil => rw [List.mapM_nil] at h; cases h; rfl
  | cons t ts ih =>
    rw [List.mapM_cons] at h
    replace h := bind_ok h; obtain ⟨s, h1, h⟩ := h
    replace h := bind_ok h; obtain ⟨ss', h2, h⟩ := h
    cases h
    rw [string_right h1, ih h2]; rfl

/-! ## Patterns and rules -/

theorem pattern_right {cx N} (fit : Fits cx N) (n : Nat) : ∀ t, Clean (patternIn n cx t) fun r => SaysPattern N t r.1 r.2 := by
  induction n with
  | zero => exact fun _ => Clean.bad _
  | succ n ih =>
    intro t
    show Clean (Round.pattern (patternIn n) cx t) _
    unfold Round.pattern
    split
    · dsimp only
      split
      · intro _ _ _ e _; cases e
      · exact Clean.pure .var
    · refine Clean.bind (tag_right fit _ _ _ _) (fun _ => by grows) fun _ hc => ?_
      split
      · exact Clean.pure (.con0 hc)
      · exact Clean.bind (ih _) (fun _ => by grow) fun _ h => Clean.pure (.con1 hc h)
      · exact Clean.bad _
    · exact Clean.bad _

theorem patterns_right {cx N} (fit : Fits cx N) (ts : List J) :
    Clean (ts.mapM (pattern cx)) fun rs => SaysPatterns N ts (rs.map (·.1)) (rs.map (·.2)).flatten := by
  induction ts with
  | nil => rw [List.mapM_nil]; exact Clean.pure .nil
  | cons t ts ih =>
    rw [List.mapM_cons]
    exact Clean.bind (pattern_right fit _ t) (fun _ => by grows) fun _ h => Clean.bind ih (fun _ => by grow) fun _ hs => Clean.pure (.cons h hs)

theorem eraseDups_length (n : Nat) : ∀ l : List String, l.length ≤ n → l.eraseDups.length ≤ l.length ∧ (l.length ≤ l.eraseDups.length → l.eraseDups = l ∧ l.Nodup) := by
  induction n with
  | zero => intro l h; cases l with | nil => simp | cons => simp at h
  | succ n ih =>
    intro l h
    cases l with
    | nil => simp
    | cons a l =>
      rw [List.eraseDups_cons]
      have hf := List.length_filter_le (fun b => !b == a) l
      simp only [List.length_cons] at h ⊢
      obtain ⟨h1, h2⟩ := ih (l.filter fun b => !b == a) (by omega)
      refine ⟨by omega, fun h3 => ?_⟩
      have e : l.filter (fun b => !b == a) = l := List.filter_eq_self.2 (List.length_filter_eq_length_iff.1 (by omega))
      rw [e] at h1 h2 h3 ⊢
      obtain ⟨h4, h5⟩ := h2 (by omega)
      refine ⟨by rw [h4], List.nodup_cons.2 ⟨fun m => ?_, h5⟩⟩
      have := List.filter_eq_self.1 e a m
      simp at this

/-- `grows` for a text with a loop over numbers. -/
macro "growsToo" : tactic => `(tactic| (grow; all_goals first
  | exact expr_grows _ _ _ _ _ | exact pattern_grows _ _ _ | (rw [Std.Legacy.Range.forIn_eq_forIn_range']; grow)))

theorem rule_right {cx N} (fit : Fits cx N) (d : DefDoc) (i : Nat) (t : J) : Clean (rule cx d i t) (SaysRule N d.name (.obj d.sites) i t) := by
  unfold rule
  refine Clean.bind (Clean.lift _) (fun _ => by dsimp only; growsToo) fun l hl => ?_
  have := closed_right hl; subst this
  refine Clean.bind (Clean.lift _) (fun _ => by dsimp only; growsToo) fun p hp => ?_
  refine Clean.bind (Clean.lift _) (fun _ => by dsimp only; growsToo) fun ps hps => ?_
  have := list_right hps; subst this
  refine Clean.bind (patterns_right fit ps) (fun _ => by dsimp only; growsToo) fun rs hrs => ?_
  dsimp only
  split
  · exact Clean.bind (Clean.ground _) (fun _ => by growsToo) fun _ h => h.elim
  rw [Std.Legacy.Range.forIn_eq_forIn_range']
  refine Clean.bind (Clean.forIn (P := fun _ => False) _ _ (fun _ _ => by grow) fun _ _ _ => Clean.bind (Clean.ground _) (fun _ => by grow) fun _ h => h.elim) (fun _ => by grows) fun _ hno => ?_
  have hlen : (rs.map (·.2)).flatten.length ≤ (rs.map (·.2)).flatten.eraseDups.length := by
    refine Nat.le_of_not_lt fun h => hno (rs.map (·.2)).flatten.eraseDups.length ?_
    simp only [Std.Legacy.Range.size, List.mem_range'_1]
    omega
  obtain ⟨e, once⟩ := (eraseDups_length _ _ (Nat.le_refl _)).2 hlen
  rw [e]
  refine Clean.bind (Clean.lift _) (fun _ => by grows) fun b hb => ?_
  exact Clean.bind (expr_right fit d _ _ _) (fun _ => by grow) fun _ h => Clean.pure ⟨_, _, _, get_right hp, get_right hb, hrs, once, h⟩

theorem rules_right {N : Names} (d : DefDoc) {g : J × Nat → M Rule} (gg : ∀ p, Grows (g p)) (h : ∀ t i, Clean (g (t, i)) (SaysRule N d.name (.obj d.sites) i t))
    (ts : List J) : ∀ i, Clean ((ts.zipIdx i).mapM g) (SaysRules N d.name (.obj d.sites) i ts) := by
  induction ts with
  | nil => intro i; rw [List.zipIdx_nil, List.mapM_nil]; exact Clean.pure .nil
  | cons t ts ih =>
    intro i
    rw [List.zipIdx_cons, List.mapM_cons]
    exact Clean.bind (h t i) (fun _ => by grow; exact gg _) fun _ h => Clean.bind (ih _) (fun _ => by grow) fun _ hs => Clean.pure (.cons h hs)

/-! ## Definitions -/

theorem defDoc_right {f : String} {t : J} {d : DefDoc} (h : defDoc f t = .ok d) :
    d.name = f ∧ Has t "parameters" (.arr (d.params.map .str)) ∧ Has t "sites" (.obj d.sites) ∧
      ((∃ r, d.body = .inl r ∧ Has t "root" r) ∨ ∃ rs, d.body = .inr rs ∧ Has t "rules" (.arr rs) ∧ ∀ v, ¬ Has t "root" v) := by
  unfold defDoc at h
  replace h := bind_ok h; obtain ⟨l, h1, h⟩ := h
  have := closed_right h1; subst this
  replace h := bind_ok h; obtain ⟨p, h2, h⟩ := h
  replace h := bind_ok h; obtain ⟨ps, h3, h⟩ := h
  have := list_right h3; subst this
  replace h := bind_ok h; obtain ⟨params, h4, h⟩ := h
  have := strings_right h4; subst this
  replace h := bind_ok h; obtain ⟨s, h5, h⟩ := h
  replace h := bind_ok h; obtain ⟨sites, h6, h⟩ := h
  have := members_right h6; subst this
  dsimp only at h
  split at h
  · cases h
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  split at h
  · cases h
  split at h
  · cases h
  have hp := get_right h2
  have hs := get_right h5
  split at h
  · rename_i hr _; cases h; exact ⟨rfl, hp, hs, .inl ⟨_, rfl, has_obj.2 hr⟩⟩
  · rename_i hno hr
    replace h := bind_ok h; obtain ⟨rs', h7, h⟩ := h
    have := list_right h7; subst this
    cases h
    exact ⟨rfl, hp, hs, .inr ⟨_, rfl, has_obj.2 hr, fun v hv => by rw [has_obj, hno] at hv; cases hv⟩⟩
  · cases h

theorem definition_right {cx N} (fit : Fits cx N) {t : J} {d : DefDoc} (h : defDoc d.name t = .ok d) : Clean (definition cx d) (SaysDefinition N d.name t) := by
  obtain ⟨-, hp, hs, hb⟩ := defDoc_right h
  unfold definition
  refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
  rcases hb with ⟨r, e, hr⟩ | ⟨rs, e, hr, no⟩ <;> rw [e] <;> dsimp only
  · refine Clean.bind (expr_right fit d _ _ _) (fun _ => by grow) fun _ he => ?_
    refine Clean.bind (P := (· = _)) (Clean.pure rfl) (fun _ => by grow) fun _ e => ?_
    subst e
    refine Clean.look fun s => ?_
    split
    · intro _ _ _ e _; cases e
    · exact Clean.pure (.plain hp hs hr he)
  · split
    · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
    split
    · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
    refine Clean.bind (rules_right d (fun _ => rule_grows _ _ _ _) (fun _ _ => rule_right fit d _ _) _ 0) (fun _ => by grow) fun _ h => ?_
    refine Clean.bind (P := (· = _)) (Clean.pure rfl) (fun _ => by grow) fun _ e => ?_
    subst e
    refine Clean.look fun s => ?_
    split
    · intro _ _ _ e _; cases e
    · exact Clean.pure (.ruled hp hs hr no h)

theorem definitions_right {cx N} (fit : Fits cx N) : ∀ {ts : List (String × J)} {ds : List DefDoc}, ts.mapM (fun (n, d) => defDoc n d) = (.ok ds : R _) →
    Clean (ds.mapM (definition cx)) (SaysDefinitions N ts)
  | [], ds, h => by rw [List.mapM_nil] at h; cases h; rw [List.mapM_nil]; exact Clean.pure .nil
  | (f, t) :: ts, ds, h => by
    rw [List.mapM_cons] at h
    replace h := bind_ok h; obtain ⟨d, h1, h⟩ := h
    replace h := bind_ok h; obtain ⟨ds', h2, h⟩ := h
    cases h
    have e := (defDoc_right h1).1
    subst e
    rw [List.mapM_cons]
    exact Clean.bind (definition_right fit h1) (fun _ => by grows) fun _ h => Clean.bind (definitions_right fit h2) (fun _ => by grow) fun _ hs => Clean.pure (.cons h hs)

theorem places_right : ∀ {ts : List (String × J)} {ds : List DefDoc}, ts.mapM (fun (n, d) => defDoc n d) = (.ok ds : R _) → ds.map (·.name) = ts.map (·.1)
  | [], ds, h => by rw [List.mapM_nil] at h; cases h; rfl
  | (f, t) :: ts, ds, h => by
    rw [List.mapM_cons] at h
    replace h := bind_ok h; obtain ⟨d, h1, h⟩ := h
    replace h := bind_ok h; obtain ⟨ds', h2, h⟩ := h
    cases h
    rw [List.map_cons, List.map_cons, (defDoc_right h1).1, places_right h2]

theorem findIdx_names {α β : Type} {l : List α} {m : List β} {f : α → String} {g : β → String} (h : l.map f = m.map g) (x : String) :
    l.findIdx? (fun a => f a == x) = m.findIdx? (fun b => g b == x) := by
  have hl := List.findIdx?_map (f := f) (l := l) (p := (· == x))
  have hm := List.findIdx?_map (f := g) (l := m) (p := (· == x))
  rw [h] at hl
  exact hl.symm.trans hm

/-! ## The pool -/

theorem entry_right {t : J} {e : Entry} (h : entry t = .ok e) : match e with
    | .nat n => t = .num n ∨ ∃ w s, t = .arr [.str "natural", .num w, .str s] ∧ s.toList.length = w ∧ s.toList = (Nat.toDigits 2 n).reverse
    | .tuple rs => t = .arr [.str "tuple", .arr (rs.map .str)]
    | .case c j r => t = .arr [.str "case", .str c.name, .num c.count, .num j, .str r] := by
  unfold entry at h
  split at h
  · cases h; exact .inl rfl
  · rename_i w s
    dsimp only at h
    split at h
    · cases h
    · rename_i hd
      cases h
      have h01 : ∀ c ∈ s.toList, c = '0' ∨ c = '1' := by
        intro c hc
        rcases Classical.em (c = '0' ∨ c = '1') with h | h
        · exact h
        · refine absurd (.inr (.inr (.inl ?_))) hd
          exact List.any_eq_true.2 ⟨c, hc, by simpa [not_or] using h⟩
      have hw : s.toList.length = w := Classical.byContradiction fun h => hd (.inl h)
      refine .inr ⟨w, s, rfl, hw, ?_⟩
      have hw0 : w ≠ 0 := fun h => hd (.inr (.inl h))
      have hlast : s.toList.length > 1 → s.toList.getLast? = some '1' := fun h1 =>
        Classical.byContradiction fun h => hd (.inr (.inr (.inr ⟨by omega, h⟩)))
      have key := toDigits_ofDigitChars (b := 2) (by decide) (by decide) s.toList.reverse
        (fun h => hw0 (by rw [← hw, ← List.length_reverse, h]; rfl))
        (fun c hc => by rcases h01 c (List.mem_reverse.1 hc) with h | h <;> subst h <;> decide)
        (fun hl => by rw [List.head?_reverse, hlast (by simpa using hl)]; decide)
      have sum : ∀ l : List Char, (∀ c ∈ l, c = '0' ∨ c = '1') → l.foldr (fun c n => 2 * n + (if c = '1' then 1 else 0)) 0 = Nat.ofDigitChars 2 l.reverse 0 := by
        intro l
        induction l with
        | nil => intro _; rfl
        | cons c l ih =>
          intro hl
          rw [List.foldr_cons, ih fun d hd => hl d (.tail _ hd), List.reverse_cons, Nat.ofDigitChars_append, Nat.ofDigitChars_cons, Nat.ofDigitChars_nil]
          rcases hl c (.head _) with h | h <;> subst h <;> rfl
      rw [sum _ h01, key, List.reverse_reverse]
  · obtain ⟨rs, h1, h2⟩ := bind_ok h
    cases h2
    dsimp only
    rw [strings_right h1]
  · cases h; rfl
  · cases h

theorem entries_right : ∀ {ts : List (String × J)} {pool : Pool}, (ts.mapM fun (r, e) => do return (r, ← entry e)) = (.ok pool : R _) →
    ∀ r e, pool.lookup r = some e → ∃ t, ts.lookup r = some t ∧ entry t = .ok e
  | [], pool, h, r, e, hr => by rw [List.mapM_nil] at h; cases h; cases hr
  | (k, t) :: ts, pool, h, r, e, hr => by
    rw [List.mapM_cons] at h
    replace h := bind_ok h; obtain ⟨p, h1, h⟩ := h
    replace h1 := bind_ok h1; obtain ⟨e', h1, h1'⟩ := h1
    cases h1'
    replace h := bind_ok h; obtain ⟨ps, h2, h⟩ := h
    cases h
    rw [List.lookup_cons] at hr ⊢
    split at hr
    · cases hr; exact ⟨t, rfl, h1⟩
    · exact entries_right h2 r e hr

/-- Every value that is kept is the one that its label stands for. -/
def Kept (pool : J) (s : List (String × Value)) : Prop := ∀ r x, s.lookup r = some x → Stands pool r x

theorem state_ok {σ α β : Type} {m : StateT σ R α} {f : α → StateT σ R β} {s : σ} {b : β} {t : σ} (h : (m >>= f) s = .ok (b, t)) :
    ∃ a s', m s = .ok (a, s') ∧ f a s' = .ok (b, t) := by
  obtain ⟨⟨a, s'⟩, h1, h2⟩ := bind_ok (show (m s >>= fun p => f p.1 p.2) = .ok (b, t) from h)
  exact ⟨a, s', h1, h2⟩

theorem build_right {pool : Pool} {ts : List (String × J)} (hp : ∀ r e, pool.lookup r = some e → ∃ t, ts.lookup r = some t ∧ entry t = .ok e) (n : Nat) :
    ∀ path r s x s', buildIn n pool path r s = .ok (x, s') → Kept (.obj ts) s → Kept (.obj ts) s' ∧ Stands (.obj ts) r x := by
  induction n with
  | zero => intro _ _ _ _ _ h; cases h
  | succ n ih =>
    intro path r s x s' h hs
    have many : ∀ (rs : List String) path s xs s', rs.mapM (buildIn n pool path) s = .ok (xs, s') → Kept (.obj ts) s →
        Kept (.obj ts) s' ∧ ∃ part : List (String × Value), rs = part.map (·.1) ∧ xs = part.map (·.2) ∧ ∀ p ∈ part, Stands (.obj ts) p.1 p.2 := by
      intro rs
      induction rs with
      | nil => intro _ _ _ _ h hs; rw [List.mapM_nil] at h; cases h; exact ⟨hs, [], rfl, rfl, by simp⟩
      | cons a rs ihr =>
        intro path s xs s' h hs
        rw [List.mapM_cons] at h
        replace h := state_ok h; obtain ⟨y, s1, h1, h⟩ := h
        replace h := state_ok h; obtain ⟨ys, s2, h2, h⟩ := h
        cases h
        obtain ⟨k1, hy⟩ := ih _ _ _ _ _ h1 hs
        obtain ⟨k2, part, rfl, rfl, hall⟩ := ihr _ _ _ _ h2 k1
        exact ⟨k2, (a, y) :: part, rfl, rfl, List.forall_mem_cons.2 ⟨hy, hall⟩⟩
    have put : ∀ s x, Kept (.obj ts) s → Stands (.obj ts) r x → Kept (.obj ts) ((r, x) :: s) := by
      intro s x hs hx r' x' h
      rw [List.lookup_cons] at h
      split at h
      · rename_i e; cases h; rw [beq_iff_eq] at e; subst e; exact hx
      · exact hs _ _ h
    change Round.build (buildIn n) pool path r s = _ at h
    unfold Round.build at h
    replace h := state_ok h; obtain ⟨s0, s1, h0, h⟩ := h
    cases h0
    dsimp only at h
    cases hx : s.lookup r with
    | some x' => rw [hx] at h; cases h; exact ⟨hs, hs _ _ hx⟩
    | none =>
    rw [hx] at h
    dsimp only at h
    split at h
    · cases h
    cases he : pool.lookup r with
    | none => rw [he] at h; cases h
    | some e =>
      rw [he] at h
      dsimp only at h
      obtain ⟨t, ht, hte⟩ := hp _ _ he
      have ht := has_obj.2 ht
      have ent := entry_right hte
      split at h
      · rename_i k
        dsimp only at ent
        cases h
        have : Stands (.obj ts) r (.nat k) := by
          rcases ent with rfl | ⟨w, s, rfl, hw, hd⟩
          · exact .number ht
          · exact .digits ht hw hd
        exact ⟨put _ _ hs this, this⟩
      · dsimp only at ent
        replace h := state_ok h; obtain ⟨ys, s1, h1, h⟩ := h
        cases h
        obtain ⟨k, part, rfl, rfl, hall⟩ := many _ _ _ _ _ h1 hs
        have : Stands (.obj ts) r (.tuple (part.map (·.2))) := .tuple (by rw [ent] at ht; simpa [Function.comp_def] using ht) hall
        exact ⟨put _ _ k this, this⟩
      · dsimp only at ent
        replace h := state_ok h; obtain ⟨y, s1, h1, h⟩ := h
        cases h
        obtain ⟨k, hy⟩ := ih _ _ _ _ _ h1 hs
        rw [ent] at ht
        have := Stands.case ht hy
        exact ⟨put _ _ k this, this⟩

theorem values_right {pool : Pool} {ts : List (String × J)} (hp : ∀ r e, pool.lookup r = some e → ∃ t, ts.lookup r = some t ∧ entry t = .ok e) :
    ∀ (l : Pool) s u s', (l.forM fun (r, _) => discard (build pool [] r)) s = .ok (u, s') → Kept (.obj ts) s → Kept (.obj ts) s'
  | [], s, u, s', h, hs => by cases h; exact hs
  | (r, _) :: l, s, u, s', h, hs => by
    change (discard (build pool [] r) >>= fun _ => l.forM _) s = _ at h
    replace h := state_ok h; obtain ⟨_, s1, h1, h⟩ := h
    change (build pool [] r >>= fun _ => pure ()) s = _ at h1
    replace h1 := state_ok h1; obtain ⟨x, s2, h1, h1'⟩ := h1
    cases h1'
    exact values_right hp l _ _ _ h (build_right hp _ _ _ _ _ _ h1 hs).1

/-! ## The whole document -/

theorem declarations_right {t : J} {cs : List Choice} (h : declarations t = .ok cs) : SaysChoices t cs := by
  unfold declarations at h
  split at h
  · rename_i l
    have : l = cs.map fun c => (c.name, .num c.count) := by
      induction l generalizing cs with
      | nil => rw [List.mapM_nil] at h; cases h; rfl
      | cons p l ih =>
        rw [List.mapM_cons] at h
        replace h := bind_ok h; obtain ⟨c, h1, h⟩ := h
        replace h := bind_ok h; obtain ⟨cs', h2, h⟩ := h
        replace h1 := bind_ok h1; obtain ⟨n, h1, h1'⟩ := h1
        cases h; cases h1'
        rw [ih h2, List.map_cons, ← nat_right h1]
    subst this; exact .object cs
  · replace h := bind_ok h; obtain ⟨l, h1, h⟩ := h
    have := list_right h1; subst this
    have : l = cs.map fun c => .arr [.str c.name, .num c.count] := by
      clear h1 ‹∀ _, _›
      induction l generalizing cs with
      | nil => rw [List.mapM_nil] at h; cases h; rfl
      | cons p l ih =>
        rw [List.mapM_cons] at h
        replace h := bind_ok h; obtain ⟨c, h1, h⟩ := h
        replace h := bind_ok h; obtain ⟨cs', h2, h⟩ := h
        cases h
        rw [ih h2, List.map_cons]
        split at h1 <;> cases h1; rfl
    subst this; exact .list cs

theorem schedule_right {defs top} {t : J} {σ : Schedule} (h : schedule defs top t = .ok σ) : SaysSchedule t σ := by
  unfold schedule at h
  split at h
  · cases h; exact .never
  · replace h := bind_ok h; obtain ⟨l, h1, h⟩ := h
    have := closed_right h1; subst this
    replace h := bind_ok h; obtain ⟨sel, h2, h⟩ := h
    replace h := bind_ok h; obtain ⟨⟨s, v⟩, h3, h⟩ := h
    replace h := bind_ok h; obtain ⟨a, h4, h⟩ := h
    replace h := bind_ok h; obtain ⟨after, h5, h⟩ := h
    have := string_right h5; subst this
    have hs : ∃ f o, sel = .arr [.str f, .str o, .num v] ∧ s = ⟨f, o⟩ := by
      unfold triple at h3
      split at h3 <;> cases h3; exact ⟨_, _, rfl, rfl⟩
    obtain ⟨f, o, rfl, rfl⟩ := hs
    dsimp only at h
    split at h
    · rename_i a ha
      split at h
      · cases h
      split at h
      · cases h
      replace h := bind_ok h; obtain ⟨c, h6, h⟩ := h
      replace h := bind_ok h; obtain ⟨cause, h7, h⟩ := h
      have := string_right h7; subst this
      cases h
      exact .at (get_right h2) (get_right h4) ha (get_right h6)
    · cases h

/-- What the reader calls a start, without the names for a record. -/
def start (a : Decode.Start) : Start := ⟨a.program, a.input, a.allowance, a.schedule⟩

/-- The reader hands over the start a for these bytes and has no ground against it: the document can run. -/
def Admits (bytes : ByteArray) (a : Decode.Start) : Prop := ∃ d, documentOfBytes bytes = .ok d ∧ d.grounds = [] ∧ d.start = .ok a

/-- The first loop of the reader: it leaves a ground at a name that is built in, and at one that was there before. -/
theorem names_once {f : Choice → List String → M (ForInStep (List String))} {built : List String} (g : ∀ c b, Grows (f c b))
    (h : ∀ c b, Clean (f c b) fun r => r = .yield (c.name :: b) ∧ c.name ∉ built ∧ c.name ∉ b) (l : List Choice) :
    ∀ b, Clean (forIn l b f) fun _ => (∀ c ∈ l, c.name ∉ built ∧ c.name ∉ b) ∧ (l.map (·.name)).Nodup := by
  induction l with
  | nil => intro b; rw [List.forIn_nil]; exact Clean.pure ⟨by simp, .nil⟩
  | cons c l ih =>
    intro b
    rw [List.forIn_cons]
    refine Clean.bind (h c b) (fun r => by grow; exact g _ _) fun r hr => ?_
    obtain ⟨rfl, h1, h2⟩ := hr
    refine (ih _).imp fun _ ⟨h3, h4⟩ => ⟨List.forall_mem_cons.2 ⟨⟨h1, h2⟩, fun a m => ⟨(h3 a m).1, fun k => (h3 a m).2 (.tail _ k)⟩⟩, ?_⟩
    rw [List.map_cons, List.nodup_cons]
    refine ⟨fun m => ?_, h4⟩
    obtain ⟨a, ha, e⟩ := List.mem_map.1 m
    exact (h3 a ha).2 (e ▸ .head _)

theorem choices_once {l : List Choice} (h : (∀ c ∈ l, c.name ∉ ["option", "order", "truth"] ∧ c.name ∉ ([] : List String)) ∧ (l.map (·.name)).Nodup) :
    (([option, order, truth] ++ l).map (·.name)).Nodup := by
  rw [List.map_append, List.nodup_append]
  refine ⟨by decide, h.2, fun a ha b hb e => ?_⟩
  obtain ⟨c, hc, rfl⟩ := List.mem_map.1 hb
  exact (h.1 c hc).1 (e ▸ ha)

theorem guard_ok {β : Type} {c : Prop} [Decidable c] {w : String} {f : Unit → R β} {b : β} (h : (if c then .error w >>= f else f ()) = .ok b) : ¬ c ∧ f () = .ok b := by
  split at h
  · cases h
  · exact ⟨‹_›, h⟩

open Lean Meta Elab Tactic in
/-- Opens the abbreviations at the head of the left side of `h`, and nothing below them. -/
elab "opened " h:ident : tactic => withMainContext do
  let d ← getLocalDeclFromUserName h.getId
  let some (_, l, r) := (← instantiateMVars d.type).eq? | throwError "no equation"
  let l := (← (if (← isProjectionFn (l.getAppFn.constName?.getD .anonymous)) then delta? l else pure none)).getD l
  replaceMainGoal [← (← getMainGoal).replaceLocalDeclDefEq d.fvarId (← mkEq (← whnfCore l) r)]

theorem document_right {text : String} {d : Document} {a : Decode.Start} (h : document text = .ok d) (hg : d.grounds = []) (hs : d.start = .ok a) :
    ∃ t, Decode.read text = .ok t ∧ SaysStart t (start a) := by
  unfold document at h
  replace h := bind_ok h; obtain ⟨t, h1, h⟩ := h
  refine ⟨t, h1, ?_⟩
  replace h := bind_ok h; obtain ⟨top, h2, h⟩ := h
  have := closed_right h2; subst this
  opened h
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := bind_ok h; obtain ⟨context, hctx, h⟩ := h
  replace h := bind_ok h; obtain ⟨ctx, h3, h⟩ := h
  have := closed_right h3; subst this
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := (guard_ok h).2
  replace h := (guard_ok h).2
  replace h := bind_ok h; obtain ⟨descriptors, hds, h⟩ := h
  replace h := bind_ok h; obtain ⟨ds, h4, h⟩ := h
  have := closed_right h4; subst this
  replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
  replace h := bind_ok h; obtain ⟨profile, hpr, h⟩ := h
  have hpr := get_right hpr
  obtain ⟨L, hL⟩ : ∃ L : Bool, ∀ s, profile = .str s → L = (s == "a4-pair") := ⟨match profile with | .str s => s == "a4-pair" | _ => false, by intro s e; subst e; rfl⟩
  opened h; split at h
  case h_4 => cases h
  all_goals
    replace h := bind_ok h; obtain ⟨rl, e, h⟩ := h
    cases e
    opened h
    replace h := bind_ok h; obtain ⟨p, hpool, h⟩ := h
    replace h := bind_ok h; obtain ⟨ts, h5, h⟩ := h
    have := members_right h5; subst this
    replace h := bind_ok h; obtain ⟨pool, h6, h⟩ := h
    replace h := bind_ok h; obtain ⟨⟨_, values⟩, h7, h⟩ := h
    have entries := entries_right h6
    have kept := values_right entries _ _ _ _ h7 (fun _ _ h => by cases h)
    opened h
    replace h := (guard_ok h).2
    replace h := bind_ok h; obtain ⟨program, hprog, h⟩ := h
    replace h := bind_ok h; obtain ⟨prog, h8, h⟩ := h
    have := closed_right h8; subst this
    replace h := bind_ok h; obtain ⟨main, hmain, h⟩ := h
    replace h := bind_ok h; obtain ⟨main', h9, h⟩ := h
    have := string_right h9; subst this
    replace h := bind_ok h; obtain ⟨defs, hdefs, h⟩ := h
    replace h := bind_ok h; obtain ⟨tds, h10, h⟩ := h
    have := members_right h10; subst this
    replace h := bind_ok h; obtain ⟨dds, h11, h⟩ := h
    have place := fun g => findIdx_names (f := DefDoc.name) (g := Prod.fst) (places_right h11) g
    opened h; split at h
    case h_2 => cases h
    rename_i entry hentry
    rw [place] at hentry
    opened h
    replace h := (guard_ok h).2
    replace h := bind_ok h; obtain ⟨decl, hdecl, h⟩ := h
    replace h := bind_ok h; obtain ⟨declared, h12, h⟩ := h
    replace h := (guard_ok h).2
    replace h := bind_ok h; obtain ⟨adm, hadm, h⟩ := h
    replace h := bind_ok h; obtain ⟨admissions, h13, h⟩ := h
    have := members_right h13; subst this
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨offered, hoff, h⟩ := h
    opened h; split at h
    case h_2 => cases h
    rename_i handle
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨reserved, _, h⟩ := h
    replace h := (guard_ok h).2
    replace h := bind_ok h; obtain ⟨grant, hgr, h⟩ := h
    replace h := bind_ok h; obtain ⟨gr, h14, h⟩ := h
    have := closed_right h14; subst this
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨_, _, h⟩ := h
    replace h := bind_ok h; obtain ⟨sch, hsch, h⟩ := h
    replace h := bind_ok h; obtain ⟨σ, h15, h⟩ := h
    replace h := bind_ok h; obtain ⟨⟨defs', st⟩, hcheck, h⟩ := h
    cases h
    let N : Names := ⟨[option, order, truth] ++ declared, .obj ts, tds, L⟩
    replace hL := hL _ rfl
    have hd : SaysDefinitions N tds defs' := by
      refine (?_ : Clean _ (SaysDefinitions N tds)) _ _ _ hcheck hg
      dsimp only
      split
      · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
      refine Clean.bind (names_once (built := ["option", "order", "truth"]) (fun _ _ => by grow) ?_ declared []) (fun _ => by grows) fun _ once => ?_
      · intro c b
        split
        · exact Clean.bind (Clean.ground _) (fun _ => by grow) fun _ h => h.elim
        rename_i hb
        split
        · exact Clean.bind (Clean.ground _) (fun _ => by grow) fun _ h => h.elim
        rename_i hc
        refine Clean.pure ⟨rfl, fun m => hb ?_, by simpa using hc⟩
        simp only [option, order, truth, List.any_cons, List.any_nil, Bool.or_false, Bool.or_eq_true, beq_iff_eq]
        simp only [List.mem_cons, List.not_mem_nil, or_false] at m
        rcases m with m | m | m <;> simp [m]
      split
      · refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
        split
        · intro _ _ _ e _; cases e
        refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
        refine definitions_right (N := N) ?_ h11
        refine ⟨rfl, choices_once once, hL.trans ?_, kept, place⟩
        first
          | exact (by decide : ("a3a-pair" == "a4-pair") = false)
          | exact (by decide : ("a3b-pair" == "a4-pair") = false)
          | exact (by decide : ("a4-pair" == "a4-pair") = true)
      · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
    opened hs
    replace hs := (guard_ok hs).2
    opened hs; split at hs
    case h_2 => cases hs
    rename_i label W C e
    simp only [Prod.mk.injEq] at e
    obtain ⟨hlabel, hW, hC⟩ := e
    opened hs; split at hs
    case h_2 => cases hs
    rename_i input hinput
    replace hs := (guard_ok hs).2
    cases hs
    have hlabel : admissions.lookup handle = some (.str label) := by
      split at hlabel
      · cases hlabel; assumption
      · cases hlabel
    exact {
      names := ⟨N, _, _, _, _, _, _, get_right hprog, get_right hdefs, hd, get_right hmain, hentry, get_right hdecl, declarations_right h12, rfl,
        get_right hpool, get_right hctx, get_right hds, hpr, hL⟩
      input := ⟨_, _, _, _, get_right hpool, get_right hoff, get_right hadm, has_obj.2 hlabel, kept _ _ hinput⟩
      allowance := ⟨_, get_right hgr, has_obj.2 hW, has_obj.2 hC⟩
      schedule := ⟨_, _, get_right hctx, get_right hsch, schedule_right h15⟩ }

/-- THEOREM. What the reader hands over, the file says. -/
theorem right {bytes : ByteArray} {a : Decode.Start} (h : Admits bytes a) : FileSays bytes (start a) := by
  obtain ⟨d, h, hg, hs⟩ := h
  obtain ⟨text, ht, h⟩ := documentOfBytes_ok h
  obtain ⟨t, hr, h⟩ := document_right h hg hs
  exact ⟨t, (file_iff _ _).2 ⟨text, ht, hr⟩, h⟩

end LoomE4.Written
