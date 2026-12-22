/-
PROPOSED · Card 0222. Lean 4 core-only source draft, NOT RUN.
Rule numbers refer to 0207 DEFINITION-CORRECTED.md.
No byte decoder, native execution, or physical access certification.
The admitted-start hypotheses, not an invented validation algorithm,
are part of the theorem statement. All helper bounds are metalevel.
-/
import Init
namespace LoomTrial

-- R1–3. Exact mathematical carriers; content keys, not addresses.
inductive VName where
  | pool (label : String)
  | canonicalZero | builtinEmpty | builtinNone | formed (ordinal : Nat)
  deriving DecidableEq, Repr

inductive Key where
  | natural (n : Nat)
  | tuple (fields : List VName)
  | choice (declaration : String) (tag : Nat) (payload : VName)
  deriving DecidableEq, Repr

abbrev Env := List (String × VName)
abbrev Site := String
structure Ref where
  definitionId : String
  site : Site
  deriving DecidableEq, Repr

inductive Op where
  | literal (label : String)
  | localRef (binder : String)
  | binding (binder : String) (init body : Site)
  | call (target : String) (children : List Site)
  | makeTuple (children : List Site)
  | getField (subject index : Site)
  | getLength (subject : Site)
  | add (left right : Site)
  | sub (left right : Site)
  deriving Repr

structure Definition where
  parameters : List String
  root : Site
  sites : List (Site × Op)
  deriving Repr
structure Pair where
  w : Nat
  c : Nat
  deriving DecidableEq, Repr
def zero : Pair := ⟨0,0⟩
def plus (a b : Pair) : Pair := ⟨a.w+b.w,a.c+b.c⟩
def minus (a b : Pair) : Pair := ⟨a.w-b.w,a.c-b.c⟩

-- R4–5. Resolved start, not document text.
structure Locus where
  ref : Ref
  visit : Nat
  activation : Nat
  deriving DecidableEq, Repr
inductive Marker where
  | beforeQuote | hold | commit
  deriving DecidableEq, Repr
structure Schedule where
  ref : Ref
  visit : Nat
  atPhase : Marker
  cause : String
  deriving Repr
structure Selection where
  ref : Ref
  visit : Nat
  deriving Repr
structure Start where
  defs : List (String × Definition)
  top : String
  catalogue : Env
  offered : VName
  seeds : List (VName × Key)
  emptyName : VName
  noneName : VName
  grant : Pair
  descriptor : String
  context : List (String × String)
  selection : Option Selection
  schedule : Option Schedule
  grounds : List String
  deriving Repr

def find [DecidableEq α] (k : α) : List (α × β) → Option β
  | [] => none
  | (x,v)::xs => if k = x then some v else find k xs
def findKey (k : Key) : List (VName × Key) → Option VName
  | [] => none
  | (n,x)::xs => if k = x then some n else findKey k xs

-- R5 and added unary entry/exact call arity sentence.
def arities (s : Start) : Bool :=
  match find s.top s.defs with
  | none => false
  | some d =>
    (d.parameters.length == 1) &&
    s.defs.all (fun (_, f) =>
      decide (f.parameters.length > 0) && f.sites.all (fun (_, op) =>
        match op with
        | .call target children =>
          match find target s.defs with
          | none => false
          | some g => children.length == g.parameters.length
        | _ => true))

structure Obtained where
  name : VName
  origin : Nat
  deriving DecidableEq, Repr
structure Operand where
  name : VName
  origin : Option Nat
  deriving Repr
def operand (x : Obtained) : Operand := ⟨x.name,some x.origin⟩
structure Context where
  defId : String
  activation : Nat
  env : Env
  deriving Repr
inductive CollectOp where
  | call (target : String) | tuple | get | length | add | sub
  deriving Repr
inductive Frame where
  | collect (ctx : Context) (site : Site) (kind : CollectOp)
      (completed : List Obtained) (rest : List Site)
  | initLet (ctx : Context) (site : Site) (binder : String) (body : Site)
  | bodyLet (ctx : Context) (site : Site) (obtained : Obtained)
  | callee (caller : Context) (site : Site) (origin activation : Nat)
  deriving Repr

-- R6. Logical pending/read data, not physical tickets.
inductive Position where
  | arg (index : Nat) | initializer | body
  deriving Repr
structure Pending where
  ref : Ref
  activation : Nat
  position : Option Position := none
  completed : List Obtained := []
  callOrigin : Option Nat := none
  calleeAct : Option Nat := none
  deriving Repr
def pendingFrame : Frame → Pending
  | .collect c site _ done _ =>
    {ref := ⟨c.defId,site⟩, activation := c.activation,
     position := some (.arg done.length), completed := done}
  | .initLet c site _ _ =>
    {ref := ⟨c.defId,site⟩, activation := c.activation, position := some .initializer}
  | .bodyLet c site v =>
    {ref := ⟨c.defId,site⟩, activation := c.activation, position := some .body,
     completed := [v]}
  | .callee c site o a =>
    {ref := ⟨c.defId,site⟩, activation := c.activation, callOrigin := some o, calleeAct := some a}

structure Request where
  w : Nat
  c : Option Nat
  deriving Repr
structure Evidence where
  shape : String
  sizeLo : Nat
  sizeHi : Nat
  deficitLo : Nat
  deficitHi : Nat
  status : String
  exactWidth : Option Nat
  exactDeficit : Option Nat
  term : String
  operands : List Operand
  creditC : Nat
  deriving Repr
inductive Effect where
  | select (n : VName) | form (k : Key) | bind (e : Env)
  deriving Repr
inductive StopKind where
  | work | construction | host (phase : Marker) (cause : String)
  deriving Repr
structure StopInfo where
  locus : Locus
  reason : StopKind
  «prefix» : Nat
  committed : Pair
  outstanding : Pair
  deriving Repr
structure Row where
  locus : Locus
  operation : String
  operands : List Operand
  source : Option String := none
  pre : Pair
  post : Pair
  requested : Option Request := none
  deficits : Option Request := none
  fragments : List String := []
  holds : List Pair := []
  releases : List Pair := []
  debit : Pair := zero
  cumulative : Pair := zero
  pending : List Pending := []
  access : List String := []
  assignments : List Nat := []
  widthEvidence : Option Evidence := none
  measuredWidth : Option Nat := none
  interned : Option Bool := none
  resultName : Option VName := none
  effect : Option Effect := none
  ordinal : Option Nat := none
  stop : Option StopInfo := none
  deriving Repr

