/-
SOURCE-BOUND DESK DRAFT ONLY. Lean 4 core, deliberately not compiled.
Pin: see INPUT_BINDINGS.json.
All SOURCE quotations below are from the pinned pages. Interpret the
edition's candidate rows only within E3. No claim about installation,
wire records, native capacity, or applicability to previous profiles.
-/
import Lean

namespace E3Desk

-- EDITION E3-a: "Bind by resolved identity thereafter."
-- PROPOSED: unique admitted choice ID + declared count, not spelling.
structure Tag where
  choice : Nat
  count : Nat
  ordinal : Nat
  deriving DecidableEq, Repr

-- PROGRAM-INPUT, E3: "Use the acyclic catalogue with unique content."
-- EDITION E3-a: "Use a pool map from unique labels to numeral, ["natural",w,s], ["tuple",[labels…]] or ["case",name,count,j,label]."
-- Abstraction by immutable content, not a claim about node names.
inductive Val where
  | num : Nat → Val
  | tuple : List Val → Val
  | tagged : Tag → Val → Val
  deriving Repr

-- EDITION E3-a: "Resolve option/2, order/3, truth/2 then unique declarations in UTF-8 byte order, indices from zero."
-- PROPOSED coding of resolved choice indices: option=0, order=1, truth=2.
def noneVal : Val := .tagged ⟨0, 2, 0⟩ (.tuple [])
def orderVal (j : Nat) : Val := .tagged ⟨1, 3, j⟩ (.tuple [])

-- EDITION E3-a: "Child names are local occurrence IDs."
-- PROPOSED: bijective numbering within a definition, retained across visits.
structure Site where
  defId : Nat
  occurrence : Nat
  deriving DecidableEq, Repr

-- EDITION E3-a names "add, sub and compare".
inductive Bin where
  | add | sub | compare
  deriving Repr

-- MATCH, Patterns: "A variable matches any obtained value and binds its reference."
-- Zero-child and one-child constructor syntax are distinct.
inductive Pat where
  | var : Nat → Pat
  | empty : Tag → Pat
  | payload : Tag → Pat → Pat
  deriving Repr

-- EDITION E3-a: "Definitions give parameters, sites and either root or ordered rules with patterns and body."
-- Each binder number is its resolved identity, never a display name.
inductive Expr where
  | localRead : Site → Nat → Expr
  | literal : Site → Val → Expr
  | letIn : Nat → Expr → Expr → Expr
  | call : Site → Nat → List Expr → Expr
  | tuple : Site → List Expr → Expr
  | tagged : Site → Tag → Expr → Expr
  | analysis : Nat → Nat → Expr → List (Nat × Nat × Expr) → Option Expr → Expr
  | prim : Site → Bin → Expr → Expr → Expr
  | length : Site → Expr → Expr
  | get : Site → Expr → Expr → Expr
  deriving Repr

-- analysis fields: resolved choice ID/count, subject, written (ordinal, binder,
-- body) vector, optional else. Structural sites omitted from price skeleton.
-- No explicit loop constructor: E3-a "Reject ... loop, divmod, guards, nullary calls".
-- Self-recursion nevertheless exists; E3-c "Jump only to self in whole-result position".
-- PROPOSED erasure: ordinary logical invocation for both call/jump; same
-- content and charge, no physical frame, activation-depth, cleanup claim.
structure Rule where
  head : List Pat
  body : Expr
  deriving Repr
inductive Defn where
  | plain : List Nat → Expr → Defn
  | ruled : Nat → List Rule → Defn
  deriving Repr
structure Prog where
  defs : List Defn
  entryDef : Nat
  entrySite : Site
  deriving Repr

-- E3-b: "Each pair below is work / construction. Exact arithmetic only."
structure Pair where
  w : Nat
  c : Nat
  deriving DecidableEq, Repr
def zero : Pair := ⟨0,0⟩
def plus (a b : Pair) : Pair := ⟨a.w + b.w, a.c + b.c⟩
def minus (a b : Pair) : Pair := ⟨a.w - b.w, a.c - b.c⟩
def fits (a b : Pair) : Prop := a.w ≤ b.w ∧ a.c ≤ b.c

