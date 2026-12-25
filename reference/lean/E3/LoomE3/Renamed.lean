import LoomE3.Rules
/-
Another program with the same proof: names changed, definitions moved or added, choices renamed.

Q is `Alike` P if it has each definition of P, at the place that `place` says, with the same body but for the names of definitions
and sites, and with each choice under the name that `choice` says. What else Q has doesn't matter. Then, for every input:

* `run_before`: if a run of Q returned a value, P returns the same value at the same price. So what is proved about P holds for Q.
* `returns_after`: if P returns v at the price p, so does Q.
* `returned_before`, `returns_alike`: the same with choices renamed, also in the input and in the answer.
* `runs_named`: every run, also one that is refused or interrupted, step by step. Here different sites must keep different names,
  since a schedule and the numbers of the visits speak of them.
-/
namespace LoomE3

/-- What becomes of the choices, of the places of definitions, and of the sites. No two choices become one, and the two in which a
primitive operation answers stay as they are: `option`, for none, and `order`. -/
structure Renaming where
  choice : Choice → Choice := id
  place : Nat → Nat := id
  site : Site → Site := id
  one : ∀ {c d}, choice c = choice d → c = d := by exact fun h => h
  opt : choice option = option := by rfl
  ord : choice order = order := by rfl

namespace Renaming
variable (r : Renaming)

/-! ## What it does to values, programs and runs -/

mutual
def val : Value → Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vals vs)
  | .case c j v => .case (r.choice c) j (val v)
def vals : List Value → List Value
  | [] => []
  | v :: vs => val v :: vals vs
end

mutual
def expr : Expr → Expr
  | .loc s i => .loc (r.site s) i
  | .lit s v => .lit (r.site s) (r.val v)
  | .letIn s a b => .letIn (r.site s) (expr a) (expr b)
  | .call s f es => .call (r.site s) (r.place f) (exprs es)
  | .tup s es => .tup (r.site s) (exprs es)
  | .cas s c j e => .cas (r.site s) (r.choice c) j (expr e)
  | .caseOf s e c arms els => .caseOf (r.site s) (expr e) (r.choice c) (branches arms) (other els)
  | .prim s op a b => .prim (r.site s) op (expr a) (expr b)
  | .len s e => .len (r.site s) (expr e)
  | .get s t i => .get (r.site s) (expr t) (expr i)
def exprs : List Expr → List Expr
  | [] => []
  | e :: es => expr e :: exprs es
def branches : List (Nat × Expr) → List (Nat × Expr)
  | [] => []
  | (j, e) :: rest => (j, expr e) :: branches rest
def other : Option Expr → Option Expr
  | none => none
  | some e => some (expr e)
end

def pattern : Pattern → Pattern
  | .var => .var
  | .con0 c j => .con0 (r.choice c) j
  | .con1 c j p => .con1 (r.choice c) j (pattern p)

def body : Body → Body
  | .plain e => .plain (r.expr e)
  | .ruled rs => .ruled (rs.map fun a => ⟨a.patterns.map r.pattern, r.expr a.body⟩)

def op : Op → Op
  | .call f => .call (r.place f)
  | .cas c j => .cas (r.choice c) j
  | o => o

def control : Control → Control
  | .enter v => .enter (r.val v)
  | .eval env e => .eval (env.map r.val) (r.expr e)
  | .obtain env s o done todo => .obtain (env.map r.val) (r.site s) (r.op o) (done.map r.val) (r.exprs todo)
  | .transfer f vs => .transfer (r.place f) (vs.map r.val)
  | .ret v => .ret (r.val v)

def frame : Frame → Frame
  | .letBody env e => .letBody (env.map r.val) (r.expr e)
  | .child env s o done todo => .child (env.map r.val) (r.site s) (r.op o) (done.map r.val) (r.exprs todo)
  | .arms env c arms els => .arms (env.map r.val) (r.choice c) (r.branches arms) (r.other els)

def quote (q : Quote) : Quote := { q with operands := q.operands.map r.val }
def interrupt (i : Interrupt) : Interrupt := { i with site := r.site i.site }
def event (e : Event) : Event := { e with site := r.site e.site }

