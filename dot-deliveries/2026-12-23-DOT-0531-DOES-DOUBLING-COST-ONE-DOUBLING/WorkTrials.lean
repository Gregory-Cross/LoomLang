import LoomE3.Rules
namespace LoomE3.WorkTrials531
def mkTuple (j : Nat) : Expr :=
 .tup ⟨"main","tuple"⟩ ((List.range j).map (fun i => .loc ⟨"main",s!"read{i}"⟩ 0))
def body (j : Nat) (double : Bool) : Expr :=
 let e := .len ⟨"main","length"⟩ (mkTuple j)
 if double then .letIn ⟨"main","bind"⟩ e (.prim ⟨"main","add"⟩ .add (.loc ⟨"main","left"⟩ 0) (.loc ⟨"main","right"⟩ 0))
 else e
def program (j : Nat) (double : Bool) : Program := ⟨[],[⟨"main",1,.plain (body j double)⟩],0⟩
def price (j : Nat) (double : Bool) : Pair :=
 let p : Pair := ⟨3*j+bits j+3,j+1+bits j⟩
 if double then p + ⟨(addQuote j j).work+2,bits (j+j)⟩ else p
def check (j : Nat) (double : Bool) : Bool :=
 let p := price j double
 let P := program j double
 P.enters none (.nat 1) && match runFor P none 10000 (start (.nat 1) p) with
 | some o => match o.result with | .returned (.nat x) => x == (if double then j+j else j) && decide (total o.trace=p) | _ => false
 | none => false
def js := [17,18,19,20,21,22,23,24,25,26,27,28,29,31,32,33]
#eval js.map fun j => (j,price j false,check j false,price j true,check j true)
theorem controls : js.all (fun j => check j false && check j true) = true := by decide
#print axioms controls
end LoomE3.WorkTrials531
