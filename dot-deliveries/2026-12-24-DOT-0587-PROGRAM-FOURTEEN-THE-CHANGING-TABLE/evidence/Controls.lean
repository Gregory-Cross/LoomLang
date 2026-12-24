import Shelf.Table.General
namespace LoomE3.TableShelf
open LoomE3 Table14
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000
def page1 := input 1 [([1],7), ([3],5), ([1],9)] [[1], [3], [0]]
def pagePrice1 := totalPrice 1 [([1],7), ([3],5), ([1],9)] [[1], [3], [0]]
def page2 := input 2 [([0, 3],78), ([1, 3],34), ([2, 0],37), ([0, 2],84), ([3, 2],38), ([3, 2],87), ([3, 0],50), ([0, 3],33), ([1, 3],40), ([2, 3],33), ([2, 3],80), ([1, 0],20), ([2, 0],21), ([0, 0],83), ([0, 2],15), ([2, 2],3)] [[0, 2], [2, 0], [1, 2], [3, 0], [3, 0], [3, 2], [0, 3], [0, 3], [2, 3], [1, 1], [0, 3], [3, 3], [1, 2], [2, 0], [3, 2], [1, 2]]
def pagePrice2 := totalPrice 2 [([0, 3],78), ([1, 3],34), ([2, 0],37), ([0, 2],84), ([3, 2],38), ([3, 2],87), ([3, 0],50), ([0, 3],33), ([1, 3],40), ([2, 3],33), ([2, 3],80), ([1, 0],20), ([2, 0],21), ([0, 0],83), ([0, 2],15), ([2, 2],3)] [[0, 2], [2, 0], [1, 2], [3, 0], [3, 0], [3, 2], [0, 3], [0, 3], [2, 3], [1, 1], [0, 3], [3, 3], [1, 2], [2, 0], [3, 2], [1, 2]]
-- Raw scope controls; some Value.none is a returned value, not Option.none.
def shortTree := Value.tuple [leaf (.nat 9)]
def overTree := Value.tuple [leaf (.nat 1),leaf (.nat 2),leaf (.nat 3),leaf (.nat 4),leaf (.nat 99)]
example : rawRead shortTree (way 1 (way 0 .empty))=some (.nat 9) := rfl
example : rawChange shortTree (way 1 (way 0 .empty)) (.nat 7) =
    some (.tuple [leaf (.nat 7),.none,.none,.none]) := rfl
example : rawRead shortTree (way 2 (way 0 .empty))=none := rfl
example : rawChange overTree (way 1 (way 0 .empty)) (.nat 8) =
    some (.tuple [leaf (.nat 8),leaf (.nat 2),leaf (.nat 3),leaf (.nat 4)]) := rfl
example : rawRead overTree (way 0 .empty)=none := rfl
example : rawMain (.tuple [.empty,cell 0 .empty,cell 0 .empty])=some (.nat 0) := rfl
def wrongRead : Value := .tuple [.nat 0,encChanges [([],.empty)],encPlaces [[]]]
example : rawMain wrongRead=some .none := rfl
def shortWay := input 1 [([],7)] []
example : rawMain shortWay=none := rfl
def depth0 := input 0 [([],7),([],9)] [[],[]]
def depth2 := input 2 [([0,1],7),([0,3],9),([3,1],12),([0,1],8)] [[0,1],[0,3],[3,1],[0,0]]
def blank := input 3 [] [[0,1,2],[3,3,3]]
def cases : List (String × Value × Option Nat × Option Pair) :=
  [("page1",page1,some 14,some ⟨478,43⟩),("page2",page2,some 510,some ⟨3174,339⟩),
    ("depth0",depth0,some 18,some (totalPrice 0 [([],7),([],9)] [[],[]])),
    ("depth2",depth2,some 29,some (totalPrice 2 [([0,1],7),([0,3],9),([3,1],12),([0,1],8)] [[0,1],[0,3],[3,1],[0,0]])),
    ("blank",blank,some 0,some (totalPrice 3 [] [[0,1,2],[3,3,3]])),
    ("badDepthEmpty",.tuple [.empty,cell 0 .empty,cell 0 .empty],some 0,none),
    ("badKey",shortWay,none,none),("wrongRead",wrongRead,none,none)]
def showEnd : End → String
  | .returned (.nat n)=>s!"nat {n}"
  | .returned _=>"other value"
  | .failed f _=>s!"failed {f}"
  | .cut _=>"cut"
  | .interrupted _ _=>"interrupt"
  | .malformed=>"malformed"
def check : IO Unit := do
 for (name,x,result,price) in cases do
  let r := runFor program none 100000 (start x ⟨100000,100000⟩)
  match r with
  | none=>IO.println s!"{name}: NOT RUN TO COMPLETION"
  | some o=>
    let got := match o.result with | .returned (.nat n)=>some n | _=>none
    let endok:=if name=="badKey" then match o.result with | .failed _ _=>true | _=>false
      else if name=="wrongRead" then match o.result with | .returned (.case c 0 (.tuple []))=>c==⟨"option",2⟩ | _=>false
      else got==result
    let pok:=match price with | some p=>total o.trace==p | none=>true
    IO.println s!"{name}: {if endok && pok then "MATCH" else "DIFF"} {showEnd o.result}; total {repr (total o.trace)}; events={o.trace.length}"
def threshold : IO Unit := do
 for (name,x,W,C) in [("page1",page1,478,43),("page2",page2,3174,339)] do
  for (label,p,ok) in [("exact",⟨W,C⟩,true),("W-1",⟨W-1,C⟩,false),("C-1",⟨W,C-1⟩,false)] do
   match runFor program none 100000 (start x p) with
   | none=>IO.println s!"{name}/{label}: NOT RUN TO COMPLETION"
   | some o=>
     let got:=if ok then match o.result with | .returned (.nat _)=>true | _=>false
       else match o.result with | .cut _=>true | _=>false
     IO.println s!"{name}/{label}: {if got then "MATCH" else "DIFF"} {showEnd o.result}; paid {repr (total o.trace)}"
#eval pagePrice1
#eval pagePrice2
#eval check
#eval threshold
end LoomE3.TableShelf
