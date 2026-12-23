import E4Core

namespace LoomE4.Unified
open LoomE3 LoomE3.Names

/-- A per-site annotation, not a program-wide choice of interpreter. New binary
operators are represented by a call to the first unused definition slot.  The
source reader/admission must preserve this annotation and reject collisions.
The empty list is the embedding of every old tree, including malformed trees. -/
abbrev Extensions := List (Site × LoomE4.Op)
def lookup (ext : Extensions) (s : Site) : Option LoomE4.Op :=
  (ext.find? (fun p => p.1 == s)).map Prod.snd

def refText : Name → String
  | .formed k => LoomE4.name k
  | .doc .zero => "canonical:natural-zero"
  | .doc .builtinNone => "builtin:none"
  | .doc .builtinEmpty => "builtin:empty-tuple"
  | .doc (.label l) => l

def operand (v : NValue) : V := ⟨v.erase, refText v.name, []⟩

def result (D : Catalogue) (op : LoomE4.Op) (x y : NValue) (k : Nat) : NValue :=
  match x,y with
  | .nat _ a,.nat _ b =>
    if op = .divmod then
      if b = 0 then .tuple (.formed k) [D.dress (.nat 0),x]
      else .tuple (.formed (k+2)) [.nat (.formed k) (a/b),.nat (.formed (k+1)) (a%b)]
    else
      match answer op a b with
      | .nat n => .nat (.formed k) n
      | _ => D.dress Value.none
  | _,_ => D.dress Value.none

def hook (σ : Schedule) (s : Site) (visit : Nat) : Hook :=
  if σ.hits s visit .beforeQuote then .beforeQuote
  else if σ.hits s visit .hold then .hold
  else if σ.hits s visit .commit then .commit
  else .none

/-- New journal stores the exact transaction separately from the old event
carrier. The carrier uses callOrdinary solely for cross-lane visit bookkeeping.
It is not a valid E3 priced-row assertion for an extended transaction. -/
structure Entry where
  site : Site
  visit : Nat
  op : LoomE4.Op
  record : Record
deriving Repr

structure State where
  core : NConfig Nat
  journal : List Entry
deriving Repr

inductive End where
  | old (o : NOutcome Nat) (journal : List Entry)
  | extension (s : State)
deriving Repr

inductive Next where
  | go (s : State)
  | stop (o : End)
deriving Repr

def ordinary (D : Catalogue) (P : Program) (σ : Schedule) (s : State) : Next :=
  match nstep newRule D P σ s.core with
  | .go c => .go ⟨c,s.journal⟩
  | .stop o => .stop (.old o s.journal)

def extended (D : Catalogue) (pol : Policy) (σ : Schedule) (s : State)
    (site : Site) (op : LoomE4.Op) (x y : NValue) : Next :=
  let visit := visitOf site (s.core.trace.map NEvent.base)
  let r := transaction pol op (operand x) (operand y) s.core.bal s.core.names (hook σ site visit)
  let journal := ⟨site,visit,op,r⟩ :: s.journal
  let s' := { s with journal := journal }
  match r.result with
  | none => .stop (.extension s')
  | some _ =>
    let v := result D op x y s.core.names
    let ev : NEvent := ⟨⟨site,visit,.callOrdinary,r.debit.W,r.debit.C⟩,[x.name,y.name],.chose v.name⟩
    let c : NConfig Nat := ⟨.ret v,s.core.stack,r.settled,ev :: s.core.trace,r.nextName⟩
    let s'' := ⟨c,journal⟩
    if r.stop = "commit" then .stop (.extension s'') else .go s''

def step (D : Catalogue) (P : Program) (ext : Extensions) (pol : Policy)
    (σ : Schedule) (s : State) : Next :=
  match s.core.control with
  | .obtain _ site (.call f) [x,y] [] =>
    if f = P.defs.length then
      match lookup ext site with
      | some op => extended D pol σ s site op x y
      | none => ordinary D P σ s
    else ordinary D P σ s
  | _ => ordinary D P σ s

theorem old_step (D : Catalogue) (P : Program) (pol : Policy) (σ : Schedule) (s : State) :
    step D P [] pol σ s = ordinary D P σ s := by
  unfold step
  split
  · split
    · simp [lookup]
    · rfl
  · rfl

/-- Bounded terminal outcome semantics: None denotes an exhausted external step budget. -/
def runSteps (D : Catalogue) (P : Program) (ext : Extensions) (pol : Policy)
    (σ : Schedule) : Nat → State → Option End
  | 0, _ => none
  | n+1,s =>
    match step D P ext pol σ s with
    | .stop o => some o
    | .go t => runSteps D P ext pol σ n t

def oldSteps (D : Catalogue) (P : Program) (σ : Schedule) :
    Nat → NConfig Nat → Option (NOutcome Nat)
  | 0,_ => none
  | n+1,c =>
    match nstep newRule D P σ c with
    | .stop o => some o
    | .go t => oldSteps D P σ n t

theorem old_prefix (D : Catalogue) (P : Program) (pol : Policy) (σ : Schedule)
    (n : Nat) (c : NConfig Nat) :
    runSteps D P [] pol σ n ⟨c,[]⟩ = (oldSteps D P σ n c).map (fun o => .old o []) := by
  induction n generalizing c with
  | zero => rfl
  | succ n ih =>
    simp only [runSteps, oldSteps, old_step, ordinary]
    cases nstep newRule D P σ c with
    | stop o => rfl
    | go t => exact ih t

theorem old_terminates (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig Nat) :
    ∃ n, oldSteps D P σ n c = some (nrun newRule D P σ c) := by
  match h : nstep newRule D P σ c with
  | .stop o =>
    refine ⟨1, ?_⟩
    simp [oldSteps,h,nrun_stop h]
  | .go t =>
    obtain ⟨n,hn⟩ := old_terminates D P σ t
    refine ⟨n+1, ?_⟩
    simp [oldSteps,h,hn,nrun_go h]
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem old_program (D : Catalogue) (P : Program) (pol : Policy)
    (σ : Schedule) (input : Value) (grant : Pair) :
    ∃ n, runSteps D P [] pol σ n ⟨nstart D 1 input grant,[]⟩ =
      some (.old (newRun D P σ input grant) []) := by
  obtain ⟨n,hn⟩ := old_terminates D P σ (nstart D 1 input grant)
  refine ⟨n, ?_⟩
  simp [old_prefix,hn,newRun]

#print axioms old_step
#print axioms old_prefix
#print axioms old_terminates
#print axioms old_program
end LoomE4.Unified
