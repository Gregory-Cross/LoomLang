import Panel
/- Reviewer's own check, card 0238: does R = (4M+2)*W + D fall at every step of Core's own `next`?
   D and E are typed in from the words of PROOFS.md (part I), nothing is imported from the author's desk.py.
   Every start is run with Core's `next`; at most 4000 steps per run, a reached bound is counted as `capped`. -/
open LoomTrial

/-! The author's measure -/
def kids : Op → List Site
  | .literal _ | .localRef _ => [] | .binding _ a b => [a,b] | .call _ cs => cs | .makeTuple cs => cs
  | .getField a b => [a,b] | .getLength a => [a] | .add a b => [a,b] | .sub a b => [a,b]
def nodes (d : Definition) : Nat → Site → Nat
  | 0,_ => 0
  | n+1,s => match find s d.sites with | none => 0 | some o => 1 + ((kids o).map (nodes d n)).foldl (·+·) 0
/-- `cr` = the extra 1 reserved at a call; `lw` = the let constant (3 in the paper) -/
def E (cr lw : Nat) (d : Definition) : Nat → Site → Nat
  | 0,_ => 0
  | n+1,s => match find s d.sites with
    | none => 0
    | some o =>
      let ks := ((kids o).map (E cr lw d n)).foldl (·+·) 0
      match o with
      | .literal _ | .localRef _ => 1
      | .binding .. => lw + ks
      | .call _ cs => 2 + cr + cs.length + ks
      | o => 2 + (kids o).length + ks
def isCall : CollectOp → Bool | .call _ => true | _ => false
structure Knob where (cr lw add : Nat) (mTop mSites : Bool) deriving Repr
def paper : Knob := ⟨1,3,2,false,false⟩
def fuelT := 40
def debt (kn : Knob) (s : Start) (m : Machine) : Nat :=
  let ev (c : Context) (x : Site) := match find c.defId s.defs with | none => 0 | some d => E kn.cr kn.lw d fuelT x
  let rd (k : CollectOp) := 1 + (if isCall k then kn.cr else 0)
  let ctl := match m.ctrl with
    | .entry => 1 | .eval c x => ev c x | .ready _ _ k _ => rd k | .ret _ => 0 | _ => 0
  let fr : Frame → Nat
    | .collect c _ k _ rest => 1 + (rest.map (fun x => ev c x + 1)).foldl (·+·) 0 + rd k
    | .initLet c _ _ b => 2 + ev c b
    | .bodyLet .. => 1
    | .callee .. => kn.cr
  1 + ctl + (m.stack.map fr).foldl (·+·) 0
def bigM (kn : Knob) (s : Start) : Nat :=
  (s.defs.map fun (n,d) => if kn.mTop && n != s.top then 0 else if kn.mSites then d.sites.length else nodes d fuelT d.root).foldl max 1
def rank (kn : Knob) (M : Nat) (s : Start) (m : Machine) : Nat :=
  if final m.ctrl then 0 else (4*M+kn.add) * m.st.remaining.w + debt kn s m

structure Tally where
  runs : Nat := 0
  steps : Nat := 0
  bad : Nat := 0       -- rank did not fall
  silentNot1 : Nat := 0 -- a silent nonfinal step that did not lower D by exactly 1
  capped : Nat := 0
  outside : Nat := 0
  kinds : List (String × Nat) := []
  maxSlack : Nat := 0
  first : Option String := none
def bump (k : String) : List (String × Nat) → List (String × Nat)
  | [] => [(k,1)] | (a,n)::r => if a = k then (a,n+1)::r else (a,n)::bump k r
