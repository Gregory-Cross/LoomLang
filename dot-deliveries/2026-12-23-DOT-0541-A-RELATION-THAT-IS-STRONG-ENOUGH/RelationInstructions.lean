import Init

/- 0541: local abstract microinstruction obligations of R+, not an actual C proof.
   Each theorem works for all indicated small abstract states, not just a numeral.
   The omitted parts of R+ (actual image, event witnesses, heap tables and ABI)
   must be related independently. -/
namespace Repair

abbrev Val := Nat
abbrev Cell := Option Val
def full : Cell → Nat
  | none => 0
  | some _ => 1

structure Ticket where
  value : Val
  ordinal : Nat
  assigned : Bool
  activation : Nat
  payer : Nat
  deriving DecidableEq

def fresh (v n a : Nat) : Ticket := ⟨v,n,false,a,0⟩
def assigned (t : Ticket) : Ticket := {t with assigned := true}
def adopt (t : Ticket) (a : Nat) : Ticket := {t with activation := a, payer := t.activation}
def retTicket (t : Ticket) (n a : Nat) : Ticket :=
  {t with ordinal := n, activation := a}

-- Entry/read/literal/operation acquisition slice. Semantic value computation
-- is an input to this lemma; no claimed arithmetic correctness.
def newCell (c : Cell) (v : Val) : Cell := if c.isNone then some v else c
theorem entry_acquires (v : Val) : full (newCell none v) = 1 := rfl
theorem read_acquires (v n a : Nat) : (fresh v n a).value = v ∧
    (fresh v n a).assigned = false ∧ (fresh v n a).ordinal = n := by
  exact ⟨rfl,rfl,rfl⟩
theorem literal_acquires (c : Cell) (v : Val) (hc : c = none) :
    newCell c v = some v := by
  subst c
  rfl
theorem operation_acquires (v n a : Nat) (h : n > 0) :
    (fresh v n a).ordinal > 0 ∧ (fresh v n a).assigned = false := by
  exact ⟨h,rfl⟩
theorem call_assign (t : Ticket) (h : t.assigned = false) :
    (assigned t).assigned = true ∧ (assigned t).value = t.value ∧
    (assigned t).ordinal = t.ordinal := by
  exact ⟨rfl,rfl,rfl⟩
theorem receive_ticket (t : Ticket) (a : Nat) (h : t.assigned = true) :
    (adopt t a).payer = t.activation ∧ (adopt t a).activation = a ∧
    (adopt t a).assigned = true := by
  exact ⟨rfl,rfl,h⟩
theorem return_unassigned (t : Ticket) (n a : Nat) (h : t.assigned = false) :
    (retTicket t n a).assigned = false ∧ (retTicket t n a).ordinal = n ∧
    (retTicket t n a).value = t.value := by
  exact ⟨h,rfl,rfl⟩

-- Transfer slice: pass bytes never count as a second owner.
inductive Phase where
  | caller | copied | inTransit | received
  deriving DecidableEq
structure Transfer where
  source : Cell
  pass : Cell
  transit : Cell
  dest : Cell
  phase : Phase
  deriving DecidableEq

def owners (s : Transfer) : Nat := full s.source + full s.transit + full s.dest
def transferR (v : Val) (s : Transfer) : Prop :=
  owners s = 1 ∧
  match s.phase with
  | .caller => s.source = some v ∧ s.pass = none ∧ s.transit = none ∧ s.dest = none
  | .copied => s.source = some v ∧ s.pass = some v ∧ s.transit = none ∧ s.dest = none
  | .inTransit => s.source = none ∧ s.pass = some v ∧ s.transit = some v ∧ s.dest = none
  | .received => s.source = none ∧ s.pass = some v ∧ s.transit = none ∧ s.dest = some v
def copyPass (s : Transfer) : Transfer :=
  {s with pass := s.source, phase := .copied}
def clearSource (s : Transfer) : Transfer :=
  {s with transit := s.source, source := none, phase := .inTransit}
def receive (s : Transfer) : Transfer :=
  {s with dest := s.transit, transit := none, phase := .received}
theorem pass_copy (v : Val) (s : Transfer) (h : transferR v s) (hp : s.phase = .caller) :
    transferR v (copyPass s) := by
  rcases h with ⟨_, h⟩
  rw [hp] at h
  rcases h with ⟨hs,hp',ht,hd⟩
  simp [transferR,copyPass,owners,full,hs,ht,hd]
