import Shelf.Poly.Certificates
open LoomE3
namespace PolyRunControls

def z (i : Int) : Value := match i with
  | .ofNat n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .negSucc n => .case ⟨"zrow",2⟩ 1 (.nat n)
def ll : List Value → Value
  | [] => .empty
  | a::as => .tuple [a,ll as]
def poly (f : List Int) : Value := ll (f.map z)
def residue (f : List Nat) : Value := ll (f.map Value.nat)
def row (p : Nat) (fs : List (List Nat)) : Value := .tuple [.nat p,ll (fs.map residue)]
def eis (f : List Int) (p s : Nat) : Value :=
  .tuple [poly f,.case ⟨"claim",3⟩ 1 (.tuple [.nat p,.nat s])]
def md (f : List Int) (rs : List Value) : Value :=
  .tuple [poly f,.case ⟨"claim",3⟩ 2 (ll rs)]
def quartet : List Int := [1,0,-7,3,1]
def row2 := row 2 [[1,1],[1,1,0,1]]
def row3 := row 3 [[1,0,1],[1,0,1]]
def controls : List (String × Value × Nat) :=
  [("Eisenstein",eis [2,0,1] 2 0,1),
   ("quartic",md quartet [row2,row3],2),
   ("linear",md [0,1] [row 2 [[0,1]]],2),
   ("shifted",eis [1,1,1] 3 1,1),
   ("constant",eis [1] 2 0,0),
   ("nonmonic",eis [2,2] 2 0,0),
   ("trailing-zero",eis [2,1,0] 2 0,0),
   ("fault-p",eis [2,0,1] 4 0,0),
   ("fault-shift",eis [2,0,1] 2 2,0),
   ("fault-p2-divides",eis [4,0,1] 2 0,0),
   ("fault-product",md quartet [row 2 [[0,1],[1,1,0,1]],row3],0),
   ("fault-reducible-factor",md [1,0,1] [row 2 [[1,0,1]]],0),
   ("fault-allallow-degree1",md [1,2,1] [row 2 [[1,1],[1,1]]],0)]

def category : End → Option Nat
  | .returned (.nat 0) => some 0
  | .returned (.case c j (.tuple [])) =>
    if c = ⟨"answer",3⟩ then some j else none
  | _ => none

def checkControls : IO Unit := do
  for (n,x,want) in controls do
    match runFor Generated.program none 100000 (start x ⟨1000000,1000000⟩) with
    | none => IO.println s!"{n}: NOT RUN TO COMPLETION (100000-step bound)"
    | some o =>
      let got := category o.result
      IO.println s!"{n}: {if got == some want then "MATCH" else "DIFF"} result={repr got} paid={repr (total o.trace)} events={o.trace.length}"
end PolyRunControls
#eval PolyRunControls.checkControls
open PolyRunControls in
def thresholds : IO Unit := do
  for (name,x,j,w,c) in [("Eisenstein",eis [2,0,1] 2 0,1,2897,234),("quartic",md quartet [row2,row3],2,54074,4657)] do
    for (label,g,yes) in [("exact",⟨w,c⟩,true),("W-1",⟨w-1,c⟩,false),("C-1",⟨w,c-1⟩,false)] do
      let o := runFor Generated.program none 100000 (start x g)
      match o with
      | none => IO.println s!"{name}/{label}: NOT RUN TO COMPLETION"
      | some o =>
        let ok := if yes then category o.result == some j else match o.result with
          | .cut _ => true
          | _ => false
        IO.println s!"{name}/{label}: {if ok then "MATCH" else "DIFF"} paid={repr (total o.trace)} balance={repr o.bal}"
#eval thresholds
