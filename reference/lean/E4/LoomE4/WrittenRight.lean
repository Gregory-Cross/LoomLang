import LoomE4.WrittenText
/-
A start that the reader hands over, with no ground against it, is a start that the file writes (`right`).
-/
namespace LoomE4.Written
open Decode

theorem has_obj {l : List (String × J)} {k : String} {v : J} : Has (.obj l) k v ↔ l.lookup k = some v :=
  ⟨fun ⟨_, e, h⟩ => by cases e; exact h, fun h => ⟨l, rfl, h⟩⟩

/-! ## Grounds only grow -/

abbrev Dirty (s : St) : Prop := s.grounds ≠ []
/-- A ground that is there stays there. -/
abbrev Grows {α} (m : M α) : Prop := Agree Dirty Dirty m m

theorem Grows.ground (c : String) : Grows (ground c) := Agree.modify _ fun _ _ => by simp [Dirty]
theorem Grows.look {α} {f : St → M α} (h : ∀ s, Grows (f s)) : Grows (MonadState.get >>= f) :=
  Agree.look fun s hs => Agree.weaken (h s) (fun _ e => e ▸ hs) fun _ h => h
theorem Grows.modify (g : St → St) (h : ∀ s, (g s).grounds = s.grounds) : Grows (_root_.modify g) :=
  Agree.modify _ fun s hs => by simpa [Dirty, h] using hs

