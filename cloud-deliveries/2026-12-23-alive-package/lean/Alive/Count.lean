import LoomE3.Alive.Cells
import LoomE3.Names.Memory
/-
PROPOSED, an addition: how much is alive when an event is checked.

A state of `Names/Run.lean` doesn't show all that the page of the third limit counts. A call pushes no frame, so
the state doesn't say where one open call ends and the next begins; a call in last place forgets the bindings of its
caller; and a definition by rules keeps the variables of the rule but not its parameters. So the open calls are
written beside the state, by a function that looks at each step and never steers it.
The words are those of the planned page, sections A-b, A-c and A-d (not adopted).
-/
namespace LoomE3.Names

/-! ## Open calls -/

/-- One open call. `base` is the number of frames that waited when it opened; so the frames above are its own.
`hidden` are the parameters that the environment doesn't show: those of a definition by rules, also the unreadable
ones. `env` are the bindings that it keeps while it waits for another call, and empty while it runs. -/
structure Activation where
  f : Nat
  base : Nat
  hidden : List NValue
  env : List NValue
deriving Repr

/-- The operands, fields, payloads and arguments that wait in a frame. -/
def NFrame.waiting : NFrame → List NValue
  | .child _ _ _ done _ => done
  | _ => []

def NControl.env : NControl → List NValue
  | .eval env _ => env
  | .obtain env _ _ _ _ => env
  | _ => []

def hiddenArgs (P : Program) (f : Nat) (vs : List NValue) : List NValue :=
  match P.defs[f]? with
  | some ⟨_, _, .ruled _⟩ => vs
  | _ => []

/-- A jump: the call in last place of the definition that runs. In last place no frame of the running call waits. -/
def jumps (f depth : Nat) : List Activation → Bool
  | a :: _ => decide (a.f = f ∧ a.base = depth)
  | [] => false

/-- The open calls, the running one first, after the Commit of the entry, of a call or of a jump. -/
def openCall (P : Program) (env : List NValue) (f : Nat) (vs : List NValue) (depth : Nat) (as : List Activation) :
    List Activation :=
  ⟨f, depth, hiddenArgs P f vs, []⟩ ::
    match as with
    | [] => []
    | a :: rest => if jumps f depth as then rest else { a with env := env } :: rest

/-- After a value was given with `depth` frames waiting: all calls that opened with so many have returned it. -/
def closeCalls (depth : Nat) (as : List Activation) : List Activation :=
  match as.dropWhile (fun a => decide (depth ≤ a.base)) with
  | [] => []
  | a :: rest => { a with env := [] } :: rest

/-- The open calls after one step. -/
def follow (D : Catalogue) (P : Program) (c : NConfig Nat) (as : List Activation) : List Activation :=
  match nplan D P c.control c.stack with
  | .pay _ _ _ (.go _ (.transfer f vs)) k => openCall P c.control.env f vs k.length as
  | .pay _ _ _ (.go _ (.ret _)) k => closeCalls k.length as
  | .pay _ _ _ (.form _) k => closeCalls k.length as
  | .move (.ret _) k => closeCalls k.length as
  | _ => as

/-! ## The amount -/

def Name.isFormed : Name → Bool
  | .formed _ => true
  | .doc _ => false

/-- Each name once. -/
def distinct : List NValue → List NValue
  | [] => []
  | v :: vs => if v.name ∈ (distinct vs).map NValue.name then distinct vs else v :: distinct vs

/-- The formed values that these reach, each once. -/
def aliveOf (vs : List NValue) : List NValue := distinct ((partsAll vs).filter fun u => u.name.isFormed)

/-- All places of a state from which a value is alive. -/
def ownersOf (c : NConfig Nat) (as : List Activation) : List NValue :=
  c.holders ++ as.flatMap fun a => a.hidden ++ a.env

def valuesAlive (c : NConfig Nat) (as : List Activation) : Nat :=
  ((aliveOf (ownersOf c as)).map NValue.cells).sum

/-- What the waiting frames hold, in places. -/
def waitingIn (k : List NFrame) : Nat := (k.flatMap NFrame.waiting).length

