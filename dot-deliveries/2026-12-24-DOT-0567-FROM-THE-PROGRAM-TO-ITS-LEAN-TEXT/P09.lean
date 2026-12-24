import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- backward(T, u, v)

def «body_backward» : Expr :=
  (.caseOf ⟨"backward", "s000"⟩ (.call ⟨"backward", "s001"⟩ 8 [(.get ⟨"backward", "s002"⟩ (.loc ⟨"backward", "s003"⟩ 0) (.prim ⟨"backward", "s004"⟩ .sub (.loc ⟨"backward", "s005"⟩ 2) (.lit ⟨"backward", "s006"⟩ (.nat 1)))), (.lit ⟨"backward", "s007"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"backward", "s008"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.call ⟨"backward", "s009"⟩ 8 [(.get ⟨"backward", "s010"⟩ (.loc ⟨"backward", "s011"⟩ 1) (.prim ⟨"backward", "s012"⟩ .sub (.loc ⟨"backward", "s013"⟩ 2) (.lit ⟨"backward", "s014"⟩ (.nat 1)))), (.lit ⟨"backward", "s015"⟩ (.nat 1))]))] none)

def «definition_backward» : Def := ⟨"backward", 3, .plain «body_backward»⟩

-- boundedWalk(G, m, ids, limit, start)

def «body_boundedWalk» : Expr :=
  (.letIn ⟨"boundedWalk", "s000"⟩ (.len ⟨"boundedWalk", "s001"⟩ (.loc ⟨"boundedWalk", "s002"⟩ 2)) (.caseOf ⟨"boundedWalk", "s003"⟩ (.call ⟨"boundedWalk", "s004"⟩ 13 [(.loc ⟨"boundedWalk", "s005"⟩ 0), (.loc ⟨"boundedWalk", "s006"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"boundedWalk", "s007"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"boundedWalk", "s008"⟩ 24 [(.loc ⟨"boundedWalk", "s009"⟩ 2), (.loc ⟨"boundedWalk", "s010"⟩ 3), (.loc ⟨"boundedWalk", "s011"⟩ 4), (.loc ⟨"boundedWalk", "s012"⟩ 1), (.lit ⟨"boundedWalk", "s013"⟩ (.nat 0)), (.loc ⟨"boundedWalk", "s014"⟩ 6), (.lit ⟨"boundedWalk", "s015"⟩ (.nat 0)), (.lit ⟨"boundedWalk", "s016"⟩ (.nat 0))]))] none))

def «definition_boundedWalk» : Def := ⟨"boundedWalk", 5, .plain «body_boundedWalk»⟩

-- check(input)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "s000"⟩ (.call ⟨"check", "s001"⟩ 8 [(.len ⟨"check", "s002"⟩ (.loc ⟨"check", "s003"⟩ 0)), (.lit ⟨"check", "s004"⟩ (.nat 5))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s006"⟩ (.get ⟨"check", "s007"⟩ (.loc ⟨"check", "s008"⟩ 1) (.lit ⟨"check", "s009"⟩ (.nat 0))) (.letIn ⟨"check", "s010"⟩ (.get ⟨"check", "s011"⟩ (.loc ⟨"check", "s012"⟩ 2) (.lit ⟨"check", "s013"⟩ (.nat 1))) (.letIn ⟨"check", "s014"⟩ (.get ⟨"check", "s015"⟩ (.loc ⟨"check", "s016"⟩ 3) (.lit ⟨"check", "s017"⟩ (.nat 2))) (.letIn ⟨"check", "s018"⟩ (.get ⟨"check", "s019"⟩ (.loc ⟨"check", "s020"⟩ 4) (.lit ⟨"check", "s021"⟩ (.nat 3))) (.letIn ⟨"check", "s022"⟩ (.get ⟨"check", "s023"⟩ (.loc ⟨"check", "s024"⟩ 5) (.lit ⟨"check", "s025"⟩ (.nat 4))) (.letIn ⟨"check", "s026"⟩ (.len ⟨"check", "s027"⟩ (.loc ⟨"check", "s028"⟩ 1)) (.caseOf ⟨"check", "s029"⟩ (.call ⟨"check", "s030"⟩ 13 [(.lit ⟨"check", "s031"⟩ (.nat 1)), (.loc ⟨"check", "s032"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s033"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s034"⟩ (.call ⟨"check", "s035"⟩ 23 [(.loc ⟨"check", "s036"⟩ 5), (.loc ⟨"check", "s037"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s038"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s039"⟩ (.call ⟨"check", "s040"⟩ 23 [(.loc ⟨"check", "s041"⟩ 5), (.loc ⟨"check", "s042"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s043"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s044"⟩ (.call ⟨"check", "s045"⟩ 17 [(.loc ⟨"check", "s046"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s047"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s048"⟩ (.call ⟨"check", "s049"⟩ 7 [(.loc ⟨"check", "s050"⟩ 6), (.loc ⟨"check", "s051"⟩ 9), (.loc ⟨"check", "s052"⟩ 4), (.lit ⟨"check", "s053"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s054"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"check", "s055"⟩ 3 [(.loc ⟨"check", "s056"⟩ 7), (.loc ⟨"check", "s057"⟩ 10), (.loc ⟨"check", "s058"⟩ 5), (.loc ⟨"check", "s059"⟩ 9), (.loc ⟨"check", "s060"⟩ 8), (.loc ⟨"check", "s061"⟩ 6)]))] none))] none))] none))] none))] none))))))))] none)

def «definition_check» : Def := ⟨"check", 1, .plain «body_check»⟩

-- dispatch(G, n, m, s, t, c)