/-- Goes through a text and leaves what isn't known to grow. -/
macro "grow" : tactic => `(tactic| repeat' first
  | assumption
  | with_reducible exact Agree.badBind _
  | with_reducible exact Agree.bad _
  | with_reducible exact Agree.pure _
  | with_reducible exact Agree.lift _
  | with_reducible exact Grows.ground _
  | with_reducible exact Grows.modify _ fun _ => rfl
  | with_reducible refine Grows.look fun _ => ?_
  | with_reducible refine Agree.mapM _ fun _ _ => ?_
  | with_reducible refine Agree.forM _ fun _ _ => ?_
  | with_reducible refine Agree.forIn _ _ fun _ _ _ => ?_
  | with_reducible refine Agree.map _ ?_
  | with_reducible refine Agree.seq ?_ fun _ => ?_
  | split)

theorem rootGrounds_grows (n : Nat) : ∀ cx r, Grows (rootGroundsIn n cx r) := by
  induction n with
  | zero => exact fun _ _ => Agree.bad _
  | succ n ih =>
    intro cx r
    show Grows (Round.rootGrounds (rootGroundsIn n) cx r)
    unfold Round.rootGrounds
    dsimp only
    grow
    all_goals exact ih _ _

theorem tag_grows (cx : Ctx) (name : String) (j : Nat) (a b : String) : Grows (tag cx name j a b) := by
  unfold tag; dsimp only; grow

theorem expr_grows (n : Nat) : ∀ cx d scope t, Grows (exprIn n cx d scope t) := by
  induction n with
  | zero => exact fun _ _ _ _ => Agree.bad _
  | succ n ih =>
    intro cx d scope t
    show Grows (exprRound (exprIn n) cx d scope t)
    unfold exprRound
    dsimp only
    grow
    all_goals first | exact ih _ _ _ _ | exact rootGrounds_grows _ _ _ | exact tag_grows _ _ _ _ _

theorem pattern_grows (n : Nat) : ∀ cx t, Grows (patternIn n cx t) := by
  induction n with
  | zero => exact fun _ _ => Agree.bad _
  | succ n ih =>
    intro cx t
    show Grows (Round.pattern (patternIn n) cx t)
    unfold Round.pattern
    dsimp only
    grow
    all_goals first | exact ih _ _ | exact tag_grows _ _ _ _ _

theorem rule_grows (cx : Ctx) (d : DefDoc) (i : Nat) (t : J) : Grows (rule cx d i t) := by
  unfold rule; dsimp only; grow
  all_goals first | exact pattern_grows _ _ _ | exact expr_grows _ _ _ _ _ | (rw [Std.Legacy.Range.forIn_eq_forIn_range']; grow)

theorem definition_grows (cx : Ctx) (d : DefDoc) : Grows (definition cx d) := by
  unfold definition; dsimp only; grow
  all_goals first | exact expr_grows _ _ _ _ _ | exact rule_grows _ _ _ _

/-! ## Readings that end without a ground -/

/-- What m hands over has Q, if no ground is there at the end. -/
def Clean {α} (m : M α) (Q : α → Prop) : Prop := ∀ s a t, m s = .ok (a, t) → t.grounds = [] → Q a

namespace Clean
variable {α β : Type} {m : M α} {f : α → M β} {P : α → Prop} {Q : β → Prop}

theorem bind (h : Clean m P) (g : ∀ a, Grows (f a)) (k : ∀ a, P a → Clean (f a) Q) : Clean (m >>= f) Q := by
  intro s b t e ht
  obtain ⟨⟨a, s'⟩, h1, h2⟩ := bind_ok (show (m s >>= fun p => f p.1 p.2) = .ok (b, t) from e)
  have hs : s'.grounds = [] := Classical.byContradiction fun hs => ((g a) s' hs).2 _ _ h2 ht
  exact k a (h _ _ _ h1 hs) _ _ _ h2 ht
theorem any : Clean m fun _ => True := fun _ _ _ _ _ => trivial
theorem pure {b : β} (h : Q b) : Clean (Pure.pure b) Q := fun _ _ _ e _ => by cases e; exact h
theorem bad (w : String) : Clean (liftM (bad w : R β)) Q := fun _ _ _ e _ => nomatch e
theorem lift (x : R α) : Clean (liftM x) fun a => x = .ok a := fun s a t e _ => by
  cases x with
  | error => cases e
  | ok b => cases e; rfl
/-- After a ground nothing is clean. -/
theorem ground (c : String) : Clean (Decode.ground c) fun _ => False := fun _ _ _ e ht => by cases e; cases ht
theorem look {f : St → M β} (h : ∀ s, Clean (f s) Q) : Clean (MonadState.get >>= f) Q := fun s b t e ht => h s s b t e ht
theorem imp {P' : α → Prop} (h : Clean m P) (i : ∀ a, P a → P' a) : Clean m P' := fun s a t e ht => i a (h s a t e ht)
theorem map {f : α → β} (h : Clean m fun a => Q (f a)) : Clean (f <$> m) Q := by
  rw [← bind_pure_comp]
  exact bind h (fun _ => Agree.pure _) fun _ => pure
/-- A loop that never stops early has done every step. -/
theorem forIn {γ : Type} {f : γ → β → M (ForInStep β)} {P : γ → Prop} (l : List γ) (b : β) (g : ∀ a b, Grows (f a b))
    (h : ∀ a ∈ l, ∀ b, Clean (f a b) fun r => P a ∧ ∃ b', r = .yield b') : Clean (ForIn.forIn l b f) fun _ => ∀ a ∈ l, P a := by
  induction l generalizing b with
  | nil => intro _ _ _ _ _ a ha; cases ha
  | cons a l ih =>
    rw [List.forIn_cons]
    refine bind (h a (.head _) b) (fun r => by grow; exact g _ _) fun r hr => ?_
    obtain ⟨hp, b', rfl⟩ := hr
    exact (ih b' fun a m => h a (.tail _ m)).imp fun _ hl => List.forall_mem_cons.2 ⟨hp, hl⟩
end Clean

/-! ## Expressions -/

/-- What the reader has built from the document, and what the rules call names. -/
structure Fits (cx : Ctx) (N : Names) : Prop where
  choices : N.choices = cx.choices
  once : (cx.choices.map (·.name)).Nodup
  later : N.later = cx.later
  values : ∀ r x, cx.values.lookup r = some x → Stands N.pool r x
  definitions : ∀ g, cx.defs.findIdx? (·.name == g) = N.definitions.findIdx? (·.1 == g)

theorem filter_once {l : List Choice} (h : (l.map (·.name)).Nodup) (name : String) : (l.filter (·.name == name)).length ≤ 1 := by
  induction l with
  | nil => simp
  | cons a l ih =>
    rw [List.map_cons, List.nodup_cons] at h
    rw [List.filter_cons]
    split
    · rename_i e
      have : l.filter (·.name == name) = [] := List.filter_eq_nil_iff.2 fun b hb e' => h.1 (List.mem_map.2 ⟨b, hb, by rw [beq_iff_eq.1 e, beq_iff_eq.1 e']⟩)
      simp [this]
    · exact ih h.2

/-- A name that is declared stands for one choice. -/
theorem resolve_right {cx N} (fit : Fits cx N) (name : String) :
    cx.resolve name = none ∨ ∃ c, cx.resolve name = some (some c) ∧ N.Choice name c := by
  have h := filter_once fit.once name
  unfold Ctx.resolve Names.Choice
  rw [fit.choices]
  cases e : cx.choices.filter (·.name == name) with
  | nil => exact .inl rfl
  | cons c l =>
    rw [e] at h
    cases l with
    | nil => exact .inr ⟨c, rfl, rfl⟩
    | cons => simp at h

theorem tag_right {cx N} (fit : Fits cx N) (name : String) (j : Nat) (a b : String) : Clean (tag cx name j a b) (N.Choice name) := by
  unfold tag
  rcases resolve_right fit name with h | ⟨c, h, hc⟩ <;> rw [h] <;> dsimp only
  · exact Clean.bind (Clean.ground _) (fun _ => by grow) fun _ h => h.elim
  · split
    · exact Clean.bind (Clean.ground _) (fun _ => by grow) fun _ h => h.elim
    · exact Clean.pure hc

/-- Closes "grounds only grow" for whatever the reader does after a step. -/
macro "grows" : tactic => `(tactic| (grow; all_goals first
  | exact expr_grows _ _ _ _ _ | exact rootGrounds_grows _ _ _ | exact tag_grows _ _ _ _ _ | exact pattern_grows _ _ _ | exact rule_grows _ _ _ _ | exact definition_grows _ _))