/-- 1 for each open call, and 1 for each place that a waiting one keeps. -/
def openCells (k : List NFrame) : List Activation → Nat
  | [] => 0
  | a :: rest => 1 + rest.length + (rest.map fun b => b.hidden.length + b.env.length).sum + waitingIn (k.drop (k.length - a.base))

/-- What an event asks to add: the construction, or for the entry 1, or for a call that is no jump 1 and the
places that the caller keeps. -/
def growthOf (env : List NValue) (k : List NFrame) (as : List Activation) : Effect → Nat
  | .form w => w.cells
  | .go _ (.transfer f _) =>
    match as with
    | [] => 1
    | a :: _ => if jumps f k.length as then 0 else 1 + (a.hidden.length + env.length + waitingIn (k.take (k.length - a.base)))
  | .go _ _ => 0

/-- The numbers of one LiveCheck. -/
structure LiveCheck where
  site : Site
  visit : Nat
  values : Nat
  calls : Nat
  growth : Nat
deriving DecidableEq, Repr

/-- A + g. -/
def LiveCheck.total (l : LiveCheck) : Nat := l.values + l.calls + l.growth

/-- The check that the next event has: none if it adds nothing, or if it ends before, by a stop before its quote
or by a refusal for work or construction. -/
def liveCheck (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig Nat) (as : List Activation) : Option LiveCheck :=
  match nplan D P c.control c.stack with
  | .pay s q _ e k =>
    let v := visitOf s (c.trace.map NEvent.base)
    let g := growthOf c.control.env k as e
    if σ.hits s v .beforeQuote ∨ c.bal.W < q.work ∨ c.bal.C < q.cons ∨ g = 0 then none
    else some ⟨s, v, valuesAlive c as, openCells k as, g⟩
  | _ => none

/-- All checks of the run from a state, the first one first. The run itself is the old one. -/
def checks (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig Nat) (as : List Activation) : List LiveCheck :=
  (liveCheck D P σ c as).toList ++
    match _h : nstep newRule D P σ c with
    | .stop _ => []
    | .go c' => checks D P σ c' (follow D P c as)
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem checks_stop {D P σ} {c : NConfig Nat} {as o} (h : nstep newRule D P σ c = .stop o) :
    checks D P σ c as = (liveCheck D P σ c as).toList := by
  rw [checks]; split
  · simp
  · rename_i h'; rw [h] at h'; cases h'

theorem checks_go {D P σ} {c c' : NConfig Nat} {as} (h : nstep newRule D P σ c = .go c') :
    checks D P σ c as = (liveCheck D P σ c as).toList ++ checks D P σ c' (follow D P c as) := by
  rw [checks]; split
  · rename_i h'; rw [h] at h'; cases h'
  · rename_i h'; rw [h] at h'; cases h'; rfl

/-- The same with a bound on the steps, so that Lean can compute it. -/
def checksFor (D : Catalogue) (P : Program) (σ : Schedule) : Nat → NConfig Nat → List Activation → Option (List LiveCheck)
  | 0, _, _ => none
  | n + 1, c, as =>
    match nstep newRule D P σ c with
    | .stop _ => some (liveCheck D P σ c as).toList
    | .go c' => (checksFor D P σ n c' (follow D P c as)).map ((liveCheck D P σ c as).toList ++ ·)

theorem checksFor_eq {D P σ} : ∀ {n} {c : NConfig Nat} {as l}, checksFor D P σ n c as = some l → checks D P σ c as = l
  | 0, _, _, _, h => by simp [checksFor] at h
  | n + 1, c, as, l, h => by
    simp only [checksFor] at h
    split at h
    · rename_i hs; rw [checks_stop hs]; simpa using h
    · rename_i c' hs
      simp only [Option.map_eq_some_iff] at h
      obtain ⟨l', h1, rfl⟩ := h
      rw [checks_go hs, checksFor_eq h1]

/-- The checks of a whole run. -/
def liveChecks (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) : List LiveCheck :=
  checks D P σ (nstart D 1 x k) []

/-- The largest A + g among some checks, and 0 if there is none. -/
def largest (l : List LiveCheck) : Nat := (l.map LiveCheck.total).foldr max 0

