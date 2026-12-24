import Text.Right
/-
The suppositions don't contradict each other, and they leave room for limits: here are machines, made of nothing but `Memory`, for
which all of them hold and which take every offer. One never meets a limit. The others meet one when a certain number of events is
paid, or at the line that announces a certain choice, or at the one that selects a path: no storage for the next line (`short`), a
fault, or a stop by a guard, after which a whole record is written that isn't the program's. They are no models of GCC; they only show
that `text_right` isn't true for want of a machine.
-/
namespace LoomText
open LoomE3

/-- Where a machine meets a limit: before the event with this number, counted from 0; at `a1_enter` for this row; at `a1_select` for this
row; or never. And which of the two variables of the runtime it sets then. -/
structure Weak where
  before : Option Nat := none
  enter : Option Nat := none
  select : Option Nat := none
  short : Bool := false
  fault : Bool := false

/-- What such a machine leaves behind when it meets its limit. -/
def Weak.meets (w : Weak) (m : Memory) : Memory := { m with limit := true, short := w.short, fault := w.fault }

def modelCall (w : Weak) (text : String) (o : Offer) (c : Call) (m : Memory) : Memory × Bool :=
  match c with
  | .step i =>
    if w.before = some m.trace.length then (w.meets m, false) else
    match (read text).bind fun t => t.due o m.cells i with
    | some d =>
      match pay o.schedule d.site d.quote (.ret d.value) [] m.bal m.trace with
      | .go c => ({ m with cells := put m.cells d.dest (some d.value), bal := c.bal, trace := c.trace }, true)
      | .stop e => ({ m with stop := some e.result, bal := e.bal, trace := e.trace }, false)
    | none => ({ m with fault := true }, false)
  | .bind i =>
    match (read text).bind fun t => t.moves i with
    | some (a, b) => ({ m with cells := put (put m.cells a none) b (m.cells a) }, true)
    | none => ({ m with fault := true }, false)
  | .enter i => if w.enter = some i then (w.meets m, false) else (m, true)
  | .release i | .clean i => ({ m with cells := put m.cells i none }, true)
  | .releaseResult | .cleanResult => ({ m with result := none }, true)
  | .move i => ({ m with cells := put m.cells i none, result := m.cells i }, true)
  | .project => ({ m with record := some ⟨m.stop.getD (.returned (m.result.getD .empty)), m.bal, m.trace⟩ }, true)

def modelSelect (w : Weak) (text : String) (i : Nat) (m : Memory) : Memory × Option Nat :=
  if w.select = some i then (w.meets m, none) else
  match (read text).bind fun t => t.way m.cells i with
  | some y => ({ m with cells := y.move m.cells }, some y.path)
  | none => ({ m with fault := true }, none)

def modelStart (o : Offer) : Memory := ⟨fun _ => none, none, o.allowance, [], none, none, false, false, false, false⟩

/-- Everything but `run` and `exit`: what `Machine.line` needs. -/
def modelParts (w : Weak) : Machine where
  State := Memory
  view := id
  taken := fun _ _ => True
  atRoot := fun _ o => modelStart o
  call := modelCall w
  select := fun text _ i m => modelSelect w text i m
  abandon := fun _ _ m => m
  run := fun _ o => (modelStart o, .invalid)
  exit := fun _ _ => 0

/-- Lines without a jump, one after another. -/
def exec (w : Weak) (text : String) (o : Offer) : List Stmt → Nat → Memory → Memory × Status
  | _, 0, m => (m, .invalid)
  | l, fuel + 1, m =>
    match (modelParts w).line text o (behind (((read text).map CText.body).getD [])) l m with
    | some (.on l' m') => exec w text o l' fuel m'
    | some (.back m' st) => (m', st)
    | none => (m, .invalid)

/-- Steps enough for every way through the lines. -/
def weight : List Stmt → Nat
  | [] => 0
  | .sweep n :: l => n + 1 + weight l
  | _ :: l => 1 + weight l