def ending : End → End
  | .returned v => .returned (r.val v)
  | .failed f vs => .failed (r.place f) (vs.map r.val)
  | .cut f => .cut { f with site := r.site f.site, operands := f.operands.map r.val }
  | .interrupted i out => .interrupted (r.interrupt i) out
  | .malformed => .malformed

def outcome (o : Outcome) : Outcome := ⟨r.ending o.result, o.bal, o.trace.map r.event⟩
def config (c : Config) : Config := ⟨r.control c.control, c.stack.map r.frame, c.bal, c.trace.map r.event⟩

def next : Next → Next
  | .go c => .go (r.config c)
  | .stop o => .stop (r.outcome o)

def planned : Plan → Plan
  | .move c k => .move (r.control c) (k.map r.frame)
  | .pay s q c k => .pay (r.site s) (r.quote q) (r.control c) (k.map r.frame)
  | .halt e => .halt (r.ending e)

/-- Q has what the renaming makes of P. At the place of no definition of P there is none of Q. -/
structure Makes (P Q : Program) : Prop where
  entry : Q.entry = r.place P.entry
  site : Q.entrySite = r.site P.entrySite
  defs : ∀ f, (Q.defs[r.place f]?).map Def.body = (P.defs[f]?).map fun d => r.body d.body

/-! ## Nothing that a run looks at changes -/

variable {r}
@[simp] theorem choice_eq {c d} : r.choice c = r.choice d ↔ c = d := ⟨r.one, fun h => h ▸ rfl⟩
@[simp] theorem vals_eq (vs) : r.vals vs = vs.map r.val := by induction vs <;> simp [vals, *]
@[simp] theorem val_none : r.val Value.none = Value.none := by simp [Value.none, Value.empty, val, r.opt]
@[simp] theorem val_order (x y) : r.val (orderOf x y) = orderOf x y := by simp [orderOf, Value.empty, val, r.ord]
@[simp] theorem val_h (v) : (r.val v).h = v.h := by cases v <;> simp [val, Value.h]
theorem h_val : Value.h ∘ r.val = Value.h := funext val_h

theorem fit_eq (p : Pattern) (v) : (r.pattern p).fit (r.val v) = (p.fit v).map (List.map r.val) := by
  induction p generalizing v with
  | var => rfl
  | con0 c j =>
    rcases v with _ | _ | ⟨c', j', _ | vs | _⟩ <;> try rfl
    cases vs <;> simp [pattern, val, Pattern.fit]
  | con1 c j p ih => cases v <;> simp [pattern, val, Pattern.fit, ih]; split <;> rfl

theorem head_eq (ps vs) : fitHead (ps.map r.pattern) (vs.map r.val) = (fitHead ps vs).map (List.map r.val) := by
  induction ps generalizing vs with
  | nil => cases vs <;> rfl
  | cons p ps ih =>
    cases vs with
    | nil => rfl
    | cons v vs => simp only [List.map_cons, fitHead, fit_eq, ih]; cases p.fit v <;> cases fitHead ps vs <;> simp

theorem match_eq (rs vs) : firstMatch (rs.map fun a => ⟨a.patterns.map r.pattern, r.expr a.body⟩) (vs.map r.val) =
    (firstMatch rs vs).map fun m => (m.1.map r.val, r.expr m.2) := by
  induction rs with
  | nil => rfl
  | cons a rs ih => simp only [List.map_cons, firstMatch, head_eq]; cases fitHead a.patterns vs <;> simp [ih]

theorem arm_eq (j arms) : findArm j (r.branches arms) = (findArm j arms).map r.expr := by
  induction arms with
  | nil => rfl
  | cons a arms ih => simp only [branches, findArm]; split <;> simp [ih]

theorem analyse_eq (env c arms els v) :
    analyse (env.map r.val) (r.choice c) (r.branches arms) (r.other els) (r.val v) = (analyse env c arms els v).map r.control := by
  rcases v with _ | _ | ⟨c', j, v⟩ <;> try simp [analyse, val, control]
  split
  · rw [arm_eq]; cases findArm j arms <;> cases els <;> simp [other, control]
  · simp [control]

