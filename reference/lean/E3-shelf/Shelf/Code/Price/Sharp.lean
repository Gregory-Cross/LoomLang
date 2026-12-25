import Shelf.Code.Price.Main
/- The allowance as it comes out of the parts of the program. `Allowance.lean` has the short form. -/
set_option linter.all false
namespace LoomE3.CodeAllowance
open Bounds ShelfCode
set_option maxHeartbeats 10000000
set_option maxRecDepth 40000

def width (n m d:Nat):Nat:=bits (max 6 (max n (max m (max (2^m) d))))
def sharp (n m d:Nat):Pair:=entryQuote.price+mainBill (width n m d) m n

/-- The right form. It constrains
the shape but *not* the truth of evidence submitted for a distance. -/
def Formed (n m:Nat)(G W:List (List Nat))(coef wd:List Nat):Prop:=
 G.length=m ∧ (∀ xs∈G,xs.length=n ∧ ∀ x∈xs,x<2) ∧
 coef.length=m ∧ (∀ x∈coef,x<2) ∧ wd.length=n ∧ (∀ x∈wd,x<2) ∧
 W.length=2^m ∧ (∀ xs∈W,xs.length=n ∧ ∀ x∈xs,x<2)

/-- All canonical right-formed plain certificates, including false ones, finish
under an adequate unmarked logical grant. No semantic validity assumption. -/
theorem returns_within (n m d:Nat)(G W:List (List Nat))(coef wd:List Nat)
 (h:Formed n m G W coef wd):
 ∃ v p,Returns program (mainInput n d G coef wd W) v p ∧ p≤sharp n m d:=by
 obtain ⟨hGl,hG,hc,hBits,hw,hwBits,hwl,hWrows⟩:=h
 let B:=width n m d
 have h6:bits 6≤B:=bits_mono (by show 6≤max 6 (max n (max m (max (2^m) d))); omega)
 have hm:bits m≤B:=bits_mono (by show m≤max 6 (max n (max m (max (2^m) d))); omega)
 have hn:bits n≤B:=bits_mono (by show n≤max 6 (max n (max m (max (2^m) d))); omega)
 have hd:bits d≤B:=bits_mono (by show d≤max 6 (max n (max m (max (2^m) d))); omega)
 have hW:bits (2^m)≤B:=bits_mono (by show (2^m)≤max 6 (max n (max m (max (2^m) d))); omega)
 obtain ⟨v,p,hp,hb⟩:=main_call_bound B m n d G W coef wd hGl hG hc hBits hw hwBits hwl hWrows hm hn hd hW h6
 exact ⟨v,entryQuote.price+p,program_returns_whole (d:=checkDef) (e:=checkBody) rfl rfl hp,leA (leR _) hb⟩

theorem sharp_enough (n m d:Nat)(G W:List (List Nat))(coef wd:List Nat)
 (h:Formed n m G W coef wd)(k:Pair)(hk:sharp n m d≤k):
 ∃ o v p,Runs program none (mainInput n d G coef wd W) k o ∧
 (∀ o',Runs program none (mainInput n d G coef wd W) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤sharp n m d:=by
 obtain ⟨v,p,hp,hb⟩:=returns_within n m d G W coef wd h
 obtain ⟨o,ho,hu,hfinish,_⟩:=hp k
 obtain ⟨hr,ht,_⟩:=hfinish (leT hb hk)
 exact ⟨o,v,p,ho,hu,hr,ht,hb⟩
end LoomE3.CodeAllowance
