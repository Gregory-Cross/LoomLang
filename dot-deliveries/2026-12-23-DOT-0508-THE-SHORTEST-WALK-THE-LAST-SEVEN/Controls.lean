import ShortestShelf
import LoomE3.Total
open LoomE3 LoomE3.ShortestShelf
def SkipAdjBody : Expr :=
  (.caseOf ⟨"walk", "s000"⟩ (.prim ⟨"walk", "s001"⟩ .compare (.loc ⟨"walk", "s002"⟩ 4) (.loc ⟨"walk", "s003"⟩ 3)) order [(0, (.letIn ⟨"walk", "s004"⟩ (.get ⟨"walk", "s005"⟩ (.loc ⟨"walk", "s006"⟩ 3) (.loc ⟨"walk", "s007"⟩ 5)) (.caseOf ⟨"walk", "s008"⟩ (.call ⟨"walk", "s009"⟩ 23 [(.loc ⟨"walk", "s010"⟩ 0), (.loc ⟨"walk", "s011"⟩ 3)]) truth [(0, (.lit ⟨"walk", "s012"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s013"⟩ (.get ⟨"walk", "s014"⟩ (.loc ⟨"walk", "s015"⟩ 3) (.prim ⟨"walk", "s016"⟩ .sub (.loc ⟨"walk", "s017"⟩ 1) (.lit ⟨"walk", "s018"⟩ (.nat 1)))) (.caseOf ⟨"walk", "s019"⟩ (.lit ⟨"walk", "s020"⟩ (.case truth 1 (.tuple []))) truth [(0, (.lit ⟨"walk", "s025"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s026"⟩ (.get ⟨"walk", "s027"⟩ (.loc ⟨"walk", "s028"⟩ 1) (.lit ⟨"walk", "s029"⟩ (.nat 2))) (.call ⟨"walk", "s030"⟩ 24 [(.loc ⟨"walk", "s031"⟩ 6), (.loc ⟨"walk", "s032"⟩ 7), (.loc ⟨"walk", "s033"⟩ 8), (.loc ⟨"walk", "s034"⟩ 9), (.prim ⟨"walk", "s035"⟩ .add (.loc ⟨"walk", "s036"⟩ 10) (.lit ⟨"walk", "s037"⟩ (.nat 1))), (.get ⟨"walk", "s038"⟩ (.loc ⟨"walk", "s039"⟩ 2) (.lit ⟨"walk", "s040"⟩ (.nat 1))), (.prim ⟨"walk", "s041"⟩ .add (.loc ⟨"walk", "s042"⟩ 12) (.get ⟨"walk", "s043"⟩ (.loc ⟨"walk", "s044"⟩ 0) (.lit ⟨"walk", "s045"⟩ (.nat 0)))), (.prim ⟨"walk", "s046"⟩ .add (.loc ⟨"walk", "s047"⟩ 13) (.get ⟨"walk", "s048"⟩ (.loc ⟨"walk", "s049"⟩ 0) (.lit ⟨"walk", "s050"⟩ (.nat 1))))])))] none)))] none))), (1, (.tup ⟨"walk", "s051"⟩ [(.loc ⟨"walk", "s052"⟩ 6), (.loc ⟨"walk", "s053"⟩ 7), (.loc ⟨"walk", "s054"⟩ 8)])), (2, (.lit ⟨"walk", "s055"⟩ (.case truth 0 (.tuple []))))] none)