-- E3-b: "For natural x let bits(x) be binary length with bits(0)=1."
-- If core log2's exact theorem/interface needs a different name, replace
-- with a proved repeated-halving binary length; do not change the tariff.
def bits (n : Nat) : Nat := if n = 0 then 1 else n.log2 + 1
-- E3-b: "h for natural width or one on every tuple and every case."
def h : Val → Nat
  | .num n => bits n
  | _ => 1
def readPrice : Pair := ⟨1,0⟩
-- E3-b: "s+j+1 / j+1" counts ordered positions, aliases included.
def sumH : List Val → Nat
  | [] => 0
  | v::vs => h v + sumH vs
def tuplePrice (xs : List Val) : Pair :=
  ⟨sumH xs + xs.length + 1, xs.length + 1⟩
def casePrice (v : Val) : Pair := ⟨h v + 2, 2⟩

-- ADD Price and transition: "The work invoice is w=a+b+R+T+2(m+1)."
-- SUB Domain and price: "The equations name the result and price."
-- COMPARE: "Use ordinals 0, 1 and 2 for x<y, x=y and x>y, respectively."
-- E3-b table controls newer contribution/price regime, including wrong kinds.
-- INFERENCE: complete *mathematical* value/price pair; does not authorize
-- a runtime result sizing pass before work funding.
def binary (op : Bin) (x y : Val) : Val × Pair :=
  match x, y with
  | .num n, .num k =>
    let a := bits n
    let b := bits k
    let m := max a b
    let p := bits (2 * (a + b + 2))
    match op with
    | .add => (.num (n+k), ⟨a+b+(m+1)+4*p+2*(m+1), bits (n+k)⟩)
    | .sub => (.num (n-k), ⟨a+b+a+4*p+2*(m+1), bits (n-k)⟩)
    | .compare =>
      (orderVal (if n < k then 0 else if n = k then 1 else 2),
       ⟨a+b+3+4*p+1+(if a=b then 2*m else 0),2⟩)
  | _, _ => (noneVal, ⟨h x+h y+1,0⟩)

-- GET, Position base: "The owner chose zero as the position origin."
-- LENGTH price is E3-b table: "1+bits(j) / bits(j)" and wrong-kind h+1/0.
-- No result-field read is represented as a performed access here.
def atIndex {α : Type} : List α → Nat → Option α
  | [], _ => none
  | a::_, 0 => some a
  | _::xs, n+1 => atIndex xs n

def getVal (x y : Val) : Val × Pair :=
  let fee : Pair := ⟨h x+h y+1,0⟩
  match x,y with
  | .tuple xs, .num i => ((atIndex xs i).getD noneVal, fee)
  | _,_ => (noneVal,fee)

def lengthVal (v : Val) : Val × Pair :=
  match v with
  | .tuple xs => (.num xs.length, ⟨1+bits xs.length,bits xs.length⟩)
  | _ => (noneVal,⟨h v+1,0⟩)

-- CALL: "For a returned nested call, use the Commit at its own caller-site occurrence and visit."
-- E3-c: "For an outside subject keep its supplying payment."
-- PROPOSED: event ordinals stand for supplying payments only, not origins,
-- holders or tickets. A read of an existing value receives a new supplier.
structure Obtained where
  v : Val
  supplier : Nat
  deriving Repr
abbrev Env := List (Nat × Val)
def lookup (i : Nat) : Env → Option Val
  | [] => none
  | (j,v)::xs => if i=j then some v else lookup i xs

-- MATCH: "A head matches when every position does."
-- MATCH: "A head with no subpattern in that constructor requires the empty tuple as its payload."
-- Pattern variables distinct and tag validity are admission premises.
def matchPat : Pat → Val → Option Env
  | .var b, v => some [(b,v)]
  | .empty t, .tagged s (.tuple []) => if t=s then some [] else none
  | .payload t p, .tagged s v => if t=s then matchPat p v else none
  | _, _ => none
