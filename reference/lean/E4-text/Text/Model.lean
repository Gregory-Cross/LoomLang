import Text.Right
/-
The suppositions don't contradict each other, and they leave room for limits: here are machines, made of nothing but `Memory`, for
which all of them hold and which take every offer. One never meets a limit. The others meet one when a certain number of events is
paid, at the line that announces a certain choice, at the one that selects a path, or at a call in a frame that is too deep: no storage for the next
line (`short`), a fault, or a stop by a guard, after which a whole record is written that isn't the program's. They are no models of GCC; they only show
that `text_right` isn't true for want of a machine.
-/
namespace LoomText4
open LoomE4

/-! ## The way through the lines is only one -/

/-- One line further, in one function or from one to another. -/
inductive Machine.Step (M : Machine) (text : String) (o : Offer) (t : CText) : Stack → M.State → Stack → M.State → Prop where
  | next {g l S s l' s'} : M.line text o g l s = some (.on l' s') → M.Step text o t ((g, l) :: S) s ((g, l') :: S) s'
  | call {g F i cs sp via l S s F' h} : t.goes via i F = some F' → t.fn F' = some h →
      M.Step text o t ((g, .call F i cs sp via :: l) :: S) s ((h, h.body) :: (g, .call F i cs sp via :: l) :: S) (M.enter text o i cs s)
  | back {h l' g F i cs sp via l S s s' st} : M.line text o h l' s = some (.back s' st) → via = none ∨ st ≠ .done ∨ (M.view s').next = 0 →
      M.Step text o t ((h, l') :: (g, .call F i cs sp via :: l) :: S) s ((g, if st = .done then l else behind g.body) :: S) (M.leave text o s')
  | over {h l' g F i cs sp G l S s s' F' h'} : M.line text o h l' s = some (.back s' .done) → (M.view s').next ≠ 0 → t.road G (M.view s').next = some F' →
      t.fn F' = some h' → M.Step text o t ((h, l') :: (g, .call F i cs sp (some G) :: l) :: S) s ((h', h'.body) :: (g, .call F i cs sp (some G) :: l) :: S) (M.follow text o s')

theorem Machine.Step.one {M : Machine} {text o t} {S S1 S2 : Stack} {s s1 s2 : M.State} (h1 : M.Step text o t S s S1 s1) (h2 : M.Step text o t S s S2 s2) :
    S1 = S2 ∧ s1 = s2 := by
  cases h1 with
  | next e => cases h2 with
    | next e' => rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩
    | call _ => simp [Machine.line] at e
    | back e' _ | over e' _ _ _ => rw [e] at e'; cases e'
  | call a e => cases h2 with
    | next e' => simp [Machine.line] at e'
    | call a' e' => rw [a] at a'; cases a'; rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩
    | back e' _ | over e' _ _ _ => simp [Machine.line] at e'
  | back e a => cases h2 with
    | next e' => rw [e] at e'; cases e'
    | call _ => simp [Machine.line] at e
    | back e' _ => rw [e] at e'; cases e'; exact ⟨rfl, rfl⟩
    | over e' b _ _ =>
      rw [e] at e'; cases e'
      rcases a with a | a | a
      · cases a
      · exact absurd rfl a
      · exact absurd a b
  | over e a w f => cases h2 with
    | next e' => rw [e] at e'; cases e'
    | call _ => simp [Machine.line] at e
    | back e' b =>
      rw [e] at e'; cases e'
      rcases b with b | b | b
      · cases b
      · exact absurd rfl b
      · exact absurd b a
    | over e' _ w' f' => rw [e] at e'; cases e'; rw [w] at w'; cases w'; rw [f] at f'; cases f'; exact ⟨rfl, rfl⟩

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
  | call _ a e ih => exact fun h => ih (.on (.call a e) h)
  | back _ e a ih => exact fun h => ih (.on (.back e a) h)
  | over _ e a b c ih => exact fun h => ih (.on (.over e a b c) h)

theorem Machine.Returns.one {M : Machine} {text o t r r'} (h : M.Returns text o t r) (h' : M.Returns text o t r') : r = r' := by
  obtain ⟨g, l, s, h1, h2⟩ := h
  obtain ⟨g', l', s', h3, h4⟩ := h'
  obtain ⟨f, hf, l1⟩ := h1.leads (.back h2)
  obtain ⟨f', hf', l2⟩ := h3.leads (.back h4)
  rw [hf] at hf'; cases hf'
  exact l1.one l2

/-! ## The machines -/

/-- Where a machine meets a limit: before the event with this number, counted from 0; at `a1_enter` for this row; at `a1_select` for this
row; at `a1_match` for this row; at a call that waits, in the frame with this number, counted from 1; at this very call of
`a1_open`, `a1_return`, `a1_jump` or `a1_hand`; or never. And which of the two variables of the runtime it sets then. -/
structure Weak where
  before : Option Nat := none
  enter : Option Nat := none
  select : Option Nat := none
  matching : Option Nat := none
  deep : Option Nat := none
  own : Option Call := none
  short : Bool := false
  fault : Bool := false

/-- What such a machine leaves behind when it meets its limit. -/
def Weak.meets (w : Weak) (m : Memory) : Memory := { m with limit := true, short := w.short, fault := w.fault }

/-- What it remembers. -/
structure Toy where
  m : Memory
  pass : Nat → Option Value

/-- What a call leaves in `pass`: only `a1_hand` writes there. -/
def modelPass (text : String) (c : Call) (s : Toy) : Nat → Option Value :=
  match c with
  | .hand i => match (read text).bind fun t => t.arguments i with
    | some cs => handed s.m.cells cs
    | none => s.pass
  | _ => s.pass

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
        ({ s.m with limit := true, stop := some (.interrupted ⟨x, visitOf x s.m.trace, .hold, "stack guard"⟩ ⟨1, 0⟩) }, false)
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
  | .opened i => if w.own = some (.opened i) then (w.meets s.m, false) else (s.m, true)
  | .receive j => ({ s.m with cells := put s.m.cells j (s.pass j), next := if j = 0 then 0 else s.m.next }, true)
  | .hand i => if w.own = some (.hand i) then (w.meets s.m, false) else ({ s.m with cells := fun _ => none, next := i }, true)
  | .ret i =>
    if w.own = some (.ret i) then (w.meets s.m, false) else
    match s.m.below, (read text) with
    | (k, c) :: B, some t =>
      match t.rows[k]? with
      | some r => ({ s.m with cells := put s.m.cells i none, below := (k, put c r.dest (s.m.cells i)) :: B }, true)
      | none => ({ s.m with fault := true }, false)
    | _, _ => ({ s.m with fault := true }, false)
  | .jump i =>
    if w.own = some (.jump i) then (w.meets s.m, false) else
    match (read text).bind fun t => t.arguments i with
    | some cs => ({ s.m with cells := fun j => if j < cs.length then handed s.m.cells cs j else without s.m.cells cs j }, true)
    | none => ({ s.m with fault := true }, false)

def modelSelect (w : Weak) (text : String) (i : Nat) (m : Memory) : Memory × Option Nat :=
  if w.select = some i then (w.meets m, none) else
  match (read text).bind fun t => t.way m.cells i with
  | some y => ({ m with cells := y.move m.cells }, some y.path)
  | none => ({ m with fault := true }, none)

def modelMatching (w : Weak) (text : String) (i : Nat) (m : Memory) : Memory × Option Nat :=
  if w.matching = some i then (w.meets m, none) else
  match (read text).bind fun t => t.found m.cells i with
  | some (k, xs) => ({ m with cells := fill m.cells (xs.map (·.1)) (xs.map (·.2)) }, some k)
  | none => ({ m with fault := true }, none)

def modelStart (o : Offer) : Toy := ⟨⟨fun _ => none, [], 0, none, o.allowance, [], none, none, false, false, false⟩, fun _ => none⟩

def modelLeave (m : Memory) : Memory := match m.below with
  | (_, c) :: B => { m with cells := c, below := B }
  | [] => m

/-- Everything but `run` and `exit`: what the lines need. -/
def modelParts (w : Weak) : Machine where
  State := Toy
  view := Toy.m
  pass := Toy.pass
  taken := fun _ _ => True
  atRoot := fun _ o => modelStart o
  call := fun text o c s => (⟨(modelCall w text o c s).1, modelPass text c s⟩, (modelCall w text o c s).2)
  select := fun text _ i s => (s.with (modelSelect w text i s.m).1, (modelSelect w text i s.m).2)
  matching := fun text _ i s => (s.with (modelMatching w text i s.m).1, (modelMatching w text i s.m).2)
  abandon := fun _ _ s => s
  close := fun _ _ s => s
  enter := fun _ _ i cs s => ⟨{ s.m with cells := fun _ => none, below := (i, without s.m.cells cs) :: s.m.below }, handed s.m.cells cs⟩
  leave := fun _ _ s => s.with (modelLeave s.m)
  follow := fun _ _ s => s.with { s.m with cells := fun _ => none }
  run := fun _ o => (modelStart o, .invalid)
  exit := fun _ _ => 0

open Classical in
/-- What the lines return, if they do. -/
noncomputable def modelRun (w : Weak) (text : String) (o : Offer) : Toy × Status :=
  if h : ∃ r t, read text = some t ∧ (modelParts w).Returns text o t r then Classical.choose h else (modelStart o, .invalid)

noncomputable def model (w : Weak) : Machine :=
  { modelParts w with
    run := modelRun w
    exit := fun text o => if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.m.limit = false then 0 else 3 }

theorem line_parts (w text o g l) (s : Toy) : (modelParts w).line text o g l s = (model w).line text o g l s := by
  unfold Machine.line
  split <;> rfl

theorem at_parts {w text o t S} {s : (model w).State} (h : (model w).At text o t S s) : (modelParts w).At text o t S s := by
  induction h with
  | start h => exact .start h
  | next _ e ih => exact ih.next ((line_parts ..).trans e)
  | call _ a e ih => exact ih.call a e
  | back _ e a ih => exact ih.back ((line_parts ..).trans e) a
  | over _ e a b c ih => exact ih.over ((line_parts ..).trans e) a b c

theorem parts_at {w text o t S} {s : (modelParts w).State} (h : (modelParts w).At text o t S s) : (model w).At text o t S s := by
  induction h with
  | start h => exact .start h
  | next _ e ih => exact ih.next ((line_parts ..).symm.trans e)
  | call _ a e ih => exact ih.call a e
  | back _ e a ih => exact ih.back ((line_parts ..).symm.trans e) a
  | over _ e a b c ih => exact ih.over ((line_parts ..).symm.trans e) a b c

theorem model_run {w text o t r} (T : (model w).Taken text o t) (h : (model w).Returns text o t r) : modelRun w text o = r := by
  obtain ⟨g, l, s, h1, h2⟩ := h
  have h : (modelParts w).Returns text o t r := ⟨g, l, s, at_parts h1, (line_parts ..).trans h2⟩
  have ex : ∃ r t, read text = some t ∧ (modelParts w).Returns text o t r := ⟨r, t, T.tree, h⟩
  have hr : modelRun w text o = Classical.choose ex := by unfold modelRun; exact dite_eq_left ex
  obtain ⟨t', ht', h'⟩ := Classical.choose_spec ex
  have := T.tree
  rw [ht'] at this; cases this
  rw [hr]; exact h'.one h

/-- The lines, one after another, by computation: what they return, if that needs no more than `fuel` steps. -/
def exec (w : Weak) (text : String) (o : Offer) (t : CText) : (fuel : Nat) → Stack → Toy → Option (Toy × Status)
  | 0, _, _ => none
  | _, [], _ => none
  | fuel + 1, (g, .call F i cs sp via :: l) :: S, s =>
    match t.goes via i F with
    | some F' => match t.fn F' with
      | some h => exec w text o t fuel ((h, h.body) :: (g, .call F i cs sp via :: l) :: S) ((modelParts w).enter text o i cs s)
      | none => none
    | none => none
  | fuel + 1, (g, l) :: S, s =>
    match (modelParts w).line text o g l s, S with
    | some (.on l' s'), S => exec w text o t fuel ((g, l') :: S) s'
    | some (.back s' st), [] => some (s', st)
    | some (.back s' st), (g', .call F i cs sp via :: l') :: S' =>
      if via = none ∨ st ≠ .done ∨ s'.m.next = 0 then
        exec w text o t fuel ((g', if st = .done then l' else behind g'.body) :: S') ((modelParts w).leave text o s')
      else match via with
        | none => none
        | some G => match t.road G s'.m.next with
          | some F' => match t.fn F' with
            | some h' => exec w text o t fuel ((h', h'.body) :: (g', .call F i cs sp (some G) :: l') :: S') ((modelParts w).follow text o s')
            | none => none
          | none => none
    | _, _ => none

theorem exec_at {w text o t} : ∀ (fuel : Nat) {S : Stack} {s : Toy} {r}, (modelParts w).At text o t S s → exec w text o t fuel S s = some r →
    (modelParts w).Returns text o t r
  | 0, _, _, _, _, h => by simp [exec] at h
  | fuel + 1, S, s, r, here, h => by
    rw [exec.eq_def] at h
    split at h
    · contradiction
    · contradiction
    · split at h
      · next ha =>
        split at h
        · next hf => exact exec_at _ (here.call ha hf) h
        · contradiction
      · contradiction
    · split at h
      · next hl => exact exec_at _ (here.next hl) h
      · next hl => cases h; exact ⟨_, _, _, here, hl⟩
      · next hl =>
        split at h
        · next ha => exact exec_at _ (here.back hl ha) h
        · next ha =>
          simp only [not_or, ne_eq, Decidable.not_not] at ha
          obtain ⟨h1, rfl, h3⟩ := ha
          split at h
          · contradiction
          · split at h
            · next hw =>
              split at h
              · next hf => exact exec_at _ (here.over hl h3 hw hf) h
              · contradiction
            · contradiction
      · contradiction

/-- So this is what the machine does. -/
theorem exec_run {w text o t g r} (ht : read text = some t) (hg : t.root = some g) (fuel : Nat)
    (h : exec w text o t fuel [(g, g.body)] (modelStart o) = some r) : modelRun w text o = r := by
  have h := exec_at fuel (.start hg) h
  have ex : ∃ r t, read text = some t ∧ (modelParts w).Returns text o t r := ⟨r, t, ht, h⟩
  have hr : modelRun w text o = Classical.choose ex := by unfold modelRun; exact dite_eq_left ex
  obtain ⟨t', ht', h'⟩ := Classical.choose_spec ex
  rw [ht'] at ht; cases ht
  rw [hr]; exact h'.one h

/-! ## What stays as it is -/

/-- What the start has, and every call of a function and every step from one frame to another keeps, the end of a run has too. -/
theorem run_keeps (w : Weak) {text o} (Q : Memory → Prop) (start : Q (modelStart o).m)
    (call : ∀ c s, Q s.m → Q (modelCall w text o c s).1) (select : ∀ i m, Q m → Q (modelSelect w text i m).1) (matching : ∀ i m, Q m → Q (modelMatching w text i m).1)
    (enter : ∀ (m : Memory) c b, Q m → Q { m with cells := c, below := b }) : Q (modelRun w text o).1.m := by
  have line : ∀ g l (s : Toy) x, (modelParts w).line text o g l s = some x → Q s.m → (match x with | .on _ s' | .back s' _ => Q s'.m) := by
    intro g l s x h hq
    unfold Machine.line at h
    split at h
    case h_12 =>
      simp only [Option.some.injEq] at h
      split at h <;> (subst h; exact select _ _ hq)
    case h_13 =>
      simp only [Option.some.injEq] at h
      split at h <;> (subst h; exact matching _ _ hq)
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
  have reach : ∀ {t S} {s : (modelParts w).State}, (modelParts w).At text o t S s → Q (Toy.m s) := by
    intro t S s h
    induction h with
    | start => exact start
    | next _ e ih => exact line _ _ _ _ e ih
    | call _ _ _ ih => exact enter _ _ _ ih
    | back _ e _ ih => exact leave _ (line _ _ _ _ e ih)
    | over _ e _ _ _ ih => exact enter _ _ _ (line _ _ _ _ e ih)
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

theorem matching_limit (w text i m) (h : m.limit = true) : (modelMatching w text i m).1.limit = true := by
  unfold modelMatching
  repeat' split
  all_goals simp_all [Weak.meets]

theorem call_limit (w text o c) (s : Toy) (h : s.m.limit = true) : (modelCall w text o c s).1.limit = true := by
  unfold modelCall modelFee
  repeat' split
  all_goals simp_all [Weak.meets]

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
theorem model_assumed (w : Weak) : Assumed (model w) where
  c_run := by intro text o t T r h; rw [show (model w).run text o = r from model_run T h]; exact .inr ⟨rfl, rfl⟩
  c_enter := by intros; exact ⟨rfl, fun _ _ h => h⟩
  c_leave := by
    intro text o t T h l' g F i cs sp via l S s s' st _ _
    refine ⟨?_, fun j c B hb => ?_⟩
    · show (modelLeave s'.m).said = s'.m.said
      unfold modelLeave; split <;> rfl
    · replace hb : s'.m.below = (j, c) :: B := hb
      show modelLeave s'.m = _
      unfold modelLeave; rw [hb]; rfl
  c_follow := by intros; exact ⟨rfl, fun _ _ h => h⟩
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
        obtain ⟨⟨h1, h2, h3, h4, h5⟩, _⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5]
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
      · obtain ⟨⟨h1, h2, h3, h4, h5⟩, _⟩ := ready
        simp [Memory.Stopped, h2, h3, h4, h5]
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
  r_open := by
    intro text o t T g i l S s _ ready
    show ((modelCall w text o (.opened i) s).2 = false ∧ (modelCall w text o (.opened i) s).1.limit = true) ∨
      ((modelCall w text o (.opened i) s).2 = true ∧ (modelCall w text o (.opened i) s).1 = s.m)
    simp only [modelCall]
    split
    · exact .inl ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
  r_receive := by
    intro text o t T g j l S s _ v ready hp he
    replace hp : s.pass j = some v := hp
    refine ⟨rfl, fun _ _ _ h => h, ?_⟩
    show (modelCall w text o (.receive j) s).1 = { s.m with cells := put s.m.cells j (some v), next := if j = 0 then 0 else s.m.next }
    simp [modelCall, hp]
  r_close := by intros; rfl
  r_return := by
    intro text o t T g i l S s _ v k c B r ready hv hb hr he
    replace hv : s.m.cells i = some v := hv
    replace hb : s.m.below = (k, c) :: B := hb
    show ((modelCall w text o (.ret i) s).2 = false ∧ (modelCall w text o (.ret i) s).1.limit = true) ∨
      ((modelCall w text o (.ret i) s).2 = true ∧
      (modelCall w text o (.ret i) s).1 = { s.m with cells := put s.m.cells i none, below := (k, put c r.dest (some v)) :: B })
    by_cases h : w.own = some (.ret i)
    · exact .inl (by simp [modelCall, h, Weak.meets])
    · exact .inr (by simp [modelCall, h, hb, T.tree, hr, hv])
  r_jump := by
    intro text o t T g i l S s _ cs ready args full empty
    have : ((read text).bind fun t => t.arguments i) = some cs := by rw [T.tree]; exact args
    show ((modelCall w text o (.jump i) s).2 = false ∧ (modelCall w text o (.jump i) s).1.limit = true) ∨
      ((modelCall w text o (.jump i) s).2 = true ∧ (modelCall w text o (.jump i) s).1 =
      { s.m with cells := fun j => if j < cs.length then handed s.m.cells cs j else without s.m.cells cs j })
    by_cases h : w.own = some (.jump i)
    · exact .inl (by simp [modelCall, h, Weak.meets])
    · exact .inr (by simp [modelCall, h, this])
  r_hand := by
    intro text o t T g i l S s _ cs ready args full empty
    have hc : ((read text).bind fun t => t.arguments i) = some cs := by rw [T.tree]; exact args
    show ((modelCall w text o (.hand i) s).2 = false ∧ (modelCall w text o (.hand i) s).1.limit = true) ∨
      ((modelCall w text o (.hand i) s).2 = true ∧ (∀ j v, handed s.m.cells cs j = some v → modelPass text (.hand i) s j = some v) ∧
        (modelCall w text o (.hand i) s).1 = { s.m with cells := fun _ => none, next := i })
    by_cases h : w.own = some (.hand i)
    · exact .inl (by simp [modelCall, h, Weak.meets])
    · exact .inr (by simp [modelCall, modelPass, h, hc])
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
  r_match := by
    intro text o t T g i l S s _ r k xs ready row full found empty
    replace found : t.found s.m.cells i = some (k, xs) := found
    have : ((read text).bind fun t => t.found s.m.cells i) = some (k, xs) := by rw [T.tree]; exact found
    show ((modelMatching w text i s.m).2 = none ∧ (modelMatching w text i s.m).1.limit = true) ∨
      ((modelMatching w text i s.m).2 = some k ∧ (modelMatching w text i s.m).1 = { s.m with cells := fill s.m.cells (xs.map (·.1)) (xs.map (·.2)) })
    simp only [modelMatching, this]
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
    simp [modelCall, hr, show s.m.stop = none from ready.1.1]
  r_projectStop := by
    intro text o t T g l S s _ e h
    replace h : s.m.Stopped e := h
    refine .inr ⟨rfl, ?_, ?_⟩
    · show (modelCall w text o .project s).1.record = some e
      simp [modelCall, h.1, h.2.1, h.2.2.1]
    · exact h.2.2.2.2.2.2
  r_limit := by intro text o t T g l S s _ h; exact ⟨fun c _ => call_limit w text o c s h, fun _ => h, fun i _ => select_limit w text i s.m h, fun i _ => matching_limit w text i s.m h⟩
  r_exit := by
    intro text o t T h
    replace h : (if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.m.limit = false then 0 else 3) = 0 := h
    by_cases c : (modelRun w text o).2 = .done ∧ (modelRun w text o).1.m.limit = false
    · exact c
    · rw [ite_eq_right c] at h; cases h

/-- And these machines end with exit 0 if `root` gave M1_DONE without a limit. -/
theorem model_done {w text o} (h1 : ((model w).run text o).2 = .done) (h2 : ((model w).view ((model w).run text o).1).limit = false) : (model w).exit text o = 0 :=
  ite_eq_left ⟨h1, h2⟩

/-! ## One never meets a limit, the others do -/

noncomputable def strong : Machine := model {}

theorem strong_limit {text o} : ((strong).view ((strong).run text o).1).limit = false := by
  refine run_keeps {} (fun m => m.limit = false) rfl (fun c s h => ?_) (fun i m h => ?_) (fun i m h => ?_) (fun _ _ _ h => h)
  · unfold modelCall modelFee
    repeat' split
    all_goals first | exact h | simp_all
  · unfold modelSelect
    repeat' split
    all_goals first | exact h | simp_all
  · unfold modelMatching
    repeat' split
    all_goals first | exact h | simp_all

end LoomText4
