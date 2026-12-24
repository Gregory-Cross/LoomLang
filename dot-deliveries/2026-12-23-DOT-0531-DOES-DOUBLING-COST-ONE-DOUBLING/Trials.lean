import LoomE3.Rules
namespace LoomE3.WeightedTrials531
def locOf (name : String) (env : List Nat) (n : Nat) : Expr :=
 if n=0 then .lit ⟨"main",name⟩ (.nat 0)
 else .loc ⟨"main",name⟩ (env.idxOf n)
def build (env : List Nat) (j : Nat) : List (Nat × Nat × Bool) → Expr
 | [] => .loc ⟨"main","final"⟩ 0
 | (x,y,plus)::xs =>
   let e := .prim ⟨"main",s!"p{j}"⟩ (if plus then .add else .sub)
       (locOf s!"a{j}" env x) (locOf s!"b{j}" env y)
   if xs.isEmpty then e
   else .letIn ⟨"main",s!"l{j}"⟩ e (build ((if plus then x+y else x-y)::env) (j+1) xs)
def program (ops : List (Nat × Nat × Bool)) : Program := ⟨[],[⟨"main",1,.plain (build [1] 0 ops)⟩],0⟩
def cases : List (Nat × Pair × List (Nat × Nat × Bool)) := [
  (1,⟨2,0⟩,[]),
  (2,⟨27,2⟩,[(1,1,true)]),
  (3,⟨57,4⟩,[(1,1,true),(1,2,true)]),
  (4,⟨58,5⟩,[(1,1,true),(2,2,true)]),
  (5,⟨88,7⟩,[(1,1,true),(1,2,true),(2,3,true)]),
  (7,⟨123,10⟩,[(1,1,true),(2,2,true),(1,2,true),(4,3,true)]),
  (8,⟨98,9⟩,[(1,1,true),(2,2,true),(4,4,true)]),
  (11,⟨163,14⟩,[(1,1,true),(2,2,true),(1,2,true),(4,3,true),(4,7,true)]),
  (13,⟨162,14⟩,[(1,1,true),(1,2,true),(3,3,true),(1,6,true),(6,7,true)]),
  (15,⟨171,15⟩,[(1,1,true),(1,2,true),(3,3,true),(6,6,true),(3,12,true)]),
  (16,⟨143,14⟩,[(1,1,true),(2,2,true),(4,4,true),(8,8,true)]),
  (17,⟨181,18⟩,[(1,1,true),(2,2,true),(4,4,true),(1,8,true),(8,9,true)]),
  (31,⟨237,23⟩,[(1,1,true),(2,2,true),(4,4,true),(8,8,true),(16,1,false),(16,15,true)]),
  (32,⟨193,20⟩,[(1,1,true),(2,2,true),(4,4,true),(8,8,true),(16,16,true)]),
  (47,⟨268,27⟩,[(1,1,true),(1,2,true),(3,3,true),(6,6,true),(12,12,true),(24,1,false),(24,23,true)]),
  (60,⟨266,26⟩,[(1,1,true),(1,2,true),(3,3,true),(6,6,true),(3,12,true),(15,15,true),(30,30,true)]),
  (63,⟨296,31⟩,[(1,1,true),(2,2,true),(4,4,true),(8,8,true),(16,16,true),(32,1,false),(32,31,true)]),
  (127,⟨360,40⟩,[(1,1,true),(2,2,true),(4,4,true),(8,8,true),(16,16,true),(32,32,true),(64,1,false),(64,63,true)]),
  (191,⟨395,44⟩,[(1,1,true),(1,2,true),(3,3,true),(6,6,true),(12,12,true),(24,24,true),(48,48,true),(96,1,false),(96,95,true)]),
  (382,⟨464,53⟩,[(1,1,true),(1,2,true),(3,3,true),(6,6,true),(12,12,true),(24,24,true),(48,48,true),(96,1,false),(96,95,true),(191,191,true)])
]
def check (row : Nat × Pair × List (Nat × Nat × Bool)) : Bool :=
 let (n,p,ops) := row
 let P := program ops
 P.enters none (.nat 1) && match runFor P none 10000 (start (.nat 1) p) with
 | some o => match o.result with | .returned (.nat v) => v == n && decide (total o.trace = p) | _ => false
 | none => false
def checkLow (row : Nat × Pair × List (Nat × Nat × Bool)) : Bool :=
 let (_,p,ops) := row
 match runFor (program ops) none 10000 (start (.nat 1) ⟨p.W,p.C-1⟩) with
 | some o => match o.result with | .cut _ => true | _ => false
 | none => false
#eval cases.map fun r => (r.1,r.2.1,check r)
#eval (cases.drop 1 |>.take 16).map fun r => (r.1, checkLow r)
theorem allMatched : cases.all check = true := by decide
theorem lowMatched : ((cases.drop 1).take 16).all checkLow = true := by decide
#print axioms allMatched
#print axioms lowMatched
end LoomE3.WeightedTrials531