def matchHead : List Pat → List Val → Option Env
  | [], [] => some []
  | p::ps, v::vs =>
    match matchPat p v, matchHead ps vs with
    | some a, some b => some (a++b)
    | _, _ => none
  | _, _ => none
-- MATCH: "It selects the least written rule index whose whole head matches."
def selectRule : List Rule → List Val → Option (Expr × Env)
  | [], _ => none
  | r::rs, vs =>
    match matchHead r.head vs with
    | some env => some (r.body,env)
    | none => selectRule rs vs
def bindArgs : List Nat → List Val → Option Env
  | [], [] => some []
  | b::bs, v::vs => (bindArgs bs vs).map (fun tail => (b,v)::tail)
  | _,_ => none

-- ANALYSIS: "Admission makes this branch unique."
-- Lookup in written order; duplicate ordinal is outside assumed admission.
def findArm (j : Nat) : List (Nat × Nat × Expr) → Option (Nat × Expr)
  | [] => none
  | (k,b,e)::rs => if j=k then some (b,e) else findArm j rs

-- EDITION E3-d "Only zero grounds permit the following screen."
-- PROPOSED interface to external whole-document admission, not a parser or
-- validated certificate. full list/count is supplied and never inferred
-- from a successful value. ok means valid source, zero grounds, passed B14.
inductive Gate where
  | ok
  | invalid
  | oneGround : String → Gate
  | manyGrounds : Nat → Gate
  | liveOperandAnalysis
  deriving Repr

-- SOURCE E3-b: "Failure pays nothing." E3-e distinguishes three scheduled phases.
-- Reducing a concrete tool failure to one of these outcomes would need
-- independent evidence. DomainGap/stepLimit are model statuses, not E3 results.
inductive Axis where
  | work | construction
  deriving Repr
inductive Phase where
  | beforeQuote | hold | commit
  deriving DecidableEq, Repr
structure Marker where
  site : Site
  visit : Nat
  phase : Phase
  cause : String
  deriving Repr
inductive End where
  | returned : Val → End
  | unmatched : Nat → List Val → End
  | cut : Axis → Site → Nat → End
  | hostStop : Marker → End
  | invalidDocument
  | preEntry : String → End
  | manyGrounds : Nat → End
  | b14
  | domainGap : String → End
  | stepLimit
  | incomplete : String → End
  deriving Repr

-- E3-e: "committed_prefix counts committed events through the boundary".
-- This is an abstract invoice locus, NOT the priced event's private record.
structure Invoice where
  site : Site
  visit : Nat
  fee : Pair
  deriving Repr

-- E3-b: "Evaluate left to right once per reach."
-- Administrative continuation machine: explicitly ordered child queue.
inductive Act where
  | tuple : Site → Act
  | tagged : Site → Tag → Act
  | bin : Site → Bin → Act
  | length : Site → Act
  | get : Site → Act
  | call : Site → Nat → Act
  deriving Repr
inductive Frame where
  | letBody : Nat → Expr → Env → Frame
  | arms : Nat → Nat → List (Nat × Nat × Expr) → Option Expr → Env → Frame
  | args : Act → List Expr → Env → List Obtained → Frame
  | returnCall : Nat → Frame
  deriving Repr
inductive Ctrl where
  | eval : Expr → Env → Ctrl
  | obtained : Obtained → Ctrl
  | gather : Act → List Expr → Env → List Obtained → Ctrl
  | perform : Act → List Obtained → Ctrl
  | done : End → Ctrl
  deriving Repr
structure Machine where
  ctrl : Ctrl
  stack : List Frame
  revInvoices : List Invoice
  used : List Nat
  deriving Repr

-- E3-c: "Enter analysis once per reach with a run-wide checked visit."
-- Only priced loci counted here; record-free structural visits omitted.
def visits (s : Site) : List Invoice → Nat
  | [] => 0
  | x::xs => (if s=x.site then 1 else 0) + visits s xs

-- E3-b: "Each reached written literal selects its pooled reference."
-- A planned invoice is NOT yet a paid event. Funding occurs in settle.
def appendInvoice (m : Machine) (s : Site) (p : Pair) : Nat × Machine :=
  (m.revInvoices.length,
   { m with revInvoices := ⟨s,visits s m.revInvoices + 1,p⟩::m.revInvoices })