theorem largest_le {l : List LiveCheck} {L : Nat} : largest l ≤ L ↔ ∀ x ∈ l, x.total ≤ L := by
  induction l with
  | nil => simp [largest]
  | cons a l ih =>
    simp only [largest, List.map_cons, List.foldr_cons, List.mem_cons, forall_eq_or_imp] at *
    rw [Nat.max_le, ih]

/-! ## The values alone never exceed the construction paid -/

theorem mem_distinct {v : NValue} : ∀ {vs : List NValue}, v ∈ distinct vs → v ∈ vs
  | [], h => by simp [distinct] at h
  | w :: vs, h => by
    simp only [distinct] at h
    split at h
    · exact List.mem_cons_of_mem _ (mem_distinct h)
    · rcases List.mem_cons.1 h with rfl | h
      · exact List.mem_cons_self ..
      · exact List.mem_cons_of_mem _ (mem_distinct h)

theorem distinct_nodup : ∀ vs : List NValue, ((distinct vs).map NValue.name).Nodup
  | [] => by simp [distinct]
  | w :: vs => by
    simp only [distinct]
    split
    · exact distinct_nodup vs
    · rename_i h; rw [List.map_cons, List.nodup_cons]; exact ⟨h, distinct_nodup vs⟩

/-- Books that also hold what the open calls keep. -/
def Kept (c : NConfig Nat) (as : List Activation) : Prop :=
  Books c.trace c.names c.holders ∧ ∀ a ∈ as, ∀ v ∈ a.hidden ++ a.env, Made (made c.trace) v

theorem Kept.values_le {c : NConfig Nat} {as : List Activation} (h : Kept c as) : valuesAlive c as ≤ paidC c.trace := by
  have hb : Books c.trace c.names (ownersOf c as) := ⟨h.1.numbered, h.1.priced, by
    intro v hv
    rcases List.mem_append.1 hv with hv | hv
    · exact h.1.held v hv
    · obtain ⟨a, ha, hv⟩ := List.mem_flatMap.1 hv; exact h.2 a ha v hv⟩
  have := hb.cost (us := aliveOf (ownersOf c as)) (fun u hu => ?_) (distinct_nodup _)
  · rw [valuesAlive, show NValue.cells = fun u => u.key.cost from funext NValue.cells_eq_cost]; exact this
  · obtain ⟨h1, h2⟩ := List.mem_filter.1 (mem_distinct hu)
    refine ⟨mem_partsAll.1 h1, ?_⟩
    cases hn : u.name with
    | doc d => rw [hn] at h2; simp [Name.isFormed] at h2
    | formed m => exact ⟨m, rfl⟩

theorem made_append {new t : List NEvent} : ∀ x ∈ made t, x ∈ made (new ++ t) := by
  induction new with
  | nil => exact fun _ h => h
  | cons y new ih =>
    intro x hx
    simp only [List.cons_append, made]
    split
    · exact List.mem_cons_of_mem _ (ih x hx)
    · exact ih x hx

theorem step_grows {D P σ} {c c' : NConfig Nat} (h : nstep newRule D P σ c = .go c') : ∃ new, c'.trace = new ++ c.trace := by
  have := step_core (D := D) (P := P) (σ := σ) (c := c) (d := c) rfl
  rw [h] at this
  obtain ⟨_, new, h1, _⟩ := this
  exact ⟨new, h1⟩

theorem env_held {S : Type} (c : NConfig S) : ∀ v ∈ c.control.env, v ∈ c.holders := by
  intro v hv
  refine List.mem_append_left _ ?_
  cases hc : c.control <;> rw [hc] at hv <;> simp_all [NControl.env, NControl.holders]

theorem close_sub {depth : Nat} {as : List Activation} {a : Activation} (h : a ∈ closeCalls depth as) :
    ∃ b ∈ as, ∀ v ∈ a.hidden ++ a.env, v ∈ b.hidden ++ b.env := by
  unfold closeCalls at h
  have hs : ∀ x ∈ as.dropWhile (fun a => decide (depth ≤ a.base)), x ∈ as := fun x hx => (List.dropWhile_sublist _).mem hx
  split at h
  · simp at h
  · rename_i b rest he
    rw [he] at hs
    rcases List.mem_cons.1 h with rfl | h
    · exact ⟨b, hs b (List.mem_cons_self ..), fun v hv => by simp at hv; simp [hv]⟩
    · exact ⟨a, hs a (List.mem_cons_of_mem _ h), fun v hv => hv⟩

