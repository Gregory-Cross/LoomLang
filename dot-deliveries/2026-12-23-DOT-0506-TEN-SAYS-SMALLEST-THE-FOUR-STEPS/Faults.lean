import LoomE3.Total
import Shelf10
open LoomE3 Shelf10
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

partial def alter (target : Site) (f : Expr → Expr) (e : Expr) : Expr :=
  let go := alter target f
  let out : Expr := match e with
   | .loc s i => (.loc s i)
   | .lit s v => (.lit s v)
   | .letIn s a b => .letIn s (go a) (go b)
   | .call s d args => .call s d (args.map go)
   | .tup s args => .tup s (args.map go)
   | .cas s c j p => .cas s c j (go p)
   | .caseOf s a c bs els => .caseOf s (go a) c (bs.map fun (j,b) => (j,go b)) (els.map go)
   | .prim s o a b => .prim s o (go a) (go b)
   | .len s a => .len s (go a)
   | .get s a b => .get s (go a) (go b)
  let s := match out with
   | .loc s _ | .lit s _ | .letIn s _ _ | .call s _ _ | .tup s _
   | .cas s _ _ _ | .caseOf s _ _ _ _ | .prim s _ _ _ | .len s _ | .get s _ _ => s
  if s=target then f out else out

def changed (p : Program) (site : Site) (f : Expr → Expr) : Program :=
 {p with defs := p.defs.map fun d =>
    {d with body := match d.body with
      | .plain e => .plain (alter site f e)
      | .ruled rs => .ruled (rs.map fun r => {r with body := alter site f r.body})}}
def literalChange (v : Nat) : Expr → Expr
 | .lit s _ => .lit s (.nat v)
 | e => e
def locChange (i : Nat) : Expr → Expr
 | .loc s _ => .loc s i
 | e => e
def fault (p : Program) (site : Site) (v : Nat) : Program := changed p site (literalChange v)
def rows (r : List (Nat × Nat × Nat)) : Value :=
 .tuple (r.map fun (m,z,a) => .tuple [.nat m,.nat z,.nat a])
def inp (d x y a0 : Nat) (r : List (Nat × Nat × Nat)) : Value :=
 .tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,rows r]
def probe (label : String) (p : Program) (v : Value) : IO Unit := do
 let o := runFor p none 100000 (start v ⟨1000000,1000000⟩)
 IO.println s!"{label}: {reprStr (o.map fun r => (r.result,total r.trace))}"
def callProbe (p : Program) : Program :=
 let d : Def := ⟨"mulProbe",1,.plain (.call ⟨"mulProbe","s0"⟩ 2
  [.get ⟨"mulProbe","s1"⟩ (.loc ⟨"mulProbe","s2"⟩ 0) (.lit ⟨"mulProbe","s3"⟩ (.nat 0)),
   .get ⟨"mulProbe","s4"⟩ (.loc ⟨"mulProbe","s5"⟩ 0) (.lit ⟨"mulProbe","s6"⟩ (.nat 1))])⟩
 {p with defs := p.defs ++ [d], entry := p.defs.length}
def main : IO Unit := do
 let a := inp 2 3 2 1 [(1,1,2)]
 let b := inp 3 2 1 1 [(1,2,1),(1,1,2)]
 let wrong := inp 2 4 2 1 [(1,1,2)]
 let m : Value := .tuple [.nat 2,.nat 3]
 probe "mul original" (callProbe shelf) m
 probe "mul mutant" (callProbe (fault shelf ⟨"ladder","s77"⟩ 1)) m
 probe "d2 original" shelf a
 probe "d3 original" shelf b
 -- computed p1-next local s570 has p2 at index 28 (check source scope separately)
 probe "turn mutant" (changed shelf ⟨"loop","s570"⟩ (locChange 28)) b
 probe "final mutant" (fault shelf ⟨"finish","s55"⟩ 0) a
 probe "entry mutant" (fault shelf ⟨"main","s124"⟩ 1) a
 probe "wrapper original wrong-x" shelf wrong
 probe "wrapper mutant wrong-x" (changed shelf ⟨"pair","s24"⟩ fun e =>
   match e with | .cas s _ _ v => .cas s ⟨"pell",3⟩ 0 v | _ => e) wrong
 probe "duplicate period d2" shelf (inp 2 3 2 1 [(1,1,2),(1,1,2)])
