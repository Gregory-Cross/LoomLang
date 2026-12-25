import LoomE4.Decode
/-
The nine functions of the reader that call themselves have enough rounds (Decode.lean). `Round.f g` is the text of f, with g for what the text calls f.
For each f there are two theorems: `f_text`, f = Round.f f, so f does what its text says and no number of rounds shows; and `f_unique`, a g with
g = Round.f g is f. The three that read letters call each other and share `read_text` and `read_unique`.

The way is the same each time: two functions that are both made of rounds agree as soon as there are more rounds than something can still be entered: a label
on the path or in the list, a site, a visit, a letter. What a function answers with no round left is nowhere asked for.
-/
namespace LoomE4.Decode

/-! ## Two readings that agree, and what they keep of the state -/

variable {σ α β : Type}

/-- From a state with `I` both do the same, and where they come to an end the state has `J`. -/
def Agree (I J : σ → Prop) (m m' : StateT σ R α) : Prop :=
  ∀ s, I s → m s = m' s ∧ ∀ a t, m' s = .ok (a, t) → J t

namespace Agree
variable {I J L : σ → Prop}

theorem bind {m m' : StateT σ R α} {f f' : α → StateT σ R β} (h : Agree I J m m') (k : ∀ a, Agree J L (f a) (f' a)) :
    Agree I L (m >>= f) (m' >>= f') := by
  intro s hs
  obtain ⟨e, keep⟩ := h s hs
  show (Except.bind (m s) fun p => f p.1 p.2) = (Except.bind (m' s) fun p => f' p.1 p.2) ∧ ∀ a t, Except.bind (m' s) (fun p => f' p.1 p.2) = .ok (a, t) → L t
  rw [e]
  cases hm : m' s with
  | error => exact ⟨rfl, fun _ _ h => by cases h⟩
  | ok p => exact k p.1 p.2 (keep p.1 p.2 hm)

/-- The same with one condition throughout. -/
theorem seq {m m' : StateT σ R α} {f f' : α → StateT σ R β} (h : Agree I I m m') (k : ∀ a, Agree I I (f a) (f' a)) : Agree I I (m >>= f) (m' >>= f') :=
  bind h k

theorem pure (a : α) : Agree I I (Pure.pure a) (Pure.pure a : StateT σ R α) :=
  fun s hs => ⟨rfl, fun _ _ h => by cases h; exact hs⟩

theorem weaken {m m' : StateT σ R α} {I' J' : σ → Prop} (h : Agree I J m m') (i : ∀ s, I' s → I s) (j : ∀ s, J s → J' s) : Agree I' J' m m' :=
  fun s hs => ⟨(h s (i s hs)).1, fun a t e => j t ((h s (i s hs)).2 a t e)⟩

theorem bad (what : String) : Agree I J (liftM (bad what : R α)) (liftM (Decode.bad what : R α) : StateT σ R α) :=
  fun _ _ => ⟨rfl, fun _ _ h => by cases h⟩

theorem badBind (what : String) {f f' : α → StateT σ R β} : Agree I J (liftM (Decode.bad what : R α) >>= f) (liftM (Decode.bad what : R α) >>= f') :=
  bind (J := fun _ => False) (bad what) fun _ _ h => h.elim

theorem lift (x : R α) : Agree I I (liftM x) (liftM x : StateT σ R α) := by
  intro s hs
  cases x with
  | error => exact ⟨rfl, fun _ _ h => by cases h⟩
  | ok => exact ⟨rfl, fun _ _ h => by cases h; exact hs⟩

theorem modify (g : σ → σ) (h : ∀ s, I s → J (g s)) : Agree I J (_root_.modify g) (_root_.modify g : StateT σ R PUnit) :=
  fun s hs => ⟨rfl, fun _ _ e => by cases e; exact h s hs⟩