def «body_dispatch» : Expr :=
  (.letIn ⟨"dispatch", "s000"⟩ (.get ⟨"dispatch", "s001"⟩ (.loc ⟨"dispatch", "s002"⟩ 5) (.lit ⟨"dispatch", "s003"⟩ (.nat 0))) (.caseOf ⟨"dispatch", "s004"⟩ (.call ⟨"dispatch", "s005"⟩ 13 [(.loc ⟨"dispatch", "s006"⟩ 0), (.lit ⟨"dispatch", "s007"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"dispatch", "s008"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"dispatch", "s009"⟩ (.call ⟨"dispatch", "s010"⟩ 8 [(.loc ⟨"dispatch", "s011"⟩ 1), (.lit ⟨"dispatch", "s012"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"dispatch", "s013"⟩ (.call ⟨"dispatch", "s014"⟩ 8 [(.loc ⟨"dispatch", "s015"⟩ 2), (.lit ⟨"dispatch", "s016"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.call ⟨"dispatch", "s017"⟩ 18 [(.loc ⟨"dispatch", "s018"⟩ 4), (.loc ⟨"dispatch", "s019"⟩ 5), (.loc ⟨"dispatch", "s020"⟩ 6), (.loc ⟨"dispatch", "s021"⟩ 7), (.loc ⟨"dispatch", "s022"⟩ 8), (.loc ⟨"dispatch", "s023"⟩ 9)])), (1, (.call ⟨"dispatch", "s024"⟩ 19 [(.loc ⟨"dispatch", "s025"⟩ 4), (.loc ⟨"dispatch", "s026"⟩ 5), (.loc ⟨"dispatch", "s027"⟩ 6), (.loc ⟨"dispatch", "s028"⟩ 7), (.loc ⟨"dispatch", "s029"⟩ 8), (.loc ⟨"dispatch", "s030"⟩ 9)]))] none)), (1, (.call ⟨"dispatch", "s031"⟩ 9 [(.loc ⟨"dispatch", "s032"⟩ 3), (.loc ⟨"dispatch", "s033"⟩ 4), (.loc ⟨"dispatch", "s034"⟩ 5), (.loc ⟨"dispatch", "s035"⟩ 6), (.loc ⟨"dispatch", "s036"⟩ 7), (.loc ⟨"dispatch", "s037"⟩ 8)]))] none))] none))

def «definition_dispatch» : Def := ⟨"dispatch", 6, .plain «body_dispatch»⟩

-- edgeValid(e, n)