theorem pass_clear (v : Val) (s : Transfer) (h : transferR v s) (hp : s.phase = .copied) :
    transferR v (clearSource s) := by
  rcases h with ⟨_, h⟩
  rw [hp] at h
  rcases h with ⟨hs,hp',ht,hd⟩
  simp [transferR,clearSource,owners,full,hs,hp',hd]
theorem pass_receive (v : Val) (s : Transfer) (h : transferR v s) (hp : s.phase = .inTransit) :
    transferR v (receive s) := by
  rcases h with ⟨_, h⟩
  rw [hp] at h
  rcases h with ⟨hs,hp',ht,hd⟩
  simp [transferR,receive,owners,full,hs,hp',ht]

-- One bind / ordinary return / projection move: disjoint empty destination.
def move (src dst : Cell) : Cell × Cell :=
  if dst.isNone then (none,src) else (src,dst)
theorem bind_move (v : Val) (src dst : Cell) (hs : src = some v) (hd : dst = none) :
    move src dst = (none,some v) ∧ full (move src dst).1 + full (move src dst).2 = 1 := by
  subst src
  subst dst
  exact ⟨rfl,rfl⟩
theorem return_move (v : Val) :
    (move (some v) none).2 = some v := rfl
theorem projection_move (v : Val) :
    (move (some v) none).1 = none := rfl
def release (_ : Cell) : Cell := none
theorem release_once (v : Val) : full (release (some v)) = 0 := rfl
theorem cleanup_empty : release none = none := rfl

-- Argument producer stage: provisional may be overwritten; final must match.
inductive Pos where
  | empty | provisional (ordinal : Nat) | complete (ordinal : Nat)
  deriving DecidableEq
def openSet : Pos := .empty
def landing (_ : Pos) (n : Nat) : Pos := .provisional n
def completePos (p : Pos) (n : Nat) : Option Pos :=
  match p with
  | .provisional k => if k == n then some (.complete n) else none
  | _ => none
theorem open_empty : openSet = .empty := rfl
theorem provisional_replaced (p : Pos) (n m : Nat) :
    landing (landing p n) m = .provisional m := rfl
theorem land_complete (p : Pos) (n : Nat) :
    completePos (landing p n) n = some (.complete n) := by simp [landing,completePos]
def closeSet (_ : Pos) : Pos := .empty
theorem close_set (p : Pos) : closeSet p = .empty := rfl

-- Tail adopts activation and bound, preserving physical continuation.
structure Frame where
  number : Nat
  bound : Nat
  level : Nat
  origin : Nat
  caller : Nat
  deriving DecidableEq
def jumpAdopt (f : Frame) (a n : Nat) : Frame := {f with number := a,bound := n}
theorem jump_preserves (f : Frame) (a n : Nat) :
    (jumpAdopt f a n).number = a ∧ (jumpAdopt f a n).bound = n ∧
    (jumpAdopt f a n).level = f.level ∧ (jumpAdopt f a n).origin = f.origin ∧
    (jumpAdopt f a n).caller = f.caller := by
  exact ⟨rfl,rfl,rfl,rfl,rfl⟩

-- Analysis: open descriptor before subject; selection adds an unassigned
-- payload owner before releasing subject. A branch is not a paid argument.
def enterSubject (qs : List Nat) (site : Nat) := qs ++ [site]
theorem enter_subject (qs : List Nat) (s : Nat) :
    (enterSubject qs s).length = qs.length + 1 := by simp [enterSubject]
def selectKeep (subject : Cell) (payload : Val) : Cell × Cell :=
    (subject,some payload)
theorem select_before_release (s v : Val) :
    full (selectKeep (some s) v).1 + full (selectKeep (some s) v).2 = 2 ∧
    (selectKeep (some s) v).2 = some v := by exact ⟨rfl,rfl⟩
theorem select_release_subject (s v : Val) :
    full (release (selectKeep (some s) v).1) + full (selectKeep (some s) v).2 = 1 := rfl

-- Pending output: ghost bytes equal complete prefix plus accepted fragment.
structure Output where
  expected : List Nat
  actual : List Nat
  pending : List Nat
  accepted : Nat
def stableOut (o : Output) : Prop :=
  o.actual = o.expected ∧ o.pending = [] ∧ o.accepted = o.actual.length
def prepare (o : Output) (b : List Nat) : Output := {o with pending := b}
def inSend (o : Output) (b : List Nat) : Prop :=
  o.actual = o.expected ∧ o.pending = b ∧ o.accepted = o.actual.length
theorem prepare_line (o : Output) (b : List Nat) (h : stableOut o) :
    inSend (prepare o b) b := by
  rcases h with ⟨ha,_,hn⟩
  exact ⟨ha,rfl,hn⟩
def send (o : Output) : Output :=
  ⟨o.expected ++ o.pending,o.actual ++ o.pending,[],o.actual.length + o.pending.length⟩
theorem send_line (o : Output) (b : List Nat) (h : inSend o b) :
    stableOut (send o) := by
  rcases h with ⟨ha,hb,hn⟩
  simp [stableOut,send,ha]
-- Absent linked sample and successful HOST classification.
def sampleDebit (hit : Bool) (d : Nat × Nat) : Nat × Nat := if hit then d else (0,0)
theorem absent_sample (d : Nat × Nat) : sampleDebit false d = (0,0) := rfl
def semanticEnd (fault resource transport host controlled : Bool) : Bool :=
  !fault && !resource && !transport && (!host || controlled)
theorem host_stop_good : semanticEnd false false false true true = true := rfl
theorem host_stop_bad : semanticEnd false false false true false = false := rfl

-- Bounded Commit and exceptional precondition. This abstracts one paid
-- event, not its concrete amount calculation or the C integer operations.
structure Account where
  grantW : Nat
  grantC : Nat
  spentW : Nat
  spentC : Nat
  count : Nat
def canCommit (s : Account) (w c lim : Nat) : Prop :=
  s.spentW + w ≤ s.grantW ∧ s.spentC + c ≤ s.grantC ∧ s.count < lim
def commit (s : Account) (w c : Nat) : Account :=
  {s with spentW := s.spentW + w, spentC := s.spentC + c, count := s.count + 1}
theorem commit_bounded (s : Account) (w c lim : Nat) (h : canCommit s w c lim) :
    (commit s w c).spentW ≤ s.grantW ∧
    (commit s w c).spentC ≤ s.grantC ∧ (commit s w c).count ≤ lim := by
  rcases h with ⟨hw,hc,hn⟩
  exact ⟨hw,hc,Nat.succ_le_of_lt hn⟩
theorem no_commit_at_limit (s : Account) (w c lim : Nat) (h : s.count = lim) :
    ¬ canCommit s w c lim := by
  intro h'
  have hn := h'.2.2
  rw [h] at hn
  exact (Nat.lt_irrefl lim) hn
def cut (s : Account) : Account := s
theorem refusal_preserves (s : Account) : cut s = s := rfl

def sentPrefix (o : Output) (k : Nat) : List Nat := o.actual ++ o.pending.take k
theorem partial_exact_prefix (o : Output) (b : List Nat) (k : Nat) (h : inSend o b) :
    sentPrefix o k = o.expected ++ b.take k := by
  rcases h with ⟨ha,hb,_⟩
  simp [sentPrefix,ha,hb]
-- Release: if exactly one owner disappears, nonzero predecessor refs remain
-- live; at one the cursor phase begins. No full heap cascade theorem here.
def dropOne (refs : Nat) := refs - 1
theorem drop_last : dropOne 1 = 0 := rfl
theorem drop_nonlast (n : Nat) : dropOne (n + 2) = n + 1 := by simp [dropOne]

#print axioms commit_bounded
#print axioms no_commit_at_limit
#print axioms refusal_preserves
#print axioms partial_exact_prefix
#print axioms drop_last
#print axioms drop_nonlast
#print axioms entry_acquires
#print axioms read_acquires
#print axioms literal_acquires
#print axioms operation_acquires
#print axioms call_assign
#print axioms receive_ticket
#print axioms return_unassigned
#print axioms pass_copy
#print axioms pass_clear
#print axioms pass_receive
#print axioms bind_move
#print axioms return_move
#print axioms projection_move
#print axioms release_once
#print axioms cleanup_empty
#print axioms open_empty
#print axioms provisional_replaced
#print axioms land_complete
#print axioms close_set
#print axioms jump_preserves
#print axioms enter_subject
#print axioms select_before_release
#print axioms select_release_subject
#print axioms prepare_line
#print axioms send_line
#print axioms absent_sample
#print axioms host_stop_good
#print axioms host_stop_bad
end Repair
