import Shelf4.Pell.Program
import PellCaps673
namespace LoomE4.PellShape681
open PellGrant673
abbrev prog:=PellGenerated.program
abbrev Shapes:=Nat→Shape
mutual
def sh (calls:Shapes):Nat→Expr→Shape
 | 0,_=>.empty
 | k+1,.loc .. => .event 0
 | k+1,.lit .. => .event 0
 | k+1,.letIn _ a b => .seq (sh calls k a) (sh calls k b)
 | k+1,.prim _ op a b => .seq (.seq (sh calls k a) (sh calls k b)) (.event (match op with | .mul=>1 | .add=>2 | .sub=>2 | _=>3))
 | k+1,.get _ a b=>.seq (.seq (sh calls k a) (sh calls k b)) (.event 4)
 | k+1,.len _ a=>.seq (sh calls k a) (.event 5)
 | k+1,.cas _ _ _ a=>.seq (sh calls k a) (.event 6)
 | k+1,.tup _ es=>.seq (shList calls k es) (.event 7)
 | k+1,.call _ f es=>.seq (.seq (shList calls k es) (.event 0)) (calls f)
 | k+1,.caseOf _ a _ arms els=>.seq (sh calls k a) (.branch (arms.foldr (fun a acc => .branch (sh calls k a.2) acc) .empty) (match els with | none=>.empty | some b=>sh calls k b))
def shList (calls:Shapes):Nat→List Expr→Shape
 | 0,_=>.empty
 | _+1,[]=>.empty
 | k+1,e::es=>.seq (sh calls k e) (shList calls k es)
end

def shArms (calls:Shapes)(k:Nat)(arms:List (Nat×Expr)):Shape:=arms.foldr (fun a acc=>.branch (sh calls k a.2) acc) .empty

def shRules (calls:Shapes)(k:Nat):List Rule→Shape
 | []=>.empty
 | r::rs=>.branch (sh calls k r.body) (shRules calls k rs)
def bodyShape (calls:Shapes)(k f:Nat):Shape:=match prog.defs[f]? with
 | none=>.empty
 | some d=>match d.body with | .plain e=>sh calls k e | .ruled rs=>shRules calls k rs
def calls:Nat→Shapes
 | 0=>fun _=>.empty
 | k+1=>fun f=>if f=3 ∨ f=4 then .event 7 else bodyShape (calls k) 100 f

def actualMain:=bodyShape (calls 4) 100 5
def actualLoop:=bodyShape (calls 4) 100 4
def actualFinish:=bodyShape (calls 4) 100 3
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem actual_main_cap : cap actualMain=mainCap:=by funext i;rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
theorem actual_loop_cap : cap actualLoop=loopCap:=by funext i;rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
theorem actual_finish_cap : cap actualFinish=finishCap:=by funext i;rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
#print axioms actual_main_cap
#print axioms actual_loop_cap
#print axioms actual_finish_cap
end LoomE4.PellShape681
