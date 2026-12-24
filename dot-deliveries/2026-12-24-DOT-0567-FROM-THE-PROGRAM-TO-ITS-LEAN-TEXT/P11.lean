import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- branchLoop(B, O, n, bn, i)

def «body_branchLoop» : Expr :=
  (.caseOf ⟨"branchLoop", "s000"⟩ (.prim ⟨"branchLoop", "s001"⟩ .compare (.loc ⟨"branchLoop", "s002"⟩ 4) (.loc ⟨"branchLoop", "s003"⟩ 3)) ⟨"order", 3⟩ [(0, (.letIn ⟨"branchLoop", "s004"⟩ (.get ⟨"branchLoop", "s005"⟩ (.loc ⟨"branchLoop", "s006"⟩ 1) (.loc ⟨"branchLoop", "s007"⟩ 5)) (.caseOf ⟨"branchLoop", "s008"⟩ (.call ⟨"branchLoop", "s009"⟩ 21 [(.loc ⟨"branchLoop", "s010"⟩ 0), (.loc ⟨"branchLoop", "s011"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"branchLoop", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"branchLoop", "s013"⟩ (.get ⟨"branchLoop", "s014"⟩ (.loc ⟨"branchLoop", "s015"⟩ 4) (.loc ⟨"branchLoop", "s016"⟩ 1)) (.caseOf ⟨"branchLoop", "s017"⟩ (.call ⟨"branchLoop", "s018"⟩ 9 [(.get ⟨"branchLoop", "s019"⟩ (.loc ⟨"branchLoop", "s020"⟩ 0) (.lit ⟨"branchLoop", "s021"⟩ (.nat 0))), (.lit ⟨"branchLoop", "s022"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"branchLoop", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"branchLoop", "s024"⟩ (.call ⟨"branchLoop", "s025"⟩ 9 [(.get ⟨"branchLoop", "s026"⟩ (.loc ⟨"branchLoop", "s027"⟩ 1) (.lit ⟨"branchLoop", "s028"⟩ (.nat 1))), (.loc ⟨"branchLoop", "s029"⟩ 9)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"branchLoop", "s030"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"branchLoop", "s031"⟩ 0 [(.loc ⟨"branchLoop", "s032"⟩ 6), (.loc ⟨"branchLoop", "s033"⟩ 7), (.loc ⟨"branchLoop", "s034"⟩ 8), (.loc ⟨"branchLoop", "s035"⟩ 9), (.prim ⟨"branchLoop", "s036"⟩ .add (.loc ⟨"branchLoop", "s037"⟩ 10) (.lit ⟨"branchLoop", "s038"⟩ (.nat 1)))]))] none))] none)))] none))), (1, (.lit ⟨"branchLoop", "s039"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"branchLoop", "s040"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_branchLoop» : Def := ⟨"branchLoop", 5, .plain «body_branchLoop»⟩

-- check(input)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "s000"⟩ (.call ⟨"check", "s001"⟩ 9 [(.len ⟨"check", "s002"⟩ (.loc ⟨"check", "s003"⟩ 0)), (.lit ⟨"check", "s004"⟩ (.nat 4))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s006"⟩ (.get ⟨"check", "s007"⟩ (.loc ⟨"check", "s008"⟩ 1) (.lit ⟨"check", "s009"⟩ (.nat 0))) (.letIn ⟨"check", "s010"⟩ (.get ⟨"check", "s011"⟩ (.loc ⟨"check", "s012"⟩ 2) (.lit ⟨"check", "s013"⟩ (.nat 1))) (.letIn ⟨"check", "s014"⟩ (.get ⟨"check", "s015"⟩ (.loc ⟨"check", "s016"⟩ 3) (.lit ⟨"check", "s017"⟩ (.nat 2))) (.letIn ⟨"check", "s018"⟩ (.get ⟨"check", "s019"⟩ (.loc ⟨"check", "s020"⟩ 4) (.lit ⟨"check", "s021"⟩ (.nat 3))) (.letIn ⟨"check", "s022"⟩ (.len ⟨"check", "s023"⟩ (.loc ⟨"check", "s024"⟩ 2)) (.caseOf ⟨"check", "s025"⟩ (.call ⟨"check", "s026"⟩ 22 [(.loc ⟨"check", "s027"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s028"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s029"⟩ (.call ⟨"check", "s030"⟩ 22 [(.loc ⟨"check", "s031"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s033"⟩ (.call ⟨"check", "s034"⟩ 20 [(.loc ⟨"check", "s035"⟩ 4), (.lit ⟨"check", "s036"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s037"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s038"⟩ (.call ⟨"check", "s039"⟩ 8 [(.loc ⟨"check", "s040"⟩ 6), (.loc ⟨"check", "s041"⟩ 7), (.loc ⟨"check", "s042"⟩ 3), (.lit ⟨"check", "s043"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s044"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s045"⟩ (.call ⟨"check", "s046"⟩ 9 [(.loc ⟨"check", "s047"⟩ 6), (.lit ⟨"check", "s048"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"check", "s049"⟩ 24 [(.loc ⟨"check", "s050"⟩ 8), (.loc ⟨"check", "s051"⟩ 9), (.loc ⟨"check", "s052"⟩ 5), (.loc ⟨"check", "s053"⟩ 6), (.loc ⟨"check", "s054"⟩ 7)])), (1, (.call ⟨"check", "s055"⟩ 33 [(.loc ⟨"check", "s056"⟩ 8), (.loc ⟨"check", "s057"⟩ 9), (.loc ⟨"check", "s058"⟩ 5), (.loc ⟨"check", "s059"⟩ 6)]))] none))] none))] none))] none))] none)))))))] none)

def «definition_check» : Def := ⟨"check", 1, .plain «body_check»⟩

-- countE(A, G, m, rt, i, c)