def modelRun (w : Weak) (text : String) (o : Offer) : Memory × Status :=
  let body := ((read text).map CText.body).getD []
  exec w text o body (weight body + weight (behind body) + 1) (modelStart o)

def model (w : Weak) : Machine :=
  { modelParts w with
    run := modelRun w
    exit := fun text o => if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.limit = false then 0 else 3 }

/-! ## What it does is what the lines say -/

/-- A line that can jump behind the label. -/
def Stmt.jumps : Stmt → Bool
  | .orStop _ | .projectOrStop | .select _ => true
  | _ => false

/-- With D blocks open around it, the list closes them all and ends with the last line of the function; `if(b==0) {` stands only behind a
`select`, and `after` says that one was just there. -/
def ends : (D : Nat) → (after : Bool) → List Stmt → Bool
  | _, _, [] => false
  | D, f, .path k :: l => if k = 0 then f && ends (D + 1) false l else D ≠ 0 && ends D false l
  | D, _, .join :: l => D ≠ 0 && ends (D - 1) false l
  | D, _, .select _ :: l => ends D true l
  | D, _, .returnProject :: l => D = 0 && l.isEmpty
  | D, _, _ :: l => ends D false l

/-- The list can't be left at its end. -/
def Sound (l : List Stmt) : Prop := ∃ D, ends D false l = true

theorem ends_shut {D : Nat} {l : List Stmt} (h : Shut l) (f : Bool) : ends D f l = ends D false l := by
  cases l with
  | nil => rfl
  | cons x l => cases x <;> first | rfl | (simp only [Shut] at h; simp [ends, h])

theorem ends_releases (D f l) (ds : List Nat) (h : Shut l) : ends D f (releases ds ++ l) = ends D false l := by
  unfold releases
  induction ds.reverse generalizing f with
  | nil => exact ends_shut h f
  | cons d ds ih => simpa [ends] using ih false

mutual
theorem Form.ends_code : ∀ (e : Form) (n v b w D : Nat) (f : Bool) (l : List Stmt), Shut l → ends D f (e.code n v b w ++ l) = ends D false l
  | .loc _ _, _, _, _, _, _, _, _, _ | .lit _ _, _, _, _, _, _, _, _, _ => by simp [Form.code, ends]
  | .letIn _ a e, n, v, b, w, D, f, l, h => by
    simp only [Form.code, List.append_assoc, List.cons_append, List.nil_append]
    rw [a.ends_code _ _ _ _ _ _ _ (by exact trivial)]; simp only [ends]; rw [e.ends_code _ _ _ _ _ _ _ (by exact trivial)]; rfl
  | .op _ _ es, n, v, b, w, D, f, l, h => by
    simp only [Form.code, List.append_assoc, List.cons_append]
    rw [es.ends_code _ _ _ _ _ _ (by exact trivial)]; simp only [ends]; exact ends_releases _ _ _ _ h
  | .caseOf _ e _ ps, n, v, b, w, D, f, l, h => by
    have := ps.ends_code (n + e.size) (v + e.lets) b w 0 D true l h (fun _ => rfl)
    simp only [ite_true] at this
    simp only [Form.code, List.append_assoc, List.cons_append, ends]
    rw [e.ends_code _ _ _ _ _ _ _ (by exact trivial)]; simp only [ends]; exact this
theorem Forms.ends_code : ∀ (es : Forms) (n v b D : Nat) (f : Bool) (l : List Stmt), Shut l → ends D f (es.code n v b ++ l) = ends D false l
  | .nil, _, _, _, _, f, _, h => ends_shut h f
  | .cons e es, n, v, b, D, f, l, h => by
    simp only [Forms.code, List.append_assoc]
    rw [e.ends_code _ _ _ _ _ _ _ (es.shut _ _ _ _ h), es.ends_code _ _ _ _ _ _ h]
