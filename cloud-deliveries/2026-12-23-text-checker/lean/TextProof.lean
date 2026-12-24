import LoomE3.Text
/-
The proof: the relation between a state of the evaluator and a state of the text (`R`, RELATION.md), and that each step of
the evaluator is met by steps of the text that lead back into it.
-/
namespace LoomE3.Text

variable {ap : AP} {P : Program} {D : Nat} {σ : Schedule}

/-! ## Frames -/

@[simp] theorem Mem.set_same {μ : Mem} {c v} : μ.set c v c = v := by simp [Mem.set]
theorem Mem.set_ne {μ : Mem} {c v x} (h : x ≠ c) : μ.set c v x = μ x := by simp [Mem.set, h]

/-- Exactly the cells of F are full. -/
def Holds (μ : Mem) (F : List Nat) : Prop := ∀ c, μ c ≠ none ↔ c ∈ F
/-- Cell by cell the values stand there. -/
inductive Full (μ : Mem) : List Nat → List Value → Prop where
  | nil : Full μ [] []
  | cons {c v cs vs} : μ c = some v → Full μ cs vs → Full μ (c :: cs) (v :: vs)
/-- The binders in scope: each value is in its cell. -/
def EnvOK (μ : Mem) (ρ : List Nat) (env : List Value) : Prop := Full μ ρ env

theorem Holds.none {μ F c} (h : Holds μ F) (hc : c ∉ F) : μ c = none := by
  cases hm : μ c with
  | none => rfl
  | some v => exact absurd ((h c).1 (by simp [hm])) hc

theorem Holds.set {μ F c v} (h : Holds μ F) : Holds (μ.set c (some v)) (c :: F) := by
  intro x
  by_cases hx : x = c
  · subst hx; simp
  · rw [Mem.set_ne hx, h x]; simp [hx]

theorem all_set {μ : Mem} {d w} (hd : μ d = none) : ∀ {cs : List Nat} {vs : List Value},
    Full μ cs vs → Full (μ.set d w) cs vs
  | _, _, .nil => .nil
  | _, _, .cons h t => .cons (by rw [Mem.set_ne (by rintro rfl; rw [hd] at h; cases h)]; exact h) (all_set hd t)

theorem all_get {μ : Mem} : ∀ {cs : List Nat} {vs : List Value} {i v},
    Full μ cs vs → vs[i]? = some v → i < cs.length ∧ μ (cs.getD i 0) = some v
  | _, _, 0, _, .cons h _, e => by simp at e; subst e; simp [h]
  | _, _, i + 1, _, .cons _ t, e => by
    have := all_get t (by simpa using e)
    simpa using this
  | _, _, _, _, .nil, e => by simp at e

theorem all_len {μ : Mem} : ∀ {cs : List Nat} {vs : List Value}, Full μ cs vs → cs.length = vs.length
  | _, _, .nil => rfl
  | _, _, .cons _ t => by simp [all_len t]

theorem all_mapM {μ : Mem} : ∀ {cs : List Nat} {vs : List Value}, Full μ cs vs → cs.mapM μ = some vs
  | _, _, .nil => rfl
  | _, _, .cons h t => by simp [List.mapM_cons, h, all_mapM t]

theorem all_snoc {μ : Mem} {c v} (h : μ c = some v) : ∀ {cs : List Nat} {vs : List Value},
    Full μ cs vs → Full μ (cs ++ [c]) (vs ++ [v])
  | _, _, .nil => .cons h .nil
  | _, _, .cons h' t => .cons h' (all_snoc h t)

