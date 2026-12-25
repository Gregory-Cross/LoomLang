import Shelf.Walk.Price.Dispatch
import Shelf.Walk.Price.NoPath
import Shelf.Walk.Price.EdgeForward
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxHeartbeats 10000000
set_option maxRecDepth 50000

def width (n m k M:Nat):Nat:=bits (max 6 (max n (max m (max k (max M (max (3*M) ((k+1)*M)))))))
def sharpNoPath (n m M:Nat):Pair:=
 let B:=width n m 0 M
 entryQuote.price+checkBill B m (noPathBill B n (edgesForwardBill B m))
def graphForm (n M s t:Nat)(G:List Edges.Edge):Prop:=1≤n ∧ 1≤s ∧ s≤n ∧ 1≤t ∧ t≤n ∧ GraphOK n M G
def finiteForm (n M:Nat)(xs ys:List Nat)(ps:List (Nat×Nat))(ids:List Nat):Prop:=
 xs.length=n ∧ ys.length=n ∧ ps.length=n ∧ (∀ x∈xs,x≤M) ∧ (∀ y∈ys,y≤M) ∧
 (∀ p∈ps,p.1≤M ∧ p.2≤M) ∧ (∀ i∈ids,i≤M)
def noPathForm (n M:Nat)(xs:List Nat):Prop:=xs.length=n ∧ (∀ x∈xs,x≤M)
theorem edgeEndpoint_of_ok {n M:Nat}{e:Edges.Edge}(h:EdgeOK n M e):EndpointOK n M e:=⟨h.1,h.2.1,h.2.2.1,h.2.2.2.1,h.2.2.2.2.1,h.2.2.2.2.2.1⟩
theorem sizeFacts (n m k M:Nat):
 bits 6≤width n m k M ∧ bits n≤width n m k M ∧ bits m≤width n m k M ∧
 bits k≤width n m k M ∧ bits M≤width n m k M ∧ bits (3*M)≤width n m k M ∧
 bits ((k+1)*M)≤width n m k M := by
 unfold width
 repeat' apply And.intro
 all_goals apply bits_mono;omega

theorem returnsNoPath (n M s t:Nat)(G:List Edges.Edge)(xs:List Nat)
 (hg:graphForm n M s t G)(hf:noPathForm n M xs):
 ∃ v p,Returns program (entryInput n s t G (.tuple [.nat 1,nv xs])) v p ∧ p≤sharpNoPath n G.length M:=by
 obtain ⟨hn1,hs1,hs,ht1,ht,hgraph⟩:=hg
 obtain ⟨hxl,hx⟩:=hf
 let B:=width n G.length 0 M
 obtain ⟨h6,hn,hm,hk,hM,hM3,hCap⟩:=sizeFacts n G.length 0 M
 have hxb:∀ x∈xs,bits x≤B:=fun x h=>hsmall (hx x h) hM
 obtain ⟨ev,hEv,hEdge⟩:=edgesForward_call B n M 0 G xs (fun e he=>edgeEndpoint_of_ok (hgraph e he)) hxl hxb (Nat.zero_le _) hm hn hM3 h6
 obtain ⟨v,hno⟩:=noPath_call B n s t G xs hxb hxl hs1 hs ht1 ht hn h6 ev (edgesForwardBill B G.length) hEv (by simpa using hEdge)
 let P:=noPathBill B n (edgesForwardBill B G.length)
 have hd:=dispatch_call B n s t 1 G [nv xs] v P (by decide) h6 hno
 obtain ⟨p,hp,hb⟩:=check_call B n M s t G (.tuple [.nat 1,nv xs]) v P hn1 hs1 hs ht1 ht hgraph hn hm hM h6 hd
 exact ⟨v,entryQuote.price+p,program_returns_whole (e:=checkBody) rfl rfl hp,leA (leR _) hb⟩

theorem coversReturn {x:Value}{B k:Pair}(h:∃ v p,Returns program x v p ∧ p≤B)(hk:B≤k):
 ∃ o v p,Runs program none x k o ∧ (∀ o',Runs program none x k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤B:=by
 obtain ⟨v,p,hp,hb⟩:=h
 obtain ⟨o,ho,hu,hfinish,_⟩:=hp k
 obtain ⟨hr,ht,_⟩:=hfinish (leT hb hk)
 exact ⟨o,v,p,ho,hu,hr,ht,hb⟩
end LoomE3.WalkAllowance