theorem Paths.ends_code : ∀ (ps : Paths) (n v b w k D : Nat) (f : Bool) (l : List Stmt), Shut l → (k = 0 → f = true) →
    ends (if k = 0 then D else D + 1) f (ps.code n v b w k ++ l) = ends D false l
  | .nil, _, _, _, _, k, D, f, l, h, _ => by
    by_cases hk : k = 0
    · simpa [Paths.code, hk] using ends_shut h f
    · simp [Paths.code, hk, ends]
  | .els e, n, v, b, w, k, D, f, l, h, hf => by
    have := e.ends_code n v b w (D + 1) false (.join :: l) trivial
    by_cases hk : k = 0
    · simp [Paths.code, hk, ends, hf hk]; simpa [ends, hk] using this
    · simp [Paths.code, hk, ends]; simpa [ends] using this
  | .arm _ e ps, n, v, b, w, k, D, f, l, h, hf => by
    have h2 := ps.ends_code (n + e.size) v b w (k + 1) D false l h (by simp)
    have h1 := e.ends_code n (v + 1) b w (D + 1) false (.orInvalid (.release v) :: (ps.code (n + e.size) v b w (k + 1) ++ l)) trivial
    simp only [Nat.add_eq_zero_iff, Nat.one_ne_zero, and_false, ite_false] at h2
    simp only [ends, h2] at h1
    by_cases hk : k = 0
    · subst hk; simp [Paths.code, ends, hf rfl]; exact h1
    · simp [Paths.code, hk, ends]; exact h1
end

theorem later_sound (b : Option Nat) : ∀ (l : List Stmt) (d D : Nat) (f : Bool), ends (D + 1 + d) f l = true → Sound (later b d l)
  | [], _, _, _, h => by simp [ends] at h
  | .path k :: l, d, D, f, h => by
    simp only [ends] at h
    simp only [later]
    split at h
    · next hk =>
      simp only [Bool.and_eq_true] at h
      rw [ite_eq_left hk]; exact later_sound b l (d + 1) D false (by rw [show D + 1 + (d + 1) = D + 1 + d + 1 by omega]; exact h.2)
    · next hk =>
      simp only [Bool.and_eq_true] at h
      rw [ite_eq_right hk]
      split
      · exact ⟨_, h.2⟩
      · exact later_sound b l d D false h.2
  | .join :: l, 0, D, f, h => by simp only [ends, Bool.and_eq_true] at h; exact ⟨_, h.2⟩
  | .join :: l, d + 1, D, f, h => by simp only [ends, Bool.and_eq_true] at h; exact later_sound b l d D false h.2
  | .returnProject :: l, d, D, f, h => by simp [ends] at h
  | .select _ :: l, d, D, f, h => later_sound b l d D true h
  | .orStop _ :: l, d, D, f, h | .orInvalid _ :: l, d, D, f, h | .projectOrStop :: l, d, D, f, h | .returnDone :: l, d, D, f, h
  | .label :: l, d, D, f, h | .ifFault :: l, d, D, f, h | .sweep _ :: l, d, D, f, h | .abandon :: l, d, D, f, h | .ifShort :: l, d, D, f, h =>
    later_sound b l d D false h

theorem branch_sound (b : Nat) {l : List Stmt} {D : Nat} (h : ends D true l = true) : Sound (branch b l) := by
  unfold branch
  split
  · next l =>
    simp only [ends, ite_true, Bool.true_and] at h
    split
    · exact ⟨_, h⟩
    · exact later_sound _ l 0 D false h
  · next hl =>
    refine ⟨D, ?_⟩
    rw [← ends_shut ?_ true]; exact h
    cases l with
    | nil => trivial
    | cons x l => cases x <;> first | trivial | (intro hk; subst hk; exact hl _ rfl)