theorem params_env (vs : List Value) : EnvOK (params vs) (List.range vs.length) vs := by
  have gen : ∀ (n : Nat) (ws : List Value), (∀ i, ws[i]? = vs[n + i]?) → Full (params vs) (List.range' n ws.length) ws := by
    intro n ws
    induction ws generalizing n with
    | nil => intro _; exact .nil
    | cons w ws ih =>
      intro h
      refine .cons (by simpa [params] using (h 0).symm) (ih (n + 1) fun i => ?_)
      have := h (i + 1); simp only [List.getElem?_cons_succ] at this; rw [this]; congr 1; omega
  have := gen 0 vs (by simp)
  rwa [← List.range_eq_range'] at this

theorem params_holds (vs : List Value) : Holds (params vs) (List.range vs.length) := by
  intro c; simp [params]

/-! ## The relation -/

/-- What follows when a value arrives in cell d: `k` waits in the evaluator, the lines `r` and the frames `ts` in the text. The memory is that before
the value arrives. -/
inductive Cont (ap : AP) : Nat → List Frame → List I → Mem → Nat → List TF → Prop where
  | retNil {f μ d b} : ap[f]? = some b → (∀ x, μ x ≠ none → x < b.1) → Cont ap f [] [.ret d] μ d []
  | retCons {f k μ d b w ts} : ap[f]? = some b → (∀ x, μ x ≠ none → x < b.1) → w.mem w.d = none →
      Cont ap w.cur k w.code w.mem w.d ts → Cont ap f k [.ret d] μ d (w :: ts)
  | release {f k r μ d ts x} : x ≠ d → μ x ≠ none → Cont ap f k r (μ.set x none) d ts → Cont ap f k (.release x :: r) μ d ts
  | letBody {f k r μ d ts env ρ F x} {b : A} {last} : Holds μ F → EnvOK μ ρ env → x ∉ F → x ≠ d → b.ok ap f last (x :: ρ) (x :: F) = true →
      (last = true → Cont ap f k [.ret 0] (fun _ => none) 0 ts) → Cont ap f k r μ b.dest ts →
      Cont ap f (.letBody env b.erase :: k) (.bind d x :: (b.lines (x :: ρ) ++ (.release x :: r))) μ d ts
  | child {f k r μ d ts env ρ F s o h done cs} {as : AL} {to last} : Holds μ (cs.reverse ++ F) → EnvOK μ ρ env → (∀ c ∈ ρ, c ∈ F) →
      Full μ cs done → cs.Nodup → (∀ c ∈ cs, c ∉ F) → d ∉ cs → d ∉ F →
      as.ok ap f ρ (d :: (cs.reverse ++ F)) = true → okFin ap f last ρ F (cs ++ d :: as.dests) o h = true → to ∉ F →
      (h = .value → to ∉ cs ++ d :: as.dests) →
      (last = true → Cont ap f k [.ret 0] (fun _ => none) 0 ts) → Cont ap f k r (μ.clear cs) to ts →
      Cont ap f (.child env s o done as.erase :: k) (as.lines ρ ++ (fin s ρ (cs ++ d :: as.dests) to o h ++ r)) μ d ts
  | arms {f k r μ d ts env ρ F c} {ars : AR} {els : AO} {to last} : Holds μ F → EnvOK μ ρ env → ars.ok ap f last ρ F d to = true → els.ok ap f last ρ F to = true →
      to ∉ F → to ≠ d → (last = true → Cont ap f k [.ret 0] (fun _ => none) 0 ts) → Cont ap f k r μ to ts →
      Cont ap f (.arms env c ars.erase els.erase :: k) (.select d c (ars.lines ρ) (els.lines ρ) to :: r) μ d ts

/-- The body of f stands in last place for k and ts. -/
abbrev Tail (ap : AP) (f : Nat) (k : List Frame) (ts : List TF) : Prop := Cont ap f k [.ret 0] (fun _ => none) 0 ts

/-- A state of the evaluator and a state of the text belong together. -/
inductive R (ap : AP) (P : Program) : Config → TC → Prop where
  | enter {v b t c} : ap[P.entry]? = some b → b.1 = 1 →
      R ap P ⟨.enter v, [], c, t⟩ ⟨P.entry, .entry P.entrySite v 0 :: code b, fun _ => none, [], c, t⟩
  | eval {f k r μ ts env ρ F} {a : A} {last b t} : Holds μ F → EnvOK μ ρ env → a.ok ap f last ρ F = true → (last = true → Tail ap f k ts) →
      Cont ap f k r μ a.dest ts → R ap P ⟨.eval env a.erase, k, b, t⟩ ⟨f, a.lines ρ ++ r, μ, ts, b, t⟩
  | obtain {f k r μ ts env ρ F s o h done cs} {as : AL} {to last b t} : Holds μ (cs.reverse ++ F) → EnvOK μ ρ env → (∀ c ∈ ρ, c ∈ F) →
      Full μ cs done → cs.Nodup → (∀ c ∈ cs, c ∉ F) →
      as.ok ap f ρ (cs.reverse ++ F) = true → okFin ap f last ρ F (cs ++ as.dests) o h = true → to ∉ F → (h = .value → to ∉ cs ++ as.dests) →
      (last = true → Tail ap f k ts) → Cont ap f k r (μ.clear cs) to ts →
      R ap P ⟨.obtain env s o done as.erase, k, b, t⟩ ⟨f, as.lines ρ ++ (fin s ρ (cs ++ as.dests) to o h ++ r), μ, ts, b, t⟩
  | transfer {g vs k ts a b t} : ap[g]? = some a → a.1 = vs.length → Tail ap g k ts →
      R ap P ⟨.transfer g vs, k, b, t⟩ ⟨g, code a, params vs, ts, b, t⟩
  | ret {f v k r μ d ts b t} : μ d = none → Cont ap f k r μ d ts → R ap P ⟨.ret v, k, b, t⟩ ⟨f, r, μ.set d (some v), ts, b, t⟩

/-- One step of the evaluator is met. -/
def Met (ap : AP) (P : Program) (D : Nat) (σ : Schedule) (e : Config) (c : TC) : Prop :=
  match step P σ e with
  | .go e' => ∃ c', TReach ap D σ c c' ∧ (R ap P e' c' ∨ tstep ap D σ c' = .guard)
  | .stop o => ∃ c', TReach ap D σ c c' ∧ tstep ap D σ c' = .stop o

theorem Met.before {e c c'} (h : tstep ap D σ c = .go c') (m : Met ap P D σ e c') : Met ap P D σ e c := by
  unfold Met at *
  split at m <;> obtain ⟨x, hx, m⟩ := m <;> exact ⟨x, .step h hx, m⟩

/-! ## Payment -/

/-- The evaluator's `pay` in terms of the text's. -/
theorem met_pay {s q ctl k b t} {c : TC} {go : Pair → List Event → TNext} (hb : c.bal = b) (ht : c.trace = t)
    (hs : tstep ap D σ c = payT σ s q c go)
    (hp : ∀ p u, (∃ c', go p u = .go c' ∧ R ap P ⟨ctl, k, p, u⟩ c') ∨ go p u = .guard)
    {e : Config} (he : step P σ e = pay σ s q ctl k b t) : Met ap P D σ e c := by
  subst hb; subst ht
  unfold Met; rw [he]
  have key : (∃ o, pay σ s q ctl k c.bal c.trace = .stop o ∧ pay σ s q (.ret .empty) [] c.bal c.trace = .stop o) ∨
      ∃ p u, pay σ s q ctl k c.bal c.trace = .go ⟨ctl, k, p, u⟩ ∧ pay σ s q (.ret .empty) [] c.bal c.trace = .go ⟨.ret .empty, [], p, u⟩ := by
    unfold pay
    simp only
    repeat' split
    all_goals first
      | exact .inl ⟨_, rfl, rfl⟩
      | exact .inr ⟨_, _, rfl, rfl⟩
  rcases key with ⟨o, h, h'⟩ | ⟨p, u, h, h'⟩
  · rw [h]; exact ⟨c, .refl _, by rw [hs]; simp [payT, h']⟩
  · rw [h]
    have hs' : tstep ap D σ c = go p u := by rw [hs]; simp [payT, h']
    rcases hp p u with ⟨c', hg, hr⟩ | hg
    · exact ⟨c', .step (hs'.trans hg) (.refl _), .inl hr⟩
    · exact ⟨c, .refl _, .inr (hs'.trans hg)⟩

/-! ## Small facts -/

theorem ok_dest {f last ρ F} {a : A} (h : a.ok ap f last ρ F = true) : a.dest ∉ F := by
  cases a <;> simp_all [A.ok, A.dest]

theorem env_sub {μ ρ env F} (h : Holds μ F) (he : EnvOK μ ρ env) : ∀ c ∈ ρ, c ∈ F := by
  induction he with
  | nil => simp
  | cons h' _ ih =>
    intro c hc
    rcases List.mem_cons.1 hc with rfl | hc
    · exact (h _).1 (by simp [h'])
    · exact ih c hc

theorem two {α} : ∀ {l : List α}, l.length = 2 → ∃ a b, l = [a, b]
  | [a, b], _ => ⟨a, b, rfl⟩

theorem plan_node {env s o es k} (h : wfOp o es.length = true) : plan P (.eval env (eraseNode s o es)) k = .move (.obtain env s o [] es) k := by
  cases o <;> simp only [wfOp] at h
  · rfl
  · rfl
  all_goals
    simp only [beq_iff_eq] at h
    first
      | (obtain ⟨a, rfl⟩ := List.length_eq_one_iff.1 h; rfl)
      | (obtain ⟨a, b, rfl⟩ := two h; rfl)

theorem event_value {o : Op} {vs : List Value} (h : wfOp o vs.length = true) (hc : ∀ g, o ≠ .call g) : ∃ q v, o.event vs = some (q, .ret v) := by
  cases o <;> simp only [wfOp] at h
  · exact absurd rfl (hc _)
  · exact ⟨_, _, rfl⟩
  all_goals
    simp only [beq_iff_eq] at h
    first
      | (obtain ⟨a, rfl⟩ := List.length_eq_one_iff.1 h; exact ⟨_, _, rfl⟩)
      | (obtain ⟨a, b, rfl⟩ := two h; exact ⟨_, _, rfl⟩)

theorem erase_len : ∀ as : AL, as.erase.length = as.dests.length
  | .nil => rfl
  | .cons _ as => by simp [AL.erase, AL.dests, erase_len as]

theorem okFin_wf {f last ρ F cs o h} (hk : okFin ap f last ρ F cs o h = true) : wfOp o cs.length = true := by
  cases o <;> cases h <;> simp_all [okFin, wfOp]

theorem clear_nil {μ : Mem} : μ.clear [] = μ := by funext x; simp [Mem.clear]

theorem set_none {μ : Mem} {d v} (h : μ d = none) : (μ.set d v).set d none = μ := by
  funext x; by_cases hx : x = d
  · subst hx; simp [h]
  · simp [Mem.set, hx]

theorem set_swap {μ : Mem} {c d v w} (h : c ≠ d) : (μ.set c v).set d w = (μ.set d w).set c v := by
  funext x; simp only [Mem.set]; split <;> split <;> simp_all

/-- The operands go one after the other. -/
theorem cont_releases {f k r d ts} : ∀ {cs : List Nat} {μ : Mem}, cs.Nodup → d ∉ cs → (∀ c ∈ cs, μ c ≠ none) →
    Cont ap f k r (μ.clear cs) d ts → Cont ap f k (cs.map .release ++ r) μ d ts
  | [], μ, _, _, _, h => by simpa [clear_nil] using h
  | c :: cs, μ, hn, hd, hf, h => by
    simp only [List.nodup_cons, List.mem_cons, not_or] at hn hd
    refine .release (Ne.symm hd.1) (hf c (by simp)) (cont_releases hn.2 hd.2 (fun x hx => ?_) ?_)
    · rw [Mem.set_ne (by rintro rfl; exact hn.1 hx)]; exact hf x (by simp [hx])
    · have : (μ.set c none).clear cs = μ.clear (c :: cs) := by
        funext x; simp only [Mem.clear, Mem.set, List.mem_cons]
        by_cases h1 : x ∈ cs <;> by_cases h2 : x = c <;> simp [h1, h2]
      rwa [this]

theorem clear_reverse {μ : Mem} {cs} : μ.clear cs.reverse = μ.clear cs := by funext x; simp [Mem.clear]

theorem find_arm {f last ρ F d to j} : ∀ {ars : AR} {e}, ars.ok ap f last ρ F d to = true → findArm j ars.erase = some e →
    ∃ (x : Nat) (a : A), a.erase = e ∧ findT j (ars.lines ρ) = some (x, a.lines (x :: ρ) ++ [.release x]) ∧ x ∉ F ∧ x ≠ d ∧ x ≠ to ∧ a.dest = to ∧
      a.ok ap f last (x :: ρ) (x :: F) = true
  | .nil, _, _, h => by simp [AR.erase, findArm] at h
  | .cons i x a rest, e, hk, h => by
    simp only [AR.ok, Bool.and_eq_true, bne_iff_ne, beq_iff_eq, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
    simp only [AR.erase, findArm] at h
    simp only [AR.lines, findT]
    split at h
    · rename_i hi; cases h
      exact ⟨x, a, rfl, by simp [hi], hk.1.1.1.1.1, hk.1.1.1.1.2, hk.1.1.1.2, hk.1.1.2, hk.1.2⟩
    · rename_i hi; simp only [hi, if_false]; exact find_arm hk.2 h

theorem find_none {ρ j} : ∀ {ars : AR}, findArm j ars.erase = none → findT j (ars.lines ρ) = none
  | .nil, _ => rfl
  | .cons i x a rest, h => by
    simp only [AR.erase, findArm] at h
    simp only [AR.lines, findT]
    split at h
    · cases h
    · rename_i hi; simp only [hi, if_false]; exact find_none h

/-! ## A value arrives -/

theorem met_ret {f k r μ d ts} (h : Cont ap f k r μ d ts) : ∀ {v b t}, μ d = none →
    Met ap P D σ ⟨.ret v, k, b, t⟩ ⟨f, r, μ.set d (some v), ts, b, t⟩ := by
  induction h with
  | @retNil f μ d a ha hx =>
    intro v b t hd
    refine ⟨_, .refl _, ?_⟩
    have : ∀ x, x ≠ d → (μ.set d (some v)) x ≠ none → x < a.1 := fun x h h' => hx x (by rwa [Mem.set_ne h] at h')
    simp only [tstep, Mem.set_same, ha]
    rw [if_pos this]
  | @retCons f k μ d a w ts ha hx hw _ ih =>
    intro v b t hd
    have : ∀ x, x ≠ d → (μ.set d (some v)) x ≠ none → x < a.1 := fun x h h' => hx x (by rwa [Mem.set_ne h] at h')
    refine Met.before ?_ (ih hw)
    simp only [tstep, Mem.set_same, ha]
    rw [if_pos this, if_pos hw]
  | @release f k r μ d ts x hx hf _ ih =>
    intro v b t hd
    refine Met.before (c' := ⟨f, r, (μ.set x none).set d (some v), ts, b, t⟩) ?_ (ih ?_)
    · have : (μ.set d (some v)) x ≠ none := by rwa [Mem.set_ne hx]
      simp only [tstep, if_neg this]; rw [set_swap (Ne.symm hx)]
    · rw [Mem.set_ne (Ne.symm hx)]; exact hd
  | @letBody f k r μ d ts env ρ F x a last hh he hx hxd hk hl hc _ _ =>
    intro v b t hd
    have hμx : μ x = none := hh.none hx
    refine ⟨⟨f, a.lines (x :: ρ) ++ (.release x :: r), μ.set x (some v), ts, b, t⟩, .step ?_ (.refl _), .inl ?_⟩
    · have h1 : (μ.set d (some v)) x = none := by rw [Mem.set_ne hxd]; exact hμx
      simp only [tstep, Mem.set_same, h1]
      rw [set_swap (Ne.symm hxd), set_none (by rw [Mem.set_ne (Ne.symm hxd)]; exact hd)]
    · refine .eval hh.set (.cons (by simp) (all_set hμx he)) hk hl ?_
      have hdest := ok_dest hk
      simp only [List.mem_cons, not_or] at hdest
      exact .release (Ne.symm hdest.1) (by simp) (by rwa [set_none hμx])
  | @child f k r μ d ts env ρ F s o h done cs as to last hh he hρ hv hn hdis hdc hdF hk hfin hto hto' hl hc _ _ =>
    intro v b t hd
    refine ⟨_, .refl _, .inl ?_⟩
    have e1 : cs ++ d :: as.dests = (cs ++ [d]) ++ as.dests := by simp
    have e2 : d :: (cs.reverse ++ F) = (cs ++ [d]).reverse ++ F := by simp
    rw [e1]
    refine .obtain (F := F) (last := last) (by rw [← e2]; exact hh.set) (all_set hd he) hρ (all_snoc (by simp) (all_set hd hv)) ?_ ?_ (by rwa [← e2]) (by rwa [← e1]) hto
      (by rwa [← e1]) hl ?_
    · simp only [List.nodup_append, hn, true_and, List.mem_singleton]
      exact ⟨by simp, by rintro a ha _ rfl rfl; exact hdc ha⟩
    · intro c hc'; simp only [List.mem_append, List.mem_singleton] at hc'
      rcases hc' with h | rfl
      · exact hdis c h
      · exact hdF
    · have : (μ.set d (some v)).clear (cs ++ [d]) = μ.clear cs := by
        funext x; simp only [Mem.clear, Mem.set, List.mem_append, List.mem_singleton]
        by_cases h1 : x ∈ cs <;> by_cases h2 : x = d <;> simp [h1, h2, hd]
      rwa [this]
  | @arms f k r μ d ts env ρ F c ars els to last hh he ha hel hto htd hl hc _ _ =>
    intro v b t hd
    have hto0 : (μ.set d (some v)) to = none := by rw [Mem.set_ne htd]; exact hh.none hto
    have outside : analyse env c ars.erase els.erase v = some (.ret .none) →
        tstep ap D σ ⟨f, .select d c (ars.lines ρ) (els.lines ρ) to :: r, μ.set d (some v), ts, b, t⟩ =
          .go ⟨f, r, μ.set to (some .none), ts, b, t⟩ → Met ap P D σ ⟨.ret v, .arms env c ars.erase els.erase :: k, b, t⟩
            ⟨f, .select d c (ars.lines ρ) (els.lines ρ) to :: r, μ.set d (some v), ts, b, t⟩ := by
      intro h1 h2
      unfold Met; simp only [step, plan, h1]
      exact ⟨_, .step h2 (.refl _), .inl (.ret (hh.none hto) hc)⟩
    have fix : ((μ.set d (some v)).set to (some Value.none)).set d none = μ.set to (some .none) := by
      rw [set_swap htd.symm, set_none (by rw [Mem.set_ne htd.symm]; exact hd)]
    cases v with
    | nat n => exact outside rfl (by simp only [tstep, Mem.set_same, hto0, if_true, fix])
    | tuple vs => exact outside rfl (by simp only [tstep, Mem.set_same, hto0, if_true, fix])
    | case c' j w =>
      by_cases hcc : c' = c
      · subst hcc
        cases hf : findArm j ars.erase with
        | some e =>
          obtain ⟨x, a, rfl, hfT, hx, hxd, hxt, hdest, hok⟩ := find_arm ha hf
          have hμx : μ x = none := hh.none hx
          unfold Met; simp only [step, plan, analyse, hf, if_true]
          refine ⟨⟨f, a.lines (x :: ρ) ++ (.release x :: r), μ.set x (some w), ts, b, t⟩, .step ?_ (.refl _), .inl ?_⟩
          · have h1 : (μ.set d (some (.case c' j w))) x = none := by rw [Mem.set_ne hxd]; exact hμx
            simp only [tstep, Mem.set_same, if_true, hfT, h1, List.append_assoc, List.singleton_append]
            rw [set_swap hxd.symm, set_none (by rw [Mem.set_ne hxd.symm]; exact hd)]
          · refine .eval hh.set (.cons (by simp) (all_set hμx he)) hok hl ?_
            rw [hdest]
            exact .release hxt (by simp) (by rwa [set_none hμx])
        | none =>
          have hT := find_none (ρ := ρ) hf
          cases els with
          | none =>
            unfold Met; simp only [step, plan, analyse, hf, if_true, AO.erase]
            exact ⟨_, .refl _, by simp only [tstep, Mem.set_same, if_true, hT, AO.lines]⟩
          | some a =>
            simp only [AO.ok, Bool.and_eq_true, beq_iff_eq] at hel
            unfold Met; simp only [step, plan, analyse, hf, if_true, AO.erase]
            refine ⟨⟨f, a.lines ρ ++ r, μ, ts, b, t⟩, .step ?_ (.refl _), .inl (.eval hh he hel.2 hl (by rwa [hel.1]))⟩
            simp only [tstep, Mem.set_same, if_true, hT, AO.lines, set_none hd]
      · exact outside (by simp only [analyse, if_neg hcc]) (by simp only [tstep, Mem.set_same, if_neg hcc, hto0, if_true, fix])

/-! ## Every step is met -/

theorem holds_clear {μ : Mem} {cs F} (h : Holds μ (cs.reverse ++ F)) (hd : ∀ c ∈ cs, c ∉ F) : Holds (μ.clear cs) F := by
  intro x; by_cases hx : x ∈ cs
  · simp [Mem.clear, hx, hd x hx]
  · have := h x; simp only [List.mem_append, List.mem_reverse, hx, false_or] at this; simpa [Mem.clear, hx] using this

theorem tail_ret {f k ts a} (h : Tail ap f k ts) (ha : ap[f]? = some a) {μ : Mem} {d} (hx : ∀ x, μ x ≠ none → x < a.1) : Cont ap f k [.ret d] μ d ts := by
  unfold Tail at h
  generalize hr : [I.ret 0] = r at h
  cases h with
  | retNil hb _ => exact .retNil ha hx
  | retCons hb _ hw hc => exact .retCons ha hx hw hc
  | release => cases hr
  | letBody => cases hr
  | arms => cases hr
  | @child _ _ r _ _ _ _ ρ F s o h' done cs as to _ =>
    exfalso
    cases hl : as.lines ρ with
    | nil => rw [hl] at hr; cases o <;> cases h' <;> simp [fin] at hr
    | cons y ys =>
      rw [hl] at hr
      simp only [List.cons_append, List.cons.injEq, List.nil_eq, List.append_eq_nil_iff] at hr
      have := hr.2.2.1; cases o <;> cases h' <;> simp [fin] at this

theorem met (hc : Checked ap P) {e c} (h : R ap P e c) : Met ap P D σ e c := by
  cases h with
  | ret hd h => exact met_ret h hd
  | @enter v b t p hb h1 =>
    refine met_pay (s := P.entrySite) (q := entryQuote) (ctl := .transfer P.entry [v]) (k := []) rfl rfl (by simp only [tstep, if_true]; rfl) (fun p u => .inl ⟨_, rfl, ?_⟩) rfl
    have : Mem.set (fun _ => none) 0 (some v) = params [v] := by
      funext x; cases x <;> simp [Mem.set, params]
    simp only [this]
    exact .transfer hb (by simp [h1]) (.retNil hb (by simp))
  | @transfer g vs k ts a b t ha hn hl =>
    have hg : g < P.defs.length := by rw [hc.size]; exact (List.getElem?_eq_some_iff.1 ha).1
    have hbody := hc.body (List.getElem?_eq_getElem hg) ha
    have hk := hc.ok ha
    unfold okBody at hk; rw [hn] at hk
    unfold Met; simp only [step, plan, List.getElem?_eq_getElem hg, hbody]
    refine ⟨_, .refl _, .inl ?_⟩
    unfold code; rw [hn]
    refine .eval (params_holds vs) (params_env vs) hk (fun _ => hl) (tail_ret hl ha fun x hx => ?_)
    have := (params_holds vs x).1 hx; rw [hn]; simpa using this
  | @eval f k r μ ts env ρ F a last b t hh he hk hl hr =>
    cases a with
    | loc s i d =>
      simp only [A.ok, Bool.and_eq_true, decide_eq_true_eq, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
      have hi : i < env.length := by rw [← all_len he]; exact hk.1
      have hv : env[i]? = some env[i] := List.getElem?_eq_getElem hi
      have hμ := (all_get he hv).2
      have hd := hh.none hk.2
      refine met_pay (s := s) (q := localQuote) (ctl := .ret env[i]) (k := k) rfl rfl
        (by simp only [A.lines, List.singleton_append, tstep, hμ, hd]) (fun p u => .inl ⟨_, rfl, .ret hd hr⟩) (by simp only [step, plan, A.erase, hv])
    | lit s v d =>
      simp only [A.ok, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
      have hd := hh.none hk
      refine met_pay (s := s) (q := literalQuote) (ctl := .ret v) (k := k) rfl rfl
        (by simp only [A.lines, List.singleton_append, tstep, hd, if_true]) (fun p u => .inl ⟨_, rfl, .ret hd hr⟩) (by simp only [step, plan, A.erase])
    | letIn s x a b' =>
      simp only [A.ok, Bool.and_eq_true, bne_iff_ne, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
      unfold Met; simp only [step, plan, A.erase]
      refine ⟨_, .refl _, .inl ?_⟩
      simp only [A.lines, List.append_assoc, List.cons_append, List.nil_append]
      exact .eval hh he hk.1.1.1.1 (by simp) (.letBody hh he hk.1.1.1.2 hk.1.1.2 hk.1.2 hl hr)
    | node s o h as d =>
      simp only [A.ok, Bool.and_eq_true, Bool.or_eq_true, bne_iff_ne, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
      unfold Met; simp only [step, A.erase, plan_node (P := P) (env := env) (s := s) (k := k) (by rw [erase_len]; exact okFin_wf hk.1.1.2)]
      refine ⟨_, .refl _, .inl ?_⟩
      simp only [A.lines, List.append_assoc]
      exact .obtain (cs := []) (F := F) (last := last) (by simpa using hh) he (env_sub hh he) .nil (by simp) (by simp) (by simpa using hk.1.1.1) (by simpa using hk.1.1.2)
        hk.1.2 (fun hv => by simpa using hk.2.resolve_left (by simp [hv])) hl (by simpa [clear_nil, A.dest] using hr)
    | caseOf s a c ars els d =>
      simp only [A.ok, Bool.and_eq_true, bne_iff_ne, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at hk
      unfold Met; simp only [step, plan, A.erase]
      refine ⟨_, .refl _, .inl ?_⟩
      simp only [A.lines, List.append_assoc, List.singleton_append]
      exact .eval hh he hk.1.1.1.1 (by simp) (.arms hh he hk.1.1.1.2 hk.1.1.2 hk.1.2 hk.2 hl hr)
  | @obtain f k r μ ts env ρ F s o h done cs as to last b t hh he hρ hv hn hdis hk hfin hto hto' hl hr =>
    cases as with
    | cons a as =>
      simp only [AL.ok, Bool.and_eq_true] at hk
      unfold Met; simp only [step, plan, AL.erase]
      refine ⟨_, .refl _, .inl ?_⟩
      simp only [AL.lines, List.append_assoc]
      have hd := ok_dest hk.1
      simp only [List.mem_append, List.mem_reverse, not_or] at hd
      exact .eval hh he hk.1 (by simp) (.child (F := F) (last := last) hh he hρ hv hn hdis hd.1 hd.2 hk.2 hfin hto hto' hl hr)
    | nil =>
      simp only [AL.dests, List.append_nil] at hfin hto'
      simp only [AL.lines, List.nil_append, AL.dests, List.append_nil, AL.erase]
      have hm := all_mapM hv
      have hlen := all_len hv
      have hclear := holds_clear hh hdis
      by_cases hcall : ∃ g, o = .call g
      · obtain ⟨g, rfl⟩ := hcall
        have he' : step P σ ⟨.obtain env s (.call g) done [], k, b, t⟩ = pay σ s { callQuote with operands := done } (.transfer g done) k b t := rfl
        cases h with
        | value => simp [okFin] at hfin
        | call =>
          simp only [okFin, beq_iff_eq, Option.map_eq_some_iff] at hfin
          obtain ⟨a, ha, hn'⟩ := hfin
          have hto0 : μ.clear cs to = none := hclear.none hto
          refine met_pay rfl rfl (by simp only [fin, List.singleton_append, tstep, hm, ha]; rw [if_pos ⟨hn'.trans hlen, hto0⟩]) (fun p u => ?_) he'
          by_cases hD : D ≤ ts.length + 1
          · exact .inr (by simp [hD])
          · exact .inl ⟨_, by simp only [if_neg hD]; rfl, .transfer ha (hn'.trans hlen) (.retCons ha (by simp) hto0 hr)⟩
        | jump =>
          simp only [okFin, Bool.and_eq_true, beq_iff_eq, Option.map_eq_some_iff, List.all_eq_true, List.contains_eq_mem, decide_eq_true_eq] at hfin
          obtain ⟨⟨⟨⟨h1, rfl⟩, a, ha, hn'⟩, h3⟩, h4⟩ := hfin
          have hrel : ∀ x ∈ ρ, μ x ≠ none := fun x hx => (hh x).2 (by simp [h4 x hx])
          have hall : ∀ x, (μ.clear ρ).clear cs x = none := by
            intro x; simp only [Mem.clear]
            by_cases hx : x ∈ cs
            · simp [hx]
            by_cases hx' : x ∈ ρ
            · simp [hx']
            · simp only [hx, hx', if_false]
              exact hh.none (by simp only [List.mem_append, List.mem_reverse, not_or]; exact ⟨hx, fun h => hx' (h3 x h)⟩)
          exact met_pay rfl rfl (by simp only [fin, List.singleton_append, tstep, hm, ha]; rw [if_pos ⟨hn'.trans hlen, rfl, hrel, hall⟩])
            (fun p u => .inl ⟨_, rfl, .transfer ha (hn'.trans hlen) (hl h1)⟩) he'
      · have hcall' : ∀ g, o ≠ .call g := fun g hg => hcall ⟨g, hg⟩
        have hval : h = .value := by
          cases h with
          | value => rfl
          | _ => cases o <;> first | exact absurd rfl (hcall' _) | simp [okFin] at hfin
        subst hval
        obtain ⟨q, v, hev⟩ := event_value (by rw [← hlen]; exact okFin_wf hfin) hcall'
        have hfin' : fin s ρ cs to o .value = .op s o cs to :: cs.reverse.map .release := by
          cases o <;> first | exact absurd rfl (hcall' _) | rfl
        have hnot := hto' rfl
        have hto0 : μ to = none := hh.none (by simp [hnot, hto])
        refine met_pay (s := s) (q := q) rfl rfl (by simp only [hfin', List.cons_append, tstep, hm, hto0, hev]; rfl) (fun p u => .inl ⟨_, rfl, .ret hto0 ?_⟩)
          (ctl := .ret v) (k := k) (by simp only [step, plan, hev])
        refine cont_releases (List.pairwise_reverse.2 (hn.imp Ne.symm)) (by simpa using hnot) (fun x hx => (hh x).2 (by simp only [List.mem_append]; exact .inl hx)) ?_
        rwa [clear_reverse]

/-! ## Whole runs -/

theorem TReach.trans {a b c : TC} (h : TReach ap D σ a b) (h' : TReach ap D σ b c) : TReach ap D σ a c := by
  induction h with
  | refl => exact h'
  | step h _ ih => exact .step h (ih h')

/-- The run of the text has one end. -/
theorem TEnds.unique {c : TC} {n n'} (h : TEnds ap D σ c n) (h' : TEnds ap D σ c n') : n = n' := by
  obtain ⟨hn, d, hr, hd⟩ := h
  obtain ⟨hn', d', hr', hd'⟩ := h'
  induction hr with
  | refl c =>
    cases hr' with
    | refl => exact hd.symm.trans hd'
    | step h _ => exact absurd (hd.symm.trans h) (hn _)
  | step h _ ih =>
    cases hr' with
    | refl => exact absurd (hd'.symm.trans h) (hn' _)
    | step h2 hr2 => rw [h] at h2; cases h2; exact ih hd hr2

theorem ends_met (hc : Checked ap P) {e e' o} (hr : Reach P σ e e') (hs : step P σ e' = .stop o) : ∀ {c}, R ap P e c →
    TEnds ap D σ c (.stop o) ∨ TEnds ap D σ c .guard := by
  induction hr with
  | refl e =>
    intro c h
    have m := met (D := D) (σ := σ) hc h
    unfold Met at m; rw [hs] at m
    exact .inl ⟨by simp, m⟩
  | step h _ ih =>
    intro c hR
    have m := met (D := D) (σ := σ) hc hR
    unfold Met at m; rw [h] at m
    obtain ⟨c', hr', hR' | hg⟩ := m
    · rcases ih hs hR' with ⟨h1, d, h2, h3⟩ | ⟨h1, d, h2, h3⟩
      · exact .inl ⟨h1, d, hr'.trans h2, h3⟩
      · exact .inr ⟨h1, d, hr'.trans h2, h3⟩
    · exact .inr ⟨by simp, c', hr', hg⟩

/-- THEOREM. If the checker's conditions hold, then for every input, every allowance and every scheduled stop the text ends exactly as the evaluator:
same end, same balances, same events; or it stops because D frames wait. Nothing else can happen (`TEnds.unique`), in particular no fault. -/
theorem text_runs (hc : Checked ap P) (σ : Schedule) (x : Value) (k : Pair) :
    ∃ o, Runs P σ x k o ∧ (TEnds ap D σ (tstart ap P x k) (.stop o) ∨ TEnds ap D σ (tstart ap P x k) .guard) := by
  obtain ⟨o, h, _⟩ := run_exactly_one P σ x k
  obtain ⟨a, ha⟩ := hc.entry
  obtain ⟨e', hr, hs⟩ := h
  refine ⟨o, ⟨e', hr, hs⟩, ends_met hc hr hs ?_⟩
  unfold tstart; rw [ha]
  exact .enter ha rfl

theorem text_no_fault (hc : Checked ap P) (σ : Schedule) (x : Value) (k : Pair) : ¬ TEnds ap D σ (tstart ap P x k) .fault := by
  intro h
  obtain ⟨o, _, h' | h'⟩ := text_runs (D := D) hc σ x k
  · cases h.unique h'
  · cases h.unique h'

end LoomE3.Text
