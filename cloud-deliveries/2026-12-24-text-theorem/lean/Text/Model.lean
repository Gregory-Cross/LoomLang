import Text.Right
/-
The suppositions don't contradict each other: here is a machine, made of nothing but `Memory`, for which all of them hold and which
takes every offer. It is no model of GCC; it only shows that `text_right` isn't true for want of a machine.
-/
namespace LoomText
open LoomE3

def modelCall (text : String) (o : Offer) (c : Call) (m : Memory) : Memory × Bool :=
  match c with
  | .step i =>
    match (read text).bind fun t => t.due o m.cells i with
    | some d =>
      match pay o.schedule d.site d.quote (.ret d.value) [] m.bal m.trace with
      | .go c => ({ m with cells := put m.cells d.dest (some d.value), bal := c.bal, trace := c.trace }, true)
      | .stop e => ({ m with stop := some e.result, bal := e.bal, trace := e.trace }, false)
    | none => ({ m with fault := true }, false)
  | .release i | .clean i => ({ m with cells := put m.cells i none }, true)
  | .releaseResult | .cleanResult => ({ m with result := none }, true)
  | .move i => ({ m with cells := put m.cells i none, result := m.cells i }, true)
  | .project => ({ m with record := some ⟨m.stop.getD (.returned (m.result.getD .empty)), m.bal, m.trace⟩ }, true)

def sweeping : Nat → Memory → Memory
  | 0, m => m
  | n + 1, m => sweeping n { m with cells := put m.cells n none }

/-- The lines one after another; `jump` is what `goto stop` does. -/
def exec (call : Call → Memory → Memory × Bool) (jump : Memory → Memory × Status) : List Stmt → Memory → Memory × Status
  | [], m => (m, .invalid)
  | .orStop c :: l, m => if (call c m).2 then exec call jump l (call c m).1 else jump (call c m).1
  | .orInvalid c :: l, m => if (call c m).2 then exec call jump l (call c m).1 else ((call c m).1, .invalid)
  | .projectOrStop :: l, m =>
    if (call .project m).2 then exec call jump l (call .project m).1
    else if (call .project m).1.short then jump (call .project m).1 else ((call .project m).1, .invalid)
  | .returnDone :: _, m => (m, .done)
  | .label :: l, m => exec call jump l m
  | .ifFault :: l, m => if m.fault then (m, .invalid) else exec call jump l m
  | .sweep n :: l, m => exec call jump l (sweeping n m)
  | .abandon :: l, m => exec call jump l m
  | .ifShort :: l, m => if m.short then ((call .cleanResult m).1, if (call .cleanResult m).2 then .incomplete else .invalid) else exec call jump l m
  | .returnProject :: _, m => ((call .project m).1, if (call .project m).2 then .done else .incomplete)

