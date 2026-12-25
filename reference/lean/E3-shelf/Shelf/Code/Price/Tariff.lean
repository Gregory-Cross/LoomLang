import Shelf.Price.Bounds
import Shelf.Price.Rounds
import Shelf.Code.Program
import LoomE3.Width
set_option linter.all false
namespace LoomE3.CodeAllowance
open Bounds
open ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 16000000
def u : Pair:=⟨1,0⟩
def qB (B:Nat):Pair:=⟨4*B+4+4*bits (4*B+4),2⟩
def aB (B:Nat):Pair:=⟨5*B+3+4*bits (4*B+4),B⟩
def gB (B:Nat):Pair:=⟨B+2,0⟩
def lB (B:Nat):Pair:=⟨B+1,B⟩
def sumB (k:Nat)(p:Pair):Pair:=⟨k*p.W,k*p.C⟩
def roundEnd (B:Nat):Pair:=sumB 3 u+qB B
def phaseWeight (B:Nat):Pair:=sumB 12 u+qB B+sumB 2 (aB B)+gB B
def phasePow (B:Nat):Pair:=sumB 10 u+qB B+sumB 2 (aB B)
def tariff (B:Nat):Tariff:=fun _ q=>match q.row with
 | .compareDifferentWidth | .compareSameWidth | .compareWrongKind=>qB B
 | .addNatural | .addWrongKind=>aB B
 | .getInside | .getOutside | .getWrongKind=>gB B
 | .lengthTuple | .lengthWrongKind=>lB B
 | .caseForm=>⟨3,2⟩
 | _=>u
theorem cmpQ_bound {x y B:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (compareQuote x y).price≤qB B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 unfold compareQuote qB
 dsimp only
 split <;> simp only [Quote.price,Quote.known,Pair.le_def] <;> omega
theorem add_bound {x y B:Nat}(hx:bits x≤B)(hy:bits y≤B)(hr:bits (x+y)≤B):
 (addQuote x y).price≤aB B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 simp [addQuote,Quote.price,aB,Pair.le_def]
 omega
theorem get_bound {xs:List Value}{i B:Nat}(hi:bits i≤B)(h:i<xs.length):
 (getEvent (.tuple xs) (.nat i)).1.price≤gB B:=by
 simp [getEvent,List.getElem?_eq_getElem h,Quote.price,Quote.known,gB,Pair.le_def]
 omega
theorem natcmp_tariff (B x y:Nat):tariff B ⟨"",""⟩ (compareQuote x y)=qB B:=by
 unfold compareQuote;dsimp only;split <;> rfl
theorem cmp_tariff (B x y:Nat)(s:Site):tariff B s (compareQuote x y)=qB B:=by
 unfold compareQuote;dsimp only;split <;> rfl
def rowV (xs:List Nat):Value:=.tuple (xs.map Value.nat)
def atN (xs:List Nat)(i:Nat):Nat:=xs[i]?.getD 0
theorem get_row (xs:List Nat)(i:Nat)(hi:i<xs.length):
 getEvent (rowV xs) (.nat i) = (.known .getInside (2+bits i) 0,.nat (atN xs i)) :=by
 simp [rowV,getEvent,atN,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(xs.map Value.nat).length by simp;exact hi)]
theorem sumB_succ (k:Nat)(p:Pair):sumB (k+1) p=sumB k p+p:=by
 apply Pair.ext' <;> simp [sumB,Nat.add_mul]
end LoomE3.CodeAllowance
