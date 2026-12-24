import Text.Beside
/-
The theorem: a text that `accepts` takes for a program writes the record of this program's run. Here are the functions as wholes: a stop goes up
through all open functions, a definition's lines come to its value however often it jumps, and a call does what the evaluation of its definition does.
-/
namespace LoomText
open LoomE3

variable {M : Machine} {text : String} {o : Offer} {t : CText} {g : Fun} {S : Stack}

/-! ## Behind the label -/

/-- Behind the label all cells are emptied. If a limit was met, that stays so, whichever way it goes: to the lines behind, or out of the function
without `done`. -/
theorem clear_limit (A : Assumed M) (T : M.Taken text o t) (l : List Stmt) (n : Nat) (s : M.State)
    (here : M.At text o t ((g, .ifFault :: .sweep n :: .abandon :: l) :: S) s) (h : (M.view s).limit = true) :
    (∃ s', M.At text o t ((g, l) :: S) s' ∧ (M.view s').limit = true) ∨
    ∃ l0 s0 s', M.At text o t ((g, l0) :: S) s0 ∧ M.line text o g l0 s0 = some (.back s' .invalid) ∧ (M.view s').limit = true := by
  have sweep : ∀ (n : Nat) (s : M.State), M.At text o t ((g, .sweep n :: .abandon :: l) :: S) s → (M.view s).limit = true →
      (∃ s', M.At text o t ((g, l) :: S) s' ∧ (M.view s').limit = true) ∨
      ∃ l0 s0 s', M.At text o t ((g, l0) :: S) s0 ∧ M.line text o g l0 s0 = some (.back s' .invalid) ∧ (M.view s').limit = true := by
    intro n
    induction n with
    | zero =>
      intro s h0 h
      have h1 := h0.next (l' := .abandon :: l) (s' := s) rfl
      exact .inl ⟨_, h1.next (l' := l) (s' := M.abandon text o s) rfl, (A.r_limit T h1 h).2.1 rfl⟩
    | succ n ih =>
      intro s h0 h
      have hl := (A.r_limit T h0 h).1 (.clean n) (by simp [callsOf])
      by_cases hc : (M.call text o (.clean n) s).2 = true
      · exact ih _ (h0.next (by simp only [Machine.line, hc, ite_true])) hl
      · exact .inr ⟨_, _, _, h0, by simp only [Machine.line, hc]; rfl, hl⟩
  by_cases hf : (M.view s).fault = true
  · exact .inr ⟨_, _, s, here, by simp only [Machine.line, hf, ite_true], h⟩
  · exact sweep n s (here.next (by simp only [Machine.line, hf]; rfl)) h

theorem Stopped.said {m m' : Memory} {e : Outcome} (h : m'.said = m.said) (hs : m.Stopped e) : m'.Stopped e := by
  simp only [Memory.said, Prod.mk.injEq] at h
  obtain ⟨h1, h2, h3, h4, h5, h6, h7, h8⟩ := h
  simp only [Memory.Stopped] at hs ⊢
  rw [h1, h2, h3, h4, h5, h6, h7, h8]; exact hs

/-- After a refused event the cells are emptied, and the end is as before. -/
theorem clear_stopped (A : Assumed M) (T : M.Taken text o t) (l : List Stmt) (n : Nat) (s : M.State)
    (here : M.At text o t ((g, .ifFault :: .sweep n :: .abandon :: l) :: S) s) (e : Outcome) (h : (M.view s).Stopped e) :
    ∃ s', M.At text o t ((g, l) :: S) s' ∧ (M.view s').Stopped e := by
  have sweep : ∀ (n : Nat) (s : M.State), M.At text o t ((g, .sweep n :: .abandon :: l) :: S) s → (M.view s).Stopped e →
      ∃ s', M.At text o t ((g, l) :: S) s' ∧ (M.view s').Stopped e := by
    intro n
    induction n with
    | zero =>
      intro s h0 h
      have h1 := h0.next (l' := .abandon :: l) (s' := s) rfl
      exact ⟨_, h1.next (l' := l) (s' := M.abandon text o s) rfl, Stopped.said (A.r_abandon T h1) h⟩
    | succ n ih =>
      intro s h0 h
      have hc := A.r_clean T h0 h.2.2.2.2.1
      exact ih _ (h0.next (by simp only [Machine.line, hc.1, ite_true])) (Stopped.said hc.2 h)
  exact sweep n s (here.next (by simp only [Machine.line, h.2.2.2.2.1]; rfl)) h

/-- A called function that has come to a stop returns false, and so the one that called it comes to the same stop. -/
theorem Halted.up (A : Assumed M) (T : M.Taken text o t) {h : Fun} {F i n : Nat} {cs : List Nat} {sp : Bool} {l : List Stmt} {r : Outcome}
    (hb : behind h.body = ending false n) (hh : Halted M text o t h ((g, .call F i cs sp :: l) :: S) r) : Halted M text o t g S r := by
  obtain ⟨s, here, hs⟩ := hh
  rw [hb] at here
  have out : ∀ {l0 s0 s' st}, M.At text o t ((h, l0) :: (g, .call F i cs sp :: l) :: S) s0 → M.line text o h l0 s0 = some (.back s' st) → st ≠ .done →
      ((M.view s').limit = true ∨ (M.view s').Stopped r) → Halted M text o t g S r := by
    intro l0 s0 s' st h1 h2 h3 h4
    have said := (A.c_leave T h1 h2).1
    refine ⟨_, by have := h1.back h2; rwa [ite_eq_right h3] at this, ?_⟩
    rcases h4 with h4 | h4
    · refine .inl ?_
      simp only [Memory.said, Prod.mk.injEq] at said
      rw [said.2.2.2.2.2.2.1]; exact h4
    · exact .inr (Stopped.said said h4)
  rcases hs with hs | hs
  · rcases clear_limit A T [.returnFalse] n s here hs with ⟨s', h1, h2⟩ | ⟨l0, s0, s', h1, h2, h3⟩
    · exact out h1 rfl (by simp) (.inl h2)
    · exact out h1 h2 (by simp) (.inl h3)
  · obtain ⟨s', h1, h2⟩ := clear_stopped A T [.returnFalse] n s here r hs
    exact out h1 rfl (by simp) (.inr h2)

/-- `root` returns a state in which a limit was met. -/
def Limited (M : Machine) (text : String) (o : Offer) (t : CText) : Prop :=
  ∃ r, M.Returns text o t r ∧ (M.view r.1).limit = true

theorem back_limited {l s s' st} (h : M.At text o t [(g, l)] s) (e : M.line text o g l s = some (.back s' st))
    (hl : (M.view s').limit = true) : Limited M text o t := ⟨(s', st), ⟨g, l, s, h, e⟩, hl⟩

/-- If a limit was met, the rest of `root` changes nothing about that. -/
theorem ending_limit (A : Assumed M) (T : M.Taken text o t) (n : Nat) (s : M.State) (here : M.At text o t [(g, ending true n)] s)
    (h : (M.view s).limit = true) : Limited M text o t := by
  rcases clear_limit A T [.ifShort, .returnProject] n s here h with ⟨s1, h1, hl⟩ | ⟨l0, s0, s', h1, h2, h3⟩
  · by_cases hs : (M.view s1).short = true
    · exact back_limited h1 (s' := (M.call text o .cleanResult _).1)
        (st := if (M.call text o .cleanResult s1).2 then .incomplete else .invalid)
        (by simp only [Machine.line, hs, ite_true]) ((A.r_limit T h1 hl).1 _ (by simp [callsOf]))
    · have h2 := h1.next (l' := [.returnProject]) (s' := s1) (by simp [Machine.line, hs])
      exact back_limited h2 rfl ((A.r_limit T h2 hl).1 _ (by simp [callsOf]))
  · exact back_limited h1 h2 h3

/-- After a refused event the record is closed with this end, and the status is M1_DONE. -/
theorem ending_stopped (A : Assumed M) (T : M.Taken text o t) (n : Nat) (s : M.State) (here : M.At text o t [(g, ending true n)] s) (e : Outcome)
    (h : (M.view s).Stopped e) :
    Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧ (M.view s').record = some e := by
  obtain ⟨s1, h1, st⟩ := clear_stopped A T [.ifShort, .returnProject] n s here e h
  have h2 := h1.next (l' := [.returnProject]) (s' := s1) (by simp only [Machine.line, st.2.2.2.2.2.1]; rfl)
  rcases A.r_projectStop T h2 e st with hl | ⟨h3, h4, h5⟩
  · exact .inl (back_limited h2 rfl hl)
  · exact .inr ⟨_, ⟨_, _, _, h2, by simp only [Machine.line, h3, ite_true]⟩, h4⟩

/-! ## The functions of a text -/

theorem behind_label (l1 l2 : List Stmt) (h : ∀ x ∈ l1, x ≠ .label) : behind (l1 ++ .label :: l2) = l2 := by
  induction l1 with
  | nil => rfl
  | cons x l ih =>
    have hx := h x (by simp)
    cases x <;> simp_all [behind]

theorem opened_no_label (f : LoomE3.Op) (i : Nat) : ∀ x ∈ opened f i, x ≠ .label := by cases f <;> simp [opened]
theorem finished_no_label (sp z) (f : LoomE3.Op) (i : Nat) (l : List Nat) : ∀ x ∈ finished sp z f i l, x ≠ .label := by
  intro x h
  unfold finished at h
  split at h
  · split at h
    · simp only [List.mem_cons, List.mem_append, List.mem_map, List.not_mem_nil, or_false] at h
      rcases h with h | ⟨_, _, h⟩ | h | h
      · simp [h]
      · simp [← h]
      · simp [h]
      · simp [h]
    · simp only [List.mem_cons, List.not_mem_nil, or_false] at h; rcases h with h | h <;> simp [h]
  · simp only [List.mem_cons, List.not_mem_nil, or_false] at h; rcases h with h | h <;> simp [h]
  · simp only [releases, List.mem_cons, List.mem_map] at h
    rcases h with h | ⟨_, _, h⟩
    · simp [h]
    · simp [← h]
theorem if_no_label {c : Bool} {i : Nat} : ∀ x ∈ (if c = true then [Stmt.orInvalid (.release i)] else []), x ≠ .label := by cases c <;> simp

mutual
theorem Form.no_label (sp) : ∀ (e : Form) (z) (n v b w : Nat), ∀ x ∈ e.code sp z n v b w, x ≠ .label
  | .loc _ _, _, _, _, _, _, x, h | .lit _ _, _, _, _, _, _, x, h => by simp [Form.code] at h; simp [h]
  | .letIn _ a e, z, n, v, b, w, x, h => by
    simp only [Form.code, List.mem_append, List.mem_cons] at h
    rcases h with h | h | h | h
    · exact a.no_label _ _ _ _ _ _ x h
    · simp [h]
    · exact e.no_label _ _ _ _ _ _ x h
    · exact if_no_label x h
  | .op _ _ es, z, n, v, b, w, x, h => by
    simp only [Form.code, List.mem_append] at h
    rcases h with h | h | h
    · exact opened_no_label _ _ x h
    · exact es.no_label _ _ _ _ x h
    · exact finished_no_label _ _ _ _ _ x h
  | .caseOf _ e _ ps, z, n, v, b, w, x, h => by
    simp only [Form.code, List.mem_append, List.mem_cons] at h
    rcases h with h | h | h | h
    · simp [h]
    · exact e.no_label _ _ _ _ _ _ x h
    · simp [h]
    · exact ps.no_label _ _ _ _ _ _ _ x h
theorem Forms.no_label (sp) : ∀ (es : Forms) (n v b : Nat), ∀ x ∈ es.code sp n v b, x ≠ .label
  | .nil, _, _, _, x, h => by simp [Forms.code] at h
  | .cons e es, n, v, b, x, h => by
    simp only [Forms.code, List.mem_append] at h
    rcases h with h | h
    · exact e.no_label _ _ _ _ _ _ x h
    · exact es.no_label _ _ _ _ x h
theorem Paths.no_label (sp) : ∀ (ps : Paths) (z) (n v b w k : Nat), ∀ x ∈ ps.code sp z n v b w k, x ≠ .label
  | .nil, _, _, _, _, _, k, x, h => by by_cases hk : k = 0 <;> simp [Paths.code, hk] at h; simp [h]
  | .els e, z, n, v, b, w, k, x, h => by
    simp only [Paths.code, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with h | h | h
    · simp [h]
    · exact e.no_label _ _ _ _ _ _ x h
    · simp [h]
  | .arm _ e ps, z, n, v, b, w, k, x, h => by
    simp only [Paths.code, List.mem_append, List.mem_cons] at h
    rcases h with h | h | h | h
    · simp [h]
    · exact e.no_label _ _ _ _ _ _ x h
    · exact if_no_label x h
    · exact ps.no_label _ _ _ _ _ _ _ x h
end

theorem Defn.leave_no_label (d : Defn) (root : Bool) : ∀ x ∈ d.leave root, x ≠ .label := by
  intro x h
  simp only [Defn.leave, releases, List.mem_cons, List.mem_append, List.mem_map] at h
  rcases h with h | ⟨_, _, h⟩ | h
  · simp [h]
  · simp [← h]
  · cases root <;> simp at h
    · simp [h]
    · rcases h with h | h | h <;> simp [h]

theorem Defn.begin_plain (d : Defn) (root : Bool) : ∀ x ∈ d.begin root, x ≠ .label ∧ x ≠ .body := by
  intro x h
  cases root <;> simp only [Defn.begin, Bool.false_eq_true, ite_false, ite_true, List.mem_append, List.mem_map, List.mem_cons, List.not_mem_nil, or_false] at h
  · rcases h with ⟨_, _, h⟩ | h
    · simp [← h]
    · simp [h]
  · simp [h]

/-- What stands behind the label. -/
theorem Defn.behind_fun (d : Defn) (root : Bool) (f n : Nat) : behind (d.fun root f n).body = ending root (d.root + 1) := by
  have : (d.fun root f n).body = (d.begin root ++ ((if d.body.jumps (some f) then [.body] else []) ++
      (d.body.code (decide (d.body.subjects ≠ 0)) (some ⟨f, d.parameters.length, []⟩) n d.parameters.length (d.parameters.length + d.body.lets) d.root ++
        (if d.body.gives (some f) then d.leave root else [])))) ++ .label :: ending root (d.root + 1) := by
    simp only [Defn.fun, Defn.main, List.append_assoc]
  rw [this]
  refine behind_label _ _ fun x hx => ?_
  simp only [List.mem_append] at hx
  rcases hx with hx | hx | hx | hx
  · exact (d.begin_plain root x hx).1
  · split at hx <;> simp at hx; simp [hx]
  · exact d.body.no_label _ _ _ _ _ _ x hx
  · split at hx
    · exact d.leave_no_label root x hx
    · simp at hx

theorem body_of (l1 l2 : List Stmt) (h : ∀ x ∈ l1, x ≠ .body) : bodyOf (l1 ++ .body :: l2) = l2 := by
  induction l1 with
  | nil => rfl
  | cons x l ih =>
    have hx := h x (by simp)
    cases x <;> simp_all [bodyOf]

theorem Defn.body_fun (d : Defn) (root : Bool) (f n : Nat) (h : d.body.jumps (some f) = true) : bodyOf (d.fun root f n).body = d.main root f n := by
  simp only [Defn.fun, h, ite_true, List.cons_append, List.nil_append]
  exact body_of _ _ fun x hx => (d.begin_plain root x hx).2

/-- A function stands at its first line behind the arguments: here `body:` is, if there is a jump. -/
theorem Defn.past_body (d : Defn) (root : Bool) (f n : Nat) {s : M.State}
    (h : M.At text o t ((g, (if d.body.jumps (some f) then [.body] else []) ++ d.main root f n) :: S) s) : M.At text o t ((g, d.main root f n) :: S) s := by
  split at h
  · exact h.next rfl
  · exact h

/-! ## All definitions together -/

/-- What the text says of definition F of the program p, whose first row is n. -/
structure Stood (p : Source) (o : Offer) (t : CText) (F n : Nat) (D : Defn) : Prop where
  here : p.defs[F]? = some D
  pos : 0 < n
  has : D.body.Has o.pool
  fits : D.body.fits t.choices (p.defs.map (·.parameters.length)) D.parameters.length = true
  waits : ∀ f ∈ D.body.waits (some F), (t.fn f).isSome = true
  rows : Stands t.rows (D.body.rows D.name t.choices (p.defs.map (·.name.toList)) (scopeOf D.parameters.length) n D.parameters.length
    (D.parameters.length + D.body.lets) D.root 0 0) n
  tables : ∀ q ∈ D.body.tables n, t.tables.lookup q.1 = some q.2
  arms : ∀ q ∈ D.body.armsOf D.name n D.parameters.length, t.arms.lookup q.1 = some q.2

/-- A function for F, at `body:` with the values ws in its parameters and nothing else in its frame, comes to its end with a value, whatever number of
jumps lies between; or the run ends. W is the work that is left. -/
theorem rounds (A : Assumed M) (T : M.Taken text o t) {p : Source} : ∀ (W : Nat), Calls M text o t (p.program o.pool) (p.defs.map (·.parameters.length)) W →
    ∀ {F n : Nat} {D : Defn} (_ : Stood p o t F n D) (root : Bool) (s : M.State) (k : List Frame) (ws : List Value),
    M.At text o t ((D.fun root F n, D.main root F n) :: S) s → (M.view s).Ready → (M.view s).cells = (fun j => ws[j]?) → ws.length = D.parameters.length →
    (M.view s).bal.W ≤ W →
    (∃ (s' : M.State) (v : Value) (us : List Value) (b : Pair) (tr : List Event), M.At text o t ((D.fun root F n, D.leave root ++ .label :: ending root (D.root + 1)) :: S) s' ∧
      M.view s' = { M.view s with cells := put (fun j => us[j]?) D.root (some v), bal := b, trace := tr } ∧ us.length = D.parameters.length ∧
      b.W ≤ (M.view s).bal.W ∧
      run (p.program o.pool) o.schedule ⟨.transfer F ws, k, (M.view s).bal, (M.view s).trace⟩ = run (p.program o.pool) o.schedule ⟨.ret v, k, b, tr⟩) ∨
    Ended M text o t (D.fun root F n) S (run (p.program o.pool) o.schedule ⟨.transfer F ws, k, (M.view s).bal, (M.view s).trace⟩) := by
  intro W
  induction W using Nat.strongRecOn with
  | ind W again =>
  intro calls F n D st root s k ws here ready cells len hW
  have go : run (p.program o.pool) o.schedule ⟨.transfer F ws, k, (M.view s).bal, (M.view s).trace⟩ =
      run (p.program o.pool) o.schedule ⟨.eval ws (D.body.expr D.name o.pool), k, (M.view s).bal, (M.view s).trace⟩ :=
    run_go (by simp [LoomE3.step, plan, Source.program, st.here])
  rw [go]
  have scope : (scopeOf D.parameters.length).length = D.parameters.length := by simp [scopeOf]
  have holds : Holds (M.view s).cells (scopeOf D.parameters.length) ws D.parameters.length := by
    refine ⟨by rw [scope, len], fun i c r hi => ?_⟩
    simp only [scopeOf, List.getElem?_map, Option.map_eq_some_iff, Prod.mk.injEq] at hi
    obtain ⟨a, ha, rfl, -⟩ := hi
    obtain ⟨hl, ha⟩ := List.getElem?_eq_some_iff.1 ha
    simp only [List.length_range] at hl
    simp only [List.getElem_range] at ha
    subst ha
    exact ⟨hl, by rw [cells]⟩
  have here' := here
  unfold Defn.main at here'
  rcases Form.beside A T (p.program o.pool) D.name _ _ (decide (D.body.subjects ≠ 0)) W calls D.body (some ⟨F, D.parameters.length, []⟩) _ ws n _ _ _ 0 0 _ s k
    st.pos (by split <;> trivial) st.has (by rw [scope]; exact st.fits) st.waits st.rows st.tables st.arms ready holds (Nat.le_refl _) (by simp [Defn.root])
    (fun j hj => by rw [cells]; exact List.getElem?_eq_none (by omega)) hW (fun y hy => by
      cases hy
      exact ⟨by simp [st.here], fun j x hx => .inl (by rw [cells] at hx; have := (List.getElem?_eq_some_iff.1 hx).1; simp only; omega), List.nodup_nil,
        by simp, fun j hj => ⟨_, by rw [cells]; exact List.getElem?_eq_getElem (by simp only at hj; omega)⟩, Nat.le_refl _⟩) here' with
    (⟨gives, s1, v, b1, tr1, h1, v1, w1, r1⟩ | ⟨y, hy, jumps, s1, us, b1, tr1, h1, v1, l1, w1, r1⟩) | h
  · rw [Option.map_some] at gives
    rw [ite_eq_left gives] at h1
    exact .inl ⟨s1, v, ws, b1, tr1, h1, by rw [v1, cells], len, w1, r1⟩
  · cases hy
    rw [D.body_fun root F n jumps] at h1
    rw [r1]
    have bt : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have less : (M.view s1).bal.W < W := by rw [bt.1]; omega
    have := again _ less (fun g S F i cs sp l s k vs r h1 h2 h3 h4 h5 h6 h7 h8 => calls g S F i cs sp l s k vs r h1 h2 h3 h4 h5 h6 h7 (by omega))
      st root s1 k us h1 (by rw [v1]; exact ready) (by rw [v1]) l1 (Nat.le_refl _)
    rw [bt.1, bt.2] at this
    rcases this with ⟨s2, v, us', b2, tr2, h2, v2, l2, w2, r2⟩ | h
    · exact .inl ⟨s2, v, us', b2, tr2, h2, by rw [v2, v1], l2, by omega, r2⟩
    · exact .inr h
  · exact .inr h

/-- The arguments go into the parameters, one after another. -/
theorem receives_beside (A : Assumed M) (T : M.Taken text o t) : ∀ (js : List Nat) (l : List Stmt) (s : M.State), js.Nodup →
    M.At text o t ((g, js.map (fun j => .orInvalid (.receive j)) ++ l) :: S) s → (M.view s).Ready →
    (∀ j ∈ js, (∃ v, M.pass s j = some v) ∧ (M.view s).cells j = none) →
    ∃ s', M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with cells := fun j => if j ∈ js then M.pass s j else (M.view s).cells j }
  | [], l, s, _, here, _, _ => ⟨s, here, by simp⟩
  | d :: js, l, s, hn, here, ready, full => by
    rw [List.nodup_cons] at hn
    obtain ⟨⟨v, hv⟩, he⟩ := full d (by simp)
    have rel := A.r_receive T here v ready hv he
    obtain ⟨s', h1, h2⟩ := receives_beside A T js l _ hn.2 (at_orInvalid here rel.1) (by rw [rel.2.2]; exact ready) (fun j hj => by
      have := full j (by simp [hj])
      rw [rel.2.1, rel.2.2]; simp only [put]; rw [ite_eq_right (by rintro rfl; exact hn.1 hj)]; exact this)
    refine ⟨s', h1, ?_⟩
    rw [h2, rel.2.1, rel.2.2]
    simp only [Memory.mk.injEq, and_true]
    funext j
    by_cases h : j = d
    · subst h; simp [put, hn.1, hv]
    · by_cases h' : j ∈ js <;> simp [put, h, h']

/-- Every call that waits does what the evaluation of its definition does: by induction over the work that is left, since a call pays before its body
begins. Recursion needs nothing more. -/
theorem calls_beside (A : Assumed M) (T : M.Taken text o t) {p : Source}
    (all : ∀ F h, t.fn F = some h → ∃ n D, h = D.fun false F n ∧ Stood p o t F n D) :
    ∀ W, Calls M text o t (p.program o.pool) (p.defs.map (·.parameters.length)) W := by
  intro W
  induction W using Nat.strongRecOn with
  | ind W ih =>
  intro g S F i cs sp l s k vs r here ready hF har hand row empty hW
  obtain ⟨h, hh⟩ := Option.isSome_iff_exists.1 hF
  obtain ⟨n, D, rfl, st⟩ := all F h hh
  have len : vs.length = D.parameters.length := by simpa [st.here] using har.symm
  have h1 := here.call hh
  obtain ⟨v1, p1⟩ := A.c_enter T here
  generalize M.enter text o i cs s = s1 at h1 v1 p1
  have body : (D.fun false F n).body = (List.range D.parameters.length).map (fun j => .orInvalid (.receive j)) ++ (.close ::
      ((if D.body.jumps (some F) then [.body] else []) ++ D.main false F n)) := by
    simp only [Defn.fun, Defn.begin, Bool.false_eq_true, ite_false, List.append_assoc, List.cons_append, List.nil_append]
  rw [body] at h1
  have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
  obtain ⟨s2, h2, v2⟩ := receives_beside A T _ _ s1 List.nodup_range h1 ready1 (fun j hj => by
    rw [List.mem_range] at hj
    exact ⟨⟨_, by rw [p1, hand]; exact List.getElem?_eq_getElem (by omega)⟩, by rw [v1]⟩)
  have h3 := D.past_body false F n (h2.next (s' := M.close text o s2) rfl)
  have v3 : M.view (M.close text o s2) = { M.view s with cells := fun j => vs[j]?, below := (i, without (M.view s).cells cs) :: (M.view s).below } := by
    rw [A.r_close T h2, v2, v1]
    simp only [Memory.mk.injEq, and_true]
    refine funext fun j => ?_
    simp only [List.mem_range]
    split
    · rw [p1, hand]
    · exact (List.getElem?_eq_none (by omega)).symm
  generalize M.close text o s2 = s3 at h3 v3
  have bt3 : (M.view s3).bal = (M.view s).bal ∧ (M.view s3).trace = (M.view s).trace := by rw [v3]; exact ⟨rfl, rfl⟩
  have round := rounds A T _ (ih _ hW) st false s3 k vs h3 (by rw [v3]; exact ready) (by rw [v3]) len (by rw [bt3.1]; exact Nat.le_refl _)
  rw [bt3.1, bt3.2] at round
  rcases round with ⟨s4, v, us, b4, tr4, h4, v4, l4, w4, r4⟩ | h
  case inr =>
    rcases h with h | h
    · exact .inr (.inl (h.up A T (D.behind_fun false F n)))
    · exact .inr (.inr h)
  -- the value goes to the caller
  have ready4 : (M.view s4).Ready := by rw [v4, v3]; exact ready
  have hroot : D.parameters.length ≤ D.root := by simp only [Defn.root]; omega
  simp only [Defn.leave, Bool.false_eq_true, ite_false, List.cons_append, List.append_assoc, releases] at h4
  have ret := A.r_return T h4 v i (without (M.view s).cells cs) (M.view s).below r ready4 (by rw [v4]; simp [put]) (by rw [v4, v3]) row
    (by simp only [without]; split <;> first | rfl | exact empty)
  have h5 := at_orStop h4
  rw [ite_eq_left ret.1] at h5
  replace ret := ret.2
  generalize (M.call text o (.ret D.root) s4).1 = s5 at h5 ret
  -- the parameters are emptied
  obtain ⟨s6, h6, v6⟩ := releases_beside A T (List.range D.parameters.length).reverse _ s5 ((List.reverse_perm _).nodup_iff.2 List.nodup_range) h5
    (by rw [ret]; exact ready4.2.2.1) (fun j hj => by
      simp only [List.mem_reverse, List.mem_range] at hj
      exact ⟨us[j]'(by omega), by
        rw [ret, v4]; simp only [put]; rw [ite_eq_right (by omega), ite_eq_right (by omega)]; exact List.getElem?_eq_getElem _⟩)
  have leave := A.c_leave T h6 (s' := s6) (st := .done) rfl
  have h7 := h6.back (s' := s6) (st := .done) rfl
  rw [ite_eq_left rfl] at h7
  refine .inl ⟨_, v, b4, tr4, h7, ?_, w4, r4⟩
  rw [leave.2 i (put (without (M.view s).cells cs) r.dest (some v)) (M.view s).below (by rw [v6, ret]), v6, ret, v4, v3]

/-! ## What the tree gives -/

theorem mem_funsOf {p : Source} {f : Nat} {h : Fun} (hh : h ∈ p.funsOf f) : ∃ D n, p.defs[f]? = some D ∧ (firstRows p.defs 1)[f]? = some n ∧
    ((h = D.fun false f n) ∨ (f = 0 ∧ h = D.fun true 0 n)) := by
  unfold Source.funsOf at hh
  split at hh
  · next D n h1 h2 =>
    refine ⟨D, n, h1, h2, ?_⟩
    split at hh
    · next h0 =>
      subst h0
      simp only [List.mem_append, List.mem_singleton] at hh
      rcases hh with hh | hh
      · split at hh <;> simp at hh; exact .inl hh
      · exact .inr ⟨rfl, hh⟩
    · simp only [List.mem_singleton] at hh; exact .inl hh
  · simp at hh

theorem Source.stood {p : Source} {x : Open} {o : Offer} (ht : t = p.tree x) (has : p.Has o.pool) (fits : p.fits = true)
    (ord : x.ordered p.defs.length = true) {F n : Nat} {D : Defn} (hD : p.defs[F]? = some D) (hn : (firstRows p.defs 1)[F]? = some n) : Stood p o t F n D := by
  simp only [Source.fits, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at fits
  have hmem := List.mem_of_getElem? hD
  have hch : t.choices = p.choices := by rw [ht]; rfl
  have rows : Stands t.rows (Source.each (fun d _ n => d.body.rows d.name p.choices (p.defs.map (·.name.toList)) (scopeOf d.parameters.length) n
      d.parameters.length (d.parameters.length + d.body.lets) d.root 0 0) p.defs 0 1) 1 := by
    intro j r h
    rw [ht, Nat.add_comm]; exact h
  have st := Source.each_stands (fun d f n => d.body.rows_length ..) rows hD hn
  refine ⟨hD, st.2, has D hmem, by rw [hch]; exact (fits.2 D hmem).2, fun f hf => ?_, by rw [hch]; exact st.1, fun q hq => ?_, fun q hq => ?_⟩
  · -- a call that waits finds its function
    have hfit : ∃ E, p.defs[f]? = some E := by
      have := Form.waits_fit _ _ _ (fits.2 D hmem).2 f hf
      simp only [List.getElem?_map, Option.isSome_map] at this
      exact Option.isSome_iff_exists.1 this
    obtain ⟨E, hE⟩ := hfit
    obtain ⟨m, hm⟩ := firstRows_some (n := 1) hE
    have hlt := (List.getElem?_eq_some_iff.1 hE).1
    simp only [Open.ordered, Bool.and_eq_true, List.all_eq_true, List.mem_range, List.contains_iff_mem] at ord
    have hin : E.fun false f m ∈ t.funs := by
      rw [ht]
      refine List.mem_flatMap.2 ⟨f, ord.2 f hlt, ?_⟩
      unfold Source.funsOf
      rw [hE, hm]; simp only
      split
      · next h0 =>
        subst h0
        have : p.twice = true := by
          simp only [Source.twice, List.any_eq_true, List.contains_iff_mem]
          exact ⟨(D, F), by rw [List.mem_zipIdx_iff_getElem?]; exact hD, hf⟩
        rw [ite_eq_left this]; simp
      · simp
    unfold CText.fn
    rw [List.find?_isSome]
    exact ⟨_, hin, by simp [Defn.fun]⟩
  · have : t.tables = Source.each (fun d _ n => d.body.tables n) p.defs 0 1 := by rw [ht]; rfl
    obtain ⟨m, hm⟩ := Source.each_within (g := fun d _ n => d.body.tables n) (fun d f n => d.body.tables_ok n) p.defs 0 1
    rw [this]; exact lookup_mem hm.2 q (Source.each_mem hD hn q hq)
  · have : t.arms = Source.each (fun d _ n => d.body.armsOf d.name n d.parameters.length) p.defs 0 1 := by rw [ht]; rfl
    obtain ⟨m, hm⟩ := Source.each_within (g := fun d _ n => d.body.armsOf d.name n d.parameters.length) (fun d f n => d.body.armsOf_ok _ n _) p.defs 0 1
    rw [this]; exact lookup_mem hm.2 q (Source.each_mem hD hn q hq)

/-! ## The theorem -/

/-- **A text that is accepted for a program writes the record of the program's run.** For every start that the language admits: if the run is
whole, the record is the one that the language prescribes; and unless a limit of the computer or of the build is met, it is whole. -/
theorem text_right (D : Nat) (text : String) (p : Source) (ok : accepts D text p = true) : Right D text p := by
  intro M A depth o has enters taken
  subst depth
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  have T : M.Taken text o t := ⟨ht, ⟨p, laid⟩, taken⟩
  simp only [Source.laid, Bool.and_eq_true, decide_eq_true_eq] at laid
  obtain ⟨⟨⟨⟨⟨⟨tree, fits⟩, ord⟩, -⟩, -⟩, -⟩, -⟩ := laid
  have sane : (outcome (p.program o.pool) o.schedule o.input o.allowance).result ≠ .malformed := by
    simp only [Program.enters, Bool.and_eq_true] at enters
    exact admitted_never_malformed enters.1.1.1 enters.1.1.2 (runs_iff.2 rfl)
  -- it is enough to follow the lines
  suffices key : Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧
      (M.view s').record = some (outcome (p.program o.pool) o.schedule o.input o.allowance) by
    unfold Machine.Whole Machine.record
    have : (M.view (M.run text o).1).limit = true ∨ ((M.run text o).2 = .done ∧
        (M.view (M.run text o).1).record = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) := by
      rcases key with ⟨r, h1, h2⟩ | ⟨s', h1, h2⟩
      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h]; exact .inl h2
      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h]; exact .inr ⟨rfl, h2⟩
    rcases this with h | ⟨h1, h2⟩
    · refine ⟨fun ⟨h3, h4⟩ => ?_, fun h3 => by rw [h] at h3; cases h3⟩
      have := (A.r_exit T h3).2
      rw [h, h4] at this; simp at this
    · refine ⟨fun _ => h2, fun h => ⟨A.r_done T h1 h, ?_⟩⟩
      cases hg : (M.view (M.run text o).1).guard with
      | false => rfl
      | true => rw [A.r_guard T hg] at h; cases h
  -- the entry's definition
  have fits' := fits
  simp only [Source.fits, Bool.and_eq_true, decide_eq_true_eq] at fits'
  obtain ⟨E, hE, one⟩ : ∃ E, p.defs[0]? = some E ∧ E.parameters.length = 1 := by
    have := fits'.1
    cases h : p.defs with
    | nil => rw [h] at this; simp at this
    | cons E ds => rw [h] at this; exact ⟨E, rfl, by simpa using this⟩
  have hn : (firstRows p.defs 1)[0]? = some 1 := by
    cases h : p.defs with
    | nil => rw [h] at hE; simp at hE
    | cons E ds => rfl
  have st := Source.stood tree has fits ord hE hn
  have all : ∀ F h, t.fn F = some h → ∃ n D, h = D.fun false F n ∧ Stood p o t F n D := by
    intro F h hh
    have hmem := List.mem_of_find?_eq_some hh
    have hnum := List.find?_some hh
    rw [tree] at hmem
    obtain ⟨f, -, hf⟩ := List.mem_flatMap.1 hmem
    obtain ⟨D, n, hD, hn, h1 | ⟨-, h1⟩⟩ := mem_funsOf hf
    · subst h1
      simp only [Defn.fun, Bool.false_eq_true, ite_false, Option.some.injEq, decide_eq_true_eq] at hnum
      subst hnum
      exact ⟨n, D, rfl, Source.stood tree has fits ord hD hn⟩
    · subst h1; simp [Defn.fun] at hnum
  have hroot : t.root = some (E.fun true 0 1) := by
    have hin : E.fun true 0 1 ∈ t.funs := by
      rw [tree]
      simp only [Open.ordered, Bool.and_eq_true, List.all_eq_true, List.mem_range, List.contains_iff_mem] at ord
      refine List.mem_flatMap.2 ⟨0, ord.2 0 (List.getElem?_eq_some_iff.1 hE).1, ?_⟩
      unfold Source.funsOf
      rw [hE, hn]; simp
    have some : t.root.isSome = true := by
      unfold CText.root
      rw [List.find?_isSome]
      exact ⟨_, hin, by simp [Defn.fun]⟩
    obtain ⟨h, hh⟩ := Option.isSome_iff_exists.1 some
    have hmem := List.mem_of_find?_eq_some hh
    have hnum := List.find?_some hh
    rw [tree] at hmem
    obtain ⟨f, -, hf⟩ := List.mem_flatMap.1 hmem
    obtain ⟨D, n, hD, hn', h1 | ⟨h0, h1⟩⟩ := mem_funsOf hf
    · subst h1; simp [Defn.fun] at hnum
    · subst h0
      rw [hE] at hD; rw [hn] at hn'; cases hD; cases hn'
      rw [hh, h1]
  generalize hg : E.fun true 0 1 = g at hroot
  have hbehind : behind g.body = ending true (E.root + 1) := by rw [← hg]; exact E.behind_fun true 0 1
  -- what a stop leads to
  have stopped : Ended M text o t g [] (outcome (p.program o.pool) o.schedule o.input o.allowance) →
      Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧
        (M.view s').record = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
    rintro (⟨s', h', h⟩ | h)
    case inr => exact absurd h sane
    rw [hbehind] at h'
    rcases h with h | h
    · exact .inl (ending_limit A T _ _ h' h)
    · exact ending_stopped A T _ _ h' _ h
  -- the entry
  have hb := A.r_begin T
  have h0 : M.At text o t [(g, .orStop (.step 0) :: ((if E.body.jumps (some 0) then [.body] else []) ++ E.main true 0 1))] (M.atRoot text o) := by
    have := Machine.At.start (M := M) (text := text) (o := o) hroot
    rw [← hg] at this ⊢
    exact this
  have row0 : t.rows[0]? = some (rowOf E.name "entry" none .entry 0 0 0 0 0 none 0 (0, 0) none) := by
    rw [tree]
    have : p.defs.head? = some E := by rw [List.head?_eq_getElem?]; exact hE
    simp [Source.tree, Source.rows, this]
  have ready : (M.view (M.atRoot text o)).Ready := by rw [hb]; exact ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩
  have due : t.due o (M.view (M.atRoot text o)).cells 0 = some ⟨⟨E.name, "entry"⟩, entryQuote, o.input, 0⟩ := by
    simp only [CText.due, row0, site_row, Option.bind_eq_bind, Option.bind_some]; rfl
  have start_eq : outcome (p.program o.pool) o.schedule o.input o.allowance =
      run (p.program o.pool) o.schedule ⟨.enter o.input, [], (M.view (M.atRoot text o)).bal, (M.view (M.atRoot text o)).trace⟩ := by rw [hb]; rfl
  rw [start_eq] at stopped ⊢
  rcases step_beside A T h0 ready due (by rw [hb]) (P := p.program o.pool) (c := .enter o.input) (k := [])
      (c' := .transfer 0 [o.input]) (k' := []) (by simp [plan, Program.entrySite, Source.program, hE]) with ⟨s1, b1, tr1, h1, v1, -, r1⟩ | h
  case inr => exact stopped (.inl h)
  rw [r1] at stopped ⊢
  -- the body, with all calls and jumps
  have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
  have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
  have cells1 : (M.view s1).cells = fun j => [o.input][j]? := by
    rw [v1, hb]; funext j; cases j <;> simp [put]
  have round := rounds A T _ (calls_beside A T all _) st true s1 [] [o.input] (by rw [hg]; exact E.past_body true 0 1 h1) ready1 cells1 one.symm (Nat.le_refl _)
  rw [bt1.1, bt1.2, hg] at round
  rcases round with ⟨s2, v, us, b2, tr2, h2, v2, l2, -, r2⟩ | h
  case inr => exact stopped h
  have final : run (p.program o.pool) o.schedule ⟨.ret v, [], b2, tr2⟩ = ⟨.returned v, b2, tr2⟩ := run_stop rfl
  rw [r2, final]
  -- the value goes out
  have pos : 1 ≤ E.root := by simp only [Defn.root]; omega
  simp only [Defn.leave, one, ite_true, List.cons_append, List.append_assoc, List.nil_append] at h2
  replace h2 : M.At text o t [(g, .orStop (.move E.root) :: .orInvalid (.release 0) :: .projectOrStop :: .orInvalid .releaseResult :: .returnDone :: .label ::
    ending true (E.root + 1))] s2 := h2
  have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
  have res2 : (M.view s2).result = none := by rw [v2, v1, hb]
  have mv := A.r_move T h2 v ready2.2.2.1 (by rw [v2]; simp [put]) res2
  have h3 := at_orStop h2
  rw [ite_eq_left mv.1] at h3
  generalize (M.call text o (.move E.root) s2).1 = s3 at mv h3
  have rel := A.r_release T h3 (us[0]'(by omega)) (by rw [mv.2]; exact ready2.2.2.1) (by
    rw [mv.2, v2]; simp only [put]; rw [ite_eq_right (by omega), ite_eq_right (by omega)]; exact List.getElem?_eq_getElem _)
  have h4 := at_orInvalid h3 rel.1
  generalize (M.call text o (.release 0) s3).1 = s4 at rel h4
  have ready4 : (M.view s4).Ready := by rw [rel.2, mv.2]; exact ready2
  have res4 : (M.view s4).result = some v := by rw [rel.2, mv.2]
  have bt4 : (M.view s4).bal = b2 ∧ (M.view s4).trace = tr2 := by rw [rel.2, mv.2, v2]; exact ⟨rfl, rfl⟩
  rcases A.r_project T h4 v ready4 res4 with hl | ⟨hy, h5⟩
  · -- the last line isn't taken
    refine .inl ?_
    by_cases hy : (M.call text o .project s4).2 = true
    · have h5 := h4.next (l' := .orInvalid .releaseResult :: .returnDone :: .label :: ending true (E.root + 1)) (s' := (M.call text o .project s4).1) (by simp only [Machine.line, hy, ite_true])
      have hl' := (A.r_limit T h5 hl).1 .releaseResult (by simp [callsOf])
      by_cases hz : (M.call text o .releaseResult (M.call text o .project s4).1).2 = true
      · exact back_limited (at_orInvalid h5 hz) rfl hl'
      · exact back_limited h5 (by simp only [Machine.line, hz]; rfl) hl'
    · by_cases hs : (M.view (M.call text o .project s4).1).short = true
      · have h5 := h4.next (l' := behind g.body) (s' := (M.call text o .project s4).1) (by simp [Machine.line, hy, hs])
        rw [hbehind] at h5
        exact ending_limit A T _ _ h5 hl
      · exact back_limited h4 (st := .invalid) (by simp only [Machine.line, hy, hs]; rfl) hl
  · have h6 := h4.next (l' := .orInvalid .releaseResult :: .returnDone :: .label :: ending true (E.root + 1)) (s' := (M.call text o .project s4).1) (by simp only [Machine.line, hy, ite_true])
    have out := A.r_releaseResult T h6 v (by rw [h5]; exact ready4.2.2.1) (by rw [h5]; exact res4)
    refine .inr ⟨_, ⟨_, _, _, at_orInvalid h6 out.1, rfl⟩, ?_⟩
    rw [out.2, h5, bt4.1, bt4.2]

end LoomText