theorem exec_jump {call j j'} : ∀ (l : List Stmt) (m : Memory), l.all (!·.jumps) = true → exec call j l m = exec call j' l m
  | [], _, _ => rfl
  | x :: l, m, h => by
    simp only [List.all_cons, Bool.and_eq_true] at h
    have ih := fun m => exec_jump (call := call) (j := j) (j' := j') l m h.2
    cases x <;> simp_all [exec, Stmt.jumps]

def modelRest (text : String) (o : Offer) (l : List Stmt) (m : Memory) : Memory × Status :=
  exec (modelCall text o) (exec (modelCall text o) (fun m => (m, .invalid)) (behind (((read text).map CText.body).getD []))) l m

def modelStart (o : Offer) : Memory := ⟨fun _ => none, none, o.allowance, [], none, none, false, false, false⟩

def modelRun (text : String) (o : Offer) : Memory × Status := modelRest text o (((read text).map CText.body).getD []) (modelStart o)

def model : Machine where
  State := Memory
  view := id
  taken := fun _ _ => True
  atRoot := fun _ o => modelStart o
  call := modelCall
  abandon := fun _ _ m => m
  rest := modelRest
  run := modelRun
  exit := fun text o => if (modelRun text o).2 = .done ∧ (modelRun text o).1.limit = false then 0 else 3

/-- All suppositions hold for `model`. -/
theorem model_assumed : Assumed model where
  c_body T := by simp [model, modelRun, T.tree]
  c_orStop {text o t} T c l s := by
    have hb : (((read text).map CText.body).getD []) = t.body := by simp [T.tree]
    have hj : (behind t.body).all (!·.jumps) = true := by
      have := T.sound
      simp only [CText.sound, Bool.and_eq_true] at this
      exact this.1.2
    simp only [model, modelRest, exec, hb]
    split
    · rfl
    · exact exec_jump _ _ hj
  c_orInvalid T c l s := rfl
  c_projectOrStop {text o t} T l s := by
    simp [model, modelRest, exec, modelCall]
  c_return T l s := rfl
  c_ifFault T l s := rfl
  c_sweep_end T l s := rfl
  c_sweep T n l s := rfl
  c_abandon T l s := rfl
  c_ifShort T l s := rfl
  c_returnProject T l s := rfl
  r_begin T := rfl
  r_step {text o t} T i s d ready due empty := by
    refine .inr ?_
    have : ((read text).bind fun t => t.due o s.cells i) = some d := by rw [T.tree]; exact due
    simp only [model, modelCall, id, this]
    split
    · next h => simp_all
    · next h =>
      obtain ⟨h1, h2, h3, h4, h5⟩ := ready
      simp_all only [Memory.Stopped]
      exact ⟨trivial, trivial, trivial, trivial, h2, h3, h4, h5⟩
  r_release T i s v hf hc := ⟨rfl, rfl⟩
  r_releaseResult T s v hf hr := ⟨rfl, rfl⟩
  r_clean T i s hf := ⟨rfl, rfl⟩
  r_abandon T s := rfl
  r_move T i s v hf hc hr := ⟨rfl, by simp only [model, id] at hc ⊢; simp [modelCall, hc]⟩
  r_project T s v ready hr := .inr ⟨rfl, by
    simp only [model, id, Memory.Ready] at ready hr ⊢; simp [modelCall, hr, ready.1]⟩
  r_projectStop T s e h := .inr ⟨rfl, by
    simp only [model, id, Memory.Stopped] at h ⊢; simp [modelCall, h.1, h.2.1, h.2.2.1], by
    simp only [model, id, Memory.Stopped] at h ⊢; exact h.2.2.2.2.2.2⟩
  r_limit {text o t} T s h := by
    refine ⟨fun c => ?_, h⟩
    simp only [model, id] at h ⊢
    unfold modelCall
    repeat' split
    all_goals simp_all
  r_exit {text o t} T := by
    simp only [model, id]
    split <;> simp_all

/-- `model` meets no limit. -/
theorem model_limit (text : String) (o : Offer) : (model.view (model.run text o).1).limit = false := by
  have call : ∀ c m, (modelCall text o c m).1.limit = m.limit := by
    intro c m; unfold modelCall; repeat' split
    all_goals rfl
  have sweep : ∀ n m, (sweeping n m).limit = m.limit := by
    intro n; induction n with
    | zero => intro m; rfl
    | succ n ih => intro m; exact ih _
  have all : ∀ (j : Memory → Memory × Status) (l : List Stmt), (∀ m, (j m).1.limit = m.limit) →
      ∀ m, (exec (modelCall text o) j l m).1.limit = m.limit := by
    intro j l hj
    induction l with
    | nil => intro m; rfl
    | cons x l ih =>
      intro m
      cases x <;> simp only [exec] <;> repeat' split
      all_goals simp [ih, hj, call, sweep]
  exact all _ _ (fun m => all _ _ (fun _ => rfl) m) (modelStart o)

end LoomText