def produce (m : Machine) (s : Site) (v : Val) (p : Pair) : Machine :=
  let (n,m') := appendInvoice m s p
  {m' with ctrl := .obtained ⟨v,n⟩}
def bad (m : Machine) (reason : String) : Machine :=
  {m with ctrl := .done (.domainGap reason)}
def contents (xs : List Obtained) : List Val := xs.map (fun x => x.v)
def suppliers (xs : List Obtained) : List Nat := xs.map (fun x => x.supplier)
def has (a : Nat) : List Nat → Bool
  | [] => false
  | b::bs => if a=b then true else has a bs
-- CALL: "The assignment ... is injective across the entire run".
-- Check whole proposed assignment before updating used; the bounded machine
-- itself provides the provenance link (not an external evidence checker).
def legalSuppliers (limit : Nat) (seen : List Nat) : List Nat → Bool
  | [] => true
  | x::xs => if x < limit then
      (if has x seen then false else legalSuppliers limit (x::seen) xs)
    else false

-- E3-c: "Charge the call once before transfer."
-- UNMATCHED: "The unmatched failure has an empty fragment sequence and adds no debit."
-- A call failure is a final control with original nearest target and vector.
def invoke (p : Prog) (m : Machine) (site : Site) (f : Nat)
    (xs : List Obtained) : Machine :=
  let vs := contents xs
  let ns := suppliers xs
  if xs.isEmpty then bad m "nullary"
  else if !(legalSuppliers m.revInvoices.length m.used ns) then bad m "position supplier"
  else
    match atIndex p.defs f with
    | none => bad m "unresolved callee"
    | some d =>
      let (n,m') := appendInvoice {m with used := ns ++ m.used} site readPrice
      let enter := fun (body : Expr) (env : Env) =>
        {m' with ctrl := .eval body env, stack := .returnCall n :: m'.stack}
      match d with
      | .plain bs body =>
        match bindArgs bs vs with
        | some env => enter body env
        | none => bad m "arity"
      | .ruled k rs =>
        if k = vs.length then
          match selectRule rs vs with
          | some (body,env) => enter body env
          | none => {m' with ctrl := .done (.unmatched f vs)}
        else bad m "arity"

-- E3-b: "Evaluate initializer once, extend the same activation, evaluate the body, discharge and forward."
-- ANALYSIS: "Neither a branch nor the else runs" for outside choice.
-- E3-b: "A child stop suppresses later arguments and the enclosing quote."
-- INFERENCE: explicit small-step structural control. Only logical contents,
-- suppliers, and abstract invoices survive. It plans an unmixed trajectory.
def advance (p : Prog) (m : Machine) : Machine :=
  match m.ctrl with
  | .done _ => m
  | .eval e env =>
    match e with
    | .literal s v => produce m s v readPrice
    | .localRead s b =>
      match lookup b env with
      | some v => produce m s v readPrice
      | none => bad m "unresolved local"
    | .letIn b init body =>
      {m with ctrl := .eval init env, stack := .letBody b body env :: m.stack}
    | .analysis a c subj bs other =>
      {m with ctrl := .eval subj env, stack := .arms a c bs other env :: m.stack}
    | .call s f xs => {m with ctrl := .gather (.call s f) xs env []}
    | .tuple s xs => {m with ctrl := .gather (.tuple s) xs env []}
    | .tagged s t x => {m with ctrl := .gather (.tagged s t) [x] env []}
    | .prim s op x y => {m with ctrl := .gather (.bin s op) [x,y] env []}
    | .length s x => {m with ctrl := .gather (.length s) [x] env []}
    | .get s x y => {m with ctrl := .gather (.get s) [x,y] env []}
  | .gather act todo env rev =>
    match todo with
    | [] => {m with ctrl := .perform act rev.reverse}
    | x::xs => {m with ctrl := .eval x env, stack := .args act xs env rev :: m.stack}
  | .obtained v =>
    match m.stack with
    | [] => {m with ctrl := .done (.returned v.v)}
    | fr::fs =>
      let m' := {m with stack := fs}
      match fr with
      | .letBody b body env => {m' with ctrl := .eval body ((b,v.v)::env)}
      | .returnCall n => {m' with ctrl := .obtained ⟨v.v,n⟩}
      | .args act xs env rev => {m' with ctrl := .gather act xs env (v::rev)}
      | .arms a c bs other env =>
        let outside := {m' with ctrl := .obtained ⟨noneVal,v.supplier⟩}
        match v.v with
        | .tagged t payload =>
          if t.choice=a ∧ t.count=c then
            match findArm t.ordinal bs with
            | some (b,body) => {m' with ctrl := .eval body ((b,payload)::env)}
            | none =>
              match other with
              | some body => {m' with ctrl := .eval body env}
              | none => bad m' "analysis coverage"
          else outside
        | _ => outside
  | .perform act os =>
    let vs := contents os
    match act, vs with
    | .tuple s, xs => produce m s (.tuple xs) (tuplePrice xs)
    | .tagged s t, [x] => produce m s (.tagged t x) (casePrice x)
    | .bin s op, [x,y] => let (v,fee) := binary op x y; produce m s v fee
    | .length s, [x] => let (v,fee) := lengthVal x; produce m s v fee
    | .get s, [x,y] => let (v,fee) := getVal x y; produce m s v fee
    | .call s f, _ => invoke p m s f os
    | _,_ => bad m "internal action arity"

-- E3-b: "First event of the admitted unary entry. Bind the input once at Commit."
-- PROPOSED: admission Gate is checked before entering; no cost attached.
def start (p : Prog) (v : Val) : Machine :=
  let m : Machine := ⟨.done (.domainGap "entry"),[],[],[]⟩
  match atIndex p.defs p.entryDef with
  | some (.plain [b] body) =>
    let (_,m') := appendInvoice m p.entrySite readPrice
    {m' with ctrl := .eval body [(b,v)]}
  | _ => m

-- PROPOSED finite meta bound is number of advance calls, not W or C.
-- E3-b distinguishes priced events from structural transitions. A bound
-- exhausted here is not an E3 cut. advance fixes every terminal machine.
def drive (p : Prog) : Nat → Machine → Machine
  | 0, m => m
  | k+1, m => drive p k (advance p m)

structure Plan where
  invoices : List Invoice
  ending : End
  deriving Repr
def plan (p : Prog) (v : Val) (steps : Nat) : Plan :=
  let m := drive p steps (start p v)
  ⟨m.revInvoices.reverse,
   match m.ctrl with | .done e => e | _ => .stepLimit⟩

-- E3-b: "For a known request (w,c) preserve both positive parts of (w−W,c−C), work first."
-- E3-b: "Failure pays nothing." Work-short arithmetic's exact construction
-- amount is intentionally NOT a reported deficit. The plan uses ghost
-- whole values; it is not an implemented execution or access trace.
structure RunResult where
  ending : End
  paid : Pair
  available : Pair
  deriving Repr
def finish (g spent : Pair) (e : End) : RunResult := ⟨e,spent,minus g spent⟩
def total (spent : Pair) : List Invoice → Pair
  | [] => spent
  | x::xs => total (plus spent x.fee) xs

-- Settlement without external interruption. Each affordable event commits
-- exactly once; a refused event contributes zero. Return priority is not
-- inferred from an aggregate grant test: scan in written/reached order.
def settle (g spent : Pair) (ending : End) : List Invoice → RunResult
  | [] => finish g spent ending
  | x::xs =>
    let due := plus spent x.fee
    if due.w ≤ g.w then
      if due.c ≤ g.c then settle g due ending xs
      else finish g spent (.cut .construction x.site x.visit)
    else finish g spent (.cut .work x.site x.visit)

-- E3-e: "The exact after strings are \"before-quote\", \"hold\" and \"commit\"."
-- Scheduled stop at Quote wins before affordability; hold only after full
-- affordability; commit contributes debit. Report excludes outstanding holds,
-- but settled available pair after release is retained.
def fires (mk : Marker) (x : Invoice) (ph : Phase) : Bool :=
  decide (mk.site=x.site ∧ mk.visit=x.visit ∧ mk.phase=ph)
def settleMarker (g spent : Pair) (ending : End) (mk : Marker) : List Invoice → RunResult
  | [] => finish g spent ending
  | x::xs =>
    if fires mk x .beforeQuote then finish g spent (.hostStop mk)
    else
      let due := plus spent x.fee
      if due.w ≤ g.w then
        if due.c ≤ g.c then
          if fires mk x .hold then finish g spent (.hostStop mk)
          else if fires mk x .commit then finish g due (.hostStop mk)
          else settleMarker g due ending mk xs
        else finish g spent (.cut .construction x.site x.visit)
      else finish g spent (.cut .work x.site x.visit)

-- EDITION E3-d: "Several produce an exact-count diagnostic, exit 2, void prefix."
-- Model assumes a separately verified Gate and legal Marker; otherwise do
-- not use Gate.ok. Real failures of delivery/storage/internal engine are
-- external evidence, not effects synthesized by this logical interpreter.
def run (gate : Gate) (p : Prog) (v : Val) (steps : Nat)
    (g : Pair) (mk : Option Marker := none) : RunResult :=
  match gate with
  | .invalid => finish g zero .invalidDocument
  | .oneGround why => finish g zero (.preEntry why)
  | .manyGrounds n => finish g zero (.manyGrounds n)
  | .liveOperandAnalysis => finish g zero .b14
  | .ok =>
    let q := plan p v steps
    match mk with
    | none => settle g zero q.ending q.invoices
    | some m => settleMarker g zero q.ending m q.invoices

-- Alternative proof presentation: use inductive transitions with one
-- rule per Ctrl/continuation and funding branch; prove determinism of
-- advance by case splitting and uniqueness of first complete head.
-- This functional graph does not assume uniqueness as a premise.
inductive Runs (gate : Gate) (p : Prog) (v : Val) (steps : Nat)
    (g : Pair) (mk : Option Marker) : RunResult → Prop where
  | witnessed : Runs gate p v steps g mk (run gate p v steps g mk)

theorem uniqueResult {gate : Gate} {p : Prog} {v : Val} {steps : Nat}
    {g : Pair} {mk : Option Marker} {r s : RunResult}
    (hr : Runs gate p v steps g mk r) (hs : Runs gate p v steps g mk s) : r=s := by
  cases hr
  cases hs
  rfl

-- Arithmetic lemmas; core Nat theorem spellings have not been elaborated.
-- Alternative: elementary induction on the second addend proves leAdd.
theorem fitsRefl (g : Pair) : fits g g := ⟨Nat.le_refl _,Nat.le_refl _⟩
theorem fitsTrans {a b c : Pair} (ab : fits a b) (bc : fits b c) : fits a c :=
  ⟨Nat.le_trans ab.1 bc.1, Nat.le_trans ab.2 bc.2⟩
theorem fitsPlus (a b : Pair) : fits a (plus a b) := by
  exact ⟨Nat.le_add_right a.w b.w, Nat.le_add_right a.c b.c⟩
theorem prefixLeTotal (s : Pair) (xs : List Invoice) : fits s (total s xs) := by
  induction xs generalizing s with
  | nil => exact fitsRefl s
  | cons x xs ih =>
    exact fitsTrans (fitsPlus s x.fee) (ih (plus s x.fee))

-- T2: an unscheduled returned run paid every invoice on its plan,
-- independently of its allowance. The returned ending is the plan's.
theorem returnedPaysAll (g s : Pair) (e : End) (xs : List Invoice) (v : Val)
    (h0 : fits s g) (ret : (settle g s e xs).ending = .returned v) :
    settle g s e xs = finish g (total s xs) e ∧ fits (total s xs) g ∧
    e = .returned v := by
  induction xs generalizing s with
  | nil => exact ⟨rfl,h0,ret⟩
  | cons x xs ih =>
    by_cases hw : (plus s x.fee).w ≤ g.w
    · by_cases hc : (plus s x.fee).c ≤ g.c
      · simp only [settle, hw, hc, if_true] at ret ⊢
        exact ih (plus s x.fee) ⟨hw,hc⟩ ret
      · simp [settle, hw, hc, finish] at ret
    · simp [settle, hw, finish] at ret

-- A finished semantic failure is also a completed invoice path.
inductive Completed : End → Prop where
  | result (v : Val) : Completed (.returned v)
  | failure (f : Nat) (args : List Val) : Completed (.unmatched f args)

theorem completedPaysAll (g s : Pair) (e : End) (xs : List Invoice)
    (h0 : fits s g) (done : Completed (settle g s e xs).ending) :
    settle g s e xs = finish g (total s xs) e ∧ fits (total s xs) g := by
  induction xs generalizing s with
  | nil => exact ⟨rfl,h0⟩
  | cons x xs ih =>
    by_cases hw : (plus s x.fee).w ≤ g.w
    · by_cases hc : (plus s x.fee).c ≤ g.c
      · simp only [settle, hw, hc, if_true] at done ⊢
        exact ih (plus s x.fee) ⟨hw,hc⟩ done
      · simp only [settle, hw, hc, if_true, if_false, finish] at done
        cases done
    · simp only [settle, hw, if_false, finish] at done
      cases done

-- If total fits, each prefix fits, so the scan commits all events.
theorem fundedAll (g s : Pair) (e : End) (xs : List Invoice)
    (hf : fits (total s xs) g) :
    settle g s e xs = finish g (total s xs) e := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih =>
    have pre : fits (plus s x.fee) g :=
      fitsTrans (prefixLeTotal (plus s x.fee) xs) hf
    simp only [settle, pre.1, pre.2, if_true, total]
    exact ih (plus s x.fee) hf

-- T3: same plan, componentwise greater grant. Prove same result,
-- not same available pair. In particular no model-cap hit is a return.
theorem upwardReturn (g big s : Pair) (e : End) (xs : List Invoice) (v : Val)
    (h0 : fits s g) (grow : fits g big)
    (ret : (settle g s e xs).ending = .returned v) :
    (settle big s e xs).ending = .returned v := by
  have all := returnedPaysAll g s e xs v h0 ret
  have eq := fundedAll big s e xs (fitsTrans all.2.1 grow)
  rw [eq]
  exact all.2.2

-- The meta limit is independent of logical allowance. A finished machine
-- remains fixed under any additional steps; increasing an already-sufficient
-- bound cannot alter its planned invoices/ending. Alternative direct induction
-- on the extra steps, using advance's .done case.
theorem driveDone (p : Prog) (m : Machine) (e : End) (k : Nat)
    (hd : m.ctrl = .done e) : drive p k m = m := by
  have stay : advance p m = m := by simp [advance, hd]
  induction k with
  | zero => rfl
  | succ k ih => simp only [drive, stay, ih]

theorem driveAdd (p : Prog) (m : Machine) (a b : Nat) :
    drive p (a+b) m = drive p b (drive p a m) := by
  induction a generalizing m with
  | zero => simp [drive]
  | succ a ih =>
    simp only [Nat.succ_add, drive]
    exact ih (advance p m)

theorem driveStable (p : Prog) (m : Machine) (e : End) (a b : Nat)
    (hd : (drive p a m).ctrl = .done e) :
    drive p (a+b) m = drive p a m := by
  rw [driveAdd]
  exact driveDone p (drive p a m) e b hd

-- Lift T2/T3 through the actual run for Gate.ok/no Marker, fixed steps.
-- No assumption of cost independence or identical result is used.
theorem runUpward (p : Prog) (v result : Val) (steps : Nat) (g big : Pair)
    (grow : fits g big) (ret : (run .ok p v steps g).ending = .returned result) :
    (run .ok p v steps big).ending = .returned result := by
  exact upwardReturn g big zero (plan p v steps).ending (plan p v steps).invoices
    result ⟨Nat.zero_le _,Nat.zero_le _⟩ grow ret

theorem runCompletedPaysAll (p : Prog) (v : Val) (steps : Nat) (g : Pair)
    (done : Completed (run .ok p v steps g).ending) :
    (run .ok p v steps g).paid = total zero (plan p v steps).invoices := by
  have all := completedPaysAll g zero (plan p v steps).ending
    (plan p v steps).invoices ⟨Nat.zero_le _,Nat.zero_le _⟩ done
  exact congrArg RunResult.paid all.1

-- Small closed computation proposals, not executed in Lean. All sites are
-- distinct within their definition, entry(0,0) reserved. Gate.ok here is a
-- stated desk premise for the resolved terms, not parser certification.
def s (i : Nat) : Site := ⟨0,i⟩
def u (i : Nat) : Site := ⟨1,i⟩
def lit (site : Site) (n : Nat) : Expr := .literal site (.num n)
def single (e : Expr) : Prog := ⟨[.plain [0] e],0,s 0⟩
def addProgram : Prog := single (.prim (s 1) .add (lit (s 2) 1) (lit (s 3) 2))
def subProgram : Prog := single (.prim (s 1) .sub (lit (s 2) 1) (lit (s 3) 2))
def caseProgram : Prog :=
  single (.analysis 0 2 (.tagged (s 1) ⟨0,2,1⟩ (lit (s 2) 5))
     [(1,1,.localRead (s 3) 1)] (some (lit (s 4) 0)))
def matchProgram : Prog :=
  ⟨[.plain [0] (.call (s 1) 1 [.tagged (s 2) ⟨0,2,1⟩ (lit (s 3) 7)]),
    .ruled 1 [⟨[.payload ⟨0,2,1⟩ (.var 1)],.localRead (u 1) 1⟩,
              ⟨[.var 2],lit (u 2) 99⟩]],0,s 0⟩
def failProgram : Prog :=
  ⟨[.plain [0] (.call (s 1) 1 [lit (s 2) 7]),
    .ruled 1 [⟨[.empty ⟨0,2,0⟩],lit (u 1) 99⟩]],0,s 0⟩
-- E3 rejects explicit counted loop. This is legal self recursion in whole
-- result position. It is a *finite logical work cut* at grant 4, not a
-- claim of divergence detection or of actual jump-frame storage.
def repeatProgram : Prog :=
  single (.call (s 1) 0 [.localRead (s 2) 0])

def ex1 := run .ok addProgram (.num 0) 80 ⟨100,100⟩
def ex2 := run .ok subProgram (.num 0) 80 ⟨100,100⟩
def ex3 := run .ok caseProgram (.num 0) 80 ⟨100,100⟩
def ex4 := run .ok matchProgram (.num 0) 80 ⟨100,100⟩
def ex5 := run .ok failProgram (.num 0) 80 ⟨100,100⟩
def ex6 := run .ok repeatProgram (.num 0) 80 ⟨4,0⟩

-- Proposed computation theorems (rfl after normalization; not elaborated).
-- 1: widths 1,2, m=2,p=4. Add W=28,C=2; plus entry and reads =31,2.
example : ex1.ending = .returned (.num 3) := by rfl
example : ex1.paid = ⟨31,2⟩ := by rfl
-- 2: Sub W=26,C=1; plus entry and reads =29,1.
example : ex2.ending = .returned (.num 0) := by rfl
example : ex2.paid = ⟨29,1⟩ := by rfl
-- 3: input 5 width 3; case W=5,C=2; entry/read/arm read =3.
example : ex3.ending = .returned (.num 5) := by rfl
example : ex3.paid = ⟨8,2⟩ := by rfl
-- 4: input 7 width 3; form 5,2; entry/read/call/body read =4.
example : ex4.ending = .returned (.num 7) := by rfl
example : ex4.paid = ⟨9,2⟩ := by rfl
-- 5: entry/literal/call each 1; unmatched adds zero.
example : ex5.ending = .unmatched 1 [.num 7] := by rfl
example : ex5.paid = ⟨3,0⟩ := by rfl
-- 6: entry, local(visit 1), call(visit 1), local(visit 2) commit.
-- The second call refuses; no semantics of a counted loop supplied.
example : ex6.ending = .cut .work (s 1) 2 := by rfl
example : ex6.paid = ⟨4,0⟩ := by rfl

end E3Desk