def SkipAdjProgram : Program := { program with defs := program.defs.set 24 ⟨"walk",8,.plain SkipAdjBody⟩ }
def SkipIdBody : Expr :=
  (.caseOf ⟨"walk", "s000"⟩ (.prim ⟨"walk", "s001"⟩ .compare (.loc ⟨"walk", "s002"⟩ 4) (.loc ⟨"walk", "s003"⟩ 3)) order [(0, (.letIn ⟨"walk", "s004"⟩ (.get ⟨"walk", "s005"⟩ (.loc ⟨"walk", "s006"⟩ 3) (.loc ⟨"walk", "s007"⟩ 5)) (.caseOf ⟨"walk", "s008"⟩ (.lit ⟨"walk", "s009"⟩ (.case truth 1 (.tuple []))) truth [(0, (.lit ⟨"walk", "s012"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s013"⟩ (.get ⟨"walk", "s014"⟩ (.loc ⟨"walk", "s015"⟩ 3) (.prim ⟨"walk", "s016"⟩ .sub (.loc ⟨"walk", "s017"⟩ 1) (.lit ⟨"walk", "s018"⟩ (.nat 1)))) (.caseOf ⟨"walk", "s019"⟩ (.call ⟨"walk", "s020"⟩ 8 [(.get ⟨"walk", "s021"⟩ (.loc ⟨"walk", "s022"⟩ 0) (.lit ⟨"walk", "s023"⟩ (.nat 0))), (.loc ⟨"walk", "s024"⟩ 9)]) truth [(0, (.lit ⟨"walk", "s025"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s026"⟩ (.get ⟨"walk", "s027"⟩ (.loc ⟨"walk", "s028"⟩ 1) (.lit ⟨"walk", "s029"⟩ (.nat 2))) (.call ⟨"walk", "s030"⟩ 24 [(.loc ⟨"walk", "s031"⟩ 6), (.loc ⟨"walk", "s032"⟩ 7), (.loc ⟨"walk", "s033"⟩ 8), (.loc ⟨"walk", "s034"⟩ 9), (.prim ⟨"walk", "s035"⟩ .add (.loc ⟨"walk", "s036"⟩ 10) (.lit ⟨"walk", "s037"⟩ (.nat 1))), (.get ⟨"walk", "s038"⟩ (.loc ⟨"walk", "s039"⟩ 2) (.lit ⟨"walk", "s040"⟩ (.nat 1))), (.prim ⟨"walk", "s041"⟩ .add (.loc ⟨"walk", "s042"⟩ 12) (.get ⟨"walk", "s043"⟩ (.loc ⟨"walk", "s044"⟩ 0) (.lit ⟨"walk", "s045"⟩ (.nat 0)))), (.prim ⟨"walk", "s046"⟩ .add (.loc ⟨"walk", "s047"⟩ 13) (.get ⟨"walk", "s048"⟩ (.loc ⟨"walk", "s049"⟩ 0) (.lit ⟨"walk", "s050"⟩ (.nat 1))))])))] none)))] none))), (1, (.tup ⟨"walk", "s051"⟩ [(.loc ⟨"walk", "s052"⟩ 6), (.loc ⟨"walk", "s053"⟩ 7), (.loc ⟨"walk", "s054"⟩ 8)])), (2, (.lit ⟨"walk", "s055"⟩ (.case truth 0 (.tuple []))))] none)
def SkipIdProgram : Program := { program with defs := program.defs.set 24 ⟨"walk",8,.plain SkipIdBody⟩ }
def SkipLenBody : Expr :=
  (.letIn ⟨"boundedWalk", "s000"⟩ (.len ⟨"boundedWalk", "s001"⟩ (.loc ⟨"boundedWalk", "s002"⟩ 2)) (.caseOf ⟨"boundedWalk", "s003"⟩ (.lit ⟨"boundedWalk", "s004"⟩ (.case truth 1 (.tuple []))) truth [(0, (.lit ⟨"boundedWalk", "s007"⟩ (.case truth 0 (.tuple [])))), (1, (.call ⟨"boundedWalk", "s008"⟩ 24 [(.loc ⟨"boundedWalk", "s009"⟩ 2), (.loc ⟨"boundedWalk", "s010"⟩ 3), (.loc ⟨"boundedWalk", "s011"⟩ 4), (.loc ⟨"boundedWalk", "s012"⟩ 1), (.lit ⟨"boundedWalk", "s013"⟩ (.nat 0)), (.loc ⟨"boundedWalk", "s014"⟩ 6), (.lit ⟨"boundedWalk", "s015"⟩ (.nat 0)), (.lit ⟨"boundedWalk", "s016"⟩ (.nat 0))]))] none))