theorem prim_eq (o x y) : primEvent o (r.val x) (r.val y) = ((primEvent o x y).1, r.val (primEvent o x y).2) := by
  cases o <;> cases x <;> cases y <;> first | rfl | simp [primEvent, val, wrongQuote, Value.h]

theorem get_eq (t i) : getEvent (r.val t) (r.val i) = ((getEvent t i).1, r.val (getEvent t i).2) := by
  cases t <;> cases i <;> simp [getEvent, val, Value.h, List.getElem?_map]
  rename_i vs n; cases vs[n]? <;> simp

theorem event_eq (o : Op) (vs) : (r.op o).event (vs.map r.val) = (o.event vs).map fun p => (r.quote p.1, r.control p.2) := by
  rcases vs with _ | ⟨v, _ | ⟨w, _ | ⟨u, vs⟩⟩⟩ <;> cases o <;>
    simp [op, Op.event, Op.priced, control, quote, prim_eq, get_eq, tupleQuote, caseQuote, h_val, val]
  cases v <;> simp [lengthEvent, val, Value.h]

/-- Whatever comes next in P comes next in Q. -/
theorem plan_eq {P Q} (m : r.Makes P Q) (c k) : plan Q (r.control c) (k.map r.frame) = r.planned (plan P c k) := by
  cases c with
  | enter v => simp [plan, control, planned, m.entry, m.site, quote, entryQuote, Quote.known]
  | eval env e =>
    cases e <;> simp [plan, control, expr, planned, frame, exprs, op, quote, localQuote, literalQuote, Quote.known]
    rename_i s i; cases env[i]? <;> rfl
  | obtain env s o done todo =>
    cases todo with
    | cons => rfl
    | nil => simp only [plan, control, exprs, event_eq]; cases o.event done <;> rfl
  | transfer f vs =>
    have h := m.defs f
    simp only [plan, control]
    cases hp : P.defs[f]? <;> cases hq : Q.defs[r.place f]? <;> simp [hp, hq] at h ⊢
    · rfl
    · rw [h]
      rename_i d _
      cases d.body with
      | plain e => rfl
      | ruled rs => simp only [body, match_eq]; cases firstMatch rs vs <;> rfl
  | ret v =>
    rcases k with _ | ⟨_ | _ | ⟨env, c, arms, els⟩, k⟩
    · rfl
    · rfl
    · simp [plan, control, frame, planned]
    · simp only [plan, control, List.map_cons, frame, analyse_eq]; cases analyse env c arms els v <;> rfl

/-! ## Every run, with its names -/

section
variable (hs : ∀ {s t}, r.site s = r.site t → s = t) {P Q : Program} (m : r.Makes P Q)
include hs

theorem visit_eq (s t) : visitOf (r.site s) (t.map r.event) = visitOf s t := by
  have : ∀ s t, r.site s = r.site t ↔ s = t := fun _ _ => ⟨hs, congrArg r.site⟩
  simp only [visitOf, List.countP_map]
  congr 2; funext e; simp [event, this]

theorem hits_eq (σ s v a) : Schedule.hits (σ.map r.interrupt) (r.site s) v a = Schedule.hits σ s v a := by
  have : ∀ s t, r.site s = r.site t ↔ s = t := fun _ _ => ⟨hs, congrArg r.site⟩
  cases σ <;> simp [Schedule.hits, interrupt, this]

include m
theorem step_eq (σ c) : step Q (σ.map r.interrupt) (r.config c) = r.next (step P σ c) := by
  simp only [step, config, plan_eq m]
  cases plan P c.control c.stack with
  | move | halt => rfl
  | pay s q c' k =>
    simp only [planned, pay, quote, visit_eq hs, hits_eq hs]
    split
    · cases σ <;> rfl
    split
    · rfl
    split
    · rfl
    split
    · cases σ <;> rfl
    split
    · cases σ <;> rfl
    rfl