inductive LogLine where
  | event (row : Row)
  | letExtend (ref : Ref) (activation : Nat) (binder : String)
      (obtained : Obtained) (available : Pair)
  deriving Repr
structure Sample where
  debit : Pair
  available : Pair
  deriving Repr
structure State where
  initial : Pair
  remaining : Pair
  spent : Pair
  log : List LogLine
  keys : List (VName × Key)
  visits : List (Ref × Nat)
  nextName : Nat
  nextActivation : Nat
  assigned : List Nat
  paid : Nat
  sample : Option Sample
  deriving Repr

-- R7. Independently admitted, already seeded store (not raw-pool parser).
-- Premise: keys injectively represent content; seeds follow rooted closure,
-- canonical zero iff catalogue zero; empty/none roots and no formed names.
def initialState (s : Start) : State :=
  {initial := s.grant, remaining := s.grant, spent := zero, log := [],
   keys := s.seeds, visits := [], nextName := 1, nextActivation := 2,
   assigned := [], paid := 0, sample := none}
def intern (k : Key) (s : State) : VName × Bool × State :=
  match findKey k s.keys with
  | some n => (n,true,s)
  | none =>
    let n := VName.formed s.nextName
    (n,false,{s with keys := (n,k)::s.keys, nextName := s.nextName+1})

-- R8. Deterministic explicit continuations.
inductive Control where
  | entry | eval (ctx : Context) (site : Site)
  | ready (ctx : Context) (site : Site) (kind : CollectOp) (args : List Obtained)
  | ret (value : Obtained) | cut (stop : StopInfo) | returned (value : Obtained)
  | preEntry (grounds : List String) | outside (reason : String)
  deriving Repr
structure Machine where
  st : State
  ctrl : Control
  stack : List Frame
  deriving Repr
def final : Control → Bool
  | .cut _ | .returned _ | .preEntry _ | .outside _ => true
  | _ => false
def initialMachine (s : Start) : Machine :=
  {st := initialState s, stack := [],
   ctrl := if !(arities s) then .outside "arity premise"
           else if s.grounds.isEmpty then .entry else .preEntry s.grounds}

-- R9. Reached visit, pending snapshot, marker and ready-call constraint.
def siteVisit (r : Ref) (s : State) : Nat × State :=
  let v := (find r s.visits).getD 0 + 1
  (v,{s with visits := (r,v)::s.visits.filter (fun p => decide (p.1 ≠ r))})
def hook (start : Start) (l : Locus) (atPhase : Marker) : Option String :=
  match start.schedule with
  | none => none
  | some h =>
    if h.ref = l.ref ∧ h.visit = l.visit ∧ h.atPhase = atPhase
    then some h.cause else none
def isSelected (start : Start) (l : Locus) : Bool :=
  match start.selection with
  | none => false
  | some h => decide (h.ref = l.ref ∧ h.visit = l.visit)
def distinct : List Nat → Bool
  | [] => true
  | x::xs => !xs.contains x && distinct xs
def readyOrigins (s : State) (xs : List Nat) : Bool :=
  distinct xs && xs.all (fun n => decide (0 < n ∧ n ≤ s.paid) && !(s.assigned.contains n))

-- R10. Quote knows construction or reserves work before sizing.
-- Structural fuel below computes bit length, not programme fuel.
def bitsAux : Nat → Nat → Nat
  | 0,_ => 1
  | fuel+1,n => if n < 2 then 1 else 1 + bitsAux fuel (n/2)
def bits (n : Nat) : Nat := bitsAux (n+1) n
inductive Tariff where
  | known (q : Pair) (pairCheck : Bool)
  | sized (w lo hi : Nat) (shape term : String)
  deriving Repr
structure Spec where
  op : String
  operands : List Operand := []
  source : Option String := none
  tariff : Tariff
  stage : Unit → Option Effect
  assign : Bool := false
  quoteAccess : List String := []
  sizeAccess : List String := []
  stageAccess : Unit → List String := fun _ => []
def mkEvidence (lo hi : Nat) (shape term : String) (r : Row) : Evidence :=
  let dl := lo-r.pre.c
  let dh := hi-r.pre.c
  {shape := shape, sizeLo := lo, sizeHi := hi, deficitLo := dl, deficitHi := dh,
   status := if dh = 0 then "sufficient" else if 0 < dl then "short" else "undetermined",
   exactWidth := if lo = hi then some lo else none,
   exactDeficit := if dl = dh then some dl else none,
   term := term, operands := r.operands, creditC := r.pre.c}

inductive QEnd where
  | paid (ordinal : Nat) (name : Option VName) | stopped (stop : StopInfo)
  | outside (reason : String)
  deriving Repr
structure QResult where
  state : State
  ending : QEnd
  deriving Repr