/-- The binder is in one place. -/
theorem binds {scope : List String} {b : String} {i : Nat} (h : (scope.zipIdx.filter (·.1 == b)).map (·.2) = [i]) : Binds scope b i := by
  intro k
  have : k ∈ (scope.zipIdx.filter (·.1 == b)).map (·.2) ↔ scope[k]? = some b := by
    simp only [List.mem_map, List.mem_filter, beq_iff_eq, Prod.exists, List.mk_mem_zipIdx_iff_getElem?]
    constructor
    · rintro ⟨a, j, ⟨h1, rfl⟩, rfl⟩; exact h1
    · intro h; exact ⟨b, k, ⟨h, rfl⟩, rfl⟩
  rw [← this, h]; simp

section
variable {cx : Ctx} {N : Names} {f : String} {sites : J}

theorem all_right {g : J → M Expr} {scope} (gg : ∀ t, Grows (g t)) (h : ∀ t, Clean (g t) (Says N f sites scope t)) (ts : List J) :
    Clean (ts.mapM g) (SaysAll N f sites scope ts) := by
  induction ts with
  | nil => rw [List.mapM_nil]; exact Clean.pure .nil
  | cons t ts ih =>
    rw [List.mapM_cons]
    exact Clean.bind (h t) (fun _ => by grow; exact gg _) fun e he => Clean.bind ih (fun _ => by grow) fun es hes => Clean.pure (.cons he hes)

theorem arms_right {g : J × Nat → M (Nat × Expr)} {scope own} (gg : ∀ p, Grows (g p))
    (h : ∀ t i, Clean (g (t, i)) fun r => ∃ b, t = .arr [.num r.1, b] ∧ Says N f sites (s!"{own}.b{i}" :: scope) b r.2) (ts : List J) :
    ∀ i, Clean ((ts.zipIdx i).mapM g) (SaysArms N f sites scope own i ts) := by
  induction ts with
  | nil => intro i; rw [List.zipIdx_nil, List.mapM_nil]; exact Clean.pure .nil
  | cons t ts ih =>
    intro i
    rw [List.zipIdx_cons, List.mapM_cons]
    refine Clean.bind (h t i) (fun _ => by grow; exact gg _) fun e he => Clean.bind (ih _) (fun _ => by grow) fun es hes => Clean.pure ?_
    obtain ⟨b, rfl, hb⟩ := he
    exact .cons hb hes
end

