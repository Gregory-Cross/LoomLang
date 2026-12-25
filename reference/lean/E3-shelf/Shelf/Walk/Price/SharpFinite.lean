import Shelf.Walk.Price.SharpNoPath
import Shelf.Walk.Price.Finite
import Shelf.Walk.Price.EdgeFinite
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxHeartbeats 10000000
set_option maxRecDepth 50000
def sharpFinite (n m k M:Nat):Pair:=
 let B:=width n m k M
 entryQuote.price+checkBill B m (finiteBill B n k (edgesFiniteBill B m))
theorem returnsFinite (n M s t:Nat)(G:List Edges.Edge)(xs ys:List Nat)(ps:List (Nat×Nat))(ids:List Nat)
 (hg:graphForm n M s t G)(hf:finiteForm n M xs ys ps ids):
 ∃ v p,Returns program (entryInput n s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids])) v p ∧ p≤sharpFinite n G.length ids.length M:=by
 obtain ⟨hn1,hs1,hs,ht1,ht,hgraph⟩:=hg
 obtain ⟨hxl,hyl,hpl,hx,hy,hP,hI⟩:=hf
 let B:=width n G.length ids.length M
 obtain ⟨h6,hn,hm,hk,hM,hM3,hCap⟩:=sizeFacts n G.length ids.length M
 have hxb:∀ x∈xs,bits x≤B:=fun x h=>hsmall (hx x h) hM
 have hyb:∀ y∈ys,bits y≤B:=fun y h=>hsmall (hy y h) hM
 have hib:∀ i∈ids,bits i≤B:=fun i h=>hsmall (hI i h) hM
 obtain ⟨ev,hEv,hEdge⟩:=edgesFinite_call B n M 0 G xs ys ps (fun e he=>edgeEndpoint_of_ok (hgraph e he)) hxl hyl hpl hxb hyb hP (Nat.zero_le _) hm hn hM3 h6
 obtain ⟨v,hfin⟩:=finite_call B n M s t G xs ys ps ids (fun e he=>edgeCap_of_ok (hgraph e he)) hib hxb hyb hP hxl hyl hpl hs1 hs ht1 ht hn hm hM hk hCap h6 ev (edgesFiniteBill B G.length) hEv (by simpa using hEdge)
 let P:=finiteBill B n ids.length (edgesFiniteBill B G.length)
 have hd:=dispatch_call B n s t 0 G [nv xs,nv ys,pvs ps,nv ids] v P (by decide) h6 hfin
 obtain ⟨p,hp,hb⟩:=check_call B n M s t G (.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids]) v P hn1 hs1 hs ht1 ht hgraph hn hm hM h6 hd
 exact ⟨v,entryQuote.price+p,program_returns_whole (e:=checkBody) rfl rfl hp,leA (leR _) hb⟩

end LoomE3.WalkAllowance
