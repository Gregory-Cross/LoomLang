import Shelf.Walk.Price.SharpNoPath
import Shelf.Walk.Price.Negative
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxHeartbeats 10000000
set_option maxRecDepth 50000
def longest (pre cyc post:Nat):Nat:=max pre (max cyc post)
def sharpNegative (n m M pre cyc post:Nat):Pair:=
 let B:=width n m (longest pre cyc post) M
 entryQuote.price+checkBill B m (negativeBill B pre cyc post)
def negativeForm (M v:Nat)(pre cyc post:List Nat):Prop:=v≤M ∧ (∀ x∈pre,x≤M) ∧ (∀ x∈cyc,x≤M) ∧ (∀ x∈post,x≤M)
theorem returnsNegative (n M s t v:Nat)(G:List Edges.Edge)(pre cyc post:List Nat)
 (hg:graphForm n M s t G)(hf:negativeForm M v pre cyc post):
 ∃ out p,Returns program (entryInput n s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post])) out p ∧ p≤sharpNegative n G.length M pre.length cyc.length post.length:=by
 obtain ⟨hn1,hs1,hs,ht1,ht,hgraph⟩:=hg
 obtain ⟨hv,hp,hc,hq⟩:=hf
 let k:=longest pre.length cyc.length post.length
 let B:=width n G.length k M
 obtain ⟨h6,hn,hm,hk,hM,hM3,hCap⟩:=sizeFacts n G.length k M
 have hpl:pre.length≤k:=by unfold k longest;omega
 have hcl:cyc.length≤k:=by unfold k longest;omega
 have hql:post.length≤k:=by unfold k longest;omega
 have hpa:bits (pre.length*M)≤B:=hsmall (Nat.mul_le_mul_right M (by omega)) hCap
 have hca:bits (cyc.length*M)≤B:=hsmall (Nat.mul_le_mul_right M (by omega)) hCap
 have hqa:bits (post.length*M)≤B:=hsmall (Nat.mul_le_mul_right M (by omega)) hCap
 have hge:∀ e∈G,EdgeCap n M e:=fun e he=>by
  have hh:=hgraph e he
  exact ⟨hh.2.1,hh.2.2.2.1,hh.2.2.2.2.1,hh.2.2.2.2.2.1⟩
 obtain ⟨out,hout⟩:=negative_call B n M s t v G pre cyc post hge (fun x hx=>hsmall (hp x hx) hM) (fun x hx=>hsmall (hc x hx) hM) (fun x hx=>hsmall (hq x hx) hM) hs ht hn hm hM (hsmall hv hM) (hsmall hpl hk) (hsmall hcl hk) (hsmall hql hk) hpa hca hqa h6
 let P:=negativeBill B pre.length cyc.length post.length
 have hd:=dispatch_call B n s t 2 G [.nat v,nv pre,nv cyc,nv post] out P (by decide) h6 hout
 obtain ⟨p,hp,hb⟩:=check_call B n M s t G (.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post]) out P hn1 hs1 hs ht1 ht hgraph hn hm hM h6 hd
 exact ⟨out,entryQuote.price+p,program_returns_whole (e:=checkBody) rfl rfl hp,leA (leR _) hb⟩
end LoomE3.WalkAllowance