def publishStop (s : State) (r : Row) (reason : StopKind)
    (outstanding : Pair := zero) : QResult :=
  let t : StopInfo := ⟨r.locus,reason,s.paid,s.spent,outstanding⟩
  let r' := {r with stop := some t, post := s.remaining, cumulative := s.spent}
  ⟨{s with log := s.log ++ [.event r']},.stopped t⟩

-- R11–12. One joint debit/publication path.
def settle (q : Pair) (s : State) : State :=
  {s with remaining := minus s.remaining q, spent := plus s.spent q, paid := s.paid+1}
def settleStage (s : State) (r : Row) (q : Pair) (effect : Effect)
    (start : Start) : QResult :=
  let effectResult : Option VName × Option Bool × State :=
    match effect with
    | .select n => (some n,none,s)
    | .bind _ => (none,none,s)
    | .form k =>
      let (n,b,t) := intern k s
      (some n,some b,t)
  let (n,hit,s') := effectResult
  let t := settle q s'
  let t' := if isSelected start r.locus then
      {t with sample := some ⟨q,t.remaining⟩} else t
  let row := {r with debit := q, post := t'.remaining, cumulative := t'.spent,
                     fragments := r.fragments ++ ["Stage","Commit"], ordinal := some t'.paid,
                     effect := some effect, interned := hit, resultName := n}
  match hook start r.locus .commit with
  | some cause => publishStop t' row (.host .commit cause)
  | none => ⟨{t' with log := t'.log ++ [.event row]},.paid t'.paid n⟩
def fullHold (start : Start) (s : State) (r : Row)
    (q : Pair) (stage : Unit → Option Effect) (stageAccess : Unit → List String) : QResult :=
  let row := {r with deficits := some ⟨0,some 0⟩,
                     fragments := r.fragments ++ ["FullHold"], holds := r.holds ++ [q]}
  match hook start r.locus .hold with
  | some cause =>
    publishStop s {row with fragments := row.fragments ++ ["HostStop","Release"],
                            releases := row.releases ++ [q]} (.host .hold cause) q
  | none =>
    match stage () with
    | none => ⟨s,.outside "admitted stage premise"⟩
    | some eff => settleStage s {row with access := row.access ++ stageAccess ()} q eff start
def priceEvent (start : Start) (s : State) (r : Row) (p : Spec) : QResult :=
  let row := {r with fragments := ["Quote"], access := p.quoteAccess}
  match p.tariff with
  | .known q pairCheck =>
    let d := minus q s.remaining
    let a := {row with requested := some ⟨q.w,some q.c⟩,
                       deficits := some ⟨d.w,some d.c⟩,
                       fragments := row.fragments ++ [if pairCheck then "PairCheck" else "WorkCheck"]}
    if 0 < d.w then publishStop s a .work
    else if 0 < d.c then publishStop s a .construction
    else fullHold start s a q p.stage p.stageAccess
  | .sized w lo hi shape term =>
    let dw := w-s.remaining.w
    let a := {row with requested := some ⟨w,none⟩, fragments := row.fragments ++ ["WorkCheck"]}
    if 0 < dw then
      let e := mkEvidence lo hi shape term a
      publishStop s {a with requested := some ⟨w,e.exactWidth⟩,
                             deficits := some ⟨dw,e.exactDeficit⟩,
                             widthEvidence := some e} .work
    else
      let b := {a with fragments := a.fragments ++ ["WorkHold","Size","ConstructionCheck"],
                       holds := [⟨w,0⟩], access := a.access ++ p.sizeAccess}
      match p.stage () with
      | some (.form (.natural n)) =>
        let c := bits n
        let q : Pair := ⟨w,c⟩
        let b' := {b with requested := some ⟨w,some c⟩, measuredWidth := some c}
        if s.remaining.c < c then
          publishStop s {b' with deficits := some ⟨0,some (c-s.remaining.c)⟩,
                                 fragments := b'.fragments ++ ["Release"], releases := [⟨w,0⟩]} .construction
        else fullHold start s b' q (fun _ => some (.form (.natural n))) p.stageAccess
      | _ => ⟨s,.outside "admitted natural size premise"⟩
def Q (start : Start) (m : Machine) (ctx : Context) (site : Site) (p : Spec) : QResult :=
  let ref : Ref := ⟨ctx.defId,site⟩
  let (v,s) := siteVisit ref m.st
  let l : Locus := ⟨ref,v,ctx.activation⟩
  let row : Row := {locus := l, operation := p.op, operands := p.operands,
                    source := p.source, pre := s.remaining, post := s.remaining,
                    cumulative := s.spent, pending := m.stack.reverse.map pendingFrame}
  match hook start l .beforeQuote with
  | some cause => publishStop s row (.host .beforeQuote cause)
  | none =>
    if p.assign then
      let ns := p.operands.filterMap (fun x => x.origin)
      if ns.length != p.operands.length || !(readyOrigins s ns) then
        ⟨s,.outside "assignment premise"⟩
      else priceEvent start {s with assigned := s.assigned ++ ns} {row with assignments := ns} p
    else priceEvent start s row p

-- R13. Entry binds exactly one parameter only on Commit.
def afterQ (m : Machine) (q : QResult)
    (k : Nat → Option VName → Control × List Frame × State) : Machine :=
  match q.ending with
  | .stopped t => {m with st := q.state, ctrl := .cut t}
  | .outside r => {m with st := q.state, ctrl := .outside r}
  | .paid o n =>
    let (c,h,t) := k o n
    {st := t, ctrl := c, stack := h}
def entry (start : Start) (m : Machine) : Machine :=
  match find start.top start.defs with
  | some d =>
    match d.parameters with
    | [p] =>
      let ctx : Context := ⟨start.top,1,[(p,start.offered)]⟩
      let q := Q start m ctx "entry"
        {op := "entry", operands := [⟨start.offered,none⟩],
         tariff := .known ⟨1,0⟩ false, stage := fun _ => some (.bind ctx.env)}
      afterQ m q (fun _ _ => (.eval ctx d.root,m.stack,q.state))
    | _ => {m with ctrl := .outside "entry arity"}
  | none => {m with ctrl := .outside "entry definition"}

-- R14. Resolved literal/local read.
def selectedResult (m : Machine) (q : QResult) : Machine :=
  afterQ m q (fun o n =>
    let c := match n with
             | some name => Control.ret ⟨name,o⟩
             | none => Control.outside "result reference premise"
    (c,m.stack,q.state))
def readRule (start : Start) (m : Machine) (c : Context) (site : Site)
    (kind source : String) (n : Option VName) : Machine :=
  match n with
  | none => {m with ctrl := .outside "resolved reference"}
  | some name =>
    selectedResult m (Q start m c site
      {op := kind, source := some source, tariff := .known ⟨1,0⟩ false,
       stage := fun _ => some (.select name)})

-- R15a. Collect children in written position order, separate reaches.
def args (m : Machine) (c : Context) (site : Site)
    (kind : CollectOp) (children : List Site) : Machine :=
  match children with
  | [] => {m with ctrl := .ready c site kind []}
  | child::rest =>
    {m with ctrl := .eval c child, stack := .collect c site kind [] rest :: m.stack}

-- R15b. Positive matching arity; actual earlier paid origins at ready Quote.
-- Return from callee carries caller-site paid ordinal.
def call (start : Start) (m : Machine) (c : Context) (site target : Site)
    (xs : List Obtained) : Machine :=
  match find target start.defs with
  | none => {m with ctrl := .outside "target premise"}
  | some d =>
    if d.parameters.length = xs.length ∧ xs.length > 0 then
      let env := d.parameters.zip (xs.map Obtained.name)
      let q := Q start m c site
        {op := "call", operands := xs.map operand, source := some target,
         assign := true, tariff := .known ⟨1,0⟩ false, stage := fun _ => some (.bind env)}
      afterQ m q (fun o _ =>
        let a := q.state.nextActivation
        (.eval ⟨target,a,env⟩ d.root,.callee c site o a :: m.stack,
         {q.state with nextActivation := a+1}))
    else {m with ctrl := .outside "call arity"}

-- R16. Let extends same activation; no priced event.
def letRule (m : Machine) (c : Context) (site binder init body : Site) : Machine :=
  {m with ctrl := .eval c init, stack := .initLet c site binder body :: m.stack}
def returnTo (m : Machine) (v : Obtained) : Machine :=
  match m.stack with
  | [] => {m with ctrl := .returned v}
  | f::rest =>
    match f with
    | .collect c site k done todo =>
      let got := done ++ [v]
      match todo with
      | [] => {m with stack := rest, ctrl := .ready c site k got}
      | child::tail =>
        {m with stack := .collect c site k got tail :: rest, ctrl := .eval c child}
    | .initLet c site binder body =>
      let row := LogLine.letExtend ⟨c.defId,site⟩ c.activation binder v m.st.remaining
      {m with st := {m.st with log := m.st.log ++ [row]},
              ctrl := .eval {c with env := (binder,v.name)::c.env} body,
              stack := .bodyLet c site v :: rest}
    | .bodyLet _ _ _ => {m with ctrl := .ret v, stack := rest}
    | .callee _ _ origin _ => {m with ctrl := .ret {v with origin := origin}, stack := rest}

-- R17–19. Canonical child names; key equality iff content equality
-- under admission and interning invariants.
def heightOf (k : Key) : Nat :=
  match k with
  | .natural n => bits n
  | _ => 1
def valueKeys (s : State) (xs : List Obtained) : Option (List Key) :=
  xs.mapM (fun x => find x.name s.keys)
def tupleRule (xs : List Obtained) (ks : List Key) : Spec :=
  let j := xs.length
  let h := (ks.map heightOf).foldl Nat.add 0
  {op := "tuple", operands := xs.map operand, tariff := .known ⟨h+j+1,j+1⟩ true,
   stage := fun _ => some (.form (.tuple (xs.map Obtained.name)))}
def atName : List VName → Nat → Option VName
  | [],_ => none
  | x::_,0 => some x
  | _::ys,n+1 => atName ys n
def getRule (start : Start) (xs : List Obtained) (t i : Key) : Spec :=
  let access := fun (_ : Unit) =>
    match t,i with
    | .tuple fields,.natural k =>
      if fields.isEmpty || decide (bits k > bits fields.length) then []
      else if k < fields.length then ["index-check","slot"] else ["index-check"]
    | _,_ => []
  {op := "get", operands := xs.map operand,
   tariff := .known ⟨heightOf t+heightOf i+1,0⟩ false, quoteAccess := ["headers"],
   stageAccess := access,
   stage := fun _ =>
     some (.select (match t,i with
       | .tuple fields,.natural k =>
         if fields.isEmpty || decide (bits k > bits fields.length) then start.noneName
         else if k < fields.length then (atName fields k).getD start.noneName
         else start.noneName
       | _,_ => start.noneName))}
def lengthRule (start : Start) (xs : List Obtained) (k : Key) : Spec :=
  match k with
  | .tuple fields =>
    {op := "length", operands := xs.map operand,
     tariff := .known ⟨1+bits fields.length,bits fields.length⟩ true,
     stage := fun _ => some (.form (.natural fields.length))}
  | _ =>
    {op := "length.wrong-kind", operands := xs.map operand,
     tariff := .known ⟨heightOf k+1,0⟩ false, stage := fun _ => some (.select start.noneName)}

-- R20 and R21. Header-only priced quote; mathematical size evidence.
def addWidth (a b : Nat) : Nat × Nat × String :=
  if a = b ∧ 2 ≤ a then (a+1,a+1,"points")
  else (max a b,max a b+1,"points")
def subWidth (a b : Nat) : Nat × Nat × String :=
  if a < b then (1,1,"points")
  else if a = b then (1,max 1 (a-1),"interval")
  else if a = b+1 then (1,a,"interval")
  else (a-1,a,"points")
def naturalAdd (xs : List Obtained) (x y : Nat) : Spec :=
  let a := bits x
  let b := bits y
  let w := a+b+3*(max a b+1)+4*bits (2*(a+b+2))
  let (lo,hi,shape) := addWidth a b
  {op := "add", operands := xs.map operand,
   tariff := .sized w lo hi shape "max(0,bits(left+right)-C)",
   stage := fun _ => some (.form (.natural (x+y))),
   quoteAccess := ["ordered operand headers"], sizeAccess := ["ordered read-only size"],
   stageAccess := fun _ => ["ordered emission"]}
def naturalSub (xs : List Obtained) (x y : Nat) : Spec :=
  let a := bits x
  let b := bits y
  let w := a+b+a+4*bits (2*(a+b+2))+2*(max a b+1)
  let (lo,hi,shape) := subWidth a b
  {op := "sub", operands := xs.map operand,
   tariff := .sized w lo hi shape "max(0,bits(max(left-right,0))-C)",
   stage := fun _ => some (.form (.natural (x-y))),
   quoteAccess := ["ordered operand headers"], sizeAccess := ["ordered read-only size"],
   stageAccess := fun _ => ["ordered emission"]}
-- R22. Wrong kinds are separate fixed tariffs.
def wrongKind (start : Start) (kind : String)
    (xs : List Obtained) (x y : Key) : Spec :=
  {op := kind ++ ".wrong-kind", operands := xs.map operand,
   tariff := .known ⟨heightOf x+heightOf y+1,0⟩ false,
   stage := fun _ => some (.select start.noneName)}
def applyOp (start : Start) (m : Machine) (c : Context)
    (site : Site) (k : CollectOp) (xs : List Obtained) : Machine :=
  match k with
  | .call target => call start m c site target xs
  | _ =>
    match valueKeys m.st xs with
    | none => {m with ctrl := .outside "key premise"}
    | some ks =>
      let p : Option Spec :=
        match k,ks with
        | .tuple,_ => some (tupleRule xs ks)
        | .get,[t,i] => some (getRule start xs t i)
        | .length,[t] => some (lengthRule start xs t)
        | .add,[.natural x,.natural y] => some (naturalAdd xs x y)
        | .sub,[.natural x,.natural y] => some (naturalSub xs x y)
        | .add,[x,y] => some (wrongKind start "add" xs x y)
        | .sub,[x,y] => some (wrongKind start "sub" xs x y)
        | _,_ => none
      match p with
      | none => {m with ctrl := .outside "operation arity premise"}
      | some p => selectedResult m (Q start m c site p)

-- One total transition, separate from the metalevel iteration bound.
def next (start : Start) (m : Machine) : Machine :=
  match m.ctrl with
  | .entry => entry start m
  | .ret v => returnTo m v
  | .ready c site k xs => applyOp start m c site k xs
  | .eval c site =>
    match (find c.defId start.defs).bind (fun d => find site d.sites) with
    | none => {m with ctrl := .outside "resolved site premise"}
    | some op =>
      match op with
      | .literal label => readRule start m c site "literal" label (find label start.catalogue)
      | .localRef binder => readRule start m c site "local" binder (find binder c.env)
      | .binding binder init body => letRule m c site binder init body
      | .call target children => args m c site (.call target) children
      | .makeTuple children => args m c site .tuple children
      | .getField t i => args m c site .get [t,i]
      | .getLength t => args m c site .length [t]
      | .add x y => args m c site .add [x,y]
      | .sub x y => args m c site .sub [x,y]
  | _ => m

-- R23. Logical projections. Independently admitted acyclic store expands
-- using a structural bound, not spending the run's allowances.
inductive Val where
  | natural (n : Nat)
  | tuple (fields : List Val)
  | choice (declaration : String) (tag : Nat) (payload : Val)
  deriving Repr
def expand : Nat → List (VName × Key) → VName → Option Val
  | 0,_,_ => none
  | n+1,keys,name =>
    match find name keys with
    | none => none
    | some (.natural v) => some (.natural v)
    | some (.tuple xs) => (xs.mapM (expand n keys)).map Val.tuple
    | some (.choice c j x) => (expand n keys x).map (Val.choice c j)
inductive Ordinary where
  | result (value : Val)
  | workStop | constructionStop | hostStop (cause : String)
  deriving Repr
structure Projection where
  ordinary : Ordinary
  linked : Sample
  publicActions : List String := []
  laterReadable : List String := []
  deriving Repr
def project (m : Machine) : Option Projection :=
  let sample := m.st.sample.getD ⟨zero,m.st.remaining⟩
  match m.ctrl with
  | .returned v =>
    (expand (m.st.keys.length+1) m.st.keys v.name).map
      (fun value => {ordinary := .result value, linked := sample})
  | .cut t =>
    let ordinary := match t.reason with
      | .work => Ordinary.workStop
      | .construction => Ordinary.constructionStop
      | .host _ cause => Ordinary.hostStop cause
    some {ordinary := ordinary, linked := sample}
  | _ => none

-- Ground reports are not execution projections. Their evidence and exact
-- pre-entry cause/locus are outside this model's admission boundary.
inductive PreEntryView where
  | report (ground : String)
  | voidDiagnostic (count : Nat)
  deriving Repr
def preEntryView (m : Machine) : Option PreEntryView :=
  match m.ctrl with
  | .preEntry [g] => some (.report g)
  | .preEntry gs => some (.voidDiagnostic gs.length)
  | _ => none

-- R24. Codec separately OPEN: do not use Repr as E3's byte contract.
-- Trial relation and bounded metalevel runner.
inductive Runs (start : Start) : Machine → Machine → Prop
  | halt (m : Machine) : final m.ctrl = true → Runs start m m
  | advance (m n : Machine) : final m.ctrl = false →
      Runs start (next start m) n → Runs start m n
def runFor (start : Start) : Nat → Machine → Option Machine
  | 0,m => if final m.ctrl then some m else none
  | fuel+1,m => if final m.ctrl then some m else runFor start fuel (next start m)
-- none means insufficient metalevel host-step bound, NOT evaluator stop.
def trial (start : Start) (fuel : Nat := 200) : Option Machine :=
  runFor start fuel (initialMachine start)

-- Three theorem statements. Admitted starts and invariants are prerequisites
-- to the paper proofs; machine-executable admission and codec are OPEN.
def semanticFinal : Control → Bool
  | .cut _ | .returned _ | .preEntry _ => true
  | _ => false
def debitOf : LogLine → Pair
  | .event row => row.debit
  | .letExtend _ _ _ _ _ => zero
def consumed (m : Machine) : Pair :=
  (m.st.log.map debitOf).foldl plus zero
def WithinAllowance (m : Machine) : Prop :=
  m.st.spent.w ≤ m.st.initial.w ∧ m.st.spent.c ≤ m.st.initial.c
def Conserved (m : Machine) : Prop :=
  consumed m = m.st.spent ∧ plus m.st.remaining m.st.spent = m.st.initial
def ExactlyOne (s : Start) : Prop :=
  ∃ n, Runs s (initialMachine s) n ∧ semanticFinal n.ctrl = true ∧
    ∀ n', Runs s (initialMachine s) n' → n' = n
def NoOverspend (s : Start) : Prop :=
  ∀ n, Runs s (initialMachine s) n → WithinAllowance n ∧ Conserved n
-- For returned runs, no cut/width evidence exists. Erase only the
-- remaining-balance fields, retaining quote, debits, identities, and order.
def stripBalances : LogLine → LogLine
  | .event r => .event {r with pre := zero, post := zero}
  | .letExtend ref a b x _ => .letExtend ref a b x zero
def shiftPair (oldGrant newGrant a b : Pair) : Prop :=
  plus a newGrant = plus b oldGrant
def balanceAlignment (oldGrant newGrant : Pair) : List LogLine → List LogLine → Prop
  | [],[] => True
  | .event a::xs,.event b::ys =>
    shiftPair oldGrant newGrant a.pre b.pre ∧ shiftPair oldGrant newGrant a.post b.post ∧
    balanceAlignment oldGrant newGrant xs ys
  | .letExtend _ _ _ _ k::xs,.letExtend _ _ _ _ k'::ys =>
    shiftPair oldGrant newGrant k k' ∧ balanceAlignment oldGrant newGrant xs ys
  | _,_ => False
def sampleFor (m : Machine) : Sample := m.st.sample.getD ⟨zero,m.st.remaining⟩
def SameReturningTrace (m n : Machine) : Prop :=
  (∃ x y, m.ctrl = .returned x ∧ n.ctrl = .returned y ∧ x = y) ∧
  m.st.keys = n.st.keys ∧ m.st.paid = n.st.paid ∧ m.st.spent = n.st.spent ∧
  m.st.nextName = n.st.nextName ∧ m.st.nextActivation = n.st.nextActivation ∧
  m.st.visits = n.st.visits ∧ m.st.assigned = n.st.assigned ∧
  m.st.log.map stripBalances = n.st.log.map stripBalances ∧
  balanceAlignment m.st.initial n.st.initial m.st.log n.st.log ∧
  shiftPair m.st.initial n.st.initial m.st.remaining n.st.remaining ∧
  (sampleFor m).debit = (sampleFor n).debit ∧
  shiftPair m.st.initial n.st.initial (sampleFor m).available (sampleFor n).available
def SufficientGrant (s : Start) : Prop :=
  ∀ n, Runs s (initialMachine s) n → (∃ v, n.ctrl = .returned v) →
    ∀ k, n.st.spent.w ≤ k.w → n.st.spent.c ≤ k.c →
      ∃ n', Runs {s with grant := k} (initialMachine {s with grant := k}) n' ∧
        SameReturningTrace n n'

-- Local payment lemma; candidate Lean proof, NOT checked.
theorem settle_w (q : Pair) (s : State) (h : q.w ≤ s.remaining.w) :
    (settle q s).remaining.w + (settle q s).spent.w =
      s.remaining.w + s.spent.w := by
  change s.remaining.w-q.w+(s.spent.w+q.w) = s.remaining.w+s.spent.w
  rw [Nat.add_comm s.spent.w q.w, ← Nat.add_assoc, Nat.sub_add_cancel h]
theorem settle_c (q : Pair) (s : State) (h : q.c ≤ s.remaining.c) :
    (settle q s).remaining.c + (settle q s).spent.c =
      s.remaining.c + s.spent.c := by
  change s.remaining.c-q.c+(s.spent.c+q.c) = s.remaining.c+s.spent.c
  rw [Nat.add_comm s.spent.c q.c, ← Nat.add_assoc, Nat.sub_add_cancel h]

-- Candidate determinism proof, NOT RUN. Existence and whole-run theorems OPEN.
theorem runs_unique (s : Start) {m a b : Machine}
    (h : Runs s m a) (h' : Runs s m b) : a = b := by
  induction h generalizing b with
  | halt m hm =>
    cases h' with
    | halt _ _ => rfl
    | advance _ _ hn _ => rw [hm] at hn; contradiction
  | advance m n hm _ ih =>
    cases h' with
    | halt _ hn => rw [hm] at hn; contradiction
    | advance _ _ _ hr => exact ih hr

-- Two inspection lemmas for the let/tuple trial (rfl reduction).
theorem let_install (m : Machine) (c : Context) (site b body : Site) (v : Obtained) :
    (returnTo {m with stack := .initLet c site b body :: m.stack} v).ctrl =
      .eval {c with env := (b,v.name)::c.env} body := by rfl
theorem last_field (m : Machine) (c : Context) (site : Site)
    (prior : List Obtained) (v : Obtained) :
    (returnTo {m with stack := .collect c site .tuple prior [] :: m.stack} v).ctrl =
      .ready c site .tuple (prior ++ [v]) := by rfl

-- Candidate bridge: metalevel runner has no other terminal interpretation.
theorem runFor_sound (s : Start) (fuel : Nat) (m n : Machine)
    (h : runFor s fuel m = some n) : Runs s m n := by
  induction fuel generalizing m with
  | zero =>
    by_cases hm : final m.ctrl = true
    · have e : m = n := by simpa [runFor, hm] using h
      subst n
      exact Runs.halt m hm
    · simp [runFor, hm] at h
  | succ fuel ih =>
    by_cases hm : final m.ctrl = true
    · have e : m = n := by simpa [runFor, hm] using h
      subst n
      exact Runs.halt m hm
    · have hf : final m.ctrl = false := by
        cases he : final m.ctrl <;> simp_all
      apply Runs.advance m n hf
      apply ih
      simpa [runFor, hf] using h

end LoomTrial

namespace LoomTrial
-- Ten small resolved programmes. Seed tables are admission premises.
-- Common context is schematic; no document/byte admission is claimed.
def one : VName := .pool "one"
def three : VName := .pool "three"
def zed : VName := .canonicalZero
def p11 : VName := .pool "pair11"
def p13 : VName := .pool "pair13"
def commonSeeds : List (VName × Key) :=
  [(.builtinEmpty,.tuple []),(.builtinNone,.choice "option" 0 .builtinEmpty),
   (one,.natural 1),(three,.natural 3)]
def commonCatalogue : Env := [("one",one),("three",three)]
def makeStart (root : Site) (sites : List (Site × Op))
    (g : Pair) (offered : VName := one) (extra : List (VName × Key) := [])
    (catalogueExtra : Env := []) : Start :=
  {defs := [("d",⟨["d.p"],root,sites⟩)], top := "d",
   catalogue := commonCatalogue ++ catalogueExtra, offered := offered, seeds := commonSeeds ++ extra,
   emptyName := .builtinEmpty, noneName := .builtinNone, grant := g,
   descriptor := "a3a-pair", context := [], grounds := [],
   selection := some ⟨⟨"d",root⟩,1⟩, schedule := none}

def e1 : Start := makeStart "x" [("x",.localRef "d.p")] ⟨1,0⟩
def e2 : Start := makeStart "j" [("j",.literal "three")] ⟨2,0⟩
def e3 : Start :=
  let s := makeStart "l"
    [("l",.binding "d.l" "i" "c"),("i",.localRef "d.p"),
     ("c",.call "f" ["a"]),("a",.localRef "d.l")] ⟨5,0⟩
  {s with defs := s.defs ++ [("f",⟨["f.q"],"r",[("r",.localRef "f.q")]⟩)],
          selection := some ⟨⟨"d","c"⟩,1⟩}
def e4 : Start :=
  makeStart "t" [("t",.makeTuple ["a","b"]),("a",.literal "one"),("b",.literal "one")]
    ⟨8,3⟩ p11 [(p11,.tuple [one,one])] [("pair11",p11)]
def e5 : Start :=
  makeStart "g" [("g",.getField "a" "i"),("a",.localRef "d.p"),("i",.literal "zero")]
    ⟨6,0⟩ p13 [(p13,.tuple [one,three]),(zed,.natural 0)] [("pair13",p13),("zero",zed)]
def e6 : Start :=
  makeStart "l" [("l",.getLength "a"),("a",.localRef "d.p")]
    ⟨5,0⟩ p13 [(p13,.tuple [one,three])] [("pair13",p13)]
def e7 : Start :=
  makeStart "z" [("z",.add "a" "a"),("a",.literal "one")] ⟨27,2⟩
def e8 : Start :=
  makeStart "z" [("z",.sub "a" "a"),("a",.literal "one")] ⟨26,1⟩
def e9 : Start :=
  makeStart "w" [("w",.add "a" "b"),("a",.localRef "d.p"),("b",.literal "one")]
    ⟨6,0⟩ p13 [(p13,.tuple [one,three])] [("pair13",p13)]
def e10 : Start :=
  let s := makeStart "t" [("t",.makeTuple [])] ⟨2,1⟩
  {s with schedule := some ⟨⟨"d","t"⟩,1,.commit,"ordinary-stop"⟩}

-- Predictions for actual trial machines are printed only if a future
-- Lean checker runs the file. No present execution.
def examples : List (String × Start) :=
  [("E1",e1),("E2",e2),("E3",e3),("E4",e4),("E5",e5),
   ("E6",e6),("E7",e7),("E8",e8),("E9",e9),("E10",e10)]
def exampleRecords : List (String × Option (List LogLine × Control × Pair × Pair × Option Projection)) :=
  examples.map (fun (label,s) =>
    (label,(trial s).map (fun m => (m.st.log,m.ctrl,m.st.spent,m.st.remaining,project m))))
-- Actual invocation for an installed Lean 4 only:
-- #eval exampleRecords
end LoomTrial

/-
EXPECTED WHOLE LOGICAL RECORDS — independently entered desk schedules, not actual Lean output.
Compact JSON, one complete projected record and event log per example. Constructors represented by tagged lists.
PREDICTED-RECORDS.json is the corresponding pretty-printed copy; no E3 wire or capture equivalence.
{"label":"E1","grant":[1,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[1,0],"post":[0,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","x"],1,1],"operation":"local","operands":[],"source":"d.p","pre":[0,0],"post":[0,0],"requested":[1,0],"deficits":[1,0],"fragments":["Quote","WorkCheck"],"holds":[],"releases":[],"debit":[0,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":null,"ordinal":null,"stop":{"locus":[["d","x"],1,1],"reason":"work","prefix":1,"committed":[1,0],"outstanding":[0,0]}}}],"end":["cut",{"locus":[["d","x"],1,1],"reason":"work","prefix":1,"committed":[1,0],"outstanding":[0,0]}],"spent":[1,0],"remaining":[0,0],"projection":{"ordinary":["workStop"],"linked":{"debit":[0,0],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E2","grant":[2,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[2,0],"post":[1,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","j"],1,1],"operation":"literal","operands":[],"source":"three","pre":[1,0],"post":[0,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","three"],"effect":["select",["pool","three"]],"ordinal":2,"stop":null}}],"end":["returned",{"name":["pool","three"],"origin":2}],"spent":[2,0],"remaining":[0,0],"projection":{"ordinary":["result",["natural",3]],"linked":{"debit":[1,0],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E3","grant":[5,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[5,0],"post":[4,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","i"],1,1],"operation":"local","operands":[],"source":"d.p","pre":[4,0],"post":[3,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","l"],"activation":1,"position":"initializer","completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":2,"stop":null}},{"letExtend":{"ref":["d","l"],"activation":1,"binder":"d.l","obtained":{"name":["pool","one"],"origin":2},"available":[3,0]}},{"event":{"locus":[["d","a"],1,1],"operation":"local","operands":[],"source":"d.l","pre":[3,0],"post":[2,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","l"],"activation":1,"position":"body","completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null},{"ref":["d","c"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","c"],1,1],"operation":"call","operands":[{"name":["pool","one"],"origin":3}],"source":"f","pre":[2,0],"post":[1,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[4,0],"pending":[{"ref":["d","l"],"activation":1,"position":"body","completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[3],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["f.q",["pool","one"]]]],"ordinal":4,"stop":null}},{"event":{"locus":[["f","r"],1,2],"operation":"local","operands":[],"source":"f.q","pre":[1,0],"post":[0,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[5,0],"pending":[{"ref":["d","l"],"activation":1,"position":"body","completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null},{"ref":["d","c"],"activation":1,"position":null,"completed":[],"callOrigin":4,"calleeAct":2}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":5,"stop":null}}],"end":["returned",{"name":["pool","one"],"origin":4}],"spent":[5,0],"remaining":[0,0],"projection":{"ordinary":["result",["natural",1]],"linked":{"debit":[1,0],"available":[1,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E4","grant":[8,3],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","pair11"],"origin":null}],"source":null,"pre":[8,3],"post":[7,3],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","pair11"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"literal","operands":[],"source":"one","pre":[7,3],"post":[6,3],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","t"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","b"],1,1],"operation":"literal","operands":[],"source":"one","pre":[6,3],"post":[5,3],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","t"],"activation":1,"position":["arg",1],"completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","t"],1,1],"operation":"tuple","operands":[{"name":["pool","one"],"origin":2},{"name":["pool","one"],"origin":3}],"source":null,"pre":[5,3],"post":[0,0],"requested":[5,3],"deficits":[0,0],"fragments":["Quote","PairCheck","FullHold","Stage","Commit"],"holds":[[5,3]],"releases":[],"debit":[5,3],"cumulative":[8,3],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":true,"resultName":["pool","pair11"],"effect":["form",["tuple",[["pool","one"],["pool","one"]]]],"ordinal":4,"stop":null}}],"end":["returned",{"name":["pool","pair11"],"origin":4}],"spent":[8,3],"remaining":[0,0],"projection":{"ordinary":["result",["tuple",[["natural",1],["natural",1]]]],"linked":{"debit":[5,3],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E5","grant":[6,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","pair13"],"origin":null}],"source":null,"pre":[6,0],"post":[5,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","pair13"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"local","operands":[],"source":"d.p","pre":[5,0],"post":[4,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","g"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","pair13"],"effect":["select",["pool","pair13"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","i"],1,1],"operation":"literal","operands":[],"source":"zero","pre":[4,0],"post":[3,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","g"],"activation":1,"position":["arg",1],"completed":[{"name":["pool","pair13"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["canonical-zero"],"effect":["select",["canonical-zero"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","g"],1,1],"operation":"get","operands":[{"name":["pool","pair13"],"origin":2},{"name":["canonical-zero"],"origin":3}],"source":null,"pre":[3,0],"post":[0,0],"requested":[3,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[3,0]],"releases":[],"debit":[3,0],"cumulative":[6,0],"pending":[],"access":["headers","index-check","slot"],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":4,"stop":null}}],"end":["returned",{"name":["pool","one"],"origin":4}],"spent":[6,0],"remaining":[0,0],"projection":{"ordinary":["result",["natural",1]],"linked":{"debit":[3,0],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E6","grant":[5,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","pair13"],"origin":null}],"source":null,"pre":[5,0],"post":[4,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","pair13"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"local","operands":[],"source":"d.p","pre":[4,0],"post":[3,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","l"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","pair13"],"effect":["select",["pool","pair13"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","l"],1,1],"operation":"length","operands":[{"name":["pool","pair13"],"origin":2}],"source":null,"pre":[3,0],"post":[3,0],"requested":[3,2],"deficits":[0,2],"fragments":["Quote","PairCheck"],"holds":[],"releases":[],"debit":[0,0],"cumulative":[2,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":null,"ordinal":null,"stop":{"locus":[["d","l"],1,1],"reason":"construction","prefix":2,"committed":[2,0],"outstanding":[0,0]}}}],"end":["cut",{"locus":[["d","l"],1,1],"reason":"construction","prefix":2,"committed":[2,0],"outstanding":[0,0]}],"spent":[2,0],"remaining":[3,0],"projection":{"ordinary":["constructionStop"],"linked":{"debit":[0,0],"available":[3,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E7","grant":[27,2],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[27,2],"post":[26,2],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"literal","operands":[],"source":"one","pre":[26,2],"post":[25,2],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","z"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","a"],2,1],"operation":"literal","operands":[],"source":"one","pre":[25,2],"post":[24,2],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","z"],"activation":1,"position":["arg",1],"completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","z"],1,1],"operation":"add","operands":[{"name":["pool","one"],"origin":2},{"name":["pool","one"],"origin":3}],"source":null,"pre":[24,2],"post":[0,0],"requested":[24,2],"deficits":[0,0],"fragments":["Quote","WorkCheck","WorkHold","Size","ConstructionCheck","FullHold","Stage","Commit"],"holds":[[24,0],[24,2]],"releases":[],"debit":[24,2],"cumulative":[27,2],"pending":[],"access":["ordered operand headers","ordered read-only size","ordered emission"],"assignments":[],"widthEvidence":null,"measuredWidth":2,"interned":false,"resultName":["formed",1],"effect":["form",["natural",2]],"ordinal":4,"stop":null}}],"end":["returned",{"name":["formed",1],"origin":4}],"spent":[27,2],"remaining":[0,0],"projection":{"ordinary":["result",["natural",2]],"linked":{"debit":[24,2],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E8","grant":[26,1],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[26,1],"post":[25,1],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"literal","operands":[],"source":"one","pre":[25,1],"post":[24,1],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","z"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","a"],2,1],"operation":"literal","operands":[],"source":"one","pre":[24,1],"post":[23,1],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","z"],"activation":1,"position":["arg",1],"completed":[{"name":["pool","one"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","z"],1,1],"operation":"sub","operands":[{"name":["pool","one"],"origin":2},{"name":["pool","one"],"origin":3}],"source":null,"pre":[23,1],"post":[0,0],"requested":[23,1],"deficits":[0,0],"fragments":["Quote","WorkCheck","WorkHold","Size","ConstructionCheck","FullHold","Stage","Commit"],"holds":[[23,0],[23,1]],"releases":[],"debit":[23,1],"cumulative":[26,1],"pending":[],"access":["ordered operand headers","ordered read-only size","ordered emission"],"assignments":[],"widthEvidence":null,"measuredWidth":1,"interned":false,"resultName":["formed",1],"effect":["form",["natural",0]],"ordinal":4,"stop":null}}],"end":["returned",{"name":["formed",1],"origin":4}],"spent":[26,1],"remaining":[0,0],"projection":{"ordinary":["result",["natural",0]],"linked":{"debit":[23,1],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E9","grant":[6,0],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","pair13"],"origin":null}],"source":null,"pre":[6,0],"post":[5,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","pair13"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","a"],1,1],"operation":"local","operands":[],"source":"d.p","pre":[5,0],"post":[4,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[2,0],"pending":[{"ref":["d","w"],"activation":1,"position":["arg",0],"completed":[],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","pair13"],"effect":["select",["pool","pair13"]],"ordinal":2,"stop":null}},{"event":{"locus":[["d","b"],1,1],"operation":"literal","operands":[],"source":"one","pre":[4,0],"post":[3,0],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[3,0],"pending":[{"ref":["d","w"],"activation":1,"position":["arg",1],"completed":[{"name":["pool","pair13"],"origin":2}],"callOrigin":null,"calleeAct":null}],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["pool","one"],"effect":["select",["pool","one"]],"ordinal":3,"stop":null}},{"event":{"locus":[["d","w"],1,1],"operation":"add.wrong-kind","operands":[{"name":["pool","pair13"],"origin":2},{"name":["pool","one"],"origin":3}],"source":null,"pre":[3,0],"post":[0,0],"requested":[3,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[3,0]],"releases":[],"debit":[3,0],"cumulative":[6,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":["builtin-none"],"effect":["select",["builtin-none"]],"ordinal":4,"stop":null}}],"end":["returned",{"name":["builtin-none"],"origin":4}],"spent":[6,0],"remaining":[0,0],"projection":{"ordinary":["result",["choice","option",0,["tuple",[]]]],"linked":{"debit":[3,0],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
{"label":"E10","grant":[2,1],"log":[{"event":{"locus":[["d","entry"],1,1],"operation":"entry","operands":[{"name":["pool","one"],"origin":null}],"source":null,"pre":[2,1],"post":[1,1],"requested":[1,0],"deficits":[0,0],"fragments":["Quote","WorkCheck","FullHold","Stage","Commit"],"holds":[[1,0]],"releases":[],"debit":[1,0],"cumulative":[1,0],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":null,"resultName":null,"effect":["bind",[["d.p",["pool","one"]]]],"ordinal":1,"stop":null}},{"event":{"locus":[["d","t"],1,1],"operation":"tuple","operands":[],"source":null,"pre":[1,1],"post":[0,0],"requested":[1,1],"deficits":[0,0],"fragments":["Quote","PairCheck","FullHold","Stage","Commit"],"holds":[[1,1]],"releases":[],"debit":[1,1],"cumulative":[2,1],"pending":[],"access":[],"assignments":[],"widthEvidence":null,"measuredWidth":null,"interned":true,"resultName":["builtin-empty"],"effect":["form",["tuple",[]]],"ordinal":2,"stop":{"locus":[["d","t"],1,1],"reason":["host","commit","ordinary-stop"],"prefix":2,"committed":[2,1],"outstanding":[0,0]}}}],"end":["cut",{"locus":[["d","t"],1,1],"reason":["host","commit","ordinary-stop"],"prefix":2,"committed":[2,1],"outstanding":[0,0]}],"spent":[2,1],"remaining":[0,0],"projection":{"ordinary":["hostStop","ordinary-stop"],"linked":{"debit":[1,1],"available":[0,0]},"publicActions":[],"laterReadable":[]}}
-/