theorem expr_right {cx N} (fit : Fits cx N) (d : DefDoc) (n : Nat) :
    ∀ scope t, Clean (exprIn n cx d scope t) (Says N d.name (.obj d.sites) scope t) := by
  induction n with
  | zero => exact fun _ _ => Clean.bad _
  | succ n ih =>
    intro scope t
    show Clean (exprRound (exprIn n) cx d scope t) _
    unfold exprRound
    refine Clean.bind (Clean.lift _) (fun _ => by dsimp only; grows) fun o ho => ?_
    have ht : t = .str o := by cases t <;> cases ho; rfl
    subst ht
    dsimp only
    split
    · rename_i node hn
      refine Clean.look fun s => ?_
      split
      · intro _ _ _ e _; cases e
      · refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
        have hn := has_obj.2 hn
        split
        · split
          · rename_i hb; exact Clean.pure (.loc hn (binds hb))
          · exact Clean.bad _
          · exact Clean.bad _
        · split
          · rename_i hx
            exact Clean.bind Clean.any (fun _ => by grow) fun _ _ => Clean.pure (.lit hn (fit.values _ _ hx))
          · exact Clean.bad _
        · exact Clean.bind (ih _ _) (fun _ => by grows) fun _ ha => Clean.bind (ih _ _) (fun _ => by grow) fun _ hb => Clean.pure (.letIn hn ha hb)
        · split
          · rename_i hi
            rw [fit.definitions] at hi
            split
            · intro _ _ _ e _; cases e
            · exact Clean.bind (all_right (fun _ => expr_grows _ _ _ _ _) (ih _) _) (fun _ => by grow) fun _ hs => Clean.pure (.call hn hi hs)
          · exact Clean.bad _
        · exact Clean.bind (all_right (fun _ => expr_grows _ _ _ _ _) (ih _) _) (fun _ => by grow) fun _ hs => Clean.pure (.tup hn hs)
        · exact Clean.bind (tag_right fit _ _ _ _) (fun _ => by grows) fun _ hc => Clean.bind (ih _ _) (fun _ => by grow) fun _ ha => Clean.pure (.cas hn hc ha)
        · rename_i name arms els _
          split
          · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
          refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
          rcases resolve_right fit name with h | ⟨c, h, hc⟩ <;> rw [h] <;> dsimp only
          · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
          refine Clean.bind Clean.any (fun _ => by grows) fun _ _ => ?_
          split
          · exact Clean.bind (Clean.ground _) (fun _ => by grows) fun _ h => h.elim
          refine Clean.bind (P := (· = c)) (Clean.pure rfl) (fun _ => by grows) fun _ e => ?_
          subst e
          refine Clean.bind (ih _ _) (fun _ => by grows) fun _ ha => ?_
          refine Clean.bind (arms_right (N := N) (f := d.name) (sites := .obj d.sites) (scope := scope) (own := s!"{d.name}.{o}") (fun _ => by grows) (fun t i => ?_) _ 0) (fun _ => by grows) fun _ hs => ?_
          · split
            · rename_i e; cases e
              exact Clean.bind (ih _ _) (fun _ => by grow) fun _ hb => Clean.pure ⟨_, rfl, hb⟩
            · exact Clean.bad _
          · split
            · rename_i he
              rw [beq_iff_eq] at he; subst he
              exact Clean.bind (P := (· = none)) (Clean.pure rfl) (fun _ => by grow) fun _ e => by subst e; exact Clean.pure (.caseOf hn hc ha hs)
            · refine Clean.bind (P := fun r => ∃ e, r = some e ∧ Says N d.name (.obj d.sites) scope els e) (Clean.map ((ih _ _).imp fun _ h => ⟨_, rfl, h⟩)) (fun _ => by grow) fun _ he => ?_
              obtain ⟨_, rfl, he⟩ := he
              exact Clean.pure (.caseElse hn hc ha hs he)
        · rename_i name l r _
          split
          · rename_i op hop
            refine Clean.bind (ih _ _) (fun _ => by grows) fun _ ha => ?_
            have hop : (operations ++ if N.later then laterOperations else []).lookup name = some op := by
              rw [fit.later, ← hop]; unfold operations laterOperations; cases cx.later <;> rfl
            split
            · rename_i e
              rw [beq_iff_eq] at e; subst e
              exact Clean.bind (P := (· = _)) (Clean.pure rfl) (fun _ => by grow) fun _ e => by subst e; exact Clean.pure (.prim hn hop ha ha)
            · exact Clean.bind (ih _ _) (fun _ => by grow) fun _ hb => Clean.pure (.prim hn hop ha hb)
          · exact Clean.bad _
        · exact Clean.bind (ih _ _) (fun _ => by grow) fun _ ha => Clean.pure (.len hn ha)
        · exact Clean.bind (ih _ _) (fun _ => by grows) fun _ ha => Clean.bind (ih _ _) (fun _ => by grow) fun _ hb => Clean.pure (.get hn ha hb)
        · exact Clean.bad _
    · exact Clean.bad _

end LoomE4.Written