/-- The runs of Q on the renamed input are those of P, renamed: with the same steps at the same prices and the same balances, also if
they are refused, fail or are interrupted. -/
theorem runs_named {σ x k o'} : Runs Q (σ.map r.interrupt) (r.val x) k o' ↔ ∃ o, Runs P σ x k o ∧ o' = r.outcome o := by
  constructor
  · rintro ⟨d, hr, hd⟩
    have back : ∀ {a d}, Reach Q (σ.map r.interrupt) a d → ∀ c, a = r.config c → ∃ e, Reach P σ c e ∧ d = r.config e := by
      intro a d h
      induction h with
      | refl => exact fun c he => ⟨c, .refl _, he⟩
      | step h _ ih =>
        rintro c rfl
        rw [step_eq hs m] at h
        cases hc : step P σ c <;> rw [hc] at h <;> cases h
        obtain ⟨e, he, hd⟩ := ih _ rfl
        exact ⟨e, .step hc he, hd⟩
    obtain ⟨e, he, rfl⟩ := back hr (start x k) rfl
    rw [step_eq hs m] at hd
    cases hc : step P σ e <;> rw [hc] at hd <;> cases hd
    exact ⟨_, ⟨e, he, hc⟩, rfl⟩
  · rintro ⟨o, ⟨d, hr, hd⟩, rfl⟩
    refine ⟨r.config d, ?_, by rw [step_eq hs m, hd]; rfl⟩
    have go : ∀ {c d}, Reach P σ c d → Reach Q (σ.map r.interrupt) (r.config c) (r.config d) := by
      intro c d h
      induction h with
      | refl => exact .refl _
      | step h _ ih => exact .step (by rw [step_eq hs m, h]; rfl) ih
    exact go hr
end

/-! ## Runs without a schedule, whatever the names of the sites -/

/-- The two states differ in names only, and as much is paid. -/
def Near (r : Renaming) (c c' : Config) : Prop :=
  c'.control = r.control c.control ∧ c'.stack = c.stack.map r.frame ∧ c'.bal = c.bal ∧ total c'.trace = total c.trace

section
variable {P Q : Program} (m : r.Makes P Q)
include m

/-- Both go on to such states, or both end; and if one has finished, so has the other, in the same way. -/
theorem step_near {c c'} (h : r.Near c c') : match step P none c, step Q none c' with
    | .go d, .go d' => r.Near d d'
    | .stop o, .stop o' => o'.result.finished = o.result.finished ∧ total o'.trace = total o.trace ∧ (o.result.finished = true → o'.result = r.ending o.result)
    | _, _ => False := by
  obtain ⟨c', k', b', t'⟩ := c'
  obtain ⟨rfl, rfl, rfl, ht⟩ : c' = _ ∧ k' = _ ∧ b' = _ ∧ _ := h
  simp only [step, plan_eq m]
  cases plan P c.control c.stack with
  | move c k => exact ⟨rfl, rfl, rfl, ht⟩
  | halt e => cases e <;> exact ⟨rfl, ht, fun _ => rfl⟩
  | pay s q c₁ k =>
    simp only [planned, pay, quote, Schedule.hits, Bool.false_eq_true, ite_false]
    by_cases hw : c.bal.W < q.work
    · simp only [hw, ite_true]; exact ⟨rfl, ht, nofun⟩
    by_cases hc : c.bal.C < q.cons
    · simp only [hw, hc, ite_true, ite_false]; exact ⟨rfl, ht, nofun⟩
    simp only [hw, hc, ite_false]
    exact ⟨rfl, rfl, rfl, by simp only [total, ht]⟩

theorem runs_near {x k o} (h : Runs P none x k o) : ∃ o', Runs Q none (r.val x) k o' ∧ o'.result.finished = o.result.finished ∧
    total o'.trace = total o.trace ∧ (o.result.finished = true → o'.result = r.ending o.result) := by
  obtain ⟨d, hr, hd⟩ := h
  have go : ∀ {c d}, Reach P none c d → ∀ c', r.Near c c' → ∃ d', Reach Q none c' d' ∧ r.Near d d' := by
    intro c d h
    induction h with
    | refl => exact fun c' n => ⟨c', .refl _, n⟩
    | step h _ ih =>
      intro c' n
      have n' := step_near m n
      rw [h] at n'
      cases hc : step Q none c' <;> rw [hc] at n'
      · obtain ⟨d', hr, hd⟩ := ih _ n'
        exact ⟨d', .step hc hr, hd⟩
      · exact n'.elim
  obtain ⟨d', hr', n⟩ := go hr (start (r.val x) k) ⟨rfl, rfl, rfl, rfl⟩
  have n' := step_near m n
  rw [hd] at n'
  cases hc : step Q none d' <;> rw [hc] at n'
  · exact n'.elim
  · exact ⟨_, ⟨d', hr', hc⟩, n'⟩

