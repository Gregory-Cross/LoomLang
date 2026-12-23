import LoomE3.Total
import Shelf10
open LoomE3 Shelf10
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

def rVal (r : Nat × Nat × Nat) : Value := .tuple [.nat r.1,.nat r.2.1,.nat r.2.2]
def perVal (rs : List (Nat × Nat × Nat)) : Value := .tuple (rs.map rVal)
def inpB (d x y a0 : Nat) (rs : List (Nat × Nat × Nat)) : Value :=
 .tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,perVal rs]
def initialEnv (d x y a0 : Nat) (rs : List (Nat × Nat × Nat)) : List Value :=
 [.nat d,.nat a0,perVal rs,.nat rs.length,.nat 0,.nat 0,.nat 1,.nat a0,
  .nat 0,.nat 1,.nat 1,.nat 0,.nat 0,.nat 0,.nat x,.nat y]
def expectTurn (d x y a0 : Nat) (rs : List (Nat × Nat × Nat))
    (i m z a p2 p1 q2 q1 odd : Nat) : List Value :=
 [.nat d,.nat a0,perVal rs,.nat rs.length,.nat i,.nat m,.nat z,.nat a,
  .nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]
def loopBoundary (c : Config) : Option (List Value × Nat × Pair) :=
 match c.control with
 | .eval env (.letIn s _ _) =>
   if s=⟨"loop","s0"⟩ then some (env,c.stack.length,total c.trace) else none
 | _ => none
def diff (a b : Pair) : Pair := ⟨a.W-b.W,a.C-b.C⟩
def walk (P : Program) : Nat → Config → List (List Value × Nat × Pair) → Option (Outcome × List (List Value × Nat × Pair))
 | 0, _, _ => none
 | n+1,c,ls =>
  let ls := match loopBoundary c with | some x => ls ++ [x] | none => ls
  match step P none c with
  | .go d => walk P n d ls
  | .stop o => some (o,ls)
def summarize (label : String) (d x y a0 : Nat) (rs : List (Nat × Nat × Nat))
    (expected : List (List Value)) : IO Unit := do
 match walk shelf 100000 (start (inpB d x y a0 rs) ⟨1000000,1000000⟩) [] with
 | none => IO.println s!"{label}: step cap"
 | some (o,ls) =>
   let bs := ls.map fun (_,depth,p) => (depth,p)
   let ok := (reprStr (ls.map Prod.fst)) == reprStr expected
   let costs := (bs.map Prod.snd) ++ [total o.trace]
   let deltas := (costs.zip (⟨0,0⟩ :: costs)).map fun (a,b) => diff a b
   IO.println s!"{label}: env vector matches={ok}; depths={reprStr (bs.map Prod.fst)}; state-boundary costs={reprStr deltas}; result={reprStr o.result}"
def main : IO Unit := do
 let r2 := [(1,1,2)]
 let r3 := [(1,2,1),(1,1,2)]
 summarize "d2" 2 3 2 1 r2 [initialEnv 2 3 2 1 r2]
 summarize "d3" 3 2 1 1 r3 [initialEnv 3 2 1 1 r3, expectTurn 3 2 1 1 r3 1 1 2 1 1 1 0 1 1]