/-- Seen from later on a list is no longer than before. -/
theorem later_weight (b : Option Nat) : ∀ (d : Nat) (l : List Stmt), weight (later b d l) ≤ weight l ∧
    ((later b d l).any Stmt.jumps = true → l.any Stmt.jumps = true)
  | _, [] => by simp [later]
  | d, .path k :: l => by
    have h1 := later_weight b (d + 1) l
    have h2 := later_weight b d l
    simp only [later, weight, List.any_cons, Stmt.jumps, Bool.false_or]
    split
    · exact ⟨by omega, h1.2⟩
    · split
      · exact ⟨by omega, id⟩
      · exact ⟨by omega, h2.2⟩
  | 0, .join :: l => by simp only [later, weight, List.any_cons, Stmt.jumps, Bool.false_or]; exact ⟨by omega, id⟩
  | d + 1, .join :: l => by
    have := later_weight b d l
    simp only [later, weight, List.any_cons, Stmt.jumps, Bool.false_or]; exact ⟨by omega, this.2⟩
  | d, .orStop _ :: l | d, .orInvalid _ :: l | d, .projectOrStop :: l | d, .returnDone :: l | d, .label :: l | d, .ifFault :: l
  | d, .sweep _ :: l | d, .abandon :: l | d, .ifShort :: l | d, .returnProject :: l | d, .select _ :: l => by
    have := later_weight b d l
    simp only [later, weight, List.any_cons, Bool.or_eq_true]
    exact ⟨by omega, fun h => .inr (this.2 h)⟩

theorem branch_weight (b : Nat) (l : List Stmt) : weight (branch b l) ≤ weight l ∧ ((branch b l).any Stmt.jumps = true → l.any Stmt.jumps = true) := by
  unfold branch
  split
  · next l =>
    have := later_weight (some b) 0 l
    simp only [weight, List.any_cons, Stmt.jumps, Bool.false_or]
    split
    · exact ⟨by omega, id⟩
    · exact ⟨by omega, this.2⟩
  · exact ⟨Nat.le_refl _, id⟩

/-- What the next lines are, and that they are fewer, unless there was a jump. -/
theorem line_on {w : Weak} {text o stop} {l l' : List Stmt} {m m' : Memory} (h : (model w).line text o stop l m = some (.on l' m'))
    (hc : Sound l) :
    (l' = stop ∧ l.any Stmt.jumps = true ∧ 1 ≤ weight l) ∨ (Sound l' ∧ weight l' < weight l ∧ (l'.any Stmt.jumps = true → l.any Stmt.jumps = true)) := by
  obtain ⟨D, hc⟩ := hc
  unfold Machine.line at h
  split at h
  case h_12 _ i l =>
    simp only [Option.some.injEq] at h
    split at h
    · next b _ =>
      obtain ⟨rfl, -⟩ := Then.on.inj h
      have := branch_weight b l
      exact .inr ⟨branch_sound b hc, by simp only [weight]; omega, fun h => by simp [Stmt.jumps, this.2 h]⟩
    · obtain ⟨rfl, -⟩ := Then.on.inj h
      exact .inl ⟨rfl, by simp [Stmt.jumps], by simp only [weight]; omega⟩
  case h_13 _ k l =>
    split at h
    · contradiction
    · next hk =>
      simp only [Option.some.injEq] at h
      obtain ⟨rfl, -⟩ := Then.on.inj h
      have := later_weight none 0 l
      simp only [ends, hk, ite_false, Bool.and_eq_true, decide_eq_true_eq] at hc
      obtain ⟨D, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hc.1
      exact .inr ⟨later_sound none l 0 D false hc.2, by simp only [weight]; omega, fun h => by simp [Stmt.jumps, this.2 h]⟩
  case h_14 _ l =>
    simp only [Option.some.injEq] at h
    obtain ⟨rfl, -⟩ := Then.on.inj h
    simp only [ends, Bool.and_eq_true] at hc
    exact .inr ⟨⟨_, hc.2⟩, by simp only [weight]; omega, fun h => by simpa [Stmt.jumps] using h⟩
  all_goals (try simp only [Option.some.injEq] at h)
  all_goals (try split at h) <;> (try split at h)
  all_goals (try contradiction)
  all_goals
    obtain ⟨rfl, -⟩ := Then.on.inj h
    first
      | exact .inl ⟨rfl, by simp [Stmt.jumps], by simp [weight] <;> try omega⟩
      | exact .inr ⟨⟨D, hc⟩, by simp [weight] <;> try omega, fun h => by simp_all [Stmt.jumps]⟩