def «body_countE» : Expr :=
  (.caseOf ⟨"countE", "s000"⟩ (.prim ⟨"countE", "s001"⟩ .compare (.loc ⟨"countE", "s002"⟩ 4) (.loc ⟨"countE", "s003"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"countE", "s004"⟩ 2 [(.loc ⟨"countE", "s005"⟩ 1), (.loc ⟨"countE", "s006"⟩ 2), (.loc ⟨"countE", "s007"⟩ 3), (.loc ⟨"countE", "s008"⟩ 4), (.prim ⟨"countE", "s009"⟩ .add (.loc ⟨"countE", "s010"⟩ 5) (.lit ⟨"countE", "s011"⟩ (.nat 1))), (.caseOf ⟨"countE", "s012"⟩ (.call ⟨"countE", "s013"⟩ 9 [(.get ⟨"countE", "s014"⟩ (.get ⟨"countE", "s015"⟩ (.loc ⟨"countE", "s016"⟩ 1) (.get ⟨"countE", "s017"⟩ (.get ⟨"countE", "s018"⟩ (.loc ⟨"countE", "s019"⟩ 2) (.loc ⟨"countE", "s020"⟩ 5)) (.lit ⟨"countE", "s021"⟩ (.nat 0)))) (.lit ⟨"countE", "s022"⟩ (.nat 0))), (.loc ⟨"countE", "s023"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.loc ⟨"countE", "s024"⟩ 7)), (1, (.prim ⟨"countE", "s025"⟩ .add (.loc ⟨"countE", "s026"⟩ 7) (.lit ⟨"countE", "s027"⟩ (.nat 1))))] none)])), (1, (.loc ⟨"countE", "s028"⟩ 6)), (2, (.lit ⟨"countE", "s029"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_countE» : Def := ⟨"countE", 6, .plain «body_countE»⟩

-- countF(A, H, D, nh, rt, i, c)

def «body_countF» : Expr :=
  (.caseOf ⟨"countF", "s000"⟩ (.prim ⟨"countF", "s001"⟩ .compare (.loc ⟨"countF", "s002"⟩ 5) (.loc ⟨"countF", "s003"⟩ 3)) ⟨"order", 3⟩ [(0, (.call ⟨"countF", "s004"⟩ 3 [(.loc ⟨"countF", "s005"⟩ 1), (.loc ⟨"countF", "s006"⟩ 2), (.loc ⟨"countF", "s007"⟩ 3), (.loc ⟨"countF", "s008"⟩ 4), (.loc ⟨"countF", "s009"⟩ 5), (.prim ⟨"countF", "s010"⟩ .add (.loc ⟨"countF", "s011"⟩ 6) (.lit ⟨"countF", "s012"⟩ (.nat 1))), (.caseOf ⟨"countF", "s013"⟩ (.call ⟨"countF", "s014"⟩ 9 [(.get ⟨"countF", "s015"⟩ (.get ⟨"countF", "s016"⟩ (.loc ⟨"countF", "s017"⟩ 1) (.get ⟨"countF", "s018"⟩ (.get ⟨"countF", "s019"⟩ (.loc ⟨"countF", "s020"⟩ 3) (.get ⟨"countF", "s021"⟩ (.get ⟨"countF", "s022"⟩ (.loc ⟨"countF", "s023"⟩ 2) (.loc ⟨"countF", "s024"⟩ 6)) (.lit ⟨"countF", "s025"⟩ (.nat 0)))) (.lit ⟨"countF", "s026"⟩ (.nat 0)))) (.lit ⟨"countF", "s027"⟩ (.nat 0))), (.loc ⟨"countF", "s028"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.loc ⟨"countF", "s029"⟩ 8)), (1, (.prim ⟨"countF", "s030"⟩ .add (.loc ⟨"countF", "s031"⟩ 8) (.lit ⟨"countF", "s032"⟩ (.nat 1))))] none)])), (1, (.loc ⟨"countF", "s033"⟩ 7)), (2, (.lit ⟨"countF", "s034"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_countF» : Def := ⟨"countF", 7, .plain «body_countF»⟩

-- countV(A, n, rt, i, c)

def «body_countV» : Expr :=
  (.caseOf ⟨"countV", "s000"⟩ (.prim ⟨"countV", "s001"⟩ .compare (.loc ⟨"countV", "s002"⟩ 3) (.loc ⟨"countV", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.call ⟨"countV", "s004"⟩ 4 [(.loc ⟨"countV", "s005"⟩ 1), (.loc ⟨"countV", "s006"⟩ 2), (.loc ⟨"countV", "s007"⟩ 3), (.prim ⟨"countV", "s008"⟩ .add (.loc ⟨"countV", "s009"⟩ 4) (.lit ⟨"countV", "s010"⟩ (.nat 1))), (.caseOf ⟨"countV", "s011"⟩ (.call ⟨"countV", "s012"⟩ 9 [(.get ⟨"countV", "s013"⟩ (.get ⟨"countV", "s014"⟩ (.loc ⟨"countV", "s015"⟩ 1) (.loc ⟨"countV", "s016"⟩ 4)) (.lit ⟨"countV", "s017"⟩ (.nat 0))), (.loc ⟨"countV", "s018"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.loc ⟨"countV", "s019"⟩ 6)), (1, (.prim ⟨"countV", "s020"⟩ .add (.loc ⟨"countV", "s021"⟩ 6) (.lit ⟨"countV", "s022"⟩ (.nat 1))))] none)])), (1, (.loc ⟨"countV", "s023"⟩ 5)), (2, (.lit ⟨"countV", "s024"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_countV» : Def := ⟨"countV", 5, .plain «body_countV»⟩

-- dartMeta(D, R, H, d, u, t)

def «body_dartMeta» : Expr :=
  (.letIn ⟨"dartMeta", "s000"⟩ (.get ⟨"dartMeta", "s001"⟩ (.loc ⟨"dartMeta", "s002"⟩ 0) (.loc ⟨"dartMeta", "s003"⟩ 3)) (.caseOf ⟨"dartMeta", "s004"⟩ (.call ⟨"dartMeta", "s005"⟩ 9 [(.len ⟨"dartMeta", "s006"⟩ (.loc ⟨"dartMeta", "s007"⟩ 0)), (.lit ⟨"dartMeta", "s008"⟩ (.nat 5))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s009"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dartMeta", "s010"⟩ (.call ⟨"dartMeta", "s011"⟩ 9 [(.get ⟨"dartMeta", "s012"⟩ (.loc ⟨"dartMeta", "s013"⟩ 1) (.lit ⟨"dartMeta", "s014"⟩ (.nat 0))), (.loc ⟨"dartMeta", "s015"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s016"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dartMeta", "s017"⟩ (.call ⟨"dartMeta", "s018"⟩ 9 [(.get ⟨"dartMeta", "s019"⟩ (.loc ⟨"dartMeta", "s020"⟩ 2) (.lit ⟨"dartMeta", "s021"⟩ (.nat 4))), (.loc ⟨"dartMeta", "s022"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"dartMeta", "s024"⟩ (.get ⟨"dartMeta", "s025"⟩ (.loc ⟨"dartMeta", "s026"⟩ 3) (.lit ⟨"dartMeta", "s027"⟩ (.nat 1))) (.letIn ⟨"dartMeta", "s028"⟩ (.get ⟨"dartMeta", "s029"⟩ (.loc ⟨"dartMeta", "s030"⟩ 4) (.lit ⟨"dartMeta", "s031"⟩ (.nat 2))) (.letIn ⟨"dartMeta", "s032"⟩ (.get ⟨"dartMeta", "s033"⟩ (.loc ⟨"dartMeta", "s034"⟩ 5) (.lit ⟨"dartMeta", "s035"⟩ (.nat 3))) (.letIn ⟨"dartMeta", "s036"⟩ (.get ⟨"dartMeta", "s037"⟩ (.loc ⟨"dartMeta", "s038"⟩ 8) (.loc ⟨"dartMeta", "s039"⟩ 11)) (.caseOf ⟨"dartMeta", "s040"⟩ (.call ⟨"dartMeta", "s041"⟩ 21 [(.loc ⟨"dartMeta", "s042"⟩ 3), (.len ⟨"dartMeta", "s043"⟩ (.loc ⟨"dartMeta", "s044"⟩ 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s045"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dartMeta", "s046"⟩ (.call ⟨"dartMeta", "s047"⟩ 9 [(.get ⟨"dartMeta", "s048"⟩ (.loc ⟨"dartMeta", "s049"⟩ 1) (.loc ⟨"dartMeta", "s050"⟩ 4)), (.loc ⟨"dartMeta", "s051"⟩ 12)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s052"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dartMeta", "s053"⟩ (.call ⟨"dartMeta", "s054"⟩ 21 [(.loc ⟨"dartMeta", "s055"⟩ 4), (.len ⟨"dartMeta", "s056"⟩ (.loc ⟨"dartMeta", "s057"⟩ 12))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s058"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"dartMeta", "s059"⟩ (.get ⟨"dartMeta", "s060"⟩ (.loc ⟨"dartMeta", "s061"⟩ 13) (.loc ⟨"dartMeta", "s062"⟩ 5)) (.caseOf ⟨"dartMeta", "s063"⟩ (.call ⟨"dartMeta", "s064"⟩ 21 [(.loc ⟨"dartMeta", "s065"⟩ 5), (.len ⟨"dartMeta", "s066"⟩ (.loc ⟨"dartMeta", "s067"⟩ 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s068"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dartMeta", "s069"⟩ (.call ⟨"dartMeta", "s070"⟩ 9 [(.get ⟨"dartMeta", "s071"⟩ (.loc ⟨"dartMeta", "s072"⟩ 1) (.loc ⟨"dartMeta", "s073"⟩ 6)), (.loc ⟨"dartMeta", "s074"⟩ 16)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dartMeta", "s075"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"dartMeta", "s076"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none)))] none))] none))] none))))))] none))] none))] none))

def «definition_dartMeta» : Def := ⟨"dartMeta", 6, .plain «body_dartMeta»⟩

-- edgeDarts(G, A, D, R, H, m, i)

def «body_edgeDarts» : Expr :=
  (.caseOf ⟨"edgeDarts", "s000"⟩ (.prim ⟨"edgeDarts", "s001"⟩ .compare (.loc ⟨"edgeDarts", "s002"⟩ 6) (.loc ⟨"edgeDarts", "s003"⟩ 5)) ⟨"order", 3⟩ [(0, (.letIn ⟨"edgeDarts", "s004"⟩ (.get ⟨"edgeDarts", "s005"⟩ (.loc ⟨"edgeDarts", "s006"⟩ 1) (.loc ⟨"edgeDarts", "s007"⟩ 7)) (.letIn ⟨"edgeDarts", "s008"⟩ (.get ⟨"edgeDarts", "s009"⟩ (.loc ⟨"edgeDarts", "s010"⟩ 0) (.lit ⟨"edgeDarts", "s011"⟩ (.nat 0))) (.letIn ⟨"edgeDarts", "s012"⟩ (.get ⟨"edgeDarts", "s013"⟩ (.loc ⟨"edgeDarts", "s014"⟩ 1) (.lit ⟨"edgeDarts", "s015"⟩ (.nat 1))) (.letIn ⟨"edgeDarts", "s016"⟩ (.prim ⟨"edgeDarts", "s017"⟩ .add (.loc ⟨"edgeDarts", "s018"⟩ 10) (.loc ⟨"edgeDarts", "s019"⟩ 10)) (.caseOf ⟨"edgeDarts", "s020"⟩ (.call ⟨"edgeDarts", "s021"⟩ 9 [(.get ⟨"edgeDarts", "s022"⟩ (.get ⟨"edgeDarts", "s023"⟩ (.loc ⟨"edgeDarts", "s024"⟩ 6) (.loc ⟨"edgeDarts", "s025"⟩ 2)) (.lit ⟨"edgeDarts", "s026"⟩ (.nat 0))), (.get ⟨"edgeDarts", "s027"⟩ (.get ⟨"edgeDarts", "s028"⟩ (.loc ⟨"edgeDarts", "s029"⟩ 6) (.loc ⟨"edgeDarts", "s030"⟩ 1)) (.lit ⟨"edgeDarts", "s031"⟩ (.nat 0)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeDarts", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeDarts", "s033"⟩ (.call ⟨"edgeDarts", "s034"⟩ 5 [(.loc ⟨"edgeDarts", "s035"⟩ 8), (.loc ⟨"edgeDarts", "s036"⟩ 9), (.loc ⟨"edgeDarts", "s037"⟩ 10), (.loc ⟨"edgeDarts", "s038"⟩ 1), (.loc ⟨"edgeDarts", "s039"⟩ 3), (.prim ⟨"edgeDarts", "s040"⟩ .add (.loc ⟨"edgeDarts", "s041"⟩ 1) (.lit ⟨"edgeDarts", "s042"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeDarts", "s043"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeDarts", "s044"⟩ (.call ⟨"edgeDarts", "s045"⟩ 5 [(.loc ⟨"edgeDarts", "s046"⟩ 9), (.loc ⟨"edgeDarts", "s047"⟩ 10), (.loc ⟨"edgeDarts", "s048"⟩ 11), (.prim ⟨"edgeDarts", "s049"⟩ .add (.loc ⟨"edgeDarts", "s050"⟩ 2) (.lit ⟨"edgeDarts", "s051"⟩ (.nat 1))), (.loc ⟨"edgeDarts", "s052"⟩ 3), (.loc ⟨"edgeDarts", "s053"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeDarts", "s054"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"edgeDarts", "s055"⟩ 6 [(.loc ⟨"edgeDarts", "s056"⟩ 8), (.loc ⟨"edgeDarts", "s057"⟩ 9), (.loc ⟨"edgeDarts", "s058"⟩ 10), (.loc ⟨"edgeDarts", "s059"⟩ 11), (.loc ⟨"edgeDarts", "s060"⟩ 12), (.loc ⟨"edgeDarts", "s061"⟩ 13), (.prim ⟨"edgeDarts", "s062"⟩ .add (.loc ⟨"edgeDarts", "s063"⟩ 14) (.lit ⟨"edgeDarts", "s064"⟩ (.nat 1)))]))] none))] none))] none)))))), (1, (.lit ⟨"edgeDarts", "s065"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"edgeDarts", "s066"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_edgeDarts» : Def := ⟨"edgeDarts", 7, .plain «body_edgeDarts»⟩

-- edgeValid(e, n)

def «body_edgeValid» : Expr :=
  (.caseOf ⟨"edgeValid", "s000"⟩ (.call ⟨"edgeValid", "s001"⟩ 9 [(.len ⟨"edgeValid", "s002"⟩ (.loc ⟨"edgeValid", "s003"⟩ 0)), (.lit ⟨"edgeValid", "s004"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeValid", "s006"⟩ (.call ⟨"edgeValid", "s007"⟩ 21 [(.get ⟨"edgeValid", "s008"⟩ (.loc ⟨"edgeValid", "s009"⟩ 1) (.lit ⟨"edgeValid", "s010"⟩ (.nat 0))), (.loc ⟨"edgeValid", "s011"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeValid", "s013"⟩ (.call ⟨"edgeValid", "s014"⟩ 21 [(.get ⟨"edgeValid", "s015"⟩ (.loc ⟨"edgeValid", "s016"⟩ 2) (.lit ⟨"edgeValid", "s017"⟩ (.nat 1))), (.loc ⟨"edgeValid", "s018"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"edgeValid", "s020"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)

def «definition_edgeValid» : Def := ⟨"edgeValid", 2, .plain «body_edgeValid»⟩

-- edgesValid(G, n, m, i)

def «body_edgesValid» : Expr :=
  (.caseOf ⟨"edgesValid", "s000"⟩ (.prim ⟨"edgesValid", "s001"⟩ .compare (.loc ⟨"edgesValid", "s002"⟩ 3) (.loc ⟨"edgesValid", "s003"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"edgesValid", "s004"⟩ (.call ⟨"edgesValid", "s005"⟩ 7 [(.get ⟨"edgesValid", "s006"⟩ (.loc ⟨"edgesValid", "s007"⟩ 1) (.loc ⟨"edgesValid", "s008"⟩ 4)), (.loc ⟨"edgesValid", "s009"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgesValid", "s010"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"edgesValid", "s011"⟩ 8 [(.loc ⟨"edgesValid", "s012"⟩ 2), (.loc ⟨"edgesValid", "s013"⟩ 3), (.loc ⟨"edgesValid", "s014"⟩ 4), (.prim ⟨"edgesValid", "s015"⟩ .add (.loc ⟨"edgesValid", "s016"⟩ 5) (.lit ⟨"edgesValid", "s017"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"edgesValid", "s018"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"edgesValid", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_edgesValid» : Def := ⟨"edgesValid", 4, .plain «body_edgesValid»⟩

-- eq(a, b)

def «body_eq» : Expr :=
  (.caseOf ⟨"eq", "s000"⟩ (.prim ⟨"eq", "s001"⟩ .compare (.loc ⟨"eq", "s002"⟩ 0) (.loc ⟨"eq", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"eq", "s004"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"eq", "s005"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"eq", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_eq» : Def := ⟨"eq", 2, .plain «body_eq»⟩

-- euler(A, G, H, D, n, m, nh, i)

def «body_euler» : Expr :=
  (.caseOf ⟨"euler", "s000"⟩ (.prim ⟨"euler", "s001"⟩ .compare (.loc ⟨"euler", "s002"⟩ 7) (.loc ⟨"euler", "s003"⟩ 4)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"euler", "s004"⟩ (.caseOf ⟨"euler", "s005"⟩ (.call ⟨"euler", "s006"⟩ 9 [(.get ⟨"euler", "s007"⟩ (.get ⟨"euler", "s008"⟩ (.loc ⟨"euler", "s009"⟩ 1) (.loc ⟨"euler", "s010"⟩ 8)) (.lit ⟨"euler", "s011"⟩ (.nat 0))), (.loc ⟨"euler", "s012"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"euler", "s013"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.call ⟨"euler", "s014"⟩ 11 [(.loc ⟨"euler", "s015"⟩ 2), (.loc ⟨"euler", "s016"⟩ 3), (.loc ⟨"euler", "s017"⟩ 4), (.loc ⟨"euler", "s018"⟩ 5), (.loc ⟨"euler", "s019"⟩ 6), (.loc ⟨"euler", "s020"⟩ 7), (.loc ⟨"euler", "s021"⟩ 8), (.loc ⟨"euler", "s022"⟩ 9)]))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"euler", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"euler", "s024"⟩ 10 [(.loc ⟨"euler", "s025"⟩ 2), (.loc ⟨"euler", "s026"⟩ 3), (.loc ⟨"euler", "s027"⟩ 4), (.loc ⟨"euler", "s028"⟩ 5), (.loc ⟨"euler", "s029"⟩ 6), (.loc ⟨"euler", "s030"⟩ 7), (.loc ⟨"euler", "s031"⟩ 8), (.prim ⟨"euler", "s032"⟩ .add (.loc ⟨"euler", "s033"⟩ 9) (.lit ⟨"euler", "s034"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"euler", "s035"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"euler", "s036"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_euler» : Def := ⟨"euler", 8, .plain «body_euler»⟩

-- eulerRoot(A, G, H, D, n, m, nh, rt)

def «body_eulerRoot» : Expr :=
  (.letIn ⟨"eulerRoot", "s000"⟩ (.call ⟨"eulerRoot", "s001"⟩ 4 [(.loc ⟨"eulerRoot", "s002"⟩ 0), (.loc ⟨"eulerRoot", "s003"⟩ 4), (.loc ⟨"eulerRoot", "s004"⟩ 7), (.lit ⟨"eulerRoot", "s005"⟩ (.nat 0)), (.lit ⟨"eulerRoot", "s006"⟩ (.nat 0))]) (.letIn ⟨"eulerRoot", "s007"⟩ (.call ⟨"eulerRoot", "s008"⟩ 2 [(.loc ⟨"eulerRoot", "s009"⟩ 1), (.loc ⟨"eulerRoot", "s010"⟩ 2), (.loc ⟨"eulerRoot", "s011"⟩ 6), (.loc ⟨"eulerRoot", "s012"⟩ 8), (.lit ⟨"eulerRoot", "s013"⟩ (.nat 0)), (.lit ⟨"eulerRoot", "s014"⟩ (.nat 0))]) (.letIn ⟨"eulerRoot", "s015"⟩ (.call ⟨"eulerRoot", "s016"⟩ 3 [(.loc ⟨"eulerRoot", "s017"⟩ 2), (.loc ⟨"eulerRoot", "s018"⟩ 4), (.loc ⟨"eulerRoot", "s019"⟩ 5), (.loc ⟨"eulerRoot", "s020"⟩ 8), (.loc ⟨"eulerRoot", "s021"⟩ 9), (.lit ⟨"eulerRoot", "s022"⟩ (.nat 0)), (.lit ⟨"eulerRoot", "s023"⟩ (.nat 0))]) (.caseOf ⟨"eulerRoot", "s024"⟩ (.call ⟨"eulerRoot", "s025"⟩ 9 [(.loc ⟨"eulerRoot", "s026"⟩ 1), (.lit ⟨"eulerRoot", "s027"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"eulerRoot", "s028"⟩ 9 [(.prim ⟨"eulerRoot", "s029"⟩ .add (.loc ⟨"eulerRoot", "s030"⟩ 3) (.loc ⟨"eulerRoot", "s031"⟩ 1)), (.prim ⟨"eulerRoot", "s032"⟩ .add (.loc ⟨"eulerRoot", "s033"⟩ 2) (.lit ⟨"eulerRoot", "s034"⟩ (.nat 2)))])), (1, (.caseOf ⟨"eulerRoot", "s035"⟩ (.call ⟨"eulerRoot", "s036"⟩ 9 [(.loc ⟨"eulerRoot", "s037"⟩ 3), (.lit ⟨"eulerRoot", "s038"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"eulerRoot", "s039"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"eulerRoot", "s040"⟩ (.call ⟨"eulerRoot", "s041"⟩ 9 [(.loc ⟨"eulerRoot", "s042"⟩ 2), (.lit ⟨"eulerRoot", "s043"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"eulerRoot", "s044"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"eulerRoot", "s045"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none))))

def «definition_eulerRoot» : Def := ⟨"eulerRoot", 8, .plain «body_eulerRoot»⟩

-- faceNext(R, D, d)

def «body_faceNext» : Expr :=
  (.letIn ⟨"faceNext", "s000"⟩ (.get ⟨"faceNext", "s001"⟩ (.get ⟨"faceNext", "s002"⟩ (.loc ⟨"faceNext", "s003"⟩ 1) (.loc ⟨"faceNext", "s004"⟩ 2)) (.lit ⟨"faceNext", "s005"⟩ (.nat 4))) (.letIn ⟨"faceNext", "s006"⟩ (.get ⟨"faceNext", "s007"⟩ (.loc ⟨"faceNext", "s008"⟩ 2) (.loc ⟨"faceNext", "s009"⟩ 0)) (.letIn ⟨"faceNext", "s010"⟩ (.get ⟨"faceNext", "s011"⟩ (.loc ⟨"faceNext", "s012"⟩ 2) (.get ⟨"faceNext", "s013"⟩ (.loc ⟨"faceNext", "s014"⟩ 0) (.lit ⟨"faceNext", "s015"⟩ (.nat 0)))) (.get ⟨"faceNext", "s016"⟩ (.loc ⟨"faceNext", "s017"⟩ 0) (.call ⟨"faceNext", "s018"⟩ 23 [(.get ⟨"faceNext", "s019"⟩ (.loc ⟨"faceNext", "s020"⟩ 1) (.lit ⟨"faceNext", "s021"⟩ (.nat 1))), (.len ⟨"faceNext", "s022"⟩ (.loc ⟨"faceNext", "s023"⟩ 0))])))))

def «definition_faceNext» : Def := ⟨"faceNext", 3, .plain «body_faceNext»⟩

-- facePositions(H, R, D, nd, h, i, len)

def «body_facePositions» : Expr :=
  (.caseOf ⟨"facePositions", "s000"⟩ (.prim ⟨"facePositions", "s001"⟩ .compare (.loc ⟨"facePositions", "s002"⟩ 5) (.loc ⟨"facePositions", "s003"⟩ 6)) ⟨"order", 3⟩ [(0, (.letIn ⟨"facePositions", "s004"⟩ (.get ⟨"facePositions", "s005"⟩ (.loc ⟨"facePositions", "s006"⟩ 1) (.loc ⟨"facePositions", "s007"⟩ 6)) (.caseOf ⟨"facePositions", "s008"⟩ (.call ⟨"facePositions", "s009"⟩ 21 [(.loc ⟨"facePositions", "s010"⟩ 0), (.loc ⟨"facePositions", "s011"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"facePositions", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"facePositions", "s013"⟩ (.get ⟨"facePositions", "s014"⟩ (.loc ⟨"facePositions", "s015"⟩ 5) (.loc ⟨"facePositions", "s016"⟩ 1)) (.caseOf ⟨"facePositions", "s017"⟩ (.call ⟨"facePositions", "s018"⟩ 9 [(.get ⟨"facePositions", "s019"⟩ (.loc ⟨"facePositions", "s020"⟩ 0) (.lit ⟨"facePositions", "s021"⟩ (.nat 2))), (.loc ⟨"facePositions", "s022"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"facePositions", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"facePositions", "s024"⟩ (.call ⟨"facePositions", "s025"⟩ 9 [(.get ⟨"facePositions", "s026"⟩ (.loc ⟨"facePositions", "s027"⟩ 1) (.lit ⟨"facePositions", "s028"⟩ (.nat 3))), (.loc ⟨"facePositions", "s029"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"facePositions", "s030"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"facePositions", "s031"⟩ (.call ⟨"facePositions", "s032"⟩ 9 [(.call ⟨"facePositions", "s033"⟩ 12 [(.loc ⟨"facePositions", "s034"⟩ 7), (.loc ⟨"facePositions", "s035"⟩ 8), (.loc ⟨"facePositions", "s036"⟩ 4)]), (.get ⟨"facePositions", "s037"⟩ (.loc ⟨"facePositions", "s038"⟩ 6) (.call ⟨"facePositions", "s039"⟩ 23 [(.loc ⟨"facePositions", "s040"⟩ 11), (.loc ⟨"facePositions", "s041"⟩ 12)]))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"facePositions", "s042"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"facePositions", "s043"⟩ 13 [(.loc ⟨"facePositions", "s044"⟩ 7), (.loc ⟨"facePositions", "s045"⟩ 8), (.loc ⟨"facePositions", "s046"⟩ 9), (.loc ⟨"facePositions", "s047"⟩ 10), (.loc ⟨"facePositions", "s048"⟩ 11), (.prim ⟨"facePositions", "s049"⟩ .add (.loc ⟨"facePositions", "s050"⟩ 12) (.lit ⟨"facePositions", "s051"⟩ (.nat 1))), (.loc ⟨"facePositions", "s052"⟩ 13)]))] none))] none))] none)))] none))), (1, (.lit ⟨"facePositions", "s053"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"facePositions", "s054"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_facePositions» : Def := ⟨"facePositions", 7, .plain «body_facePositions»⟩

-- faces(H, R, D, nd, nh, h)

def «body_faces» : Expr :=
  (.caseOf ⟨"faces", "s000"⟩ (.prim ⟨"faces", "s001"⟩ .compare (.loc ⟨"faces", "s002"⟩ 5) (.loc ⟨"faces", "s003"⟩ 4)) ⟨"order", 3⟩ [(0, (.letIn ⟨"faces", "s004"⟩ (.get ⟨"faces", "s005"⟩ (.loc ⟨"faces", "s006"⟩ 1) (.loc ⟨"faces", "s007"⟩ 6)) (.letIn ⟨"faces", "s008"⟩ (.len ⟨"faces", "s009"⟩ (.loc ⟨"faces", "s010"⟩ 0)) (.caseOf ⟨"faces", "s011"⟩ (.call ⟨"faces", "s012"⟩ 21 [(.lit ⟨"faces", "s013"⟩ (.nat 0)), (.loc ⟨"faces", "s014"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"faces", "s015"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"faces", "s016"⟩ (.call ⟨"faces", "s017"⟩ 13 [(.loc ⟨"faces", "s018"⟩ 2), (.loc ⟨"faces", "s019"⟩ 5), (.loc ⟨"faces", "s020"⟩ 6), (.loc ⟨"faces", "s021"⟩ 7), (.loc ⟨"faces", "s022"⟩ 9), (.lit ⟨"faces", "s023"⟩ (.nat 0)), (.loc ⟨"faces", "s024"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"faces", "s025"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"faces", "s026"⟩ 14 [(.loc ⟨"faces", "s027"⟩ 5), (.loc ⟨"faces", "s028"⟩ 6), (.loc ⟨"faces", "s029"⟩ 7), (.loc ⟨"faces", "s030"⟩ 8), (.loc ⟨"faces", "s031"⟩ 9), (.prim ⟨"faces", "s032"⟩ .add (.loc ⟨"faces", "s033"⟩ 10) (.lit ⟨"faces", "s034"⟩ (.nat 1)))]))] none))] none)))), (1, (.lit ⟨"faces", "s035"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"faces", "s036"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_faces» : Def := ⟨"faces", 6, .plain «body_faces»⟩

-- forestLink(A, G, m, u)

def «body_forestLink» : Expr :=
  (.letIn ⟨"forestLink", "s000"⟩ (.get ⟨"forestLink", "s001"⟩ (.loc ⟨"forestLink", "s002"⟩ 0) (.loc ⟨"forestLink", "s003"⟩ 3)) (.letIn ⟨"forestLink", "s004"⟩ (.get ⟨"forestLink", "s005"⟩ (.loc ⟨"forestLink", "s006"⟩ 0) (.lit ⟨"forestLink", "s007"⟩ (.nat 0))) (.letIn ⟨"forestLink", "s008"⟩ (.get ⟨"forestLink", "s009"⟩ (.loc ⟨"forestLink", "s010"⟩ 1) (.lit ⟨"forestLink", "s011"⟩ (.nat 1))) (.letIn ⟨"forestLink", "s012"⟩ (.get ⟨"forestLink", "s013"⟩ (.loc ⟨"forestLink", "s014"⟩ 2) (.lit ⟨"forestLink", "s015"⟩ (.nat 2))) (.caseOf ⟨"forestLink", "s016"⟩ (.call ⟨"forestLink", "s017"⟩ 9 [(.loc ⟨"forestLink", "s018"⟩ 1), (.lit ⟨"forestLink", "s019"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"forestLink", "s020"⟩ (.call ⟨"forestLink", "s021"⟩ 21 [(.loc ⟨"forestLink", "s022"⟩ 1), (.loc ⟨"forestLink", "s023"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestLink", "s024"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"forestLink", "s025"⟩ (.get ⟨"forestLink", "s026"⟩ (.loc ⟨"forestLink", "s027"⟩ 7) (.loc ⟨"forestLink", "s028"⟩ 2)) (.caseOf ⟨"forestLink", "s029"⟩ (.call ⟨"forestLink", "s030"⟩ 9 [(.get ⟨"forestLink", "s031"⟩ (.loc ⟨"forestLink", "s032"⟩ 0) (.lit ⟨"forestLink", "s033"⟩ (.nat 0))), (.loc ⟨"forestLink", "s034"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"forestLink", "s035"⟩ (.call ⟨"forestLink", "s036"⟩ 9 [(.get ⟨"forestLink", "s037"⟩ (.loc ⟨"forestLink", "s038"⟩ 1) (.lit ⟨"forestLink", "s039"⟩ (.nat 1))), (.loc ⟨"forestLink", "s040"⟩ 11)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestLink", "s041"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"forestLink", "s042"⟩ 29 [(.loc ⟨"forestLink", "s043"⟩ 9), (.loc ⟨"forestLink", "s044"⟩ 12), (.loc ⟨"forestLink", "s045"⟩ 7), (.loc ⟨"forestLink", "s046"⟩ 6), (.get ⟨"forestLink", "s047"⟩ (.loc ⟨"forestLink", "s048"⟩ 2) (.lit ⟨"forestLink", "s049"⟩ (.nat 0)))]))] none)), (1, (.call ⟨"forestLink", "s050"⟩ 29 [(.loc ⟨"forestLink", "s051"⟩ 8), (.loc ⟨"forestLink", "s052"⟩ 11), (.loc ⟨"forestLink", "s053"⟩ 6), (.loc ⟨"forestLink", "s054"⟩ 5), (.get ⟨"forestLink", "s055"⟩ (.loc ⟨"forestLink", "s056"⟩ 1) (.lit ⟨"forestLink", "s057"⟩ (.nat 1)))]))] none)))] none)), (1, (.caseOf ⟨"forestLink", "s058"⟩ (.call ⟨"forestLink", "s059"⟩ 9 [(.loc ⟨"forestLink", "s060"⟩ 3), (.loc ⟨"forestLink", "s061"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestLink", "s062"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"forestLink", "s063"⟩ (.call ⟨"forestLink", "s064"⟩ 9 [(.loc ⟨"forestLink", "s065"⟩ 2), (.loc ⟨"forestLink", "s066"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestLink", "s067"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"forestLink", "s068"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)))))

def «definition_forestLink» : Def := ⟨"forestLink", 4, .plain «body_forestLink»⟩

-- forestLinks(A, G, n, m, i)

def «body_forestLinks» : Expr :=
  (.caseOf ⟨"forestLinks", "s000"⟩ (.prim ⟨"forestLinks", "s001"⟩ .compare (.loc ⟨"forestLinks", "s002"⟩ 4) (.loc ⟨"forestLinks", "s003"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"forestLinks", "s004"⟩ (.call ⟨"forestLinks", "s005"⟩ 15 [(.loc ⟨"forestLinks", "s006"⟩ 1), (.loc ⟨"forestLinks", "s007"⟩ 2), (.loc ⟨"forestLinks", "s008"⟩ 4), (.loc ⟨"forestLinks", "s009"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestLinks", "s010"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"forestLinks", "s011"⟩ 16 [(.loc ⟨"forestLinks", "s012"⟩ 2), (.loc ⟨"forestLinks", "s013"⟩ 3), (.loc ⟨"forestLinks", "s014"⟩ 4), (.loc ⟨"forestLinks", "s015"⟩ 5), (.prim ⟨"forestLinks", "s016"⟩ .add (.loc ⟨"forestLinks", "s017"⟩ 6) (.lit ⟨"forestLinks", "s018"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"forestLinks", "s019"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"forestLinks", "s020"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_forestLinks» : Def := ⟨"forestLinks", 5, .plain «body_forestLinks»⟩

-- forestRow(r, n, m)

def «body_forestRow» : Expr :=
  (.caseOf ⟨"forestRow", "s000"⟩ (.call ⟨"forestRow", "s001"⟩ 9 [(.len ⟨"forestRow", "s002"⟩ (.loc ⟨"forestRow", "s003"⟩ 0)), (.lit ⟨"forestRow", "s004"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestRow", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"forestRow", "s006"⟩ (.call ⟨"forestRow", "s007"⟩ 21 [(.get ⟨"forestRow", "s008"⟩ (.loc ⟨"forestRow", "s009"⟩ 1) (.lit ⟨"forestRow", "s010"⟩ (.nat 0))), (.loc ⟨"forestRow", "s011"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestRow", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"forestRow", "s013"⟩ (.call ⟨"forestRow", "s014"⟩ 21 [(.get ⟨"forestRow", "s015"⟩ (.loc ⟨"forestRow", "s016"⟩ 2) (.lit ⟨"forestRow", "s017"⟩ (.nat 1))), (.loc ⟨"forestRow", "s018"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestRow", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"forestRow", "s020"⟩ (.call ⟨"forestRow", "s021"⟩ 20 [(.get ⟨"forestRow", "s022"⟩ (.loc ⟨"forestRow", "s023"⟩ 3) (.lit ⟨"forestRow", "s024"⟩ (.nat 2))), (.loc ⟨"forestRow", "s025"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestRow", "s026"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"forestRow", "s027"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none))] none)

def «definition_forestRow» : Def := ⟨"forestRow", 3, .plain «body_forestRow»⟩

-- forestRows(A, n, m, i)

def «body_forestRows» : Expr :=
  (.caseOf ⟨"forestRows", "s000"⟩ (.prim ⟨"forestRows", "s001"⟩ .compare (.loc ⟨"forestRows", "s002"⟩ 3) (.loc ⟨"forestRows", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"forestRows", "s004"⟩ (.call ⟨"forestRows", "s005"⟩ 17 [(.get ⟨"forestRows", "s006"⟩ (.loc ⟨"forestRows", "s007"⟩ 1) (.loc ⟨"forestRows", "s008"⟩ 4)), (.loc ⟨"forestRows", "s009"⟩ 2), (.loc ⟨"forestRows", "s010"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forestRows", "s011"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"forestRows", "s012"⟩ 18 [(.loc ⟨"forestRows", "s013"⟩ 2), (.loc ⟨"forestRows", "s014"⟩ 3), (.loc ⟨"forestRows", "s015"⟩ 4), (.prim ⟨"forestRows", "s016"⟩ .add (.loc ⟨"forestRows", "s017"⟩ 5) (.lit ⟨"forestRows", "s018"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"forestRows", "s019"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"forestRows", "s020"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_forestRows» : Def := ⟨"forestRows", 4, .plain «body_forestRows»⟩

-- incident(e, u, w)

def «body_incident» : Expr :=
  (.caseOf ⟨"incident", "s000"⟩ (.call ⟨"incident", "s001"⟩ 9 [(.get ⟨"incident", "s002"⟩ (.loc ⟨"incident", "s003"⟩ 0) (.lit ⟨"incident", "s004"⟩ (.nat 0))), (.loc ⟨"incident", "s005"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"incident", "s006"⟩ (.call ⟨"incident", "s007"⟩ 9 [(.get ⟨"incident", "s008"⟩ (.loc ⟨"incident", "s009"⟩ 1) (.lit ⟨"incident", "s010"⟩ (.nat 1))), (.loc ⟨"incident", "s011"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"incident", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"incident", "s013"⟩ (.call ⟨"incident", "s014"⟩ 9 [(.get ⟨"incident", "s015"⟩ (.loc ⟨"incident", "s016"⟩ 2) (.lit ⟨"incident", "s017"⟩ (.nat 0))), (.loc ⟨"incident", "s018"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"incident", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"incident", "s020"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none)), (1, (.call ⟨"incident", "s021"⟩ 9 [(.get ⟨"incident", "s022"⟩ (.loc ⟨"incident", "s023"⟩ 1) (.lit ⟨"incident", "s024"⟩ (.nat 1))), (.loc ⟨"incident", "s025"⟩ 3)]))] none)

def «definition_incident» : Def := ⟨"incident", 3, .plain «body_incident»⟩

-- le(a, b)

def «body_le» : Expr :=
  (.caseOf ⟨"le", "s000"⟩ (.prim ⟨"le", "s001"⟩ .compare (.loc ⟨"le", "s002"⟩ 0) (.loc ⟨"le", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"le", "s004"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"le", "s005"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"le", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_le» : Def := ⟨"le", 2, .plain «body_le»⟩

-- lt(a, b)

def «body_lt» : Expr :=
  (.caseOf ⟨"lt", "s000"⟩ (.prim ⟨"lt", "s001"⟩ .compare (.loc ⟨"lt", "s002"⟩ 0) (.loc ⟨"lt", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"lt", "s004"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"lt", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"lt", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_lt» : Def := ⟨"lt", 2, .plain «body_lt»⟩

-- natok(a)

def «body_natok» : Expr :=
  (.call ⟨"natok", "s000"⟩ 20 [(.lit ⟨"natok", "s001"⟩ (.nat 0)), (.loc ⟨"natok", "s002"⟩ 0)])

def «definition_natok» : Def := ⟨"natok", 1, .plain «body_natok»⟩

-- nextIndex(i, n)

def «body_nextIndex» : Expr :=
  (.caseOf ⟨"nextIndex", "s000"⟩ (.call ⟨"nextIndex", "s001"⟩ 9 [(.prim ⟨"nextIndex", "s002"⟩ .add (.loc ⟨"nextIndex", "s003"⟩ 0) (.lit ⟨"nextIndex", "s004"⟩ (.nat 1))), (.loc ⟨"nextIndex", "s005"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.prim ⟨"nextIndex", "s006"⟩ .add (.loc ⟨"nextIndex", "s007"⟩ 1) (.lit ⟨"nextIndex", "s008"⟩ (.nat 1)))), (1, (.lit ⟨"nextIndex", "s009"⟩ (.nat 0)))] none)

def «definition_nextIndex» : Def := ⟨"nextIndex", 2, .plain «body_nextIndex»⟩

-- nonplan(G, n, m, c, mode)

def «body_nonplan» : Expr :=
  (.caseOf ⟨"nonplan", "s000"⟩ (.call ⟨"nonplan", "s001"⟩ 9 [(.len ⟨"nonplan", "s002"⟩ (.loc ⟨"nonplan", "s003"⟩ 3)), (.lit ⟨"nonplan", "s004"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"nonplan", "s006"⟩ (.get ⟨"nonplan", "s007"⟩ (.loc ⟨"nonplan", "s008"⟩ 4) (.lit ⟨"nonplan", "s009"⟩ (.nat 0))) (.letIn ⟨"nonplan", "s010"⟩ (.get ⟨"nonplan", "s011"⟩ (.loc ⟨"nonplan", "s012"⟩ 5) (.lit ⟨"nonplan", "s013"⟩ (.nat 1))) (.letIn ⟨"nonplan", "s014"⟩ (.get ⟨"nonplan", "s015"⟩ (.loc ⟨"nonplan", "s016"⟩ 6) (.lit ⟨"nonplan", "s017"⟩ (.nat 2))) (.letIn ⟨"nonplan", "s018"⟩ (.caseOf ⟨"nonplan", "s019"⟩ (.call ⟨"nonplan", "s020"⟩ 9 [(.loc ⟨"nonplan", "s021"⟩ 8), (.lit ⟨"nonplan", "s022"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s023"⟩ (.tuple [(.tuple [(.nat 0), (.nat 3)]), (.tuple [(.nat 0), (.nat 4)]), (.tuple [(.nat 0), (.nat 5)]), (.tuple [(.nat 1), (.nat 3)]), (.tuple [(.nat 1), (.nat 4)]), (.tuple [(.nat 1), (.nat 5)]), (.tuple [(.nat 2), (.nat 3)]), (.tuple [(.nat 2), (.nat 4)]), (.tuple [(.nat 2), (.nat 5)])]))), (1, (.lit ⟨"nonplan", "s024"⟩ (.tuple [(.tuple [(.nat 0), (.nat 1)]), (.tuple [(.nat 0), (.nat 2)]), (.tuple [(.nat 0), (.nat 3)]), (.tuple [(.nat 0), (.nat 4)]), (.tuple [(.nat 1), (.nat 2)]), (.tuple [(.nat 1), (.nat 3)]), (.tuple [(.nat 1), (.nat 4)]), (.tuple [(.nat 2), (.nat 3)]), (.tuple [(.nat 2), (.nat 4)]), (.tuple [(.nat 3), (.nat 4)])])))] none) (.letIn ⟨"nonplan", "s025"⟩ (.caseOf ⟨"nonplan", "s026"⟩ (.call ⟨"nonplan", "s027"⟩ 9 [(.loc ⟨"nonplan", "s028"⟩ 9), (.lit ⟨"nonplan", "s029"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s030"⟩ (.nat 6))), (1, (.lit ⟨"nonplan", "s031"⟩ (.nat 5)))] none) (.letIn ⟨"nonplan", "s032"⟩ (.len ⟨"nonplan", "s033"⟩ (.loc ⟨"nonplan", "s034"⟩ 1)) (.caseOf ⟨"nonplan", "s035"⟩ (.call ⟨"nonplan", "s036"⟩ 9 [(.len ⟨"nonplan", "s037"⟩ (.loc ⟨"nonplan", "s038"⟩ 5)), (.loc ⟨"nonplan", "s039"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s040"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s041"⟩ (.call ⟨"nonplan", "s042"⟩ 9 [(.len ⟨"nonplan", "s043"⟩ (.loc ⟨"nonplan", "s044"⟩ 5)), (.loc ⟨"nonplan", "s045"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s046"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s047"⟩ (.call ⟨"nonplan", "s048"⟩ 9 [(.len ⟨"nonplan", "s049"⟩ (.loc ⟨"nonplan", "s050"⟩ 5)), (.loc ⟨"nonplan", "s051"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s052"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s053"⟩ (.call ⟨"nonplan", "s054"⟩ 28 [(.loc ⟨"nonplan", "s055"⟩ 6), (.loc ⟨"nonplan", "s056"⟩ 11), (.loc ⟨"nonplan", "s057"⟩ 3), (.lit ⟨"nonplan", "s058"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s059"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s060"⟩ (.call ⟨"nonplan", "s061"⟩ 0 [(.loc ⟨"nonplan", "s062"⟩ 9), (.loc ⟨"nonplan", "s063"⟩ 7), (.loc ⟨"nonplan", "s064"⟩ 12), (.loc ⟨"nonplan", "s065"⟩ 5), (.lit ⟨"nonplan", "s066"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s067"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s068"⟩ (.call ⟨"nonplan", "s069"⟩ 32 [(.loc ⟨"nonplan", "s070"⟩ 12), (.loc ⟨"nonplan", "s071"⟩ 13), (.loc ⟨"nonplan", "s072"⟩ 14), (.loc ⟨"nonplan", "s073"⟩ 8), (.loc ⟨"nonplan", "s074"⟩ 10), (.loc ⟨"nonplan", "s075"⟩ 9), (.loc ⟨"nonplan", "s076"⟩ 7), (.loc ⟨"nonplan", "s077"⟩ 5), (.lit ⟨"nonplan", "s078"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s079"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s080"⟩ (.call ⟨"nonplan", "s081"⟩ 26 [(.loc ⟨"nonplan", "s082"⟩ 9), (.loc ⟨"nonplan", "s083"⟩ 11), (.loc ⟨"nonplan", "s084"⟩ 10), (.loc ⟨"nonplan", "s085"⟩ 14), (.loc ⟨"nonplan", "s086"⟩ 7), (.loc ⟨"nonplan", "s087"⟩ 6), (.lit ⟨"nonplan", "s088"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"nonplan", "s089"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"nonplan", "s090"⟩ (.call ⟨"nonplan", "s091"⟩ 9 [(.loc ⟨"nonplan", "s092"⟩ 18), (.lit ⟨"nonplan", "s093"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.cas ⟨"nonplan", "s094"⟩ ⟨"planar", 3⟩ 2 (.lit ⟨"nonplan", "s095"⟩ (.tuple [])))), (1, (.cas ⟨"nonplan", "s096"⟩ ⟨"planar", 3⟩ 1 (.lit ⟨"nonplan", "s097"⟩ (.tuple []))))] none))] none))] none))] none))] none))] none))] none))] none))))))))] none)

def «definition_nonplan» : Def := ⟨"nonplan", 5, .plain «body_nonplan»⟩

-- ownerInverse(O, B, P, bn, pn, u)

def «body_ownerInverse» : Expr :=
  (.letIn ⟨"ownerInverse", "s000"⟩ (.get ⟨"ownerInverse", "s001"⟩ (.loc ⟨"ownerInverse", "s002"⟩ 0) (.loc ⟨"ownerInverse", "s003"⟩ 5)) (.letIn ⟨"ownerInverse", "s004"⟩ (.get ⟨"ownerInverse", "s005"⟩ (.loc ⟨"ownerInverse", "s006"⟩ 0) (.lit ⟨"ownerInverse", "s007"⟩ (.nat 0))) (.letIn ⟨"ownerInverse", "s008"⟩ (.get ⟨"ownerInverse", "s009"⟩ (.loc ⟨"ownerInverse", "s010"⟩ 1) (.lit ⟨"ownerInverse", "s011"⟩ (.nat 1))) (.caseOf ⟨"ownerInverse", "s012"⟩ (.call ⟨"ownerInverse", "s013"⟩ 9 [(.loc ⟨"ownerInverse", "s014"⟩ 1), (.lit ⟨"ownerInverse", "s015"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"ownerInverse", "s016"⟩ (.call ⟨"ownerInverse", "s017"⟩ 9 [(.loc ⟨"ownerInverse", "s018"⟩ 2), (.lit ⟨"ownerInverse", "s019"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.letIn ⟨"ownerInverse", "s020"⟩ (.prim ⟨"ownerInverse", "s021"⟩ .sub (.loc ⟨"ownerInverse", "s022"⟩ 3) (.lit ⟨"ownerInverse", "s023"⟩ (.nat 2))) (.caseOf ⟨"ownerInverse", "s024"⟩ (.call ⟨"ownerInverse", "s025"⟩ 21 [(.loc ⟨"ownerInverse", "s026"⟩ 0), (.loc ⟨"ownerInverse", "s027"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s028"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"ownerInverse", "s029"⟩ (.get ⟨"ownerInverse", "s030"⟩ (.get ⟨"ownerInverse", "s031"⟩ (.loc ⟨"ownerInverse", "s032"⟩ 9) (.loc ⟨"ownerInverse", "s033"⟩ 1)) (.lit ⟨"ownerInverse", "s034"⟩ (.nat 0))) (.caseOf ⟨"ownerInverse", "s035"⟩ (.call ⟨"ownerInverse", "s036"⟩ 21 [(.lit ⟨"ownerInverse", "s037"⟩ (.nat 0)), (.loc ⟨"ownerInverse", "s038"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s039"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"ownerInverse", "s040"⟩ (.call ⟨"ownerInverse", "s041"⟩ 21 [(.prim ⟨"ownerInverse", "s042"⟩ .add (.loc ⟨"ownerInverse", "s043"⟩ 6) (.lit ⟨"ownerInverse", "s044"⟩ (.nat 1))), (.len ⟨"ownerInverse", "s045"⟩ (.loc ⟨"ownerInverse", "s046"⟩ 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s047"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"ownerInverse", "s048"⟩ (.call ⟨"ownerInverse", "s049"⟩ 9 [(.get ⟨"ownerInverse", "s050"⟩ (.loc ⟨"ownerInverse", "s051"⟩ 2) (.loc ⟨"ownerInverse", "s052"⟩ 7)), (.loc ⟨"ownerInverse", "s053"⟩ 15)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s054"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"ownerInverse", "s055"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)))] none))), (1, (.caseOf ⟨"ownerInverse", "s056"⟩ (.call ⟨"ownerInverse", "s057"⟩ 21 [(.loc ⟨"ownerInverse", "s058"⟩ 2), (.loc ⟨"ownerInverse", "s059"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s060"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"ownerInverse", "s061"⟩ (.call ⟨"ownerInverse", "s062"⟩ 9 [(.get ⟨"ownerInverse", "s063"⟩ (.loc ⟨"ownerInverse", "s064"⟩ 7) (.loc ⟨"ownerInverse", "s065"⟩ 3)), (.loc ⟨"ownerInverse", "s066"⟩ 11)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverse", "s067"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"ownerInverse", "s068"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)), (1, (.call ⟨"ownerInverse", "s069"⟩ 9 [(.loc ⟨"ownerInverse", "s070"⟩ 1), (.lit ⟨"ownerInverse", "s071"⟩ (.nat 0))]))] none))))

def «definition_ownerInverse» : Def := ⟨"ownerInverse", 6, .plain «body_ownerInverse»⟩

-- ownerInverses(O, B, P, n, bn, pn, i)

def «body_ownerInverses» : Expr :=
  (.caseOf ⟨"ownerInverses", "s000"⟩ (.prim ⟨"ownerInverses", "s001"⟩ .compare (.loc ⟨"ownerInverses", "s002"⟩ 6) (.loc ⟨"ownerInverses", "s003"⟩ 3)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"ownerInverses", "s004"⟩ (.call ⟨"ownerInverses", "s005"⟩ 25 [(.loc ⟨"ownerInverses", "s006"⟩ 1), (.loc ⟨"ownerInverses", "s007"⟩ 2), (.loc ⟨"ownerInverses", "s008"⟩ 3), (.loc ⟨"ownerInverses", "s009"⟩ 5), (.loc ⟨"ownerInverses", "s010"⟩ 6), (.loc ⟨"ownerInverses", "s011"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerInverses", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"ownerInverses", "s013"⟩ 26 [(.loc ⟨"ownerInverses", "s014"⟩ 2), (.loc ⟨"ownerInverses", "s015"⟩ 3), (.loc ⟨"ownerInverses", "s016"⟩ 4), (.loc ⟨"ownerInverses", "s017"⟩ 5), (.loc ⟨"ownerInverses", "s018"⟩ 6), (.loc ⟨"ownerInverses", "s019"⟩ 7), (.prim ⟨"ownerInverses", "s020"⟩ .add (.loc ⟨"ownerInverses", "s021"⟩ 8) (.lit ⟨"ownerInverses", "s022"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"ownerInverses", "s023"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"ownerInverses", "s024"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_ownerInverses» : Def := ⟨"ownerInverses", 7, .plain «body_ownerInverses»⟩

-- ownerRow(r, n, p)

def «body_ownerRow» : Expr :=
  (.caseOf ⟨"ownerRow", "s000"⟩ (.call ⟨"ownerRow", "s001"⟩ 9 [(.len ⟨"ownerRow", "s002"⟩ (.loc ⟨"ownerRow", "s003"⟩ 0)), (.lit ⟨"ownerRow", "s004"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerRow", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"ownerRow", "s006"⟩ (.call ⟨"ownerRow", "s007"⟩ 20 [(.get ⟨"ownerRow", "s008"⟩ (.loc ⟨"ownerRow", "s009"⟩ 1) (.lit ⟨"ownerRow", "s010"⟩ (.nat 0))), (.prim ⟨"ownerRow", "s011"⟩ .add (.loc ⟨"ownerRow", "s012"⟩ 3) (.lit ⟨"ownerRow", "s013"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerRow", "s014"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"ownerRow", "s015"⟩ (.call ⟨"ownerRow", "s016"⟩ 21 [(.get ⟨"ownerRow", "s017"⟩ (.loc ⟨"ownerRow", "s018"⟩ 2) (.lit ⟨"ownerRow", "s019"⟩ (.nat 1))), (.prim ⟨"ownerRow", "s020"⟩ .add (.loc ⟨"ownerRow", "s021"⟩ 3) (.lit ⟨"ownerRow", "s022"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerRow", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"ownerRow", "s024"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)

def «definition_ownerRow» : Def := ⟨"ownerRow", 3, .plain «body_ownerRow»⟩

-- ownerRows(O, n, p, i)

def «body_ownerRows» : Expr :=
  (.caseOf ⟨"ownerRows", "s000"⟩ (.prim ⟨"ownerRows", "s001"⟩ .compare (.loc ⟨"ownerRows", "s002"⟩ 3) (.loc ⟨"ownerRows", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"ownerRows", "s004"⟩ (.call ⟨"ownerRows", "s005"⟩ 27 [(.get ⟨"ownerRows", "s006"⟩ (.loc ⟨"ownerRows", "s007"⟩ 1) (.loc ⟨"ownerRows", "s008"⟩ 4)), (.loc ⟨"ownerRows", "s009"⟩ 2), (.loc ⟨"ownerRows", "s010"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"ownerRows", "s011"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"ownerRows", "s012"⟩ 28 [(.loc ⟨"ownerRows", "s013"⟩ 2), (.loc ⟨"ownerRows", "s014"⟩ 3), (.loc ⟨"ownerRows", "s015"⟩ 4), (.prim ⟨"ownerRows", "s016"⟩ .add (.loc ⟨"ownerRows", "s017"⟩ 5) (.lit ⟨"ownerRows", "s018"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"ownerRows", "s019"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"ownerRows", "s020"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_ownerRows» : Def := ⟨"ownerRows", 4, .plain «body_ownerRows»⟩

-- parent(A, u, r, dep, w)

def «body_parent» : Expr :=
  (.caseOf ⟨"parent", "s000"⟩ (.caseOf ⟨"parent", "s001"⟩ (.call ⟨"parent", "s002"⟩ 9 [(.loc ⟨"parent", "s003"⟩ 1), (.loc ⟨"parent", "s004"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"parent", "s005"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"parent", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"parent", "s007"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"parent", "s008"⟩ (.call ⟨"parent", "s009"⟩ 9 [(.get ⟨"parent", "s010"⟩ (.get ⟨"parent", "s011"⟩ (.loc ⟨"parent", "s012"⟩ 1) (.loc ⟨"parent", "s013"⟩ 5)) (.lit ⟨"parent", "s014"⟩ (.nat 0))), (.loc ⟨"parent", "s015"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"parent", "s016"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"parent", "s017"⟩ (.call ⟨"parent", "s018"⟩ 9 [(.prim ⟨"parent", "s019"⟩ .add (.get ⟨"parent", "s020"⟩ (.get ⟨"parent", "s021"⟩ (.loc ⟨"parent", "s022"⟩ 2) (.loc ⟨"parent", "s023"⟩ 6)) (.lit ⟨"parent", "s024"⟩ (.nat 1))) (.lit ⟨"parent", "s025"⟩ (.nat 1))), (.loc ⟨"parent", "s026"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"parent", "s027"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"parent", "s028"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none)

def «definition_parent» : Def := ⟨"parent", 5, .plain «body_parent»⟩

-- pathCheck(G, n, m, O, B, pair, P, p)

def «body_pathCheck» : Expr :=
  (.caseOf ⟨"pathCheck", "s000"⟩ (.call ⟨"pathCheck", "s001"⟩ 9 [(.len ⟨"pathCheck", "s002"⟩ (.loc ⟨"pathCheck", "s003"⟩ 6)), (.lit ⟨"pathCheck", "s004"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"pathCheck", "s006"⟩ (.get ⟨"pathCheck", "s007"⟩ (.loc ⟨"pathCheck", "s008"⟩ 7) (.lit ⟨"pathCheck", "s009"⟩ (.nat 0))) (.letIn ⟨"pathCheck", "s010"⟩ (.get ⟨"pathCheck", "s011"⟩ (.loc ⟨"pathCheck", "s012"⟩ 8) (.lit ⟨"pathCheck", "s013"⟩ (.nat 1))) (.letIn ⟨"pathCheck", "s014"⟩ (.len ⟨"pathCheck", "s015"⟩ (.loc ⟨"pathCheck", "s016"⟩ 0)) (.letIn ⟨"pathCheck", "s017"⟩ (.len ⟨"pathCheck", "s018"⟩ (.loc ⟨"pathCheck", "s019"⟩ 2)) (.caseOf ⟨"pathCheck", "s020"⟩ (.call ⟨"pathCheck", "s021"⟩ 21 [(.lit ⟨"pathCheck", "s022"⟩ (.nat 0)), (.loc ⟨"pathCheck", "s023"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s024"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathCheck", "s025"⟩ (.call ⟨"pathCheck", "s026"⟩ 9 [(.loc ⟨"pathCheck", "s027"⟩ 1), (.prim ⟨"pathCheck", "s028"⟩ .add (.loc ⟨"pathCheck", "s029"⟩ 2) (.lit ⟨"pathCheck", "s030"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s031"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathCheck", "s032"⟩ (.call ⟨"pathCheck", "s033"⟩ 20 [(.loc ⟨"pathCheck", "s034"⟩ 2), (.loc ⟨"pathCheck", "s035"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s036"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathCheck", "s037"⟩ (.call ⟨"pathCheck", "s038"⟩ 9 [(.get ⟨"pathCheck", "s039"⟩ (.loc ⟨"pathCheck", "s040"⟩ 6) (.lit ⟨"pathCheck", "s041"⟩ (.nat 0))), (.get ⟨"pathCheck", "s042"⟩ (.loc ⟨"pathCheck", "s043"⟩ 12) (.get ⟨"pathCheck", "s044"⟩ (.loc ⟨"pathCheck", "s045"⟩ 13) (.lit ⟨"pathCheck", "s046"⟩ (.nat 0))))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s047"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathCheck", "s048"⟩ (.call ⟨"pathCheck", "s049"⟩ 9 [(.get ⟨"pathCheck", "s050"⟩ (.loc ⟨"pathCheck", "s051"⟩ 7) (.loc ⟨"pathCheck", "s052"⟩ 5)), (.get ⟨"pathCheck", "s053"⟩ (.loc ⟨"pathCheck", "s054"⟩ 13) (.get ⟨"pathCheck", "s055"⟩ (.loc ⟨"pathCheck", "s056"⟩ 14) (.lit ⟨"pathCheck", "s057"⟩ (.nat 1))))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathCheck", "s058"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"pathCheck", "s059"⟩ 31 [(.loc ⟨"pathCheck", "s060"⟩ 10), (.loc ⟨"pathCheck", "s061"⟩ 11), (.loc ⟨"pathCheck", "s062"⟩ 12), (.loc ⟨"pathCheck", "s063"⟩ 13), (.loc ⟨"pathCheck", "s064"⟩ 8), (.loc ⟨"pathCheck", "s065"⟩ 7), (.loc ⟨"pathCheck", "s066"⟩ 17), (.loc ⟨"pathCheck", "s067"⟩ 6), (.lit ⟨"pathCheck", "s068"⟩ (.nat 0))]))] none))] none))] none))] none))] none))))))] none)

def «definition_pathCheck» : Def := ⟨"pathCheck", 8, .plain «body_pathCheck»⟩

-- pathSteps(G, n, m, O, V, E, p, len, i)

def «body_pathSteps» : Expr :=
  (.caseOf ⟨"pathSteps", "s000"⟩ (.prim ⟨"pathSteps", "s001"⟩ .compare (.loc ⟨"pathSteps", "s002"⟩ 8) (.loc ⟨"pathSteps", "s003"⟩ 7)) ⟨"order", 3⟩ [(0, (.letIn ⟨"pathSteps", "s004"⟩ (.get ⟨"pathSteps", "s005"⟩ (.loc ⟨"pathSteps", "s006"⟩ 5) (.loc ⟨"pathSteps", "s007"⟩ 9)) (.letIn ⟨"pathSteps", "s008"⟩ (.get ⟨"pathSteps", "s009"⟩ (.loc ⟨"pathSteps", "s010"⟩ 6) (.prim ⟨"pathSteps", "s011"⟩ .add (.loc ⟨"pathSteps", "s012"⟩ 10) (.lit ⟨"pathSteps", "s013"⟩ (.nat 1)))) (.letIn ⟨"pathSteps", "s014"⟩ (.get ⟨"pathSteps", "s015"⟩ (.loc ⟨"pathSteps", "s016"⟩ 8) (.loc ⟨"pathSteps", "s017"⟩ 11)) (.caseOf ⟨"pathSteps", "s018"⟩ (.call ⟨"pathSteps", "s019"⟩ 21 [(.loc ⟨"pathSteps", "s020"⟩ 2), (.loc ⟨"pathSteps", "s021"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s022"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s023"⟩ (.call ⟨"pathSteps", "s024"⟩ 21 [(.loc ⟨"pathSteps", "s025"⟩ 2), (.loc ⟨"pathSteps", "s026"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s027"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s028"⟩ (.call ⟨"pathSteps", "s029"⟩ 21 [(.loc ⟨"pathSteps", "s030"⟩ 2), (.loc ⟨"pathSteps", "s031"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s033"⟩ (.caseOf ⟨"pathSteps", "s034"⟩ (.call ⟨"pathSteps", "s035"⟩ 9 [(.loc ⟨"pathSteps", "s036"⟩ 5), (.loc ⟨"pathSteps", "s037"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s038"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"pathSteps", "s039"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s040"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s041"⟩ (.call ⟨"pathSteps", "s042"⟩ 19 [(.get ⟨"pathSteps", "s043"⟩ (.loc ⟨"pathSteps", "s044"⟩ 8) (.loc ⟨"pathSteps", "s045"⟩ 4)), (.loc ⟨"pathSteps", "s046"⟩ 6), (.loc ⟨"pathSteps", "s047"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s048"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s049"⟩ (.caseOf ⟨"pathSteps", "s050"⟩ (.call ⟨"pathSteps", "s051"⟩ 9 [(.loc ⟨"pathSteps", "s052"⟩ 17), (.lit ⟨"pathSteps", "s053"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.letIn ⟨"pathSteps", "s054"⟩ (.get ⟨"pathSteps", "s055"⟩ (.loc ⟨"pathSteps", "s056"⟩ 13) (.loc ⟨"pathSteps", "s057"⟩ 8)) (.caseOf ⟨"pathSteps", "s058"⟩ (.call ⟨"pathSteps", "s059"⟩ 9 [(.get ⟨"pathSteps", "s060"⟩ (.loc ⟨"pathSteps", "s061"⟩ 0) (.lit ⟨"pathSteps", "s062"⟩ (.nat 0))), (.prim ⟨"pathSteps", "s063"⟩ .add (.loc ⟨"pathSteps", "s064"⟩ 17) (.lit ⟨"pathSteps", "s065"⟩ (.nat 2)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s066"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"pathSteps", "s067"⟩ (.call ⟨"pathSteps", "s068"⟩ 9 [(.get ⟨"pathSteps", "s069"⟩ (.loc ⟨"pathSteps", "s070"⟩ 1) (.lit ⟨"pathSteps", "s071"⟩ (.nat 1))), (.loc ⟨"pathSteps", "s072"⟩ 20)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s073"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"pathSteps", "s074"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))), (1, (.lit ⟨"pathSteps", "s075"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"pathSteps", "s076"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"pathSteps", "s077"⟩ 31 [(.loc ⟨"pathSteps", "s078"⟩ 10), (.loc ⟨"pathSteps", "s079"⟩ 11), (.loc ⟨"pathSteps", "s080"⟩ 12), (.loc ⟨"pathSteps", "s081"⟩ 13), (.loc ⟨"pathSteps", "s082"⟩ 14), (.loc ⟨"pathSteps", "s083"⟩ 15), (.loc ⟨"pathSteps", "s084"⟩ 16), (.loc ⟨"pathSteps", "s085"⟩ 17), (.prim ⟨"pathSteps", "s086"⟩ .add (.loc ⟨"pathSteps", "s087"⟩ 18) (.lit ⟨"pathSteps", "s088"⟩ (.nat 1)))]))] none))] none))] none))] none))] none))] none))))), (1, (.lit ⟨"pathSteps", "s089"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"pathSteps", "s090"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_pathSteps» : Def := ⟨"pathSteps", 9, .plain «body_pathSteps»⟩

-- paths(G, n, m, O, B, P, pairs, pn, i)

def «body_paths» : Expr :=
  (.caseOf ⟨"paths", "s000"⟩ (.prim ⟨"paths", "s001"⟩ .compare (.loc ⟨"paths", "s002"⟩ 8) (.loc ⟨"paths", "s003"⟩ 7)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"paths", "s004"⟩ (.call ⟨"paths", "s005"⟩ 30 [(.loc ⟨"paths", "s006"⟩ 1), (.loc ⟨"paths", "s007"⟩ 2), (.loc ⟨"paths", "s008"⟩ 3), (.loc ⟨"paths", "s009"⟩ 4), (.loc ⟨"paths", "s010"⟩ 5), (.get ⟨"paths", "s011"⟩ (.loc ⟨"paths", "s012"⟩ 7) (.loc ⟨"paths", "s013"⟩ 9)), (.get ⟨"paths", "s014"⟩ (.loc ⟨"paths", "s015"⟩ 6) (.loc ⟨"paths", "s016"⟩ 9)), (.loc ⟨"paths", "s017"⟩ 9)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"paths", "s018"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"paths", "s019"⟩ 32 [(.loc ⟨"paths", "s020"⟩ 2), (.loc ⟨"paths", "s021"⟩ 3), (.loc ⟨"paths", "s022"⟩ 4), (.loc ⟨"paths", "s023"⟩ 5), (.loc ⟨"paths", "s024"⟩ 6), (.loc ⟨"paths", "s025"⟩ 7), (.loc ⟨"paths", "s026"⟩ 8), (.loc ⟨"paths", "s027"⟩ 9), (.prim ⟨"paths", "s028"⟩ .add (.loc ⟨"paths", "s029"⟩ 10) (.lit ⟨"paths", "s030"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"paths", "s031"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"paths", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_paths» : Def := ⟨"paths", 9, .plain «body_paths»⟩

-- plan(G, n, m, c)

def «body_plan» : Expr :=
  (.caseOf ⟨"plan", "s000"⟩ (.call ⟨"plan", "s001"⟩ 9 [(.len ⟨"plan", "s002"⟩ (.loc ⟨"plan", "s003"⟩ 3)), (.lit ⟨"plan", "s004"⟩ (.nat 4))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"plan", "s006"⟩ (.get ⟨"plan", "s007"⟩ (.loc ⟨"plan", "s008"⟩ 4) (.lit ⟨"plan", "s009"⟩ (.nat 0))) (.letIn ⟨"plan", "s010"⟩ (.get ⟨"plan", "s011"⟩ (.loc ⟨"plan", "s012"⟩ 5) (.lit ⟨"plan", "s013"⟩ (.nat 1))) (.letIn ⟨"plan", "s014"⟩ (.get ⟨"plan", "s015"⟩ (.loc ⟨"plan", "s016"⟩ 6) (.lit ⟨"plan", "s017"⟩ (.nat 2))) (.letIn ⟨"plan", "s018"⟩ (.get ⟨"plan", "s019"⟩ (.loc ⟨"plan", "s020"⟩ 7) (.lit ⟨"plan", "s021"⟩ (.nat 3))) (.letIn ⟨"plan", "s022"⟩ (.prim ⟨"plan", "s023"⟩ .add (.loc ⟨"plan", "s024"⟩ 7) (.loc ⟨"plan", "s025"⟩ 7)) (.letIn ⟨"plan", "s026"⟩ (.len ⟨"plan", "s027"⟩ (.loc ⟨"plan", "s028"⟩ 2)) (.caseOf ⟨"plan", "s029"⟩ (.call ⟨"plan", "s030"⟩ 9 [(.len ⟨"plan", "s031"⟩ (.loc ⟨"plan", "s032"⟩ 5)), (.loc ⟨"plan", "s033"⟩ 8)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s034"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s035"⟩ (.call ⟨"plan", "s036"⟩ 9 [(.len ⟨"plan", "s037"⟩ (.loc ⟨"plan", "s038"⟩ 5)), (.loc ⟨"plan", "s039"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s040"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s041"⟩ (.call ⟨"plan", "s042"⟩ 9 [(.len ⟨"plan", "s043"⟩ (.loc ⟨"plan", "s044"⟩ 4)), (.loc ⟨"plan", "s045"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s046"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s047"⟩ (.call ⟨"plan", "s048"⟩ 22 [(.loc ⟨"plan", "s049"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s050"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s051"⟩ (.call ⟨"plan", "s052"⟩ 20 [(.loc ⟨"plan", "s053"⟩ 4), (.loc ⟨"plan", "s054"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s055"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s056"⟩ (.call ⟨"plan", "s057"⟩ 18 [(.loc ⟨"plan", "s058"⟩ 7), (.loc ⟨"plan", "s059"⟩ 13), (.loc ⟨"plan", "s060"⟩ 14), (.lit ⟨"plan", "s061"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s062"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s063"⟩ (.call ⟨"plan", "s064"⟩ 16 [(.loc ⟨"plan", "s065"⟩ 8), (.loc ⟨"plan", "s066"⟩ 13), (.loc ⟨"plan", "s067"⟩ 14), (.loc ⟨"plan", "s068"⟩ 15), (.lit ⟨"plan", "s069"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s070"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s071"⟩ (.call ⟨"plan", "s072"⟩ 6 [(.loc ⟨"plan", "s073"⟩ 14), (.loc ⟨"plan", "s074"⟩ 9), (.loc ⟨"plan", "s075"⟩ 11), (.loc ⟨"plan", "s076"⟩ 12), (.loc ⟨"plan", "s077"⟩ 10), (.loc ⟨"plan", "s078"⟩ 16), (.lit ⟨"plan", "s079"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s080"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s081"⟩ (.call ⟨"plan", "s082"⟩ 35 [(.loc ⟨"plan", "s083"⟩ 13), (.loc ⟨"plan", "s084"⟩ 12), (.loc ⟨"plan", "s085"⟩ 9), (.loc ⟨"plan", "s086"⟩ 16), (.lit ⟨"plan", "s087"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s088"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s089"⟩ (.call ⟨"plan", "s090"⟩ 14 [(.loc ⟨"plan", "s091"⟩ 12), (.loc ⟨"plan", "s092"⟩ 14), (.loc ⟨"plan", "s093"⟩ 13), (.loc ⟨"plan", "s094"⟩ 10), (.loc ⟨"plan", "s095"⟩ 9), (.lit ⟨"plan", "s096"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s097"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plan", "s098"⟩ (.call ⟨"plan", "s099"⟩ 10 [(.loc ⟨"plan", "s100"⟩ 12), (.loc ⟨"plan", "s101"⟩ 17), (.loc ⟨"plan", "s102"⟩ 13), (.loc ⟨"plan", "s103"⟩ 14), (.loc ⟨"plan", "s104"⟩ 18), (.loc ⟨"plan", "s105"⟩ 19), (.loc ⟨"plan", "s106"⟩ 10), (.lit ⟨"plan", "s107"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plan", "s108"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"plan", "s109"⟩ ⟨"planar", 3⟩ 0 (.lit ⟨"plan", "s110"⟩ (.tuple []))))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))))))))] none)

def «definition_plan» : Def := ⟨"plan", 4, .plain «body_plan»⟩

-- rotationPositions(R, D, nd, u, i, len)

def «body_rotationPositions» : Expr :=
  (.caseOf ⟨"rotationPositions", "s000"⟩ (.prim ⟨"rotationPositions", "s001"⟩ .compare (.loc ⟨"rotationPositions", "s002"⟩ 4) (.loc ⟨"rotationPositions", "s003"⟩ 5)) ⟨"order", 3⟩ [(0, (.letIn ⟨"rotationPositions", "s004"⟩ (.get ⟨"rotationPositions", "s005"⟩ (.loc ⟨"rotationPositions", "s006"⟩ 1) (.loc ⟨"rotationPositions", "s007"⟩ 5)) (.caseOf ⟨"rotationPositions", "s008"⟩ (.call ⟨"rotationPositions", "s009"⟩ 21 [(.loc ⟨"rotationPositions", "s010"⟩ 0), (.loc ⟨"rotationPositions", "s011"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rotationPositions", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"rotationPositions", "s013"⟩ (.get ⟨"rotationPositions", "s014"⟩ (.loc ⟨"rotationPositions", "s015"⟩ 4) (.loc ⟨"rotationPositions", "s016"⟩ 1)) (.caseOf ⟨"rotationPositions", "s017"⟩ (.call ⟨"rotationPositions", "s018"⟩ 9 [(.get ⟨"rotationPositions", "s019"⟩ (.loc ⟨"rotationPositions", "s020"⟩ 0) (.lit ⟨"rotationPositions", "s021"⟩ (.nat 0))), (.loc ⟨"rotationPositions", "s022"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rotationPositions", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rotationPositions", "s024"⟩ (.call ⟨"rotationPositions", "s025"⟩ 9 [(.get ⟨"rotationPositions", "s026"⟩ (.loc ⟨"rotationPositions", "s027"⟩ 1) (.lit ⟨"rotationPositions", "s028"⟩ (.nat 1))), (.loc ⟨"rotationPositions", "s029"⟩ 9)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rotationPositions", "s030"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"rotationPositions", "s031"⟩ 34 [(.loc ⟨"rotationPositions", "s032"⟩ 6), (.loc ⟨"rotationPositions", "s033"⟩ 7), (.loc ⟨"rotationPositions", "s034"⟩ 8), (.loc ⟨"rotationPositions", "s035"⟩ 9), (.prim ⟨"rotationPositions", "s036"⟩ .add (.loc ⟨"rotationPositions", "s037"⟩ 10) (.lit ⟨"rotationPositions", "s038"⟩ (.nat 1))), (.loc ⟨"rotationPositions", "s039"⟩ 11)]))] none))] none)))] none))), (1, (.lit ⟨"rotationPositions", "s040"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rotationPositions", "s041"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_rotationPositions» : Def := ⟨"rotationPositions", 6, .plain «body_rotationPositions»⟩

-- rotations(R, D, nd, n, u)

def «body_rotations» : Expr :=
  (.caseOf ⟨"rotations", "s000"⟩ (.prim ⟨"rotations", "s001"⟩ .compare (.loc ⟨"rotations", "s002"⟩ 4) (.loc ⟨"rotations", "s003"⟩ 3)) ⟨"order", 3⟩ [(0, (.letIn ⟨"rotations", "s004"⟩ (.get ⟨"rotations", "s005"⟩ (.loc ⟨"rotations", "s006"⟩ 1) (.loc ⟨"rotations", "s007"⟩ 5)) (.letIn ⟨"rotations", "s008"⟩ (.len ⟨"rotations", "s009"⟩ (.loc ⟨"rotations", "s010"⟩ 0)) (.caseOf ⟨"rotations", "s011"⟩ (.call ⟨"rotations", "s012"⟩ 22 [(.loc ⟨"rotations", "s013"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rotations", "s014"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rotations", "s015"⟩ (.call ⟨"rotations", "s016"⟩ 34 [(.loc ⟨"rotations", "s017"⟩ 2), (.loc ⟨"rotations", "s018"⟩ 5), (.loc ⟨"rotations", "s019"⟩ 6), (.loc ⟨"rotations", "s020"⟩ 8), (.lit ⟨"rotations", "s021"⟩ (.nat 0)), (.loc ⟨"rotations", "s022"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rotations", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"rotations", "s024"⟩ 35 [(.loc ⟨"rotations", "s025"⟩ 5), (.loc ⟨"rotations", "s026"⟩ 6), (.loc ⟨"rotations", "s027"⟩ 7), (.loc ⟨"rotations", "s028"⟩ 8), (.prim ⟨"rotations", "s029"⟩ .add (.loc ⟨"rotations", "s030"⟩ 9) (.lit ⟨"rotations", "s031"⟩ (.nat 1)))]))] none))] none)))), (1, (.lit ⟨"rotations", "s032"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rotations", "s033"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_rotations» : Def := ⟨"rotations", 5, .plain «body_rotations»⟩

def program : Program := ⟨[⟨"planar", 3⟩], [«definition_branchLoop», «definition_check», «definition_countE», «definition_countF», «definition_countV», «definition_dartMeta», «definition_edgeDarts», «definition_edgeValid», «definition_edgesValid», «definition_eq», «definition_euler», «definition_eulerRoot», «definition_faceNext», «definition_facePositions», «definition_faces», «definition_forestLink», «definition_forestLinks», «definition_forestRow», «definition_forestRows», «definition_incident», «definition_le», «definition_lt», «definition_natok», «definition_nextIndex», «definition_nonplan», «definition_ownerInverse», «definition_ownerInverses», «definition_ownerRow», «definition_ownerRows», «definition_parent», «definition_pathCheck», «definition_pathSteps», «definition_paths», «definition_plan», «definition_rotationPositions», «definition_rotations»], 1⟩

theorem «branchLoop_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_branchLoop») :=
  value_plain (d := «definition_branchLoop») rfl rfl

#print axioms «branchLoop_value»

theorem «check_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

#print axioms «check_value»

theorem «countE_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_countE») :=
  value_plain (d := «definition_countE») rfl rfl

#print axioms «countE_value»

theorem «countF_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_countF») :=
  value_plain (d := «definition_countF») rfl rfl

#print axioms «countF_value»

theorem «countV_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_countV») :=
  value_plain (d := «definition_countV») rfl rfl

#print axioms «countV_value»

theorem «dartMeta_value» (vs : List Value) : program.value 5 vs = (ev program.value vs «body_dartMeta») :=
  value_plain (d := «definition_dartMeta») rfl rfl

#print axioms «dartMeta_value»

theorem «edgeDarts_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_edgeDarts») :=
  value_plain (d := «definition_edgeDarts») rfl rfl

#print axioms «edgeDarts_value»

theorem «edgeValid_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_edgeValid») :=
  value_plain (d := «definition_edgeValid») rfl rfl

#print axioms «edgeValid_value»

theorem «edgesValid_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_edgesValid») :=
  value_plain (d := «definition_edgesValid») rfl rfl

#print axioms «edgesValid_value»

theorem «eq_value» (vs : List Value) : program.value 9 vs = (ev program.value vs «body_eq») :=
  value_plain (d := «definition_eq») rfl rfl

#print axioms «eq_value»

theorem «euler_value» (vs : List Value) : program.value 10 vs = (ev program.value vs «body_euler») :=
  value_plain (d := «definition_euler») rfl rfl

#print axioms «euler_value»

theorem «eulerRoot_value» (vs : List Value) : program.value 11 vs = (ev program.value vs «body_eulerRoot») :=
  value_plain (d := «definition_eulerRoot») rfl rfl

#print axioms «eulerRoot_value»

theorem «faceNext_value» (vs : List Value) : program.value 12 vs = (ev program.value vs «body_faceNext») :=
  value_plain (d := «definition_faceNext») rfl rfl

#print axioms «faceNext_value»

theorem «facePositions_value» (vs : List Value) : program.value 13 vs = (ev program.value vs «body_facePositions») :=
  value_plain (d := «definition_facePositions») rfl rfl

#print axioms «facePositions_value»

theorem «faces_value» (vs : List Value) : program.value 14 vs = (ev program.value vs «body_faces») :=
  value_plain (d := «definition_faces») rfl rfl

#print axioms «faces_value»

theorem «forestLink_value» (vs : List Value) : program.value 15 vs = (ev program.value vs «body_forestLink») :=
  value_plain (d := «definition_forestLink») rfl rfl

#print axioms «forestLink_value»

theorem «forestLinks_value» (vs : List Value) : program.value 16 vs = (ev program.value vs «body_forestLinks») :=
  value_plain (d := «definition_forestLinks») rfl rfl

#print axioms «forestLinks_value»

theorem «forestRow_value» (vs : List Value) : program.value 17 vs = (ev program.value vs «body_forestRow») :=
  value_plain (d := «definition_forestRow») rfl rfl

#print axioms «forestRow_value»

theorem «forestRows_value» (vs : List Value) : program.value 18 vs = (ev program.value vs «body_forestRows») :=
  value_plain (d := «definition_forestRows») rfl rfl

#print axioms «forestRows_value»

theorem «incident_value» (vs : List Value) : program.value 19 vs = (ev program.value vs «body_incident») :=
  value_plain (d := «definition_incident») rfl rfl

#print axioms «incident_value»

theorem «le_value» (vs : List Value) : program.value 20 vs = (ev program.value vs «body_le») :=
  value_plain (d := «definition_le») rfl rfl

#print axioms «le_value»

theorem «lt_value» (vs : List Value) : program.value 21 vs = (ev program.value vs «body_lt») :=
  value_plain (d := «definition_lt») rfl rfl

#print axioms «lt_value»

theorem «natok_value» (vs : List Value) : program.value 22 vs = (ev program.value vs «body_natok») :=
  value_plain (d := «definition_natok») rfl rfl

#print axioms «natok_value»

theorem «nextIndex_value» (vs : List Value) : program.value 23 vs = (ev program.value vs «body_nextIndex») :=
  value_plain (d := «definition_nextIndex») rfl rfl

#print axioms «nextIndex_value»

theorem «nonplan_value» (vs : List Value) : program.value 24 vs = (ev program.value vs «body_nonplan») :=
  value_plain (d := «definition_nonplan») rfl rfl

#print axioms «nonplan_value»

theorem «ownerInverse_value» (vs : List Value) : program.value 25 vs = (ev program.value vs «body_ownerInverse») :=
  value_plain (d := «definition_ownerInverse») rfl rfl

#print axioms «ownerInverse_value»

theorem «ownerInverses_value» (vs : List Value) : program.value 26 vs = (ev program.value vs «body_ownerInverses») :=
  value_plain (d := «definition_ownerInverses») rfl rfl

#print axioms «ownerInverses_value»

theorem «ownerRow_value» (vs : List Value) : program.value 27 vs = (ev program.value vs «body_ownerRow») :=
  value_plain (d := «definition_ownerRow») rfl rfl

#print axioms «ownerRow_value»

theorem «ownerRows_value» (vs : List Value) : program.value 28 vs = (ev program.value vs «body_ownerRows») :=
  value_plain (d := «definition_ownerRows») rfl rfl

#print axioms «ownerRows_value»

theorem «parent_value» (vs : List Value) : program.value 29 vs = (ev program.value vs «body_parent») :=
  value_plain (d := «definition_parent») rfl rfl

#print axioms «parent_value»

theorem «pathCheck_value» (vs : List Value) : program.value 30 vs = (ev program.value vs «body_pathCheck») :=
  value_plain (d := «definition_pathCheck») rfl rfl

#print axioms «pathCheck_value»

theorem «pathSteps_value» (vs : List Value) : program.value 31 vs = (ev program.value vs «body_pathSteps») :=
  value_plain (d := «definition_pathSteps») rfl rfl

#print axioms «pathSteps_value»

theorem «paths_value» (vs : List Value) : program.value 32 vs = (ev program.value vs «body_paths») :=
  value_plain (d := «definition_paths») rfl rfl

#print axioms «paths_value»

theorem «plan_value» (vs : List Value) : program.value 33 vs = (ev program.value vs «body_plan») :=
  value_plain (d := «definition_plan») rfl rfl

#print axioms «plan_value»

theorem «rotationPositions_value» (vs : List Value) : program.value 34 vs = (ev program.value vs «body_rotationPositions») :=
  value_plain (d := «definition_rotationPositions») rfl rfl

#print axioms «rotationPositions_value»

theorem «rotations_value» (vs : List Value) : program.value 35 vs = (ev program.value vs «body_rotations») :=
  value_plain (d := «definition_rotations») rfl rfl

#print axioms «rotations_value»

end Generated

namespace Dump
def atom (s : String) : String := toString s.utf8ByteSize ++ ":" ++ s
def row (xs : List String) : String := String.join (xs.map atom) ++ "\n"
def c (x : Choice) : List String := [x.name,toString x.count]
partial def value : Value → String
  | .nat n => row ["nat",toString n]
  | .tuple vs => row ["tuple",toString vs.length] ++ String.join (vs.map value)
  | .case ch j v => row (["case"] ++ c ch ++ [toString j]) ++ value v
def at_ (s : Site) := [s.definition,s.occurrence]
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare"
partial def walk : Expr → String
  | .loc s i => row (at_ s ++ ["local",toString i])
  | .lit s v => row (at_ s ++ ["literal"]) ++ value v
  | .letIn s x y => row (at_ s ++ ["let"]) ++ walk x ++ walk y
  | .call s f es => row (at_ s ++ ["call",toString f,toString es.length]) ++ String.join (es.map walk)
  | .tup s es => row (at_ s ++ ["tuple",toString es.length]) ++ String.join (es.map walk)
  | .cas s ch j e => row (at_ s ++ ["case"] ++ c ch ++ [toString j]) ++ walk e
  | .caseOf s e ch arms els =>
    row (at_ s ++ ["case_of"] ++ c ch ++ [toString arms.length,if els.isSome then "1" else "0"])
    ++ walk e ++ String.join (arms.map fun (j,b) => row ["arm",toString j] ++ walk b)
    ++ (match els with | some b => walk b | none => "")
  | .prim s o l r => row (at_ s ++ ["prim",op o]) ++ walk l ++ walk r
  | .len s t => row (at_ s ++ ["length"]) ++ walk t
  | .get s t i => row (at_ s ++ ["get"]) ++ walk t ++ walk i
def pattern : Pattern → String
  | .var => row ["var"]
  | .con0 ch j => row (["con0"] ++ c ch ++ [toString j])
  | .con1 ch j p => row (["con1"] ++ c ch ++ [toString j]) ++ pattern p
def rule (r : Rule) : String := row ["rule",toString r.patterns.length] ++ String.join (r.patterns.map pattern) ++ walk r.body
def defn (d : Def) : String := row ["definition",d.name,toString d.arity] ++ match d.body with
  | .plain e => row ["plain"] ++ walk e
  | .ruled rs => row ["ruled",toString rs.length] ++ String.join (rs.map rule)
def program (p : Program) : String :=
  row ["entry",toString p.entry,toString p.declared.length,toString p.defs.length] ++
  String.join (p.declared.map fun x => row ("declared" :: c x)) ++ String.join (p.defs.map defn)
end Dump


def main : IO Unit := IO.print (Dump.program Generated.program)