theorem kept_step {D P σ} {c c' : NConfig Nat} {as} (h : Kept c as) (hs : nstep newRule D P σ c = .go c') :
    Kept c' (follow D P c as) := by
  have hb := books_step (D := D) (P := P) (σ := σ) h.1
  rw [hs] at hb
  obtain ⟨new, hn⟩ := step_grows hs
  have hm : ∀ {v}, Made (made c.trace) v → Made (made c'.trace) v := fun hv => hv.mono (by rw [hn]; exact made_append)
  have old : ∀ a ∈ as, ∀ v ∈ a.hidden ++ a.env, Made (made c'.trace) v := fun a ha v hv => hm (h.2 a ha v hv)
  have closed : ∀ d, ∀ a ∈ closeCalls d as, ∀ v ∈ a.hidden ++ a.env, Made (made c'.trace) v := fun d a ha v hv => by
    obtain ⟨b, hb, hv'⟩ := close_sub ha; exact old b hb v (hv' v hv)
  refine ⟨hb, ?_⟩
  unfold follow
  split
  · rename_i s q ops act f vs k hp
    have hvs : ∀ v ∈ vs, Made (made c'.trace) v := by
      intro v hv
      refine hb.held v ?_
      simp only [nstep, hp] at hs
      have := npay_go hs; subst this
      simp [NConfig.holders, Effect.commit, NControl.holders, hv]
    have henv : ∀ v ∈ c.control.env, Made (made c'.trace) v := fun v hv => hm (h.1.held v (env_held c v hv))
    intro a ha v hv
    simp only [openCall] at ha
    rcases List.mem_cons.1 ha with rfl | ha
    · simp only [hiddenArgs, List.append_nil] at hv
      split at hv
      · exact hvs v hv
      · simp at hv
    · cases as with
      | nil => simp at ha
      | cons b rest =>
        dsimp only at ha
        split at ha
        · exact old a (List.mem_cons_of_mem _ ha) v hv
        · rcases List.mem_cons.1 ha with rfl | ha
          · rcases List.mem_append.1 hv with hv | hv
            · exact old b (List.mem_cons_self ..) v (List.mem_append_left _ hv)
            · exact henv v hv
          · exact old a (List.mem_cons_of_mem _ ha) v hv
  · exact closed _
  · exact closed _
  · exact closed _
  · exact old

theorem paid_step {D P σ} {c c' : NConfig Nat} (hs : nstep newRule D P σ c = .go c') :
    paidC c'.trace + c'.bal.C = paidC c.trace + c.bal.C := by
  have h1 := congrArg Pair.C (reach_account (Reach.step (nstep_go hs) (Reach.refl _)))
  simp only [NConfig.erase, Pair.add_C] at h1
  simp only [paidC]; omega

theorem checks_values_le {D P σ} {c : NConfig Nat} {as} {K : Nat} (h : Kept c as) (hK : paidC c.trace + c.bal.C ≤ K) :
    ∀ l ∈ checks D P σ c as, l.values ≤ K := by
  have hc : ∀ l ∈ (liveCheck D P σ c as).toList, l.values ≤ K := by
    intro l hl
    have := h.values_le
    unfold liveCheck at hl
    split at hl
    · dsimp only at hl
      split at hl
      · simp at hl
      · simp only [Option.toList_some, List.mem_singleton] at hl; subst hl; dsimp only; omega
    · simp at hl
  match hs : nstep newRule D P σ c with
  | .stop o => rw [checks_stop hs]; exact hc
  | .go c' =>
    rw [checks_go hs]
    intro l hl
    rcases List.mem_append.1 hl with hl | hl
    · exact hc l hl
    · exact checks_values_le (kept_step h hs) (by rw [paid_step hs]; exact hK) l hl
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-- THEOREM (values alone need no more than construction). At no check of a run do the values alive, each counted
once by its shallow size, come to more than the construction granted. The open calls can. -/
theorem values_within_construction (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∀ l ∈ liveChecks D P σ x k, l.values ≤ k.C :=
  checks_values_le ⟨books_start D x k, by simp⟩ (by simp [nstart, paidC, total])

end LoomE3.Names
