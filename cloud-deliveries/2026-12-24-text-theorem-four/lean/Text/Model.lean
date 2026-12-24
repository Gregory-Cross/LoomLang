import Text.Right
/-
The suppositions don't contradict each other, and they leave room for limits: here are machines, made of nothing but `Memory`, for
which all of them hold and which take every offer. One never meets a limit. The others meet one when a certain number of events is
paid, at the line that announces a certain choice, at the one that selects a path, or at a call in a frame that is too deep: no storage for the next
line (`short`), a fault, or a stop by a guard, after which a whole record is written that isn't the program's. They are no models of GCC; they only show
that `text_right` isn't true for want of a machine.
-/
namespace LoomText
open LoomE3

/-! ## The way through the lines is only one -/

/-- One line further, in one function or from one to another. -/
inductive Machine.Step (M : Machine) (text : String) (o : Offer) (t : CText) : Stack → M.State → Stack → M.State → Prop where
  | next {g l S s l' s'} : M.line text o g l s = some (.on l' s') → M.Step text o t ((g, l) :: S) s ((g, l') :: S) s'
  | call {g F i cs sp l S s h} : t.fn F = some h →
      M.Step text o t ((g, .call F i cs sp :: l) :: S) s ((h, h.body) :: (g, .call F i cs sp :: l) :: S) (M.enter text o i cs s)
  | back {h l' g F i cs sp l S s s' st} : M.line text o h l' s = some (.back s' st) →
      M.Step text o t ((h, l') :: (g, .call F i cs sp :: l) :: S) s ((g, if st = .done then l else behind g.body) :: S) (M.leave text o s')

theorem Machine.Step.one {M : Machine} {text o t} {S S1 S2 : Stack} {s s1 s2 : M.State} (h1 : M.Step text o t S s S1 s1) (h2 : M.Step text o t S s S2 s2) :
    S1 = S2 ∧ s1 = s2 := by
  cases h1 with
  | next e => cases h2 with
    | next e' => rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩
    | call _ => simp [Machine.line] at e
    | back e' => rw [e] at e'; cases e'
  | call e => cases h2 with
    | next e' => simp [Machine.line] at e'
    | call e' => rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩
    | back e' => simp [Machine.line] at e'
  | back e => cases h2 with
    | next e' => rw [e] at e'; cases e'
    | call _ => simp [Machine.line] at e
    | back e' => rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩

/-- From here the lines lead to this return of `root`. -/
inductive Leads (M : Machine) (text : String) (o : Offer) (t : CText) : Stack → M.State → M.State × Status → Prop where
  | back {g l s s' st} : M.line text o g l s = some (.back s' st) → Leads M text o t [(g, l)] s (s', st)
  | on {S s S' s' r} : M.Step text o t S s S' s' → Leads M text o t S' s' r → Leads M text o t S s r

theorem Leads.one {M : Machine} {text o t S s r r'} (h : Leads M text o t S s r) (h' : Leads M text o t S s r') : r = r' := by
  induction h with
  | back h => cases h' with
    | back h2 => rw [h] at h2; cases h2; rfl
    | on h2 _ => cases h2 with
      | next h2 => rw [h] at h2; cases h2
      | call => simp [Machine.line] at h
  | on h _ ih => cases h' with
    | back h2 => cases h with
      | next h => rw [h] at h2; cases h2
      | call => simp [Machine.line] at h2
    | on h2 h3 => obtain ⟨rfl, rfl⟩ := h.one h2; exact ih h3

theorem Machine.At.leads {M : Machine} {text o t S s r} (h : M.At text o t S s) : Leads M text o t S s r →
    ∃ g, t.root = some g ∧ Leads M text o t [(g, g.body)] (M.atRoot text o) r := by
  induction h with
  | start h => exact fun l => ⟨_, h, l⟩
  | next _ e ih => exact fun h => ih (.on (.next e) h)
  | call _ e ih => exact fun h => ih (.on (.call e) h)
  | back _ e ih => exact fun h => ih (.on (.back e) h)

theorem Machine.Returns.one {M : Machine} {text o t r r'} (h : M.Returns text o t r) (h' : M.Returns text o t r') : r = r' := by
  obtain ⟨g, l, s, h1, h2⟩ := h
  obtain ⟨g', l', s', h3, h4⟩ := h'
  obtain ⟨f, hf, l1⟩ := h1.leads (.back h2)
  obtain ⟨f', hf', l2⟩ := h3.leads (.back h4)
  rw [hf] at hf'; cases hf'
  exact l1.one l2

/-! ## The machines -/

/-- Where a machine meets a limit: before the event with this number, counted from 0; at `a1_enter` for this row; at `a1_select` for this
row; at a call that waits, in the frame with this number, counted from 1; or never. And which of the two variables of the runtime it sets then. -/
structure Weak where
  before : Option Nat := none
  enter : Option Nat := none
  select : Option Nat := none
  deep : Option Nat := none
  short : Bool := false
  fault : Bool := false

/-- What such a machine leaves behind when it meets its limit. -/
def Weak.meets (w : Weak) (m : Memory) : Memory := { m with limit := true, short := w.short, fault := w.fault }

/-- What it remembers. -/
structure Toy where
  m : Memory
  pass : Nat → Option Value

def Toy.with (s : Toy) (m : Memory) : Toy := { s with m }

/-- The payment of a call. -/
def modelFee (o : Offer) (x : Site) (q : Quote) (m : Memory) : Memory × Bool :=
  match pay o.schedule x q (.ret .empty) [] m.bal m.trace with
  | .go c => ({ m with bal := c.bal, trace := c.trace }, true)
  | .stop e => ({ m with stop := some e.result, bal := e.bal, trace := e.trace }, false)

def modelCall (w : Weak) (text : String) (o : Offer) (c : Call) (s : Toy) : Memory × Bool :=
  match c with
  | .step i =>
    if w.before = some s.m.trace.length then (w.meets s.m, false) else
    match (read text).bind fun t => t.fee s.m.cells i with
    | some (x, q) =>
      if w.deep = some (s.m.below.length + 1) then
        ({ s.m with limit := true, guard := true, stop := some (.interrupted ⟨x, visitOf x s.m.trace, .hold, "stack guard"⟩ ⟨1, 0⟩) }, false)
      else modelFee o x q s.m
    | none =>
    match (read text).bind fun t => t.due o s.m.cells i with
    | some d =>
      match pay o.schedule d.site d.quote (.ret d.value) [] s.m.bal s.m.trace with
      | .go c => ({ s.m with cells := put s.m.cells d.dest (some d.value), bal := c.bal, trace := c.trace }, true)
      | .stop e => ({ s.m with stop := some e.result, bal := e.bal, trace := e.trace }, false)
    | none => ({ s.m with fault := true }, false)
  | .tail i =>
    match (read text).bind fun t => t.fee s.m.cells i with
    | some (x, q) => modelFee o x q s.m
    | none => ({ s.m with fault := true }, false)
  | .bind i =>
    match (read text).bind fun t => t.moves i with
    | some (a, b) => ({ s.m with cells := put (put s.m.cells a none) b (s.m.cells a) }, true)
    | none => ({ s.m with fault := true }, false)
  | .enter i => if w.enter = some i then (w.meets s.m, false) else (s.m, true)
  | .release i | .clean i => ({ s.m with cells := put s.m.cells i none }, true)
  | .releaseResult | .cleanResult => ({ s.m with result := none }, true)
  | .move i => ({ s.m with cells := put s.m.cells i none, result := s.m.cells i }, true)
  | .project => ({ s.m with record := some ⟨s.m.stop.getD (.returned (s.m.result.getD .empty)), s.m.bal, s.m.trace⟩ }, true)
  | .opened _ => (s.m, true)
  | .receive j => ({ s.m with cells := put s.m.cells j (s.pass j) }, true)
  | .ret i =>
    match s.m.below, (read text) with
    | (k, c) :: B, some t =>
      match t.rows[k]? with
      | some r => ({ s.m with cells := put s.m.cells i none, below := (k, put c r.dest (s.m.cells i)) :: B }, true)
      | none => ({ s.m with fault := true }, false)
    | _, _ => ({ s.m with fault := true }, false)
  | .jump i =>
    match (read text).bind fun t => t.arguments i with
    | some cs => ({ s.m with cells := fun j => if j < cs.length then handed s.m.cells cs j else without s.m.cells cs j }, true)
    | none => ({ s.m with fault := true }, false)

def modelSelect (w : Weak) (text : String) (i : Nat) (m : Memory) : Memory × Option Nat :=
  if w.select = some i then (w.meets m, none) else
  match (read text).bind fun t => t.way m.cells i with
  | some y => ({ m with cells := y.move m.cells }, some y.path)
  | none => ({ m with fault := true }, none)

def modelStart (o : Offer) : Toy := ⟨⟨fun _ => none, [], none, o.allowance, [], none, none, false, false, false, false⟩, fun _ => none⟩

def modelLeave (m : Memory) : Memory := match m.below with
  | (_, c) :: B => { m with cells := c, below := B }
  | [] => m

/-- Everything but `run` and `exit`: what the lines need. -/
def modelParts (D : Nat) (w : Weak) : Machine where
  State := Toy
  view := Toy.m
  depth := D
  pass := Toy.pass
  taken := fun _ _ => True
  atRoot := fun _ o => modelStart o
  call := fun text o c s => (s.with (modelCall w text o c s).1, (modelCall w text o c s).2)
  select := fun text _ i s => (s.with (modelSelect w text i s.m).1, (modelSelect w text i s.m).2)
  abandon := fun _ _ s => s
  close := fun _ _ s => s
  enter := fun _ _ i cs s => ⟨{ s.m with cells := fun _ => none, below := (i, without s.m.cells cs) :: s.m.below }, handed s.m.cells cs⟩
  leave := fun _ _ s => s.with (modelLeave s.m)
  run := fun _ o => (modelStart o, .invalid)
  exit := fun _ _ => 0

open Classical in
/-- What the lines return, if they do. -/
noncomputable def modelRun (D : Nat) (w : Weak) (text : String) (o : Offer) : Toy × Status :=
  if h : ∃ r t, read text = some t ∧ (modelParts D w).Returns text o t r then Classical.choose h else (modelStart o, .invalid)

noncomputable def model (D : Nat) (w : Weak) : Machine :=
  { modelParts D w with
    run := modelRun D w
    exit := fun text o => if (modelRun D w text o).2 = .done ∧ ((modelRun D w text o).1.m.limit = false ∨ (modelRun D w text o).1.m.guard = true) then 0 else 3 }

theorem line_parts (D w text o g l) (s : Toy) : (modelParts D w).line text o g l s = (model D w).line text o g l s := by
  unfold Machine.line
  split <;> rfl

theorem at_parts {D w text o t S} {s : (model D w).State} (h : (model D w).At text o t S s) : (modelParts D w).At text o t S s := by
  induction h with
  | start h => exact .start h
  | next _ e ih => exact ih.next ((line_parts ..).trans e)
  | call _ e ih => exact ih.call e
  | back _ e ih => exact ih.back ((line_parts ..).trans e)

theorem parts_at {D w text o t S} {s : (modelParts D w).State} (h : (modelParts D w).At text o t S s) : (model D w).At text o t S s := by
  induction h with
  | start h => exact .start h
  | next _ e ih => exact ih.next ((line_parts ..).symm.trans e)
  | call _ e ih => exact ih.call e
  | back _ e ih => exact ih.back ((line_parts ..).symm.trans e)

theorem model_run {D w text o t r} (T : (model D w).Taken text o t) (h : (model D w).Returns text o t r) : modelRun D w text o = r := by
  obtain ⟨g, l, s, h1, h2⟩ := h
  have h : (modelParts D w).Returns text o t r := ⟨g, l, s, at_parts h1, (line_parts ..).trans h2⟩
  have ex : ∃ r t, read text = some t ∧ (modelParts D w).Returns text o t r := ⟨r, t, T.tree, h⟩
  have hr : modelRun D w text o = Classical.choose ex := by unfold modelRun; exact dite_eq_left ex
  obtain ⟨t', ht', h'⟩ := Classical.choose_spec ex
  have := T.tree
  rw [ht'] at this; cases this
  rw [hr]; exact h'.one h

/-- The lines, one after another, by computation: what they return, if that needs no more than `fuel` steps. -/
def exec (D : Nat) (w : Weak) (text : String) (o : Offer) (t : CText) : (fuel : Nat) → Stack → Toy → Option (Toy × Status)
  | 0, _, _ => none
  | _, [], _ => none
  | fuel + 1, (g, .call F i cs sp :: l) :: S, s =>
    match t.fn F with
    | some h => exec D w text o t fuel ((h, h.body) :: (g, .call F i cs sp :: l) :: S) ((modelParts D w).enter text o i cs s)
    | none => none
  | fuel + 1, (g, l) :: S, s =>
    match (modelParts D w).line text o g l s, S with
    | some (.on l' s'), S => exec D w text o t fuel ((g, l') :: S) s'
    | some (.back s' st), [] => some (s', st)
    | some (.back s' st), (g', .call _ _ _ _ :: l') :: S' => exec D w text o t fuel ((g', if st = .done then l' else behind g'.body) :: S') ((modelParts D w).leave text o s')
    | _, _ => none

theorem exec_at {D w text o t} : ∀ (fuel : Nat) {S : Stack} {s : Toy} {r}, (modelParts D w).At text o t S s → exec D w text o t fuel S s = some r →
    (modelParts D w).Returns text o t r
  | 0, _, _, _, _, h => by simp [exec] at h
  | fuel + 1, S, s, r, here, h => by
    rw [exec.eq_def] at h
    split at h
    · contradiction
    · contradiction
    · split at h
      · next hf => exact exec_at _ (here.call hf) h
      · contradiction
    · split at h
      · next hl => exact exec_at _ (here.next hl) h
      · next hl => cases h; exact ⟨_, _, _, here, hl⟩
      · next hl => exact exec_at _ (here.back hl) h
      · contradiction

/-- So this is what the machine does. -/
theorem exec_run {D w text o t g r} (ht : read text = some t) (hg : t.root = some g) (fuel : Nat)
    (h : exec D w text o t fuel [(g, g.body)] (modelStart o) = some r) : modelRun D w text o = r := by
  have h := exec_at fuel (.start hg) h
  have ex : ∃ r t, read text = some t ∧ (modelParts D w).Returns text o t r := ⟨r, t, ht, h⟩
  have hr : modelRun D w text o = Classical.choose ex := by unfold modelRun; exact dite_eq_left ex
  obtain ⟨t', ht', h'⟩ := Classical.choose_spec ex
  rw [ht'] at ht; cases ht
  rw [hr]; exact h'.one h

/-! ## What stays as it is -/

/-- What the start has, and every call of a function and every step from one frame to another keeps, the end of a run has too. -/
theorem run_keeps (D : Nat) (w : Weak) {text o} (Q : Memory → Prop) (start : Q (modelStart o).m)
    (call : ∀ c s, Q s.m → Q (modelCall w text o c s).1) (select : ∀ i m, Q m → Q (modelSelect w text i m).1)
    (enter : ∀ (m : Memory) c b, Q m → Q { m with cells := c, below := b }) : Q (modelRun D w text o).1.m := by
  have line : ∀ g l (s : Toy) x, (modelParts D w).line text o g l s = some x → Q s.m → (match x with | .on _ s' | .back s' _ => Q s'.m) := by
    intro g l s x h hq
    unfold Machine.line at h
    split at h
    case h_12 =>
      simp only [Option.some.injEq] at h
      split at h <;> (subst h; exact select _ _ hq)
    all_goals (try simp only [Option.some.injEq] at h)
    all_goals (try split at h) <;> (try split at h)
    all_goals (try contradiction)
    all_goals (try simp only [Option.some.injEq] at h)
    all_goals subst h; first | exact hq | exact call _ _ hq
  have leave : ∀ s : Toy, Q s.m → Q (modelLeave s.m) := by
    intro s h
    unfold modelLeave
    split
    · exact enter _ _ _ h
    · exact h
  have reach : ∀ {t S} {s : (modelParts D w).State}, (modelParts D w).At text o t S s → Q (Toy.m s) := by
    intro t S s h
    induction h with
    | start => exact start
    | next _ e ih => exact line _ _ _ _ e ih
    | call _ _ ih => exact enter _ _ _ ih
    | back _ e ih => exact leave _ (line _ _ _ _ e ih)
  unfold modelRun
  split
  · next h =>
    obtain ⟨t, -, g, l, s, h1, h2⟩ := Classical.choose_spec h
    exact line _ _ _ _ h2 (reach h1)
  · exact start

theorem select_limit (w text i m) (h : m.limit = true) : (modelSelect w text i m).1.limit = true := by
  unfold modelSelect
  repeat' split
  all_goals simp_all [Weak.meets]

theorem call_limit (w text o c) (s : Toy) (h : s.m.limit = true) : (modelCall w text o c s).1.limit = true := by
  unfold modelCall modelFee
  repeat' split
  all_goals simp_all [Weak.meets]

theorem guard_limit (D : Nat) (w : Weak) {text o} : (modelRun D w text o).1.m.guard = true → (modelRun D w text o).1.m.limit = true := by
  refine run_keeps D w (fun m => m.guard = true → m.limit = true) (by simp [modelStart]) (fun c s h => ?_) (fun i m h => ?_) (fun m c b h => h)
  · unfold modelCall modelFee
    repeat' split
    all_goals first | exact h | (intro _; rfl)
  · unfold modelSelect
    repeat' split
    all_goals first | exact h | (intro _; rfl)

/-- A row with an event of another kind is no call. -/
theorem due_fee {t : CText} {o : Offer} {cells : Nat → Option Value} {i : Nat} {d : Due} (h : t.due o cells i = some d) : t.fee cells i = none := by
  unfold CText.due at h
  unfold CText.fee
  cases hr : t.rows[i]? with
  | none => rfl
  | some r =>
    simp only [hr, Option.bind_eq_bind, Option.bind_some] at h ⊢
    by_cases hop : r.op = .call
    · simp [hop, CText.what, Option.bind] at h
      split at h <;> simp at h
    · simp [hop]

/-- All suppositions hold for each of them. -/
theorem model_assumed (D : Nat) (w : Weak) : Assumed (model D w) where
  c_run := by intro text o t T r h; exact .inr (model_run T h)
  c_enter := by intros; exact ⟨rfl, rfl⟩
  c_leave := by
    intro text o t T h l' g F i cs sp l S s s' st _ _
    refine ⟨?_, fun j c B hb => ?_⟩
    · show (modelLeave s'.m).said = s'.m.said
      unfold modelLeave; split <;> rfl
    · replace hb : s'.m.below = (j, c) :: B := hb
      show modelLeave s'.m = _
      unfold modelLeave; rw [hb]; rfl
  r_begin T := rfl
  r_step := by
    intro text o t T g i l S s _ d ready due empty
    replace due : t.due o s.m.cells i = some d := due
    replace ready : s.m.Ready := ready
    show ((modelCall w text o (.step i) s).2 = false ∧ (modelCall w text o (.step i) s).1.limit = true) ∨
      match pay o.schedule d.site d.quote (.ret d.value) [] s.m.bal s.m.trace with
      | .go c => (modelCall w text o (.step i) s).2 = true ∧ (modelCall w text o (.step i) s).1 =
          { s.m with cells := put s.m.cells d.dest (some d.value), bal := c.bal, trace := c.trace }
      | .stop e => (modelCall w text o (.step i) s).2 = false ∧ (modelCall w text o (.step i) s).1.Stopped e
    have h1 : ((read text).bind fun t => t.due o s.m.cells i) = some d := by rw [T.tree]; exact due
    have h2 : ((read text).bind fun t => t.fee s.m.cells i) = none := by rw [T.tree]; exact due_fee due
    simp only [modelCall]
    by_cases hw : w.before = some s.m.trace.length
    · exact .inl (by simp [hw, Weak.meets])
    · refine .inr ?_
      simp only [hw, ite_false, h1, h2]
      split
      · next h => simp
      · next h =>
        obtain ⟨h1, h2, h3, h4, h5, h6⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5, h6]
  r_call := by
    intro text o t T g i l S s c hc _ x q ready fee
    replace fee : t.fee s.m.cells i = some (x, q) := fee
    replace ready : s.m.Ready := ready
    show ((modelCall w text o c s).2 = false ∧ (modelCall w text o c s).1.limit = true) ∨
      match pay o.schedule x q (.ret .empty) [] s.m.bal s.m.trace with
      | .go c' => (modelCall w text o c s).2 = true ∧ (modelCall w text o c s).1 = { s.m with bal := c'.bal, trace := c'.trace }
      | .stop e => (modelCall w text o c s).2 = false ∧ (modelCall w text o c s).1.Stopped e
    have h1 : ((read text).bind fun t => t.fee s.m.cells i) = some (x, q) := by rw [T.tree]; exact fee
    have paid : match pay o.schedule x q (.ret .empty) [] s.m.bal s.m.trace with
      | .go c' => (modelFee o x q s.m).2 = true ∧ (modelFee o x q s.m).1 = { s.m with bal := c'.bal, trace := c'.trace }
      | .stop e => (modelFee o x q s.m).2 = false ∧ (modelFee o x q s.m).1.Stopped e := by
      unfold modelFee
      split
      · simp
      · obtain ⟨h1, h2, h3, h4, h5, h6⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5, h6]
    rcases hc with rfl | rfl
    · simp only [modelCall, h1]
      by_cases hw : w.before = some s.m.trace.length
      · exact .inl (by simp [hw, Weak.meets])
      · simp only [hw, ite_false]
        split
        · exact .inl ⟨rfl, rfl⟩
        · exact .inr paid
    · simp only [modelCall, h1]
      exact .inr paid
  r_open := by intros; exact ⟨rfl, rfl⟩
  r_receive := by
    intro text o t T g j l S s _ v ready hp he
    replace hp : s.pass j = some v := hp
    refine ⟨rfl, rfl, ?_⟩
    show (modelCall w text o (.receive j) s).1 = { s.m with cells := put s.m.cells j (some v) }
    simp [modelCall, hp]
  r_close := by intros; rfl
  r_return := by
    intro text o t T g i l S s _ v k c B r ready hv hb hr he
    replace hv : s.m.cells i = some v := hv
    replace hb : s.m.below = (k, c) :: B := hb
    show (modelCall w text o (.ret i) s).2 = true ∧
      (modelCall w text o (.ret i) s).1 = { s.m with cells := put s.m.cells i none, below := (k, put c r.dest (some v)) :: B }
    simp [modelCall, hb, T.tree, hr, hv]
  r_jump := by
    intro text o t T g i l S s _ cs ready args full empty
    have : ((read text).bind fun t => t.arguments i) = some cs := by rw [T.tree]; exact args
    show (modelCall w text o (.jump i) s).2 = true ∧ (modelCall w text o (.jump i) s).1 =
      { s.m with cells := fun j => if j < cs.length then handed s.m.cells cs j else without s.m.cells cs j }
    simp [modelCall, this]
  r_bind := by
    intro text o t T g i l S s _ a b v ready moves full empty
    refine .inr ?_
    replace full : s.m.cells a = some v := full
    have : ((read text).bind fun t => t.moves i) = some (a, b) := by rw [T.tree]; exact moves
    show (modelCall w text o (.bind i) s).2 = true ∧ (modelCall w text o (.bind i) s).1 = { s.m with cells := put (put s.m.cells a none) b (some v) }
    simp [modelCall, this, full]
  r_enter := by
    intro text o t T g i l S s _ ready op
    show ((modelCall w text o (.enter i) s).2 = false ∧ (modelCall w text o (.enter i) s).1.limit = true) ∨
      ((modelCall w text o (.enter i) s).2 = true ∧ (modelCall w text o (.enter i) s).1 = s.m)
    simp only [modelCall]
    split
    · exact .inl ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
  r_select := by
    intro text o t T g i l S s _ y ready way empty
    replace way : t.way s.m.cells i = some y := way
    have : ((read text).bind fun t => t.way s.m.cells i) = some y := by rw [T.tree]; exact way
    show ((modelSelect w text i s.m).2 = none ∧ (modelSelect w text i s.m).1.limit = true) ∨
      ((modelSelect w text i s.m).2 = some y.path ∧ (modelSelect w text i s.m).1 = { s.m with cells := y.move s.m.cells })
    simp only [modelSelect, this]
    split
    · exact .inl ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
  r_release := by intros; exact ⟨rfl, rfl⟩
  r_releaseResult := by intros; exact ⟨rfl, rfl⟩
  r_clean := by intros; exact ⟨rfl, rfl⟩
  r_abandon := by intros; rfl
  r_move := by
    intro text o t T g i l S s _ v hf hc hr
    replace hc : s.m.cells i = some v := hc
    refine ⟨rfl, ?_⟩
    show (modelCall w text o (.move i) s).1 = { s.m with cells := put s.m.cells i none, result := some v }
    simp [modelCall, hc]
  r_project := by
    intro text o t T g l S s _ v ready hr
    replace hr : s.m.result = some v := hr
    refine .inr ⟨rfl, ?_⟩
    show (modelCall w text o .project s).1 = { s.m with record := some ⟨.returned v, s.m.bal, s.m.trace⟩ }
    simp [modelCall, hr, show s.m.stop = none from ready.1]
  r_projectStop := by
    intro text o t T g l S s _ e h
    replace h : s.m.Stopped e := h
    refine .inr ⟨rfl, ?_, ?_, ?_⟩
    · show (modelCall w text o .project s).1.record = some e
      simp [modelCall, h.1, h.2.1, h.2.2.1]
    · exact h.2.2.2.2.2.2.1
    · exact h.2.2.2.2.2.2.2
  r_limit := by intro text o t T g l S s _ h; exact ⟨fun c _ => call_limit w text o c s h, fun _ => h, fun i _ => select_limit w text i s.m h⟩
  r_exit := by
    intro text o t T h
    replace h : (if (modelRun D w text o).2 = .done ∧ ((modelRun D w text o).1.m.limit = false ∨ (modelRun D w text o).1.m.guard = true) then 0 else 3) = 0 := h
    by_cases c : (modelRun D w text o).2 = .done ∧ ((modelRun D w text o).1.m.limit = false ∨ (modelRun D w text o).1.m.guard = true)
    · exact c
    · rw [ite_eq_right c] at h; cases h
  r_done := by
    intro text o t T h1 h2
    show (if (modelRun D w text o).2 = .done ∧ ((modelRun D w text o).1.m.limit = false ∨ (modelRun D w text o).1.m.guard = true) then 0 else 3) = 0
    exact ite_eq_left ⟨h1, .inl h2⟩
  r_guard _ := guard_limit D w

/-! ## One never meets a limit, the others do -/

noncomputable def strong (D : Nat) : Machine := model D {}

theorem strong_limit {D text o} : ((strong D).view ((strong D).run text o).1).limit = false := by
  refine run_keeps D {} (fun m => m.limit = false) rfl (fun c s h => ?_) (fun i m h => ?_) (fun _ _ _ h => h)
  · unfold modelCall modelFee
    repeat' split
    all_goals first | exact h | simp_all
  · unfold modelSelect
    repeat' split
    all_goals first | exact h | simp_all

end LoomText
