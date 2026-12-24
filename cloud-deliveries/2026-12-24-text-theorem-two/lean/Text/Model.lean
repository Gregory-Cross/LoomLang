import Text.Right
/-
The suppositions don't contradict each other, and they leave room for limits: here are machines, made of nothing but `Memory`, for
which all of them hold and which take every offer. One never meets a limit. The others meet one when a certain number of events is
paid: no storage for the next line (`short`), a fault, or a stop by a guard, after which a whole record is written that isn't the
program's. They are no models of GCC; they only show that `text_right` isn't true for want of a machine.
-/
namespace LoomText
open LoomE3

/-- Where a machine meets a limit: before the event with this number, counted from 0, or never; and which of the two variables
of the runtime it sets then. -/
structure Weak where
  before : Option Nat
  short : Bool
  fault : Bool

def modelCall (w : Weak) (text : String) (o : Offer) (c : Call) (m : Memory) : Memory × Bool :=
  match c with
  | .step i =>
    if w.before = some m.trace.length then ({ m with limit := true, short := w.short, fault := w.fault }, false) else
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
  | .release i | .clean i => ({ m with cells := put m.cells i none }, true)
  | .releaseResult | .cleanResult => ({ m with result := none }, true)
  | .move i => ({ m with cells := put m.cells i none, result := m.cells i }, true)
  | .project => ({ m with record := some ⟨m.stop.getD (.returned (m.result.getD .empty)), m.bal, m.trace⟩ }, true)

def modelStart (o : Offer) : Memory := ⟨fun _ => none, none, o.allowance, [], none, none, false, false, false⟩

/-- Everything but `run` and `exit`: what `Machine.line` needs. -/
def modelParts (w : Weak) : Machine where
  State := Memory
  view := id
  taken := fun _ _ => True
  atRoot := fun _ o => modelStart o
  call := modelCall w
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
  | .orStop _ | .projectOrStop => true
  | _ => false

/-- The list can't be left at its end. -/
def closed (l : List Stmt) : Bool := l.getLast? = some .returnProject

theorem closed_tail {x : Stmt} {l : List Stmt} (h : closed (x :: l) = true) (hx : x ≠ .returnProject) : closed l = true := by
  cases l with
  | nil => simp [closed, hx] at h
  | cons y l => simpa [closed] using h

theorem closed_other {x y : Stmt} {l : List Stmt} (h : closed (x :: l) = true) (hx : x ≠ .returnProject) : closed (y :: l) = true := by
  have := closed_tail h hx
  cases l with
  | nil => simp [closed] at this
  | cons z l => simpa [closed] using this

/-- What the next lines are, and that they are fewer, unless there was a jump. -/
theorem line_on {w : Weak} {text o stop} {l l' : List Stmt} {m m' : Memory} (h : (model w).line text o stop l m = some (.on l' m'))
    (hc : closed l = true) :
    (l' = stop ∧ l.any Stmt.jumps = true ∧ 1 ≤ weight l) ∨ (closed l' = true ∧ weight l' < weight l ∧ (l'.any Stmt.jumps = true → l.any Stmt.jumps = true)) := by
  unfold Machine.line at h
  split at h
  all_goals (try simp only [Option.some.injEq] at h)
  all_goals (try split at h) <;> (try split at h)
  all_goals (try contradiction)
  all_goals
    obtain ⟨rfl, -⟩ := Then.on.inj h
    first
      | exact .inl ⟨rfl, by simp [Stmt.jumps], by simp [weight] <;> try omega⟩
      | (refine .inr ⟨?_, by simp [weight] <;> try omega, fun h => by simp_all [Stmt.jumps]⟩
         first
           | exact closed_tail hc (by simp)
           | exact closed_other hc (by simp))

theorem line_some {w : Weak} {text o stop} {l : List Stmt} {m : Memory} (hc : closed l = true) :
    ∃ x, (model w).line text o stop l m = some x := by
  unfold Machine.line
  split
  all_goals first | exact ⟨_, rfl⟩ | simp [closed] at hc

theorem line_parts (w : Weak) (text o stop l) (m : Memory) : (modelParts w).line text o stop l m = (model w).line text o stop l m := by
  unfold Machine.line
  split <;> rfl