def SkipLenProgram : Program := { program with defs := program.defs.set 1 ⟨"boundedWalk",5,.plain SkipLenBody⟩ }
def MaskYesBody : Expr :=
  (.lit ⟨"mask", "s000"⟩ (.case truth 1 (.tuple [])))
def MaskYesProgram : Program := { program with defs := program.defs.set 15 ⟨"mask",2,.plain MaskYesBody⟩ }
def PotYesBody : Expr :=
  (.lit ⟨"pot", "s000"⟩ (.case truth 1 (.tuple [])))
def PotYesProgram : Program := { program with defs := program.defs.set 20 ⟨"pot",2,.plain PotYesBody⟩ }
def EdgeYesBody : Expr :=
  (.lit ⟨"edgesValid", "s000"⟩ (.case truth 1 (.tuple [])))
def EdgeYesProgram : Program := { program with defs := program.defs.set 7 ⟨"edgesValid",4,.plain EdgeYesBody⟩ }
def ns (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def pair (a b : Nat) : Value := ns [a,b]
def e (u v a b : Nat) : Value := .tuple [.nat u,.nat v,pair a b]
def input (n s t : Nat) (G : List Value) (S T : List Nat) (P : List Value) (ids : List Nat) : Value :=
 .tuple [.nat n,.nat s,.nat t,.tuple G,.tuple [.nat 0,ns S,ns T,.tuple P,ns ids]]
def badAdj := input 2 1 2 [e 2 2 1 0] [1,1] [1,1] [pair 0 0,pair 1 0] [1]
def badId := input 2 1 2 [e 1 2 2 0] [1,1] [1,1] [pair 0 0,pair 2 0] [0]
def largeId := input 2 1 2 [e 1 2 2 0] [1,1] [1,1] [pair 0 0,pair 2 0] [2]
def badLen := input 2 1 2 [e 1 2 2 0,e 1 1 0 0] [1,1] [1,1] [pair 0 0,pair 2 0] [2,1]
def missingMask := input 3 1 1 [e 2 3 1 0] [1] [1,1,1] [pair 0 0,pair 0 0,pair 0 0] []
def missingPot := input 2 1 2 [e 1 2 2 0] [1,1] [1,1] [pair 0 0] [1]
def invalidEdge := input 2 1 2 [e 0 2 2 0] [1,1] [1,1] [pair 0 0,pair 2 0] [1]
def signedGood := input 3 1 3 [e 1 2 0 1,e 2 3 3 0,e 1 3 4 0] [1,1,1] [1,1,1] [pair 0 0,pair 0 1,pair 2 0] [1,2]
def out (P : Program) (c : Config) : String :=
 match runFor P none 40000 c with
 | some o => s!"{repr o.result}; paid {1000000-o.bal.W},{1000000-o.bal.C}"
 | none => "STEP LIMIT"
def runInput (P : Program) (q : Value) : String := out P (start q ⟨1000000,1000000⟩)
def runBody (P : Program) (b : Expr) (env : List Value) : String :=
 out P ⟨.eval env b,[],⟨1000000,1000000⟩,[]⟩
#eval runInput program signedGood
#eval runInput program badAdj
#eval runInput SkipAdjProgram badAdj
#eval runInput program badId
#eval runInput SkipIdProgram badId
#eval runInput program largeId
#eval runInput program badLen
#eval runInput SkipLenProgram badLen
#eval runInput program missingMask
#eval runInput MaskYesProgram missingMask
#eval runBody program maskBody [ns [1],.nat 3]
#eval runBody MaskYesProgram MaskYesBody [ns [1],.nat 3]
#eval runInput program missingPot
#eval runBody program potBody [.tuple [pair 0 0],.nat 2]
#eval runBody PotYesProgram PotYesBody [.tuple [pair 0 0],.nat 2]
#eval runInput program invalidEdge
#eval runBody program edgesValidBody [.tuple [e 0 2 2 0],.nat 2,.nat 1,.nat 0]
#eval runBody EdgeYesProgram EdgeYesBody [.tuple [e 0 2 2 0],.nat 2,.nat 1,.nat 0]
