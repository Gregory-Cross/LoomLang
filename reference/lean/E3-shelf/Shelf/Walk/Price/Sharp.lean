import Shelf.Walk.Price.SharpFinite
import Shelf.Walk.Price.SharpNegative
/- The allowances for the three kinds of certificate as they come out of the parts of the program. `Allowance.lean` has one short form for all. -/
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxHeartbeats 10000000
set_option maxRecDepth 50000

theorem enoughFinite (n M s t:Nat)(G:List Edges.Edge)(xs ys:List Nat)(ps:List (Nat×Nat))(ids:List Nat)
 (hg:graphForm n M s t G)(hf:finiteForm n M xs ys ps ids)(k:Pair)(hk:sharpFinite n G.length ids.length M≤k):
 ∃ o v p,Runs program none (entryInput n s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids])) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤sharpFinite n G.length ids.length M:=
 coversReturn (returnsFinite n M s t G xs ys ps ids hg hf) hk

theorem enoughNoPath (n M s t:Nat)(G:List Edges.Edge)(xs:List Nat)
 (hg:graphForm n M s t G)(hf:noPathForm n M xs)(k:Pair)(hk:sharpNoPath n G.length M≤k):
 ∃ o v p,Runs program none (entryInput n s t G (.tuple [.nat 1,nv xs])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 1,nv xs])) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤sharpNoPath n G.length M:=
 coversReturn (returnsNoPath n M s t G xs hg hf) hk

theorem enoughNegative (n M s t v:Nat)(G:List Edges.Edge)(pre cyc post:List Nat)
 (hg:graphForm n M s t G)(hf:negativeForm M v pre cyc post)(k:Pair)(hk:sharpNegative n G.length M pre.length cyc.length post.length≤k):
 ∃ o out p,Runs program none (entryInput n s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post])) k o'→o'=o) ∧
 o.result=.returned out ∧ total o.trace=p ∧ p≤sharpNegative n G.length M pre.length cyc.length post.length:=
 coversReturn (returnsNegative n M s t v G pre cyc post hg hf) hk
end LoomE3.WalkAllowance