theorem exec_returns {w : Weak} {text o t} (hr : (((read text).map CText.body).getD []) = t.body) (hs : closed (behind t.body) = true)
    (hj : (behind t.body).any Stmt.jumps = false) : ∀ (fuel : Nat) (l : List Stmt) (m : Memory), closed l = true →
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
  obtain ⟨hb, l, hl⟩ := behind_laid laid.1.1.1
  have hr : (((read text).map CText.body).getD []) = t.body := by simp [T.tree]
  have hs : closed (behind t.body) = true := by rw [hb]; rfl
  have hc : closed t.body = true := by
    rw [hl]
    simp only [closed, hb, ending, decide_eq_true_eq]
    simp
  have := exec_returns (w := w) (o := o) hr hs (by rw [hb]; rfl) (weight t.body + weight (behind t.body) + 1) t.body (modelStart o) hc
    (by split <;> omega) .start
  show (model w).Returns text o t (modelRun w text o)
  unfold modelRun
  rw [hr]; exact this

theorem call_limit (w text o c m) (h : m.limit = true) : (modelCall w text o c m).1.limit = true := by
  unfold modelCall
  repeat' split
  all_goals simp_all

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
    · exact .inl (by simp [hw])
    · refine .inr ?_
      simp only [hw, ite_false, this]
      split
      · next h => simp
      · next h =>
        obtain ⟨h1, h2, h3, h4, h5⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5]
  r_bind := by
    intro text o t T i l s _ a b v ready moves full empty
    refine .inr ?_
    replace full : s.cells a = some v := full
    have : ((read text).bind fun t => t.moves i) = some (a, b) := by rw [T.tree]; exact moves
    show (modelCall w text o (.bind i) s).2 = true ∧ (modelCall w text o (.bind i) s).1 = { s with cells := put (put s.cells a none) b (some v) }
    simp [modelCall, this, full]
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
    refine .inr ⟨rfl, ?_, ?_⟩
    · show (modelCall w text o .project s).1.record = some e
      simp [modelCall, h.1, h.2.1, h.2.2.1]
    · exact h.2.2.2.2.2.2
  r_limit := by intro text o t T l s _ h; exact ⟨fun c _ => call_limit w text o c s h, fun _ => h⟩
  r_exit := by
    intro text o t T
    show (if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.limit = false then 0 else 3) = 0 ↔
      (modelRun w text o).2 = .done ∧ (modelRun w text o).1.limit = false
    split <;> simp_all

/-! ## One never meets a limit, the others do -/

theorem at_keeps {M : Machine} {text o t} {Q : M.State → Prop} (start : Q (M.atRoot text o))
    (step : ∀ l s l' s', M.line text o (behind t.body) l s = some (.on l' s') → Q s → Q s') {l s} (h : M.At text o t l s) : Q s := by
  induction h with
  | start => exact start
  | next _ e ih => exact step _ _ _ _ e ih

def strong : Machine := model ⟨none, false, false⟩

theorem strong_limit {text o t} (T : strong.Taken text o t) : (strong.view (strong.run text o).1).limit = false := by
  have call : ∀ c m, (modelCall ⟨none, false, false⟩ text o c m).1.limit = m.limit := by
    intro c m; unfold modelCall; repeat' split
    all_goals first | rfl | simp_all
  have line : ∀ stop l (m : Memory) x, strong.line text o stop l m = some x → (match x with | .on _ m' | .back m' _ => m'.limit) = m.limit := by
    intro stop l m x h
    unfold Machine.line at h
    split at h
    all_goals (try simp only [Option.some.injEq] at h)
    all_goals (try split at h) <;> (try split at h)
    all_goals (try contradiction)
    all_goals subst h; first | rfl | exact call _ _
  obtain ⟨l, m, h1, h2⟩ := model_returns ⟨none, false, false⟩ T
  have h3 : (show Memory from m).limit = false :=
    at_keeps (Q := fun m : Memory => m.limit = false) rfl (fun _ _ _ _ e h => (line _ _ _ _ e).trans h) h1
  exact (line _ _ _ _ h2).trans h3

end LoomText