def «body_edgeValid» : Expr :=
  (.caseOf ⟨"edgeValid", "s000"⟩ (.call ⟨"edgeValid", "s001"⟩ 8 [(.len ⟨"edgeValid", "s002"⟩ (.loc ⟨"edgeValid", "s003"⟩ 0)), (.lit ⟨"edgeValid", "s004"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeValid", "s006"⟩ (.call ⟨"edgeValid", "s007"⟩ 23 [(.get ⟨"edgeValid", "s008"⟩ (.loc ⟨"edgeValid", "s009"⟩ 1) (.lit ⟨"edgeValid", "s010"⟩ (.nat 0))), (.loc ⟨"edgeValid", "s011"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeValid", "s013"⟩ (.call ⟨"edgeValid", "s014"⟩ 23 [(.get ⟨"edgeValid", "s015"⟩ (.loc ⟨"edgeValid", "s016"⟩ 2) (.lit ⟨"edgeValid", "s017"⟩ (.nat 1))), (.loc ⟨"edgeValid", "s018"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"edgeValid", "s020"⟩ (.call ⟨"edgeValid", "s021"⟩ 22 [(.get ⟨"edgeValid", "s022"⟩ (.loc ⟨"edgeValid", "s023"⟩ 3) (.lit ⟨"edgeValid", "s024"⟩ (.nat 2)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgeValid", "s025"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"edgeValid", "s026"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none))] none)

def «definition_edgeValid» : Def := ⟨"edgeValid", 2, .plain «body_edgeValid»⟩

-- edgesFinite(G, m, i, S, T, P)

def «body_edgesFinite» : Expr :=
  (.caseOf ⟨"edgesFinite", "s000"⟩ (.prim ⟨"edgesFinite", "s001"⟩ .compare (.loc ⟨"edgesFinite", "s002"⟩ 2) (.loc ⟨"edgesFinite", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"edgesFinite", "s004"⟩ (.call ⟨"edgesFinite", "s005"⟩ 10 [(.get ⟨"edgesFinite", "s006"⟩ (.loc ⟨"edgesFinite", "s007"⟩ 1) (.loc ⟨"edgesFinite", "s008"⟩ 3)), (.loc ⟨"edgesFinite", "s009"⟩ 4), (.loc ⟨"edgesFinite", "s010"⟩ 5), (.loc ⟨"edgesFinite", "s011"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgesFinite", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"edgesFinite", "s013"⟩ 5 [(.loc ⟨"edgesFinite", "s014"⟩ 2), (.loc ⟨"edgesFinite", "s015"⟩ 3), (.prim ⟨"edgesFinite", "s016"⟩ .add (.loc ⟨"edgesFinite", "s017"⟩ 4) (.lit ⟨"edgesFinite", "s018"⟩ (.nat 1))), (.loc ⟨"edgesFinite", "s019"⟩ 5), (.loc ⟨"edgesFinite", "s020"⟩ 6), (.loc ⟨"edgesFinite", "s021"⟩ 7)]))] none)), (1, (.lit ⟨"edgesFinite", "s022"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"edgesFinite", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_edgesFinite» : Def := ⟨"edgesFinite", 6, .plain «body_edgesFinite»⟩

-- edgesForward(G, m, i, S)

def «body_edgesForward» : Expr :=
  (.caseOf ⟨"edgesForward", "s000"⟩ (.prim ⟨"edgesForward", "s001"⟩ .compare (.loc ⟨"edgesForward", "s002"⟩ 2) (.loc ⟨"edgesForward", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.letIn ⟨"edgesForward", "s004"⟩ (.get ⟨"edgesForward", "s005"⟩ (.loc ⟨"edgesForward", "s006"⟩ 1) (.loc ⟨"edgesForward", "s007"⟩ 3)) (.caseOf ⟨"edgesForward", "s008"⟩ (.call ⟨"edgesForward", "s009"⟩ 11 [(.loc ⟨"edgesForward", "s010"⟩ 5), (.get ⟨"edgesForward", "s011"⟩ (.loc ⟨"edgesForward", "s012"⟩ 0) (.lit ⟨"edgesForward", "s013"⟩ (.nat 0))), (.get ⟨"edgesForward", "s014"⟩ (.loc ⟨"edgesForward", "s015"⟩ 0) (.lit ⟨"edgesForward", "s016"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgesForward", "s017"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"edgesForward", "s018"⟩ 6 [(.loc ⟨"edgesForward", "s019"⟩ 3), (.loc ⟨"edgesForward", "s020"⟩ 4), (.prim ⟨"edgesForward", "s021"⟩ .add (.loc ⟨"edgesForward", "s022"⟩ 5) (.lit ⟨"edgesForward", "s023"⟩ (.nat 1))), (.loc ⟨"edgesForward", "s024"⟩ 6)]))] none))), (1, (.lit ⟨"edgesForward", "s025"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"edgesForward", "s026"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_edgesForward» : Def := ⟨"edgesForward", 4, .plain «body_edgesForward»⟩

-- edgesValid(G, n, m, i)

def «body_edgesValid» : Expr :=
  (.caseOf ⟨"edgesValid", "s000"⟩ (.prim ⟨"edgesValid", "s001"⟩ .compare (.loc ⟨"edgesValid", "s002"⟩ 3) (.loc ⟨"edgesValid", "s003"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"edgesValid", "s004"⟩ (.call ⟨"edgesValid", "s005"⟩ 4 [(.get ⟨"edgesValid", "s006"⟩ (.loc ⟨"edgesValid", "s007"⟩ 1) (.loc ⟨"edgesValid", "s008"⟩ 4)), (.loc ⟨"edgesValid", "s009"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"edgesValid", "s010"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"edgesValid", "s011"⟩ 7 [(.loc ⟨"edgesValid", "s012"⟩ 2), (.loc ⟨"edgesValid", "s013"⟩ 3), (.loc ⟨"edgesValid", "s014"⟩ 4), (.prim ⟨"edgesValid", "s015"⟩ .add (.loc ⟨"edgesValid", "s016"⟩ 5) (.lit ⟨"edgesValid", "s017"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"edgesValid", "s018"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"edgesValid", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_edgesValid» : Def := ⟨"edgesValid", 4, .plain «body_edgesValid»⟩

-- eq(a, b)

def «body_eq» : Expr :=
  (.caseOf ⟨"eq", "s000"⟩ (.prim ⟨"eq", "s001"⟩ .compare (.loc ⟨"eq", "s002"⟩ 0) (.loc ⟨"eq", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"eq", "s004"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"eq", "s005"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"eq", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_eq» : Def := ⟨"eq", 2, .plain «body_eq»⟩

-- finite(G, n, m, s, t, c)

def «body_finite» : Expr :=
  (.caseOf ⟨"finite", "s000"⟩ (.call ⟨"finite", "s001"⟩ 8 [(.len ⟨"finite", "s002"⟩ (.loc ⟨"finite", "s003"⟩ 5)), (.lit ⟨"finite", "s004"⟩ (.nat 5))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"finite", "s006"⟩ (.get ⟨"finite", "s007"⟩ (.loc ⟨"finite", "s008"⟩ 6) (.lit ⟨"finite", "s009"⟩ (.nat 1))) (.letIn ⟨"finite", "s010"⟩ (.get ⟨"finite", "s011"⟩ (.loc ⟨"finite", "s012"⟩ 7) (.lit ⟨"finite", "s013"⟩ (.nat 2))) (.letIn ⟨"finite", "s014"⟩ (.get ⟨"finite", "s015"⟩ (.loc ⟨"finite", "s016"⟩ 8) (.lit ⟨"finite", "s017"⟩ (.nat 3))) (.caseOf ⟨"finite", "s018"⟩ (.call ⟨"finite", "s019"⟩ 15 [(.loc ⟨"finite", "s020"⟩ 2), (.loc ⟨"finite", "s021"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s022"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s023"⟩ (.call ⟨"finite", "s024"⟩ 15 [(.loc ⟨"finite", "s025"⟩ 2), (.loc ⟨"finite", "s026"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s027"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s028"⟩ (.call ⟨"finite", "s029"⟩ 20 [(.loc ⟨"finite", "s030"⟩ 2), (.loc ⟨"finite", "s031"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s033"⟩ (.call ⟨"finite", "s034"⟩ 8 [(.get ⟨"finite", "s035"⟩ (.loc ⟨"finite", "s036"⟩ 5) (.prim ⟨"finite", "s037"⟩ .sub (.loc ⟨"finite", "s038"⟩ 10) (.lit ⟨"finite", "s039"⟩ (.nat 1)))), (.lit ⟨"finite", "s040"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s041"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s042"⟩ (.call ⟨"finite", "s043"⟩ 8 [(.get ⟨"finite", "s044"⟩ (.loc ⟨"finite", "s045"⟩ 6) (.prim ⟨"finite", "s046"⟩ .sub (.loc ⟨"finite", "s047"⟩ 12) (.lit ⟨"finite", "s048"⟩ (.nat 1)))), (.lit ⟨"finite", "s049"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s050"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s051"⟩ (.call ⟨"finite", "s052"⟩ 8 [(.get ⟨"finite", "s053"⟩ (.loc ⟨"finite", "s054"⟩ 6) (.prim ⟨"finite", "s055"⟩ .sub (.loc ⟨"finite", "s056"⟩ 12) (.lit ⟨"finite", "s057"⟩ (.nat 1)))), (.lit ⟨"finite", "s058"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s059"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s060"⟩ (.call ⟨"finite", "s061"⟩ 8 [(.get ⟨"finite", "s062"⟩ (.loc ⟨"finite", "s063"⟩ 7) (.prim ⟨"finite", "s064"⟩ .sub (.loc ⟨"finite", "s065"⟩ 14) (.lit ⟨"finite", "s066"⟩ (.nat 1)))), (.lit ⟨"finite", "s067"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s068"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s069"⟩ (.call ⟨"finite", "s070"⟩ 8 [(.get ⟨"finite", "s071"⟩ (.get ⟨"finite", "s072"⟩ (.loc ⟨"finite", "s073"⟩ 7) (.prim ⟨"finite", "s074"⟩ .sub (.loc ⟨"finite", "s075"⟩ 14) (.lit ⟨"finite", "s076"⟩ (.nat 1)))) (.lit ⟨"finite", "s077"⟩ (.nat 0))), (.lit ⟨"finite", "s078"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s079"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s080"⟩ (.call ⟨"finite", "s081"⟩ 8 [(.get ⟨"finite", "s082"⟩ (.get ⟨"finite", "s083"⟩ (.loc ⟨"finite", "s084"⟩ 8) (.prim ⟨"finite", "s085"⟩ .sub (.loc ⟨"finite", "s086"⟩ 15) (.lit ⟨"finite", "s087"⟩ (.nat 1)))) (.lit ⟨"finite", "s088"⟩ (.nat 1))), (.lit ⟨"finite", "s089"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s090"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s091"⟩ (.call ⟨"finite", "s092"⟩ 5 [(.loc ⟨"finite", "s093"⟩ 13), (.loc ⟨"finite", "s094"⟩ 15), (.lit ⟨"finite", "s095"⟩ (.nat 0)), (.loc ⟨"finite", "s096"⟩ 11), (.loc ⟨"finite", "s097"⟩ 10), (.loc ⟨"finite", "s098"⟩ 9)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s099"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"finite", "s100"⟩ (.get ⟨"finite", "s101"⟩ (.loc ⟨"finite", "s102"⟩ 10) (.prim ⟨"finite", "s103"⟩ .sub (.loc ⟨"finite", "s104"⟩ 18) (.lit ⟨"finite", "s105"⟩ (.nat 1)))) (.letIn ⟨"finite", "s106"⟩ (.call ⟨"finite", "s107"⟩ 1 [(.loc ⟨"finite", "s108"⟩ 15), (.loc ⟨"finite", "s109"⟩ 17), (.get ⟨"finite", "s110"⟩ (.loc ⟨"finite", "s111"⟩ 20) (.lit ⟨"finite", "s112"⟩ (.nat 4))), (.prim ⟨"finite", "s113"⟩ .sub (.loc ⟨"finite", "s114"⟩ 16) (.lit ⟨"finite", "s115"⟩ (.nat 1))), (.loc ⟨"finite", "s116"⟩ 18)]) (.caseOf ⟨"finite", "s117"⟩ (.caseOf ⟨"finite", "s118"⟩ (.call ⟨"finite", "s119"⟩ 8 [(.len ⟨"finite", "s120"⟩ (.loc ⟨"finite", "s121"⟩ 0)), (.lit ⟨"finite", "s122"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s123"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s124"⟩ (.call ⟨"finite", "s125"⟩ 8 [(.get ⟨"finite", "s126"⟩ (.loc ⟨"finite", "s127"⟩ 1) (.lit ⟨"finite", "s128"⟩ (.nat 0))), (.loc ⟨"finite", "s129"⟩ 21)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s130"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"finite", "s131"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s132"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s133"⟩ (.call ⟨"finite", "s134"⟩ 8 [(.prim ⟨"finite", "s135"⟩ .add (.get ⟨"finite", "s136"⟩ (.loc ⟨"finite", "s137"⟩ 1) (.lit ⟨"finite", "s138"⟩ (.nat 1))) (.get ⟨"finite", "s139"⟩ (.loc ⟨"finite", "s140"⟩ 2) (.lit ⟨"finite", "s141"⟩ (.nat 1)))), (.prim ⟨"finite", "s142"⟩ .add (.get ⟨"finite", "s143"⟩ (.loc ⟨"finite", "s144"⟩ 1) (.lit ⟨"finite", "s145"⟩ (.nat 2))) (.get ⟨"finite", "s146"⟩ (.loc ⟨"finite", "s147"⟩ 2) (.lit ⟨"finite", "s148"⟩ (.nat 0))))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finite", "s149"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"finite", "s150"⟩ ⟨"shortest", 1⟩ 0 (.loc ⟨"finite", "s151"⟩ 3)))] none))] none))))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none)))))] none)

def «definition_finite» : Def := ⟨"finite", 6, .plain «body_finite»⟩

-- finiteEdge(e, S, T, P)

def «body_finiteEdge» : Expr :=
  (.letIn ⟨"finiteEdge", "s000"⟩ (.get ⟨"finiteEdge", "s001"⟩ (.loc ⟨"finiteEdge", "s002"⟩ 0) (.lit ⟨"finiteEdge", "s003"⟩ (.nat 0))) (.letIn ⟨"finiteEdge", "s004"⟩ (.get ⟨"finiteEdge", "s005"⟩ (.loc ⟨"finiteEdge", "s006"⟩ 1) (.lit ⟨"finiteEdge", "s007"⟩ (.nat 1))) (.caseOf ⟨"finiteEdge", "s008"⟩ (.call ⟨"finiteEdge", "s009"⟩ 11 [(.loc ⟨"finiteEdge", "s010"⟩ 3), (.loc ⟨"finiteEdge", "s011"⟩ 1), (.loc ⟨"finiteEdge", "s012"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s013"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finiteEdge", "s014"⟩ (.call ⟨"finiteEdge", "s015"⟩ 0 [(.loc ⟨"finiteEdge", "s016"⟩ 5), (.loc ⟨"finiteEdge", "s017"⟩ 2), (.loc ⟨"finiteEdge", "s018"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s019"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"finiteEdge", "s020"⟩ (.call ⟨"finiteEdge", "s021"⟩ 8 [(.get ⟨"finiteEdge", "s022"⟩ (.loc ⟨"finiteEdge", "s023"⟩ 5) (.prim ⟨"finiteEdge", "s024"⟩ .sub (.loc ⟨"finiteEdge", "s025"⟩ 3) (.lit ⟨"finiteEdge", "s026"⟩ (.nat 1)))), (.lit ⟨"finiteEdge", "s027"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s028"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.caseOf ⟨"finiteEdge", "s029"⟩ (.call ⟨"finiteEdge", "s030"⟩ 8 [(.get ⟨"finiteEdge", "s031"⟩ (.loc ⟨"finiteEdge", "s032"⟩ 7) (.prim ⟨"finiteEdge", "s033"⟩ .sub (.loc ⟨"finiteEdge", "s034"⟩ 4) (.lit ⟨"finiteEdge", "s035"⟩ (.nat 1)))), (.lit ⟨"finiteEdge", "s036"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s037"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.caseOf ⟨"finiteEdge", "s038"⟩ (.call ⟨"finiteEdge", "s039"⟩ 8 [(.get ⟨"finiteEdge", "s040"⟩ (.loc ⟨"finiteEdge", "s041"⟩ 7) (.prim ⟨"finiteEdge", "s042"⟩ .sub (.loc ⟨"finiteEdge", "s043"⟩ 4) (.lit ⟨"finiteEdge", "s044"⟩ (.nat 1)))), (.lit ⟨"finiteEdge", "s045"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s046"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.caseOf ⟨"finiteEdge", "s047"⟩ (.call ⟨"finiteEdge", "s048"⟩ 8 [(.get ⟨"finiteEdge", "s049"⟩ (.loc ⟨"finiteEdge", "s050"⟩ 9) (.prim ⟨"finiteEdge", "s051"⟩ .sub (.loc ⟨"finiteEdge", "s052"⟩ 5) (.lit ⟨"finiteEdge", "s053"⟩ (.nat 1)))), (.lit ⟨"finiteEdge", "s054"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"finiteEdge", "s055"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.call ⟨"finiteEdge", "s056"⟩ 12 [(.get ⟨"finiteEdge", "s057"⟩ (.loc ⟨"finiteEdge", "s058"⟩ 11) (.prim ⟨"finiteEdge", "s059"⟩ .sub (.loc ⟨"finiteEdge", "s060"⟩ 7) (.lit ⟨"finiteEdge", "s061"⟩ (.nat 1)))), (.get ⟨"finiteEdge", "s062"⟩ (.loc ⟨"finiteEdge", "s063"⟩ 11) (.prim ⟨"finiteEdge", "s064"⟩ .sub (.loc ⟨"finiteEdge", "s065"⟩ 6) (.lit ⟨"finiteEdge", "s066"⟩ (.nat 1)))), (.get ⟨"finiteEdge", "s067"⟩ (.loc ⟨"finiteEdge", "s068"⟩ 8) (.lit ⟨"finiteEdge", "s069"⟩ (.nat 2)))]))] none))] none))] none))] none))] none))] none)))

def «definition_finiteEdge» : Def := ⟨"finiteEdge", 4, .plain «body_finiteEdge»⟩

-- forward(S, u, v)

def «body_forward» : Expr :=
  (.caseOf ⟨"forward", "s000"⟩ (.call ⟨"forward", "s001"⟩ 8 [(.get ⟨"forward", "s002"⟩ (.loc ⟨"forward", "s003"⟩ 0) (.prim ⟨"forward", "s004"⟩ .sub (.loc ⟨"forward", "s005"⟩ 1) (.lit ⟨"forward", "s006"⟩ (.nat 1)))), (.lit ⟨"forward", "s007"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"forward", "s008"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.call ⟨"forward", "s009"⟩ 8 [(.get ⟨"forward", "s010"⟩ (.loc ⟨"forward", "s011"⟩ 1) (.prim ⟨"forward", "s012"⟩ .sub (.loc ⟨"forward", "s013"⟩ 3) (.lit ⟨"forward", "s014"⟩ (.nat 1)))), (.lit ⟨"forward", "s015"⟩ (.nat 1))]))] none)

def «definition_forward» : Def := ⟨"forward", 3, .plain «body_forward»⟩

-- ineq(a, b, w)

def «body_ineq» : Expr :=
  (.call ⟨"ineq", "s000"⟩ 13 [(.prim ⟨"ineq", "s001"⟩ .add (.prim ⟨"ineq", "s002"⟩ .add (.get ⟨"ineq", "s003"⟩ (.loc ⟨"ineq", "s004"⟩ 1) (.lit ⟨"ineq", "s005"⟩ (.nat 0))) (.get ⟨"ineq", "s006"⟩ (.loc ⟨"ineq", "s007"⟩ 0) (.lit ⟨"ineq", "s008"⟩ (.nat 1)))) (.get ⟨"ineq", "s009"⟩ (.loc ⟨"ineq", "s010"⟩ 2) (.lit ⟨"ineq", "s011"⟩ (.nat 1)))), (.prim ⟨"ineq", "s012"⟩ .add (.prim ⟨"ineq", "s013"⟩ .add (.get ⟨"ineq", "s014"⟩ (.loc ⟨"ineq", "s015"⟩ 0) (.lit ⟨"ineq", "s016"⟩ (.nat 0))) (.get ⟨"ineq", "s017"⟩ (.loc ⟨"ineq", "s018"⟩ 2) (.lit ⟨"ineq", "s019"⟩ (.nat 0)))) (.get ⟨"ineq", "s020"⟩ (.loc ⟨"ineq", "s021"⟩ 1) (.lit ⟨"ineq", "s022"⟩ (.nat 1))))])

def «definition_ineq» : Def := ⟨"ineq", 3, .plain «body_ineq»⟩

-- le(a, b)

def «body_le» : Expr :=
  (.caseOf ⟨"le", "s000"⟩ (.prim ⟨"le", "s001"⟩ .compare (.loc ⟨"le", "s002"⟩ 0) (.loc ⟨"le", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"le", "s004"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"le", "s005"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"le", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_le» : Def := ⟨"le", 2, .plain «body_le»⟩

-- lt(a, b)

def «body_lt» : Expr :=
  (.caseOf ⟨"lt", "s000"⟩ (.prim ⟨"lt", "s001"⟩ .compare (.loc ⟨"lt", "s002"⟩ 0) (.loc ⟨"lt", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"lt", "s004"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"lt", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"lt", "s006"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_lt» : Def := ⟨"lt", 2, .plain «body_lt»⟩

-- mask(A, n)

def «body_mask» : Expr :=
  (.caseOf ⟨"mask", "s000"⟩ (.call ⟨"mask", "s001"⟩ 8 [(.len ⟨"mask", "s002"⟩ (.loc ⟨"mask", "s003"⟩ 0)), (.loc ⟨"mask", "s004"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"mask", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"mask", "s006"⟩ 16 [(.loc ⟨"mask", "s007"⟩ 1), (.loc ⟨"mask", "s008"⟩ 2), (.lit ⟨"mask", "s009"⟩ (.nat 0))]))] none)

def «definition_mask» : Def := ⟨"mask", 2, .plain «body_mask»⟩

-- maskLoop(A, n, i)

def «body_maskLoop» : Expr :=
  (.caseOf ⟨"maskLoop", "s000"⟩ (.prim ⟨"maskLoop", "s001"⟩ .compare (.loc ⟨"maskLoop", "s002"⟩ 2) (.loc ⟨"maskLoop", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"maskLoop", "s004"⟩ (.call ⟨"maskLoop", "s005"⟩ 13 [(.get ⟨"maskLoop", "s006"⟩ (.loc ⟨"maskLoop", "s007"⟩ 1) (.loc ⟨"maskLoop", "s008"⟩ 3)), (.lit ⟨"maskLoop", "s009"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"maskLoop", "s010"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"maskLoop", "s011"⟩ 16 [(.loc ⟨"maskLoop", "s012"⟩ 2), (.loc ⟨"maskLoop", "s013"⟩ 3), (.prim ⟨"maskLoop", "s014"⟩ .add (.loc ⟨"maskLoop", "s015"⟩ 4) (.lit ⟨"maskLoop", "s016"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"maskLoop", "s017"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"maskLoop", "s018"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_maskLoop» : Def := ⟨"maskLoop", 3, .plain «body_maskLoop»⟩

-- natok(a)

def «body_natok» : Expr :=
  (.call ⟨"natok", "s000"⟩ 13 [(.lit ⟨"natok", "s001"⟩ (.nat 0)), (.loc ⟨"natok", "s002"⟩ 0)])

def «definition_natok» : Def := ⟨"natok", 1, .plain «body_natok»⟩

-- negative(G, n, m, s, t, c)

def «body_negative» : Expr :=
  (.caseOf ⟨"negative", "s000"⟩ (.call ⟨"negative", "s001"⟩ 8 [(.len ⟨"negative", "s002"⟩ (.loc ⟨"negative", "s003"⟩ 5)), (.lit ⟨"negative", "s004"⟩ (.nat 5))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"negative", "s006"⟩ (.get ⟨"negative", "s007"⟩ (.loc ⟨"negative", "s008"⟩ 6) (.lit ⟨"negative", "s009"⟩ (.nat 1))) (.caseOf ⟨"negative", "s010"⟩ (.call ⟨"negative", "s011"⟩ 23 [(.loc ⟨"negative", "s012"⟩ 0), (.loc ⟨"negative", "s013"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s014"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"negative", "s015"⟩ (.call ⟨"negative", "s016"⟩ 14 [(.lit ⟨"negative", "s017"⟩ (.nat 0)), (.len ⟨"negative", "s018"⟩ (.get ⟨"negative", "s019"⟩ (.loc ⟨"negative", "s020"⟩ 8) (.lit ⟨"negative", "s021"⟩ (.nat 3))))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s022"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"negative", "s023"⟩ (.call ⟨"negative", "s024"⟩ 1 [(.loc ⟨"negative", "s025"⟩ 4), (.loc ⟨"negative", "s026"⟩ 6), (.get ⟨"negative", "s027"⟩ (.loc ⟨"negative", "s028"⟩ 9) (.lit ⟨"negative", "s029"⟩ (.nat 2))), (.prim ⟨"negative", "s030"⟩ .sub (.loc ⟨"negative", "s031"⟩ 5) (.lit ⟨"negative", "s032"⟩ (.nat 1))), (.loc ⟨"negative", "s033"⟩ 7)]) (.caseOf ⟨"negative", "s034"⟩ (.caseOf ⟨"negative", "s035"⟩ (.call ⟨"negative", "s036"⟩ 8 [(.len ⟨"negative", "s037"⟩ (.loc ⟨"negative", "s038"⟩ 0)), (.lit ⟨"negative", "s039"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s040"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"negative", "s041"⟩ (.call ⟨"negative", "s042"⟩ 8 [(.get ⟨"negative", "s043"⟩ (.loc ⟨"negative", "s044"⟩ 1) (.lit ⟨"negative", "s045"⟩ (.nat 0))), (.loc ⟨"negative", "s046"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s047"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"negative", "s048"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s049"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"negative", "s050"⟩ (.call ⟨"negative", "s051"⟩ 1 [(.loc ⟨"negative", "s052"⟩ 6), (.loc ⟨"negative", "s053"⟩ 8), (.get ⟨"negative", "s054"⟩ (.loc ⟨"negative", "s055"⟩ 11) (.lit ⟨"negative", "s056"⟩ (.nat 3))), (.loc ⟨"negative", "s057"⟩ 7), (.loc ⟨"negative", "s058"⟩ 4)]) (.caseOf ⟨"negative", "s059"⟩ (.caseOf ⟨"negative", "s060"⟩ (.call ⟨"negative", "s061"⟩ 8 [(.len ⟨"negative", "s062"⟩ (.loc ⟨"negative", "s063"⟩ 0)), (.lit ⟨"negative", "s064"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s065"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"negative", "s066"⟩ (.call ⟨"negative", "s067"⟩ 8 [(.get ⟨"negative", "s068"⟩ (.loc ⟨"negative", "s069"⟩ 1) (.lit ⟨"negative", "s070"⟩ (.nat 0))), (.loc ⟨"negative", "s071"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s072"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"negative", "s073"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s074"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"negative", "s075"⟩ (.call ⟨"negative", "s076"⟩ 14 [(.get ⟨"negative", "s077"⟩ (.loc ⟨"negative", "s078"⟩ 1) (.lit ⟨"negative", "s079"⟩ (.nat 1))), (.get ⟨"negative", "s080"⟩ (.loc ⟨"negative", "s081"⟩ 1) (.lit ⟨"negative", "s082"⟩ (.nat 2)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s083"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"negative", "s084"⟩ (.call ⟨"negative", "s085"⟩ 1 [(.loc ⟨"negative", "s086"⟩ 9), (.loc ⟨"negative", "s087"⟩ 11), (.get ⟨"negative", "s088"⟩ (.loc ⟨"negative", "s089"⟩ 14) (.lit ⟨"negative", "s090"⟩ (.nat 4))), (.prim ⟨"negative", "s091"⟩ .sub (.loc ⟨"negative", "s092"⟩ 10) (.lit ⟨"negative", "s093"⟩ (.nat 1))), (.loc ⟨"negative", "s094"⟩ 7)]) (.caseOf ⟨"negative", "s095"⟩ (.caseOf ⟨"negative", "s096"⟩ (.call ⟨"negative", "s097"⟩ 8 [(.len ⟨"negative", "s098"⟩ (.loc ⟨"negative", "s099"⟩ 0)), (.lit ⟨"negative", "s100"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s101"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"negative", "s102"⟩ (.call ⟨"negative", "s103"⟩ 8 [(.get ⟨"negative", "s104"⟩ (.loc ⟨"negative", "s105"⟩ 1) (.lit ⟨"negative", "s106"⟩ (.nat 0))), (.loc ⟨"negative", "s107"⟩ 15)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s108"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"negative", "s109"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"negative", "s110"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"negative", "s111"⟩ (.case ⟨"unbounded", 1⟩ 0 (.tuple []))))] none)))] none))] none)))] none)))] none))] none)))] none)

def «definition_negative» : Def := ⟨"negative", 6, .plain «body_negative»⟩

-- noPath(G, n, m, s, t, c)

def «body_noPath» : Expr :=
  (.caseOf ⟨"noPath", "s000"⟩ (.call ⟨"noPath", "s001"⟩ 8 [(.len ⟨"noPath", "s002"⟩ (.loc ⟨"noPath", "s003"⟩ 5)), (.lit ⟨"noPath", "s004"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"noPath", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"noPath", "s006"⟩ (.get ⟨"noPath", "s007"⟩ (.loc ⟨"noPath", "s008"⟩ 6) (.lit ⟨"noPath", "s009"⟩ (.nat 1))) (.caseOf ⟨"noPath", "s010"⟩ (.call ⟨"noPath", "s011"⟩ 15 [(.loc ⟨"noPath", "s012"⟩ 0), (.loc ⟨"noPath", "s013"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"noPath", "s014"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"noPath", "s015"⟩ (.call ⟨"noPath", "s016"⟩ 8 [(.get ⟨"noPath", "s017"⟩ (.loc ⟨"noPath", "s018"⟩ 1) (.prim ⟨"noPath", "s019"⟩ .sub (.loc ⟨"noPath", "s020"⟩ 6) (.lit ⟨"noPath", "s021"⟩ (.nat 1)))), (.lit ⟨"noPath", "s022"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"noPath", "s023"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"noPath", "s024"⟩ (.call ⟨"noPath", "s025"⟩ 8 [(.get ⟨"noPath", "s026"⟩ (.loc ⟨"noPath", "s027"⟩ 2) (.prim ⟨"noPath", "s028"⟩ .sub (.loc ⟨"noPath", "s029"⟩ 8) (.lit ⟨"noPath", "s030"⟩ (.nat 1)))), (.lit ⟨"noPath", "s031"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"noPath", "s032"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"noPath", "s033"⟩ (.call ⟨"noPath", "s034"⟩ 6 [(.loc ⟨"noPath", "s035"⟩ 5), (.loc ⟨"noPath", "s036"⟩ 7), (.lit ⟨"noPath", "s037"⟩ (.nat 0)), (.loc ⟨"noPath", "s038"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"noPath", "s039"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"noPath", "s040"⟩ (.case ⟨"no-path", 1⟩ 0 (.tuple []))))] none))] none))] none))] none)))] none)

def «definition_noPath» : Def := ⟨"noPath", 6, .plain «body_noPath»⟩

-- pot(A, n)

def «body_pot» : Expr :=
  (.caseOf ⟨"pot", "s000"⟩ (.call ⟨"pot", "s001"⟩ 8 [(.len ⟨"pot", "s002"⟩ (.loc ⟨"pot", "s003"⟩ 0)), (.loc ⟨"pot", "s004"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pot", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"pot", "s006"⟩ 21 [(.loc ⟨"pot", "s007"⟩ 1), (.loc ⟨"pot", "s008"⟩ 2), (.lit ⟨"pot", "s009"⟩ (.nat 0))]))] none)

def «definition_pot» : Def := ⟨"pot", 2, .plain «body_pot»⟩

-- potLoop(A, n, i)

def «body_potLoop» : Expr :=
  (.caseOf ⟨"potLoop", "s000"⟩ (.prim ⟨"potLoop", "s001"⟩ .compare (.loc ⟨"potLoop", "s002"⟩ 2) (.loc ⟨"potLoop", "s003"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"potLoop", "s004"⟩ (.call ⟨"potLoop", "s005"⟩ 22 [(.get ⟨"potLoop", "s006"⟩ (.loc ⟨"potLoop", "s007"⟩ 1) (.loc ⟨"potLoop", "s008"⟩ 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"potLoop", "s009"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"potLoop", "s010"⟩ 21 [(.loc ⟨"potLoop", "s011"⟩ 2), (.loc ⟨"potLoop", "s012"⟩ 3), (.prim ⟨"potLoop", "s013"⟩ .add (.loc ⟨"potLoop", "s014"⟩ 4) (.lit ⟨"potLoop", "s015"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"potLoop", "s016"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"potLoop", "s017"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_potLoop» : Def := ⟨"potLoop", 3, .plain «body_potLoop»⟩

-- signed(x)

def «body_signed» : Expr :=
  (.caseOf ⟨"signed", "s000"⟩ (.call ⟨"signed", "s001"⟩ 8 [(.len ⟨"signed", "s002"⟩ (.loc ⟨"signed", "s003"⟩ 0)), (.lit ⟨"signed", "s004"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"signed", "s005"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"signed", "s006"⟩ (.get ⟨"signed", "s007"⟩ (.loc ⟨"signed", "s008"⟩ 1) (.lit ⟨"signed", "s009"⟩ (.nat 0))) (.letIn ⟨"signed", "s010"⟩ (.get ⟨"signed", "s011"⟩ (.loc ⟨"signed", "s012"⟩ 2) (.lit ⟨"signed", "s013"⟩ (.nat 1))) (.caseOf ⟨"signed", "s014"⟩ (.call ⟨"signed", "s015"⟩ 17 [(.loc ⟨"signed", "s016"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"signed", "s017"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"signed", "s018"⟩ (.call ⟨"signed", "s019"⟩ 17 [(.loc ⟨"signed", "s020"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"signed", "s021"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"signed", "s022"⟩ (.call ⟨"signed", "s023"⟩ 8 [(.loc ⟨"signed", "s024"⟩ 3), (.lit ⟨"signed", "s025"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"signed", "s026"⟩ 8 [(.loc ⟨"signed", "s027"⟩ 3), (.lit ⟨"signed", "s028"⟩ (.nat 0))])), (1, (.lit ⟨"signed", "s029"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none))] none))))] none)

def «definition_signed» : Def := ⟨"signed", 1, .plain «body_signed»⟩

-- vertex(x, n)

def «body_vertex» : Expr :=
  (.caseOf ⟨"vertex", "s000"⟩ (.call ⟨"vertex", "s001"⟩ 13 [(.lit ⟨"vertex", "s002"⟩ (.nat 1)), (.loc ⟨"vertex", "s003"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"vertex", "s004"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"vertex", "s005"⟩ (.call ⟨"vertex", "s006"⟩ 13 [(.loc ⟨"vertex", "s007"⟩ 1), (.loc ⟨"vertex", "s008"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"vertex", "s009"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"vertex", "s010"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none)

def «definition_vertex» : Def := ⟨"vertex", 2, .plain «body_vertex»⟩

-- walk(G, m, ids, len, i, cur, a, b)

def «body_walk» : Expr :=
  (.caseOf ⟨"walk", "s000"⟩ (.prim ⟨"walk", "s001"⟩ .compare (.loc ⟨"walk", "s002"⟩ 4) (.loc ⟨"walk", "s003"⟩ 3)) ⟨"order", 3⟩ [(0, (.letIn ⟨"walk", "s004"⟩ (.get ⟨"walk", "s005"⟩ (.loc ⟨"walk", "s006"⟩ 3) (.loc ⟨"walk", "s007"⟩ 5)) (.caseOf ⟨"walk", "s008"⟩ (.call ⟨"walk", "s009"⟩ 23 [(.loc ⟨"walk", "s010"⟩ 0), (.loc ⟨"walk", "s011"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"walk", "s012"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s013"⟩ (.get ⟨"walk", "s014"⟩ (.loc ⟨"walk", "s015"⟩ 3) (.prim ⟨"walk", "s016"⟩ .sub (.loc ⟨"walk", "s017"⟩ 1) (.lit ⟨"walk", "s018"⟩ (.nat 1)))) (.caseOf ⟨"walk", "s019"⟩ (.call ⟨"walk", "s020"⟩ 8 [(.get ⟨"walk", "s021"⟩ (.loc ⟨"walk", "s022"⟩ 0) (.lit ⟨"walk", "s023"⟩ (.nat 0))), (.loc ⟨"walk", "s024"⟩ 9)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"walk", "s025"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"walk", "s026"⟩ (.get ⟨"walk", "s027"⟩ (.loc ⟨"walk", "s028"⟩ 1) (.lit ⟨"walk", "s029"⟩ (.nat 2))) (.call ⟨"walk", "s030"⟩ 24 [(.loc ⟨"walk", "s031"⟩ 6), (.loc ⟨"walk", "s032"⟩ 7), (.loc ⟨"walk", "s033"⟩ 8), (.loc ⟨"walk", "s034"⟩ 9), (.prim ⟨"walk", "s035"⟩ .add (.loc ⟨"walk", "s036"⟩ 10) (.lit ⟨"walk", "s037"⟩ (.nat 1))), (.get ⟨"walk", "s038"⟩ (.loc ⟨"walk", "s039"⟩ 2) (.lit ⟨"walk", "s040"⟩ (.nat 1))), (.prim ⟨"walk", "s041"⟩ .add (.loc ⟨"walk", "s042"⟩ 12) (.get ⟨"walk", "s043"⟩ (.loc ⟨"walk", "s044"⟩ 0) (.lit ⟨"walk", "s045"⟩ (.nat 0)))), (.prim ⟨"walk", "s046"⟩ .add (.loc ⟨"walk", "s047"⟩ 13) (.get ⟨"walk", "s048"⟩ (.loc ⟨"walk", "s049"⟩ 0) (.lit ⟨"walk", "s050"⟩ (.nat 1))))])))] none)))] none))), (1, (.tup ⟨"walk", "s051"⟩ [(.loc ⟨"walk", "s052"⟩ 6), (.loc ⟨"walk", "s053"⟩ 7), (.loc ⟨"walk", "s054"⟩ 8)])), (2, (.lit ⟨"walk", "s055"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_walk» : Def := ⟨"walk", 8, .plain «body_walk»⟩

def program : Program := ⟨[⟨"shortest", 1⟩, ⟨"no-path", 1⟩, ⟨"unbounded", 1⟩], [«definition_backward», «definition_boundedWalk», «definition_check», «definition_dispatch», «definition_edgeValid», «definition_edgesFinite», «definition_edgesForward», «definition_edgesValid», «definition_eq», «definition_finite», «definition_finiteEdge», «definition_forward», «definition_ineq», «definition_le», «definition_lt», «definition_mask», «definition_maskLoop», «definition_natok», «definition_negative», «definition_noPath», «definition_pot», «definition_potLoop», «definition_signed», «definition_vertex», «definition_walk»], 2⟩

theorem «backward_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_backward») :=
  value_plain (d := «definition_backward») rfl rfl

#print axioms «backward_value»

theorem «boundedWalk_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_boundedWalk») :=
  value_plain (d := «definition_boundedWalk») rfl rfl

#print axioms «boundedWalk_value»

theorem «check_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

#print axioms «check_value»

theorem «dispatch_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_dispatch») :=
  value_plain (d := «definition_dispatch») rfl rfl

#print axioms «dispatch_value»

theorem «edgeValid_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_edgeValid») :=
  value_plain (d := «definition_edgeValid») rfl rfl

#print axioms «edgeValid_value»

theorem «edgesFinite_value» (vs : List Value) : program.value 5 vs = (ev program.value vs «body_edgesFinite») :=
  value_plain (d := «definition_edgesFinite») rfl rfl

#print axioms «edgesFinite_value»

theorem «edgesForward_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_edgesForward») :=
  value_plain (d := «definition_edgesForward») rfl rfl

#print axioms «edgesForward_value»

theorem «edgesValid_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_edgesValid») :=
  value_plain (d := «definition_edgesValid») rfl rfl

#print axioms «edgesValid_value»

theorem «eq_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_eq») :=
  value_plain (d := «definition_eq») rfl rfl

#print axioms «eq_value»

theorem «finite_value» (vs : List Value) : program.value 9 vs = (ev program.value vs «body_finite») :=
  value_plain (d := «definition_finite») rfl rfl

#print axioms «finite_value»

theorem «finiteEdge_value» (vs : List Value) : program.value 10 vs = (ev program.value vs «body_finiteEdge») :=
  value_plain (d := «definition_finiteEdge») rfl rfl

#print axioms «finiteEdge_value»

theorem «forward_value» (vs : List Value) : program.value 11 vs = (ev program.value vs «body_forward») :=
  value_plain (d := «definition_forward») rfl rfl

#print axioms «forward_value»

theorem «ineq_value» (vs : List Value) : program.value 12 vs = (ev program.value vs «body_ineq») :=
  value_plain (d := «definition_ineq») rfl rfl

#print axioms «ineq_value»

theorem «le_value» (vs : List Value) : program.value 13 vs = (ev program.value vs «body_le») :=
  value_plain (d := «definition_le») rfl rfl

#print axioms «le_value»

theorem «lt_value» (vs : List Value) : program.value 14 vs = (ev program.value vs «body_lt») :=
  value_plain (d := «definition_lt») rfl rfl

#print axioms «lt_value»

theorem «mask_value» (vs : List Value) : program.value 15 vs = (ev program.value vs «body_mask») :=
  value_plain (d := «definition_mask») rfl rfl

#print axioms «mask_value»

theorem «maskLoop_value» (vs : List Value) : program.value 16 vs = (ev program.value vs «body_maskLoop») :=
  value_plain (d := «definition_maskLoop») rfl rfl

#print axioms «maskLoop_value»

theorem «natok_value» (vs : List Value) : program.value 17 vs = (ev program.value vs «body_natok») :=
  value_plain (d := «definition_natok») rfl rfl

#print axioms «natok_value»

theorem «negative_value» (vs : List Value) : program.value 18 vs = (ev program.value vs «body_negative») :=
  value_plain (d := «definition_negative») rfl rfl

#print axioms «negative_value»

theorem «noPath_value» (vs : List Value) : program.value 19 vs = (ev program.value vs «body_noPath») :=
  value_plain (d := «definition_noPath») rfl rfl

#print axioms «noPath_value»

theorem «pot_value» (vs : List Value) : program.value 20 vs = (ev program.value vs «body_pot») :=
  value_plain (d := «definition_pot») rfl rfl

#print axioms «pot_value»

theorem «potLoop_value» (vs : List Value) : program.value 21 vs = (ev program.value vs «body_potLoop») :=
  value_plain (d := «definition_potLoop») rfl rfl

#print axioms «potLoop_value»

theorem «signed_value» (vs : List Value) : program.value 22 vs = (ev program.value vs «body_signed») :=
  value_plain (d := «definition_signed») rfl rfl

#print axioms «signed_value»

theorem «vertex_value» (vs : List Value) : program.value 23 vs = (ev program.value vs «body_vertex») :=
  value_plain (d := «definition_vertex») rfl rfl

#print axioms «vertex_value»

theorem «walk_value» (vs : List Value) : program.value 24 vs = (ev program.value vs «body_walk») :=
  value_plain (d := «definition_walk») rfl rfl

#print axioms «walk_value»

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