def kindOf (s : Start) (m n : Machine) : String :=
  let stop := match n.ctrl with
    | .cut t => match t.reason with
      | .work => "/work stop" | .construction => "/constr stop"
      | .host .beforeQuote _ => "/host before" | .host .hold _ => "/host hold" | .host .commit _ => "/host commit"
    | _ => ""
  (match m.ctrl with
  | .entry => "entry"
  | .eval c x => match (find c.defId s.defs).bind (fun d => find x d.sites) with
    | some (.binding ..) => "let push" | some (.literal _) | some (.localRef _) => "read"
    | some o => if (kids o).isEmpty then "args empty" else "args push" | none => "eval ?"
  | .ready _ _ k _ => match k with
    | .call _ => if (match m.stack with | [] => true | .callee .. :: _ | .bodyLet .. :: _ => true | _ => false) then "call at tail" else "call inner"
    | .get => "get" | .add => "add" | .sub => "sub" | .length => "length" | .tuple => "tuple"
  | .ret _ => match m.stack with
    | [] => "final return" | .collect _ _ _ _ [] :: _ => "collect last" | .collect .. :: _ => "collect next"
    | .initLet .. :: _ => "let bind" | .bodyLet .. :: _ => "let leave" | .callee .. :: _ => "callee leave"
  | _ => "final") ++ stop
def isOut : Control → Bool | .outside _ => true | _ => false

def go (kn : Knob) (s : Start) (M : Nat) : Nat → Machine → Tally → Tally
  | 0,m,t => if final m.ctrl then t else {t with capped := t.capped+1}
  | b+1,m,t =>
    if final m.ctrl then (if isOut m.ctrl then {t with outside := t.outside+1} else t) else
    let n := next s m
    let ok := rank kn M s n < rank kn M s m
    let silent := !final n.ctrl && n.st.paid == m.st.paid
    let bad := t.bad + (if ok then 0 else 1)
    let s1 := t.silentNot1 + (if silent && debt kn s n + 1 != debt kn s m then 1 else 0)
    let sl := if n.st.paid > m.st.paid then max t.maxSlack (debt kn s n - debt kn s m) else t.maxSlack
    let fst := if ok || t.first.isSome then t.first else some (kindOf s m n)
    let t := ⟨t.runs,t.steps+1,bad,s1,t.capped,t.outside,bump (kindOf s m n) t.kinds,sl,fst⟩
    go kn s M b n t

def runAll (kn : Knob) (ss : List Start) : Tally :=
  ss.foldl (fun t s => go kn s (bigM kn s) 4000 (initialMachine s) {t with runs := t.runs+1}) {}
def Tally.line (t : Tally) : String :=
  s!"runs {t.runs} steps {t.steps} not-falling {t.bad} silent-not-1 {t.silentNot1} capped {t.capped} outside {t.outside} max growth of D at a paid step {t.maxSlack} first {t.first}"

def main (a : List String) : IO Unit := do
  let n := (a.getD 0 "3000").toNat!
  let ss := panel n 7
  -- hand cases first: endless self call in tail place; shared doubling chain; small top with a big callee
  let chain := T.dbl (.dbl (.dbl (.dbl (.dbl .par))))
  let big := T.let_ (.let_ .par .loc) (.let_ (.let_ .loc .par) (.let_ .loc (.let_ .loc (.let_ .loc .loc))))
  let hand := [mk (.call "d" .par) .par .par one ⟨50,0⟩ none, mk chain .par .par one ⟨5,0⟩ none,
    mk (.call "f" .par) (.call "f" .par) .par one ⟨50,0⟩ none, mk (.call "f" .par) big .par one ⟨50,0⟩ none,
    mk (.call "f" .par) (.let_ (.call "f" .par) (.call "d" .loc)) .par one ⟨50,0⟩ none]
  let t := runAll paper (hand ++ ss)
  IO.println s!"PAPER   {t.line}"
  for (k,c) in t.kinds.toArray.qsort (fun x y => x.1 < y.1) do IO.println s!"   {k}: {c}"
  -- planted faults: each must give not-falling > 0 (or silent-not-1 > 0)
  IO.println s!"PLANT no reserve for the callee frame: {(runAll {paper with cr := 0} (hand++ss)).line}"
  IO.println s!"PLANT let constant 2:                  {(runAll {paper with lw := 2} (hand++ss)).line}"
  IO.println s!"PLANT M of the top body only:          {(runAll {paper with mTop := true} (hand++ss)).line}"
  IO.println s!"PLANT M = written sites, not positions:{(runAll {paper with mSites := true} (hand++ss)).line}"
  let r0 (s : Start) := go paper s 0 4000 (initialMachine s) {}
  IO.println s!"PLANT factor 2 (M=0), hand cases only: {((hand.map r0).map (·.bad)).foldl (·+·) 0} not falling"
