import Allowance09_650
import NegativeAllowance650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxHeartbeats 10000000
set_option maxRecDepth 50000

theorem every_covering_finite09 (n M s t:Nat)(G:List Edges.Edge)(xs ys:List Nat)(ps:List (Nat×Nat))(ids:List Nat)
 (hg:graphForm n M s t G)(hf:finiteForm n M xs ys ps ids)(k:Pair)(hk:grantFinite09 n G.length ids.length M≤k):
 ∃ o v p,Runs program none (entryInput n s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids])) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤grantFinite09 n G.length ids.length M:=
 coversReturn (sufficientFinite09 n M s t G xs ys ps ids hg hf) hk

theorem every_covering_nopath09 (n M s t:Nat)(G:List Edges.Edge)(xs:List Nat)
 (hg:graphForm n M s t G)(hf:noPathForm n M xs)(k:Pair)(hk:grantNoPath09 n G.length M≤k):
 ∃ o v p,Runs program none (entryInput n s t G (.tuple [.nat 1,nv xs])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 1,nv xs])) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤grantNoPath09 n G.length M:=
 coversReturn (sufficientNoPath09 n M s t G xs hg hf) hk

theorem every_covering_negative09 (n M s t v:Nat)(G:List Edges.Edge)(pre cyc post:List Nat)
 (hg:graphForm n M s t G)(hf:negativeForm M v pre cyc post)(k:Pair)(hk:grantNegative09 n G.length M pre.length cyc.length post.length≤k):
 ∃ o out p,Runs program none (entryInput n s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post])) k o ∧
 (∀ o',Runs program none (entryInput n s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post])) k o'→o'=o) ∧
 o.result=.returned out ∧ total o.trace=p ∧ p≤grantNegative09 n G.length M pre.length cyc.length post.length:=
 coversReturn (sufficientNegative09 n M s t v G pre cyc post hg hf) hk
#print axioms every_covering_finite09
#print axioms every_covering_nopath09
#print axioms every_covering_negative09
end LoomE3.Walk650