/-- And back: what finishes in Q has finished in P. -/
theorem near_runs {x k o'} (h : Runs Q none (r.val x) k o') (hf : o'.result.finished = true) :
    ∃ o, Runs P none x k o ∧ o.result.finished = true ∧ o'.result = r.ending o.result ∧ total o'.trace = total o.trace := by
  have ho := runs_iff.2 (Eq.refl (LoomE3.outcome P none x k))
  obtain ⟨o₁, h₁, hf₁, ht, he⟩ := runs_near m ho
  obtain rfl := runs_unique h h₁
  exact ⟨_, ho, hf₁ ▸ hf, he (hf₁ ▸ hf), ht⟩
end

mutual
theorem val_inj : ∀ v w, r.val v = r.val w → v = w
  | .nat _, .nat _, h => by simpa [val] using h
  | .tuple vs, .tuple ws, h => by simp only [val, Value.tuple.injEq] at h; rw [vals_inj vs ws h]
  | .case c j v, .case d i w, h => by simp only [val, Value.case.injEq, choice_eq] at h; rw [h.1, h.2.1, val_inj v w h.2.2]
  | .nat _, .tuple _, h | .nat _, .case .., h | .tuple _, .nat _, h | .tuple _, .case .., h | .case .., .nat _, h | .case .., .tuple _, h => by
    simp [val] at h
theorem vals_inj : ∀ vs ws, r.vals vs = r.vals ws → vs = ws
  | [], [], _ => rfl
  | v :: vs, w :: ws, h => by simp only [vals, List.cons.injEq] at h; rw [val_inj v w h.1, vals_inj vs ws h.2]
  | [], _ :: _, h | _ :: _, [], h => by simp [vals] at h
end

mutual
theorem val_same (hc : ∀ c, r.choice c = c) : ∀ v, r.val v = v
  | .nat _ => rfl
  | .tuple vs => by rw [val, vals_same hc vs]
  | .case c j v => by rw [val, hc, val_same hc v]
theorem vals_same (hc : ∀ c, r.choice c = c) : ∀ vs, r.vals vs = vs
  | [] => rfl
  | v :: vs => by rw [vals, val_same hc v, vals_same hc vs]
end
end Renaming

/-! ## For use -/

/-- Takes the names of all sites away. -/
def Renaming.noNames : Renaming := { site := fun _ => ⟨"", "entry"⟩ }

/-- The renaming r between two programs: without the names of sites, and what is no definition of P stays none in Q. -/
def Renaming.between (r : Renaming) (P Q : Program) : Renaming :=
  { r with site := noNames.site, place := fun f => if f < P.defs.length then r.place f else Q.defs.length + f }

/-- Q is P with its choices renamed as `r.choice` says, and with P's definition f at the place `r.place f`. Names of definitions and sites
don't count, nor does what else Q has. For two written programs `⟨rfl, by cbv⟩` proves it, by computing. -/
def Alike (r : Renaming) (P Q : Program) : Prop :=
  Q.entry = (r.between P Q).place P.entry ∧
  P.defs.map (fun d => some ((r.between P Q).body d.body)) =
    (List.range P.defs.length).map fun f => (Q.defs[r.place f]?).map fun d => Renaming.noNames.body d.body

namespace Renaming
variable {r : Renaming} {P Q : Program}

/-- Q without names. -/
def bare (Q : Program) : Program := ⟨Q.declared, Q.defs.map fun d => ⟨"", d.arity, noNames.body d.body⟩, Q.entry⟩

theorem bare_site : (bare Q).entrySite = ⟨"", "entry"⟩ := by
  simp only [Program.entrySite, bare, List.getElem?_map]; cases Q.defs[Q.entry]? <;> rfl

theorem makes_bare : noNames.Makes Q (bare Q) :=
  ⟨rfl, bare_site, fun f => by simp only [bare, noNames, id, List.getElem?_map]; cases Q.defs[f]? <;> rfl⟩

theorem alike_makes (h : Alike r P Q) : (r.between P Q).Makes P (bare Q) := by
  refine ⟨h.1, bare_site, fun f => ?_⟩
  by_cases hf : f < P.defs.length
  · have := congrArg (·[f]?) h.2
    simp only [List.getElem?_map, List.getElem?_range hf, List.getElem?_eq_getElem hf, Option.map_some, Option.some.injEq] at this
    rw [List.getElem?_eq_getElem hf, Option.map_some, this, show (r.between P Q).place f = r.place f from ite_eq_left hf]
    simp only [bare, List.getElem?_map]; cases Q.defs[r.place f]? <;> rfl
  · simp [bare, Renaming.between, hf]

theorem between_val (v) : (r.between P Q).val v = r.val v := by
  have go : ∀ v, (r.between P Q).val v = r.val v := by
    intro v
    induction v using Value.rec (motive_2 := fun vs => (r.between P Q).vals vs = r.vals vs) with
    | nat => rfl
    | tuple _ ih => simp only [Renaming.val, ih]
    | case _ _ _ ih => simp only [Renaming.val, ih]; rfl
    | nil => rfl
    | cons _ _ h₁ h₂ => simp only [Renaming.vals, h₁, h₂]
  exact go v

end Renaming
open Renaming

section
variable {r : Renaming} {P Q : Program}

/-- If a run of Q returned a value, then P returns the value of which this one is the renamed, with the same allowance, for the same price. -/
theorem returned_before (h : Alike r P Q) {σ x k o w} (run : Runs Q σ (r.val x) k o) (ret : o.result = .returned w) :
    ∃ v o', w = r.val v ∧ Runs P none x k o' ∧ o'.result = .returned v ∧ total o'.trace = total o.trace := by
  have run := (runs_without_schedule run).resolve_left fun ⟨_, _, hi⟩ => by rw [ret] at hi; cases hi
  obtain ⟨o₁, h₁, _, ht₁, he₁⟩ := Renaming.runs_near makes_bare run
  have he₁ := he₁ (by rw [ret]; rfl)
  rw [ret] at he₁
  rw [Renaming.val_same (r := noNames) (fun _ => rfl), ← between_val (P := P) (Q := Q)] at h₁
  obtain ⟨o', h', _, he, ht⟩ := Renaming.near_runs (alike_makes h) h₁ (by rw [he₁]; rfl)
  rw [he₁] at he
  cases hr : o'.result <;> rw [hr] at he <;> simp only [Renaming.ending, End.returned.injEq, reduceCtorEq] at he
  rw [Renaming.val_same (r := noNames) (fun _ => rfl), between_val] at he
  exact ⟨_, o', he, h', hr, ht.symm.trans ht₁⟩

/-- If P returns v at the price p, then Q returns the renamed v on the renamed input at the same price. -/
theorem returned_after (h : Alike r P Q) {x v p} (hp : Returns P x v p) : Returns Q (r.val x) (r.val v) p := by
  obtain ⟨o, ho, _, hv, _⟩ := hp p
  obtain ⟨hv, ht, _⟩ := hv ⟨Nat.le_refl _, Nat.le_refl _⟩
  obtain ⟨o₁, h₁, _, ht₁, he₁⟩ := Renaming.runs_near (alike_makes h) ho
  have he₁ := he₁ (by rw [hv]; rfl)
  rw [hv] at he₁
  have h₁ : Runs (bare Q) none (noNames.val (r.val x)) p o₁ := by rw [Renaming.val_same (r := noNames) (fun _ => rfl), ← between_val (P := P) (Q := Q)]; exact h₁
  obtain ⟨o₂, h₂, hf, he, ht₂⟩ := Renaming.near_runs makes_bare h₁ (by rw [he₁]; rfl)
  have := behaves_of_finished h₂ hf
  rw [← ht₂, ht₁, ht] at this
  rw [he₁] at he
  cases hr : o₂.result <;> rw [hr] at he <;> simp only [Renaming.ending, End.returned.injEq, reduceCtorEq] at he
  rw [Renaming.val_same (r := noNames) (fun _ => rfl), between_val] at he
  rwa [hr, ← he] at this

/-- **Names changed, definitions moved or added.** What a run of Q returned, P returns too, with the same allowance, for the same price. -/
theorem run_before {place : Nat → Nat} (h : Alike { place } P Q) {σ x k o v} (run : Runs Q σ x k o) (ret : o.result = .returned v) :
    ∃ o', Runs P none x k o' ∧ o'.result = .returned v ∧ total o'.trace = total o.trace := by
  have same := Renaming.val_same (r := { place }) fun _ => rfl
  rw [← same x] at run
  obtain ⟨w, o', rfl, h'⟩ := returned_before h run ret
  exact ⟨o', by rwa [same]⟩

/-- The other way: a known price stays. -/
theorem returns_after {place : Nat → Nat} (h : Alike { place } P Q) {x v p} (hp : Returns P x v p) : Returns Q x v p := by
  have same := Renaming.val_same (r := { place }) fun _ => rfl
  simpa only [same] using returned_after h hp
end

/-- Two choices change places, for a renaming. -/
def Renaming.swapped (a b c : Choice) : Choice := if c = a then b else if c = b then a else c
theorem Renaming.swapped_twice (a b c) : swapped a b (swapped a b c) = c := by unfold swapped; grind
/-- The choice a is called b from here on; and b, if it occurs, is called a. -/
def rename (a b : Choice) (h : swapped a b option = option ∧ swapped a b order = order := by decide) : Renaming where
  choice := swapped a b
  one {c d} he := by rw [← swapped_twice a b c, he, swapped_twice]
  opt := h.1
  ord := h.2

/-- **A choice renamed**, and definitions moved or added if you like. What a run of Q returned, P returns too, but for the name, with the same allowance, for the
same price. -/
theorem run_before_choice {P Q : Program} {a b h} {place : Nat → Nat} (alike : Alike { rename a b h with place } P Q) {σ x k o v}
    (run : Runs Q σ x k o) (ret : o.result = .returned v) :
    ∃ o', Runs P none ((rename a b h).val x) k o' ∧ o'.result = .returned ((rename a b h).val v) ∧ total o'.trace = total o.trace := by
  let r : Renaming := { rename a b h with place }
  have same : ∀ v, r.val v = (rename a b h).val v := fun v => by
    induction v using Value.rec (motive_2 := fun vs => r.vals vs = (rename a b h).vals vs) with
    | nat | nil => rfl
    | tuple _ ih => simp only [Renaming.val, ih]
    | case _ _ _ ih => simp only [Renaming.val, ih]; rfl
    | cons _ _ h₁ h₂ => simp only [Renaming.vals, h₁, h₂]
  have twice : ∀ v, r.val (r.val v) = v := fun v => by
    induction v using Value.rec (motive_2 := fun vs => r.vals (r.vals vs) = vs) with
    | nat | nil => rfl
    | tuple _ ih => simp only [Renaming.val, ih]
    | case _ _ _ ih => simp only [Renaming.val, ih]; exact congrArg (Value.case · _ _) (swapped_twice a b _)
    | cons _ _ h₁ h₂ => simp only [Renaming.vals, h₁, h₂]
  rw [← twice x] at run
  obtain ⟨w, o', rfl, h'⟩ := returned_before alike run ret
  exact ⟨o', by rwa [← same, ← same, twice]⟩
end LoomE3