theorem line_some {w : Weak} {text o stop} {l : List Stmt} {m : Memory} (hc : Sound l) :
    ∃ x, (model w).line text o stop l m = some x := by
  obtain ⟨D, hc⟩ := hc
  unfold Machine.line
  split
  case h_13 _ k l =>
    by_cases hk : k = 0
    · simp [ends, hk] at hc
    · exact ⟨_, by rw [ite_eq_right hk]⟩
  all_goals first | exact ⟨_, rfl⟩ | simp [ends] at hc

theorem line_parts (w : Weak) (text o stop l) (m : Memory) : (modelParts w).line text o stop l m = (model w).line text o stop l m := by
  unfold Machine.line
  split <;> rfl

theorem exec_returns {w : Weak} {text o t} (hr : (((read text).map CText.body).getD []) = t.body) (hs : Sound (behind t.body))
    (hj : (behind t.body).any Stmt.jumps = false) : ∀ (fuel : Nat) (l : List Stmt) (m : Memory), Sound l →
    weight l + (if l.any Stmt.jumps then weight (behind t.body) else 0) < fuel → (model w).At text o t l m →
    (model w).Returns text o t (exec w text o l fuel m)
  | 0, _, _, _, h, _ => by omega
  | fuel + 1, l, m, hc, h, here => by
    obtain ⟨x, hx⟩ := line_some (w := w) (text := text) (o := o) (stop := behind t.body) (m := m) hc
    have hx' : (modelParts w).line text o (behind (((read text).map CText.body).getD [])) l m = some x := by
      rw [hr, line_parts]; exact hx
    unfold exec
    rw [hx']
    cases x with
    | back m' st => exact ⟨l, m, here, hx⟩
    | on l' m' =>
      refine exec_returns hr hs hj fuel l' m' ?_ ?_ (here.next hx)
      · rcases line_on hx hc with ⟨rfl, -⟩ | ⟨h', -⟩
        · exact hs
        · exact h'
      · rcases line_on hx hc with ⟨rfl, h1, h2⟩ | ⟨-, h1, h2⟩
        · rw [hj]; rw [h1] at h; simp only [ite_true, Bool.false_eq_true, ite_false] at h ⊢; omega
        · by_cases hy : l'.any Stmt.jumps = true
          · rw [h2 hy] at h; rw [hy]; simp only [ite_true] at h ⊢; omega
          · rw [ite_eq_right hy]; split at h <;> omega

theorem model_returns (w : Weak) {text o t} (T : (model w).Taken text o t) : (model w).Returns text o t ((model w).run text o) := by
  obtain ⟨p, laid⟩ := T.laid
  simp only [Source.laid, Bool.and_eq_true, decide_eq_true_eq] at laid
  obtain ⟨hb, -⟩ := behind_laid laid.1.1.1.1
  have hr : (((read text).map CText.body).getD []) = t.body := by simp [T.tree]
  have hs : Sound (behind t.body) := by rw [hb]; exact ⟨0, rfl⟩
  have hc : Sound t.body := by
    refine ⟨0, ?_⟩
    rw [laid.1.1.1.1]
    simp only [Source.tree, ends]
    rw [p.body.ends_code _ _ _ _ _ _ _ (by exact trivial)]; rfl
  have := exec_returns (w := w) (o := o) hr hs (by rw [hb]; rfl) (weight t.body + weight (behind t.body) + 1) t.body (modelStart o) hc
    (by split <;> omega) .start
  show (model w).Returns text o t (modelRun w text o)
  unfold modelRun
  rw [hr]; exact this

theorem select_limit (w text i m) (h : m.limit = true) : (modelSelect w text i m).1.limit = true := by
  unfold modelSelect
  repeat' split
  all_goals simp_all [Weak.meets]

theorem call_limit (w text o c m) (h : m.limit = true) : (modelCall w text o c m).1.limit = true := by
  unfold modelCall
  repeat' split
  all_goals simp_all [Weak.meets]

theorem at_keeps {M : Machine} {text o t} {Q : M.State → Prop} (start : Q (M.atRoot text o))
    (step : ∀ l s l' s', M.line text o (behind t.body) l s = some (.on l' s') → Q s → Q s') {l s} (h : M.At text o t l s) : Q s := by
  induction h with
  | start => exact start
  | next _ e ih => exact step _ _ _ _ e ih

/-- What no call changes the run doesn't change. -/
theorem run_keeps (w : Weak) {text o t} (T : (model w).Taken text o t) (g : Memory → Bool) (call : ∀ c m, g (modelCall w text o c m).1 = g m)
    (select : ∀ i m, g (modelSelect w text i m).1 = g m) : g (modelRun w text o).1 = g (modelStart o) := by
  have line : ∀ stop l (m : Memory) x, (model w).line text o stop l m = some x → (match x with | .on _ m' | .back m' _ => g m') = g m := by
    intro stop l m x h
    unfold Machine.line at h
    split at h
    case h_12 =>
      simp only [Option.some.injEq] at h
      split at h <;> (subst h; exact select _ _)
    all_goals (try simp only [Option.some.injEq] at h)
    all_goals (try split at h) <;> (try split at h)
    all_goals (try contradiction)
    all_goals (try simp only [Option.some.injEq] at h)
    all_goals subst h; first | rfl | exact call _ _
  obtain ⟨l, m, h1, h2⟩ := model_returns w T
  have h3 : g m = g (modelStart o) :=
    at_keeps (Q := fun m : Memory => g m = g (modelStart o)) rfl (fun _ _ _ _ e h => (line _ _ _ _ e).trans h) h1
  exact (line _ _ _ _ h2).trans h3

theorem guard_model (w : Weak) {text o t} (T : (model w).Taken text o t) : (modelRun w text o).1.guard = false := by
  refine run_keeps w T (·.guard) (fun c m => ?_) (fun i m => ?_)
  · unfold modelCall; repeat' split
    all_goals rfl
  · unfold modelSelect; repeat' split
    all_goals rfl

/-- All suppositions hold for each of them. -/
theorem model_assumed (w : Weak) : Assumed (model w) where
  c_run T := .inr (model_returns w T)
  r_begin T := rfl
  r_step := by
    intro text o t T i l s _ d ready due empty
    replace due : t.due o s.cells i = some d := due
    replace ready : s.Ready := ready
    show ((modelCall w text o (.step i) s).2 = false ∧ (modelCall w text o (.step i) s).1.limit = true) ∨
      match pay o.schedule d.site d.quote (.ret d.value) [] s.bal s.trace with
      | .go c => (modelCall w text o (.step i) s).2 = true ∧ (modelCall w text o (.step i) s).1 =
          { s with cells := put s.cells d.dest (some d.value), bal := c.bal, trace := c.trace }
      | .stop e => (modelCall w text o (.step i) s).2 = false ∧ (modelCall w text o (.step i) s).1.Stopped e
    have : ((read text).bind fun t => t.due o s.cells i) = some d := by rw [T.tree]; exact due
    simp only [modelCall]
    by_cases hw : w.before = some s.trace.length
    · exact .inl (by simp [hw, Weak.meets])
    · refine .inr ?_
      simp only [hw, ite_false, this]
      split
      · next h => simp
      · next h =>
        obtain ⟨h1, h2, h3, h4, h5, h6⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5, h6]
  r_bind := by
    intro text o t T i l s _ a b v ready moves full empty
    refine .inr ?_
    replace full : s.cells a = some v := full
    have : ((read text).bind fun t => t.moves i) = some (a, b) := by rw [T.tree]; exact moves
    show (modelCall w text o (.bind i) s).2 = true ∧ (modelCall w text o (.bind i) s).1 = { s with cells := put (put s.cells a none) b (some v) }
    simp [modelCall, this, full]
  r_enter := by
    intro text o t T i l s _ ready op
    show ((modelCall w text o (.enter i) s).2 = false ∧ (modelCall w text o (.enter i) s).1.limit = true) ∨
      ((modelCall w text o (.enter i) s).2 = true ∧ (modelCall w text o (.enter i) s).1 = s)
    simp only [modelCall]
    split
    · exact .inl ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
  r_select := by
    intro text o t T i l s _ y ready way empty
    replace way : t.way s.cells i = some y := way
    have : ((read text).bind fun t => t.way s.cells i) = some y := by rw [T.tree]; exact way
    show ((modelSelect w text i s).2 = none ∧ (modelSelect w text i s).1.limit = true) ∨
      ((modelSelect w text i s).2 = some y.path ∧ (modelSelect w text i s).1 = { s with cells := y.move s.cells })
    simp only [modelSelect, this]
    split
    · exact .inl ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
  r_release := by intros; exact ⟨rfl, rfl⟩
  r_releaseResult := by intros; exact ⟨rfl, rfl⟩
  r_clean := by intros; exact ⟨rfl, rfl⟩
  r_abandon := by intros; rfl
  r_move := by
    intro text o t T i l s _ v hf hc hr
    replace hc : s.cells i = some v := hc
    refine ⟨rfl, ?_⟩
    show (modelCall w text o (.move i) s).1 = { s with cells := put s.cells i none, result := some v }
    simp [modelCall, hc]
  r_project := by
    intro text o t T l s _ v ready hr
    replace hr : s.result = some v := hr
    refine .inr ⟨rfl, ?_⟩
    show (modelCall w text o .project s).1 = { s with record := some ⟨.returned v, s.bal, s.trace⟩ }
    simp [modelCall, hr, show s.stop = none from ready.1]
  r_projectStop := by
    intro text o t T l s _ e h
    replace h : s.Stopped e := h
    refine .inr ⟨rfl, ?_, ?_, ?_⟩
    · show (modelCall w text o .project s).1.record = some e
      simp [modelCall, h.1, h.2.1, h.2.2.1]
    · exact h.2.2.2.2.2.2.1
    · exact h.2.2.2.2.2.2.2
  r_limit := by intro text o t T l s _ h; exact ⟨fun c _ => call_limit w text o c s h, fun _ => h, fun i _ => select_limit w text i s h⟩
  r_exit := by
    intro text o t T
    have guard := guard_model w T
    show (if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.limit = false then 0 else 3) = 0 ↔
      (modelRun w text o).2 = .done ∧ ((modelRun w text o).1.limit = false ∨ (modelRun w text o).1.guard = true)
    rw [guard]
    split <;> simp_all
  r_guard T := guard_model w T

/-! ## One never meets a limit, the others do -/

def strong : Machine := model {}

theorem strong_limit {text o t} (T : strong.Taken text o t) : (strong.view (strong.run text o).1).limit = false := by
  refine run_keeps {} T (·.limit) (fun c m => ?_) (fun i m => ?_)
  · unfold modelCall; repeat' split
    all_goals first | rfl | simp_all
  · unfold modelSelect; repeat' split
    all_goals first | rfl | simp_all

end LoomText