/-- After a look at the state, it is known. -/
theorem look {f f' : σ → StateT σ R α} (h : ∀ s, I s → Agree (· = s) J (f s) (f' s)) :
    Agree I J (MonadState.get >>= f) (MonadState.get >>= f') :=
  fun s hs => h s hs s rfl

theorem map {m m' : StateT σ R α} (f : α → β) (h : Agree I J m m') : Agree I J (f <$> m) (f <$> m') := by
  rw [← bind_pure_comp, ← bind_pure_comp]
  exact bind h fun a => pure _

theorem mapM {f f' : α → StateT σ R β} (l : List α) (h : ∀ a ∈ l, Agree I I (f a) (f' a)) : Agree I I (l.mapM f) (l.mapM f') := by
  induction l with
  | nil => rw [List.mapM_nil, List.mapM_nil]; exact pure _
  | cons a l ih =>
    rw [List.mapM_cons, List.mapM_cons]
    exact bind (h a (.head _)) fun _ => bind (ih fun a m => h a (.tail _ m)) fun _ => pure _

theorem forM {f f' : α → StateT σ R PUnit} (l : List α) (h : ∀ a ∈ l, Agree I I (f a) (f' a)) : Agree I I (l.forM f) (l.forM f') := by
  induction l with
  | nil => exact pure _
  | cons a l ih => exact bind (h a (.head _)) fun _ => ih fun a m => h a (.tail _ m)

theorem forIn {f f' : α → β → StateT σ R (ForInStep β)} (l : List α) (b : β) (h : ∀ a ∈ l, ∀ b, Agree I I (f a b) (f' a b)) :
    Agree I I (ForIn.forIn l b f) (ForIn.forIn l b f') := by
  induction l generalizing b with
  | nil => rw [List.forIn_nil, List.forIn_nil]; exact pure _
  | cons a l ih =>
    rw [List.forIn_cons, List.forIn_cons]
    refine bind (h a (.head _) b) fun r => ?_
    cases r with
    | done => exact pure _
    | yield => exact ih _ fun a m => h a (.tail _ m)

theorem ext {m m' : StateT σ R α} (h : Agree (fun _ => True) J m m') : m = m' := funext fun s => (h s trivial).1

end Agree

/-- Goes through the text of a round. -/
macro "through" : tactic => `(tactic| repeat' first
  | with_reducible exact Agree.badBind _
  | with_reducible exact Agree.bad _
  | with_reducible exact Agree.pure _
  | with_reducible exact Agree.lift _
  | with_reducible refine Agree.mapM _ fun _ _ => ?_
  | with_reducible refine Agree.forM _ fun _ _ => ?_
  | with_reducible refine Agree.forIn _ _ fun _ _ _ => ?_
  | with_reducible refine Agree.map _ ?_
  | with_reducible refine Agree.seq ?_ fun _ => ?_
  | split)

/-! ## Lists without repetition -/

theorem mem_of_lookup {l : List (String × α)} {r : String} {e : α} (h : l.lookup r = some e) : r ∈ l.map (·.1) := by
  obtain ⟨l₁, l₂, rfl, -⟩ := List.lookup_eq_some_iff.1 h
  simp

/-- Functions that are a round of each other, one after the other. -/
abbrev Rounds {F : Type} (round : F → F) (u : Nat → F) : Prop := ∀ n, u (n + 1) = round (u n)

abbrev Any (σ : Type) : σ → Prop := fun _ => True

/-! ## `build` -/

theorem build_agree {u v} (hu : Rounds Round.build u) (hv : Rounds Round.build v) (pool : Pool) (n : Nat) :
    ∀ (K path : List String) (r : String), K.Nodup → K ⊆ pool.map (·.1) → K ⊆ path → pool.length < n + K.length →
      Agree (Any _) (Any _) (u n pool path r) (v n pool path r) := by
  induction n with
  | zero => intro K _ _ hK sub _ h; have := hK.length_le_of_subset sub; simp at this; omega
  | succ n ih =>
    intro K path r hK sub hp h
    rw [hu, hv]
    unfold Round.build
    refine Agree.look fun s _ => Agree.weaken (I := Any _) ?_ (fun _ _ => trivial) fun _ h => h
    dsimp only
    split
    · exact Agree.pure _
    · split
      · exact Agree.badBind _
      · rename_i hr
        have hr : r ∉ path := by simpa using hr
        split
        · rename_i e he
          have go : ∀ r', Agree (Any _) (Any _) (u n pool (r :: path) r') (v n pool (r :: path) r') := fun r' =>
            ih (r :: K) (r :: path) r' (List.nodup_cons.2 ⟨fun h => hr (hp h), hK⟩) (List.cons_subset.2 ⟨mem_of_lookup he, sub⟩)
              (List.cons_subset.2 ⟨.head _, fun _ h => .tail _ (hp h)⟩) (by simp; omega)
          have put : ∀ x : Value, Agree (Any _) (Any _) (modify ((r, x) :: ·) : StateT (List (String × Value)) R PUnit) (modify ((r, x) :: ·)) :=
            fun x => Agree.modify _ fun _ _ => trivial
          through
          all_goals first | exact go _ | exact put _
        · exact Agree.bad _

/-- THEOREM. A function that does what the text of `build` says is `build`. -/
theorem build_unique {g} (h : g = Round.build g) : g = build := by
  funext pool path r
  exact (build_agree (u := fun _ => g) (v := buildIn) (fun _ => h) (fun _ => rfl) pool _ [] path r .nil (by simp) (by simp) (by simp)).ext

/-- THEOREM. `build` does what its text says; no round is missing. -/
theorem build_text : build = Round.build build := by
  funext pool path r
  have h : buildIn (pool.length + 1) pool = build pool := by
    funext path r
    exact (build_agree (u := buildIn) (v := fun n => buildIn (n + 1)) (fun _ => rfl) (fun _ => rfl) pool _ [] path r .nil (by simp) (by simp) (by simp)).ext
  show Round.build (buildIn (pool.length + 1)) pool path r = _
  unfold Round.build
  rw [h]

/-! ## `rootGrounds` -/

theorem rootGrounds_agree {u v} (hu : Rounds Round.rootGrounds u) (hv : Rounds Round.rootGrounds v) (n : Nat) :
    ∀ (w : Nat) (cx : Ctx) (r : String), walkBound < n + w → 0 < n → Agree (fun s : St => w ≤ s.walked) (fun s => w ≤ s.walked) (u n cx r) (v n cx r) := by
  induction n with
  | zero => intro _ _ _ _ h; exact absurd h (Nat.lt_irrefl 0)
  | succ n ih =>
    intro w cx r h _
    rw [hu, hv]
    unfold Round.rootGrounds
    refine Agree.bind (J := fun s => w + 1 ≤ s.walked) (Agree.modify _ fun _ h => Nat.succ_le_succ h) fun _ => ?_
    refine Agree.look fun s hs => Agree.weaken (I := fun s => w + 1 ≤ s.walked) (J := fun s => w + 1 ≤ s.walked) ?_ (fun _ h => h ▸ hs) fun _ h => Nat.le_of_succ_le h
    dsimp only
    split
    · exact Agree.badBind _
    · have go : ∀ r', Agree (fun s : St => w + 1 ≤ s.walked) (fun s => w + 1 ≤ s.walked) (u n cx r') (v n cx r') := fun r' => ih (w + 1) cx r' (by omega) (by omega)
      have say : ∀ c, Agree (fun s : St => w + 1 ≤ s.walked) (fun s => w + 1 ≤ s.walked) (ground c) (ground c) := fun c => Agree.modify _ fun _ h => h
      through
      all_goals first | exact go _ | exact say _

theorem rootGrounds_unique {g} (h : g = Round.rootGrounds g) : g = rootGrounds := by
  funext cx r
  exact ((rootGrounds_agree (u := fun _ => g) (v := rootGroundsIn) (fun _ => h) (fun _ => rfl) (walkBound + 2) 0 cx r (by omega) (by omega)).weaken (I' := Any _) (fun _ _ => Nat.zero_le _) fun _ h => h).ext

theorem rootGrounds_text : rootGrounds = Round.rootGrounds rootGrounds := by
  have h : rootGroundsIn (walkBound + 1) = rootGrounds := by
    funext cx r
    exact ((rootGrounds_agree (u := rootGroundsIn) (v := fun n => rootGroundsIn (n + 1)) (fun _ => rfl) (fun _ => rfl) (walkBound + 1) 0 cx r (by omega) (by omega)).weaken (I' := Any _) (fun _ _ => Nat.zero_le _) fun _ h => h).ext
  show Round.rootGrounds (rootGroundsIn (walkBound + 1)) = _
  rw [h]

/-! ## `reservedGrounds` -/

/-- The labels that the walk has met; they only grow. -/
def Met (K : List String) (s : List (String × List String)) : Prop := K ⊆ s.map (·.1)

theorem reservedGrounds_agree {u v} (hu : Rounds Round.reservedGrounds u) (hv : Rounds Round.reservedGrounds v) (n : Nat) :
    ∀ (K : List String) (cx : Ctx) (r : String), K.Nodup → walkBound < n + K.length → 0 < n → Agree (Met K) (Met K) (u n cx r) (v n cx r) := by
  induction n with
  | zero => intro _ _ _ _ _ h; exact absurd h (Nat.lt_irrefl 0)
  | succ n ih =>
    intro K cx r hK h _
    rw [hu, hv]
    unfold Round.reservedGrounds
    refine Agree.look fun s hs => ?_
    split
    · exact Agree.weaken (I := Met K) (Agree.pure _) (fun _ h => h ▸ hs) fun _ h => h
    · rename_i hr
      have hr : r ∉ s.map (·.1) := by
        intro m
        obtain ⟨p, mp, e⟩ := List.mem_map.1 m
        have := List.lookup_eq_none_iff.1 (Option.eq_none_iff_forall_ne_some.2 hr) p mp
        simp [e] at this
      refine Agree.look fun s' e => ?_
      subst e
      dsimp only
      split
      · exact Agree.badBind _
      · rename_i room
        have k := hK.length_le_of_subset hs
        rw [List.length_map] at k
        have enter : Agree (· = s') (Met (r :: K)) (modify ((r, []) :: ·) : StateT (List (String × List String)) R PUnit) (modify ((r, []) :: ·)) :=
          Agree.modify _ fun _ h => by subst h; exact List.cons_subset.2 ⟨.head _, fun _ h => .tail _ (hs h)⟩
        refine Agree.weaken (J := Met (r :: K)) (Agree.bind enter fun _ => ?_) (fun _ h => h) fun _ h => (List.cons_subset.1 h).2
        have go : ∀ r', Agree (Met (r :: K)) (Met (r :: K)) (u n cx r') (v n cx r') := fun r' =>
          ih (r :: K) cx r' (List.nodup_cons.2 ⟨fun h => hr (hs h), hK⟩) (by simp; omega) (by omega)
        have put : ∀ x, Agree (Met (r :: K)) (Met (r :: K)) (modify fun t => (r, x) :: t.filter (·.1 != r) : StateT (List (String × List String)) R PUnit) (modify fun t => (r, x) :: t.filter (·.1 != r)) :=
          fun x => Agree.modify _ fun t ht a ha => by
            by_cases e : a = r
            · exact e ▸ .head _
            · obtain ⟨p, mp, rfl⟩ := List.mem_map.1 (ht ha)
              exact .tail _ (List.mem_map.2 ⟨p, List.mem_filter.2 ⟨mp, by simpa using e⟩, rfl⟩)
        through
        all_goals first | exact go _ | exact put _

theorem reservedGrounds_unique {g} (h : g = Round.reservedGrounds g) : g = reservedGrounds := by
  funext cx r
  exact ((reservedGrounds_agree (u := fun _ => g) (v := reservedGroundsIn) (fun _ => h) (fun _ => rfl) (walkBound + 2) [] cx r .nil (by simp) (by omega)).weaken (I' := Any _) (fun _ _ => by simp [Met]) fun _ h => h).ext

theorem reservedGrounds_text : reservedGrounds = Round.reservedGrounds reservedGrounds := by
  have h : reservedGroundsIn (walkBound + 1) = reservedGrounds := by
    funext cx r
    exact ((reservedGrounds_agree (u := reservedGroundsIn) (v := fun n => reservedGroundsIn (n + 1)) (fun _ => rfl) (fun _ => rfl) (walkBound + 1) [] cx r .nil (by simp) (by omega)).weaken (I' := Any _) (fun _ _ => by simp [Met]) fun _ h => h).ext
  show Round.reservedGrounds (reservedGroundsIn (walkBound + 1)) = _
  rw [h]

/-! ## `closure` -/

theorem closure_agree {u v} (hu : Rounds Round.closure u) (hv : Rounds Round.closure v) (pool : Pool) (n : Nat) :
    ∀ (K seen : List String) (r : String), K.Nodup → K ⊆ pool.map (·.1) → K ⊆ seen → pool.length < n + K.length →
      u n pool seen r = v n pool seen r ∧ seen ⊆ v n pool seen r := by
  induction n with
  | zero => intro K _ _ hK sub _ h; have := hK.length_le_of_subset sub; simp at this; omega
  | succ n ih =>
    intro K seen r hK sub hp h
    rw [hu, hv]
    unfold Round.closure
    split
    · exact ⟨rfl, fun _ h => h⟩
    · rename_i hr
      have hr : r ∉ seen := by simpa using hr
      have go : ∀ e, pool.lookup r = some e → ∀ seen', r :: seen ⊆ seen' → ∀ r', u n pool seen' r' = v n pool seen' r' ∧ seen' ⊆ v n pool seen' r' := fun e he seen' hs r' =>
        ih (r :: K) seen' r' (List.nodup_cons.2 ⟨fun h => hr (hp h), hK⟩) (List.cons_subset.2 ⟨mem_of_lookup he, sub⟩)
          (List.cons_subset.2 ⟨hs (.head _), fun _ h => hs (.tail _ (hp h))⟩) (by simp; omega)
      have all : ∀ e, pool.lookup r = some e → ∀ (rs seen' : List String), r :: seen ⊆ seen' →
          rs.foldl (u n pool) seen' = rs.foldl (v n pool) seen' ∧ seen' ⊆ rs.foldl (v n pool) seen' := by
        intro e he rs
        induction rs with
        | nil => exact fun _ _ => ⟨rfl, fun _ h => h⟩
        | cons a rs ihr =>
          intro seen' hs
          have h1 := go e he seen' hs a
          have h2 := ihr (v n pool seen' a) fun _ h => h1.2 (hs h)
          exact ⟨by rw [List.foldl_cons, List.foldl_cons, h1.1, h2.1], fun _ h => h2.2 (h1.2 h)⟩
      split
      · rename_i rs he; have := all _ he rs _ fun _ h => h; exact ⟨this.1, fun _ h => this.2 (.tail _ h)⟩
      · rename_i p he; have := go _ he _ (fun _ h => h) p; exact ⟨this.1, fun _ h => this.2 (.tail _ h)⟩
      · exact ⟨rfl, fun _ h => .tail _ h⟩

theorem closure_unique {g} (h : g = Round.closure g) : g = closure := by
  funext pool seen r
  exact (closure_agree (u := fun _ => g) (v := closureIn) (fun _ => h) (fun _ => rfl) pool _ [] seen r .nil (by simp) (by simp) (by simp)).1

theorem closure_text : closure = Round.closure closure := by
  funext pool seen r
  have h : closureIn (pool.length + 1) pool = closure pool := by
    funext seen r
    exact (closure_agree (u := closureIn) (v := fun n => closureIn (n + 1)) (fun _ => rfl) (fun _ => rfl) pool _ [] seen r .nil (by simp) (by simp) (by simp)).1
  show Round.closure (closureIn (pool.length + 1)) pool seen r = _
  unfold Round.closure
  rw [h]

/-! ## `pattern` -/

theorem pattern_agree {u v} (hu : Rounds Round.pattern u) (hv : Rounds Round.pattern v) (n : Nat) :
    ∀ (cx : Ctx) (p : J), patternDepth p ≤ n → u n cx p = v n cx p := by
  induction n with
  | zero => intro _ p h; unfold patternDepth at h; split at h <;> omega
  | succ n ih =>
    intro cx p h
    rw [hu, hv]
    unfold Round.pattern
    split
    · rfl
    · congr 1; funext c
      split
      · rfl
      · rename_i q
        rw [ih cx q (by simp only [patternDepth] at h; omega)]
      · rfl
    · rfl

theorem pattern_unique {g} (h : g = Round.pattern g) : g = pattern := by
  funext cx p
  exact pattern_agree (u := fun _ => g) (v := patternIn) (fun _ => h) (fun _ => rfl) _ cx p (Nat.le_succ _)

theorem pattern_text : pattern = Round.pattern pattern := by
  have more : ∀ n cx p, patternDepth p ≤ n → patternIn n cx p = pattern cx p := fun n cx p hn => by
    have : ∀ k, patternIn (patternDepth p + k) cx p = patternIn (patternDepth p) cx p := fun k => by
      induction k with
      | zero => rfl
      | succ k ih => rw [← ih]; exact pattern_agree (u := fun n => patternIn (n + 1)) (v := patternIn) (fun _ => rfl) (fun _ => rfl) _ cx p (Nat.le_add_right ..)
    show _ = patternIn (patternDepth p + 1) cx p
    rw [this 1, ← this (n - patternDepth p), Nat.add_sub_cancel' hn]
  funext cx p
  show Round.pattern (patternIn (patternDepth p)) cx p = _
  unfold Round.pattern
  split
  · rfl
  · congr 1; funext c
    split
    · rfl
    · rw [more _ cx _ (by simp only [patternDepth]; omega)]
    · rfl
  · rfl

/-! ## `expr` -/

/-- The sites that the walk has reached; they only grow. -/
def Reached (K : List String) (s : St) : Prop := K ⊆ s.seen

theorem say (K : List String) (c : String) : Agree (Reached K) (Reached K) (ground c) (ground c) := Agree.modify _ fun _ h => h

theorem rootGrounds_keeps (K : List String) (n : Nat) : ∀ (cx : Ctx) (r : String), Agree (Reached K) (Reached K) (rootGroundsIn n cx r) (rootGroundsIn n cx r) := by
  induction n with
  | zero => exact fun _ _ => Agree.bad _
  | succ n ih =>
    intro cx r
    show Agree _ _ (Round.rootGrounds (rootGroundsIn n) cx r) _
    unfold Round.rootGrounds
    refine Agree.seq (Agree.modify _ fun _ h => h) fun _ => Agree.look fun s hs => Agree.weaken (I := Reached K) ?_ (fun _ h => h ▸ hs) fun _ h => h
    dsimp only
    through
    all_goals first | exact ih _ _ | exact say K _

theorem tag_keeps (K : List String) (cx : Ctx) (name : String) (j : Nat) (a b : String) : Agree (Reached K) (Reached K) (tag cx name j a b) (tag cx name j a b) := by
  unfold tag
  dsimp only
  through
  all_goals exact say K _

theorem expr_agree {u v} (hu : Rounds exprRound u) (hv : Rounds exprRound v) (cx : Ctx) (d : DefDoc) (n : Nat) :
    ∀ (K scope : List String) (at' : J), K.Nodup → K ⊆ d.sites.map (·.1) → d.sites.length < n + K.length →
      Agree (Reached K) (Reached K) (u n cx d scope at') (v n cx d scope at') := by
  induction n with
  | zero => intro K _ _ hK sub h; have := hK.length_le_of_subset sub; simp at this; omega
  | succ n ih =>
    intro K scope at' hK sub h
    rw [hu, hv]
    unfold exprRound
    refine Agree.seq (Agree.lift _) fun o => ?_
    dsimp only
    split
    · rename_i node hn
      refine Agree.look fun s hs => ?_
      split
      · exact Agree.badBind _
      · rename_i hr
        have hr : o ∉ s.seen := by simpa using hr
        have go : ∀ scope' a, Agree (Reached (o :: K)) (Reached (o :: K)) (u n cx d scope' a) (v n cx d scope' a) := fun scope' a =>
          ih (o :: K) scope' a (List.nodup_cons.2 ⟨fun h => hr (hs h), hK⟩) (List.cons_subset.2 ⟨mem_of_lookup hn, sub⟩) (by simp; omega)
        refine Agree.weaken (J := Reached (o :: K)) (Agree.bind (J := Reached (o :: K)) (Agree.modify _ fun _ h => ?_) fun _ => ?_) (fun _ h => h) fun _ h => (List.cons_subset.1 h).2
        · subst h; exact List.cons_subset.2 ⟨.head _, fun _ h => .tail _ (hs h)⟩
        · through
          all_goals first | exact go _ _ | exact say _ _ | exact rootGrounds_keeps _ _ _ _ | exact tag_keeps _ _ _ _ _ _
    · exact Agree.bad _

theorem expr_unique {g} (h : g = exprRound g) : g = expr := by
  funext cx d scope a
  exact ((expr_agree (u := fun _ => g) (v := exprIn) (fun _ => h) (fun _ => rfl) cx d _ [] scope a .nil (by simp) (by simp)).weaken (I' := Any _) (fun _ _ => by simp [Reached]) fun _ h => h).ext

theorem expr_text : expr = exprRound expr := by
  funext cx d scope a
  have h : exprIn (d.sites.length + 1) cx d = expr cx d := by
    funext scope a
    exact ((expr_agree (u := exprIn) (v := fun n => exprIn (n + 1)) (fun _ => rfl) (fun _ => rfl) cx d _ [] scope a .nil (by simp) (by simp)).weaken (I' := Any _) (fun _ _ => by simp [Reached]) fun _ h => h).ext
  show exprRound (exprIn (d.sites.length + 1)) cx d scope a = _
  unfold exprRound
  rw [h]

/-! ## `readValue`, `readItems`, `readMembers` -/

/-- Both do the same, and what is left is no longer than `k`. -/
def Ends (k : Nat) (x y : Reads α) : Prop := x = y ∧ ∀ a rest, y = .ok (a, rest) → rest.length ≤ k

theorem Ends.bind {k l : Nat} {x y : Reads α} {f g : α × List Char → Reads β} (h : Ends k x y) (go : ∀ a rest, rest.length ≤ k → Ends l (f (a, rest)) (g (a, rest))) :
    Ends l (Except.bind x f) (Except.bind y g) := by
  obtain ⟨rfl, h⟩ := h
  cases x with
  | error => exact ⟨rfl, fun _ _ h => by cases h⟩
  | ok p => exact go p.1 p.2 (h _ _ rfl)

theorem Ends.error {k : Nat} (e : String) : Ends k (.error e : Reads α) (.error e) := ⟨rfl, fun _ _ h => by cases h⟩
theorem Ends.ok {k : Nat} (a : α) {rest : List Char} (h : rest.length ≤ k) : Ends k (.ok (a, rest)) (.ok (a, rest)) := ⟨rfl, fun _ _ e => by cases e; exact h⟩
theorem Ends.mono {k l : Nat} {x y : Reads α} (h : Ends k x y) (le : k ≤ l) : Ends l x y := ⟨h.1, fun a r e => Nat.le_trans (h.2 a r e) le⟩

theorem skip_length (cs : List Char) : (skip cs).length ≤ cs.length := by
  induction cs with
  | nil => exact Nat.le_refl _
  | cons c cs ih => unfold skip; split <;> simp; omega

theorem readString_ends (acc cs : List Char) : Ends cs.length (readString acc cs) (readString acc cs) := by
  induction cs generalizing acc with
  | nil => exact Ends.error _
  | cons c cs ih =>
    unfold readString
    split
    · rename_i e; cases e; exact Ends.ok _ (by simp)
    · exact Ends.error _
    · rename_i e; cases e
      split
      · exact Ends.error _
      · exact (ih _).mono (by simp)
    · exact Ends.error _

/-- A round of `readValue` calls the others only on fewer letters. -/
theorem value_round {i i' m m'} (room : Nat) (cs : List Char) (hi : ∀ room acc c, c.length < cs.length → Ends c.length (i room acc c) (i' room acc c))
    (hm : ∀ room acc c, c.length < cs.length → Ends c.length (m room acc c) (m' room acc c)) :
    Ends cs.length (Round.readValue i m room cs) (Round.readValue i' m' room cs) := by
  unfold Round.readValue
  have hs := skip_length cs
  split
  · rename_i e; rw [e] at hs; simp at hs; exact Ends.ok _ (by omega)
  · rename_i e; rw [e] at hs; simp at hs
    exact Ends.bind (readString_ends _ _) fun _ _ h => Ends.ok _ (by omega)
  · rename_i cs' e; rw [e] at hs; simp at hs
    have ht := skip_length cs'
    split
    · exact Ends.error _
    · split
      · rename_i e; rw [e] at ht; simp at ht; exact Ends.ok _ (by omega)
      · exact (hi _ _ _ (by omega)).mono (by omega)
  · rename_i cs' e; rw [e] at hs; simp at hs
    have ht := skip_length cs'
    split
    · exact Ends.error _
    · split
      · rename_i e; rw [e] at ht; simp at ht; exact Ends.ok _ (by omega)
      · exact (hm _ _ _ (by omega)).mono (by omega)
  · rename_i c cs' _ _ _ _ e; rw [e] at hs
    dsimp only
    split
    · exact Ends.error _
    · exact Ends.ok _ (by rw [List.length_drop]; omega)
  · exact Ends.error _

/-- A round of `readItems` calls `readValue` on the same letters and itself on fewer. -/
theorem items_round {u u' i i'} (room : Nat) (acc : List J) (cs : List Char) (hu : Ends cs.length (u room cs) (u' room cs))
    (hi : ∀ room acc c, c.length < cs.length → Ends c.length (i room acc c) (i' room acc c)) :
    Ends cs.length (Round.readItems u i room acc cs) (Round.readItems u' i' room acc cs) := by
  unfold Round.readItems
  refine Ends.bind hu fun a rest hr => ?_
  have hs := skip_length rest
  dsimp only
  split
  · rename_i e; rw [e] at hs; simp at hs; exact (hi _ _ _ (by omega)).mono (by omega)
  · rename_i e; rw [e] at hs; simp at hs; exact Ends.ok _ (by omega)
  · exact Ends.error _

theorem members_round {u u' m m'} (room : Nat) (acc : List (String × J)) (cs : List Char) (hu : ∀ c, c.length < cs.length → Ends c.length (u room c) (u' room c))
    (hm : ∀ room acc c, c.length < cs.length → Ends c.length (m room acc c) (m' room acc c)) :
    Ends cs.length (Round.readMembers u m room acc cs) (Round.readMembers u' m' room acc cs) := by
  unfold Round.readMembers
  have hs := skip_length cs
  split
  · rename_i e; rw [e] at hs; simp at hs
    refine Ends.bind (readString_ends _ _) fun k rest hr => ?_
    have hs := skip_length rest
    dsimp only
    split
    · exact Ends.error _
    · split
      · rename_i e; rw [e] at hs; simp at hs
        refine Ends.bind (hu _ (by omega)) fun a rest hr => ?_
        have hs := skip_length rest
        dsimp only
        split
        · rename_i e; rw [e] at hs; simp at hs; exact (hm _ _ _ (by omega)).mono (by omega)
        · rename_i e; rw [e] at hs; simp at hs; exact Ends.ok _ (by omega)
        · exact Ends.error _
      · exact Ends.error _
  · exact Ends.error _

/-- Three functions of which each is a round of the others. -/
structure Rounds3 (u : Nat → Nat → List Char → Reads J) (i : Nat → Nat → List J → List Char → Reads J) (m : Nat → Nat → List (String × J) → List Char → Reads J) : Prop where
  value : ∀ n, u (n + 1) = Round.readValue (i n) (m n)
  items : ∀ n, i (n + 1) = Round.readItems (u n) (i n)
  members : ∀ n, m (n + 1) = Round.readMembers (u n) (m n)

theorem read_agree {u i m u' i' m'} (h : Rounds3 u i m) (h' : Rounds3 u' i' m') (n : Nat) :
    (∀ room cs, 2 * cs.length + 1 ≤ n → Ends cs.length (u n room cs) (u' n room cs)) ∧
    (∀ room acc cs, 2 * cs.length + 2 ≤ n → Ends cs.length (i n room acc cs) (i' n room acc cs)) ∧
    (∀ room acc cs, 2 * cs.length + 2 ≤ n → Ends cs.length (m n room acc cs) (m' n room acc cs)) := by
  induction n with
  | zero => exact ⟨fun _ _ h => by omega, fun _ _ _ h => by omega, fun _ _ _ h => by omega⟩
  | succ n ih =>
    obtain ⟨iv, ii, im⟩ := ih
    refine ⟨fun room cs hn => ?_, fun room acc cs hn => ?_, fun room acc cs hn => ?_⟩
    · rw [h.value, h'.value]
      exact value_round _ _ (fun _ _ _ _ => ii _ _ _ (by omega)) fun _ _ _ _ => im _ _ _ (by omega)
    · rw [h.items, h'.items]
      exact items_round _ _ _ (iv _ _ (by omega)) fun _ _ _ _ => ii _ _ _ (by omega)
    · rw [h.members, h'.members]
      exact members_round _ _ _ (fun _ _ => iv _ _ (by omega)) fun _ _ _ _ => im _ _ _ (by omega)

theorem rounds3 : Rounds3 readValueIn readItemsIn readMembersIn := ⟨fun _ => rfl, fun _ => rfl, fun _ => rfl⟩

/-- THEOREM. Three functions that do what the three texts say are these three. -/
theorem read_unique {g i m} (hg : g = Round.readValue i m) (hi : i = Round.readItems g i) (hm : m = Round.readMembers g m) :
    g = readValue ∧ i = readItems ∧ m = readMembers := by
  have h := fun n => read_agree (u := fun _ => g) (i := fun _ => i) (m := fun _ => m) ⟨fun _ => hg, fun _ => hi, fun _ => hm⟩ rounds3 n
  exact ⟨by funext room cs; exact ((h _).1 room cs (by omega)).1, by funext room acc cs; exact ((h _).2.1 room acc cs (by omega)).1,
    by funext room acc cs; exact ((h _).2.2 room acc cs (by omega)).1⟩

/-- Any number of rounds that is enough gives the same. -/
theorem read_enough (n : Nat) :
    (∀ room cs, 2 * cs.length + 1 ≤ n → Ends cs.length (readValue room cs) (readValueIn n room cs)) ∧
    (∀ room acc cs, 2 * cs.length + 2 ≤ n → Ends cs.length (readItems room acc cs) (readItemsIn n room acc cs)) ∧
    (∀ room acc cs, 2 * cs.length + 2 ≤ n → Ends cs.length (readMembers room acc cs) (readMembersIn n room acc cs)) := by
  have more := fun k n => read_agree (u := fun n => readValueIn (n + k)) (i := fun n => readItemsIn (n + k)) (m := fun n => readMembersIn (n + k))
    ⟨fun n => by rw [Nat.add_right_comm]; rfl, fun n => by rw [Nat.add_right_comm]; rfl, fun n => by rw [Nat.add_right_comm]; rfl⟩ rounds3 n
  refine ⟨fun room cs h => ?_, fun room acc cs h => ?_, fun room acc cs h => ?_⟩
  · have a := (more 3 (2 * cs.length + 1)).1 room cs (Nat.le_refl _)
    have b := (more (n - (2 * cs.length + 1)) (2 * cs.length + 1)).1 room cs (Nat.le_refl _)
    rw [Nat.add_sub_cancel' h] at b
    exact ⟨a.1.trans b.1.symm, b.1 ▸ b.2⟩
  · have a := (more 2 (2 * cs.length + 2)).2.1 room acc cs (Nat.le_refl _)
    have b := (more (n - (2 * cs.length + 2)) (2 * cs.length + 2)).2.1 room acc cs (Nat.le_refl _)
    rw [Nat.add_sub_cancel' h] at b
    exact ⟨a.1.trans b.1.symm, b.1 ▸ b.2⟩
  · have a := (more 2 (2 * cs.length + 2)).2.2 room acc cs (Nat.le_refl _)
    have b := (more (n - (2 * cs.length + 2)) (2 * cs.length + 2)).2.2 room acc cs (Nat.le_refl _)
    rw [Nat.add_sub_cancel' h] at b
    exact ⟨a.1.trans b.1.symm, b.1 ▸ b.2⟩

/-- THEOREM. The three do what their texts say; no round is missing. -/
theorem read_text : readValue = Round.readValue readItems readMembers ∧ readItems = Round.readItems readValue readItems ∧
    readMembers = Round.readMembers readValue readMembers := by
  refine ⟨?_, ?_, ?_⟩
  · funext room cs
    exact (value_round (i := readItems) (m := readMembers) (i' := readItemsIn (2 * cs.length + 3)) (m' := readMembersIn (2 * cs.length + 3)) room cs
      (fun _ _ _ _ => (read_enough _).2.1 _ _ _ (by omega)) fun _ _ _ _ => (read_enough _).2.2 _ _ _ (by omega)).1.symm
  · funext room acc cs
    exact (items_round (u := readValue) (i := readItems) (u' := readValueIn (2 * cs.length + 3)) (i' := readItemsIn (2 * cs.length + 3)) room acc cs
      ((read_enough _).1 _ _ (by omega)) fun _ _ _ _ => (read_enough _).2.1 _ _ _ (by omega)).1.symm
  · funext room acc cs
    exact (members_round (u := readValue) (m := readMembers) (u' := readValueIn (2 * cs.length + 3)) (m' := readMembersIn (2 * cs.length + 3)) room acc cs
      (fun _ _ => (read_enough _).1 _ _ (by omega)) fun _ _ _ _ => (read_enough _).2.2 _ _ _ (by omega)).1.symm

end LoomE4.Decode
