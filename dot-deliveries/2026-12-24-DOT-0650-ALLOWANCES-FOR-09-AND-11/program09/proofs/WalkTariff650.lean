import Loop650
import LoomE3.Width
import Shelf.Walk.ShortestShelf
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 40000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def U : Pair:=⟨1,0⟩
def Q (B:Nat):Pair:=⟨4*B+4+4*bits (4*B+4),2⟩
def A (B:Nat):Pair:=⟨5*B+3+4*bits (4*B+4),B⟩
def S (B:Nat):Pair:=⟨5*B+2+4*bits (4*B+4),B⟩
def J (B:Nat):Pair:=⟨2*B+2,0⟩
def L (B:Nat):Pair:=⟨B+1,B⟩
def T3 (B:Nat):Pair:=⟨3*B+4,4⟩
def F (B:Nat):Pair:=⟨B+2,2⟩
def bill (B u q a s j l t f:Nat):Pair:=scale u U+scale q (Q B)+scale a (A B)+scale s (S B)+scale j (J B)+scale l (L B)+scale t (T3 B)+scale f (F B)
def tariff (B:Nat):Tariff:=fun _ q=>match q.row with
 | .compareDifferentWidth | .compareSameWidth | .compareWrongKind=>Q B
 | .addNatural | .addWrongKind=>A B
 | .subNatural | .subWrongKind=>S B
 | .getInside | .getOutside | .getWrongKind=>J B
 | .lengthTuple | .lengthWrongKind=>L B
 | .caseForm=>F B
 | .tupleForm=>T3 B
 | _=>U
theorem loc_tariff (B:Nat)(s:Site):tariff B s localQuote=U:=rfl
theorem lit_tariff (B:Nat)(s:Site):tariff B s literalQuote=U:=rfl
theorem call_tariff (B:Nat)(s:Site):tariff B s callQuote=U:=rfl
theorem cmp_tariff (B x y:Nat)(s:Site):tariff B s (compareQuote x y)=Q B:=by unfold compareQuote;dsimp only;split<;>rfl
theorem add_tariff (B x y:Nat)(s:Site):tariff B s (addQuote x y)=A B:=rfl
theorem sub_tariff (B x y:Nat)(s:Site):tariff B s (subQuote x y)=S B:=rfl
theorem get_tariff (B i:Nat)(s:Site):tariff B s (.known .getInside (2+bits i) 0)=J B:=rfl
theorem len_tariff (B n:Nat)(s:Site):tariff B s (.known .lengthTuple (1+bits n) (bits n))=L B:=rfl
theorem cmp_bound {x y B:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (compareQuote x y).price≤Q B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 unfold compareQuote Q
 dsimp only
 split <;> simp only [Quote.price,Quote.known,Pair.le_def] <;> omega
theorem add_bound {x y B:Nat}(hx:bits x≤B)(hy:bits y≤B)(hr:bits (x+y)≤B):
 (addQuote x y).price≤A B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 simp [addQuote,Quote.price,A,Pair.le_def];omega
theorem sub_bound {x y B:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (subQuote x y).price≤S B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 have hr:bits (x-y)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hx
 simp [subQuote,Quote.price,S,Pair.le_def];omega
theorem get_inside_bound {i B:Nat}(hi:bits i≤B):
 (.known .getInside (2+bits i) 0:Quote).price≤J B:=by simp [J,Quote.known,Quote.price,Pair.le_def];omega
theorem len_bound {n B:Nat}(h:bits n≤B):
 (.known .lengthTuple (1+bits n) (bits n):Quote).price≤L B:=by simp [L,Quote.known,Quote.price,Pair.le_def];omega
def nv (xs:List Nat):Value:=.tuple (xs.map Value.nat)
def pv (x:Nat×Nat):Value:=.tuple [.nat x.1,.nat x.2]
def pvs (xs:List (Nat×Nat)):Value:=.tuple (xs.map pv)
def evv (e:Edges.Edge):Value:=.tuple [.nat e.u,.nat e.v,pv (e.a,e.b)]
def gv (G:List Edges.Edge):Value:=.tuple (G.map evv)
def atN (xs:List Nat)(i:Nat):Nat:=xs[i]?.getD 0
def atP (xs:List (Nat×Nat))(i:Nat):Nat×Nat:=xs[i]?.getD (0,0)
def atE (xs:List Edges.Edge)(i:Nat):Edges.Edge:=xs[i]?.getD ⟨0,0,0,0⟩
def yes : Value:=.case truth 1 .empty
def no : Value:=.case truth 0 .empty
def flag (b:Bool):Value:=if b then yes else no
def boolOut (v:Value):Prop:=v=yes ∨ v=no
theorem getMap {α:Type}(f:α→Value)(xs:List α)(i:Nat)(d:α)(hi:i<xs.length):
 getEvent (.tuple (xs.map f)) (.nat i)=(.known .getInside (2+bits i) 0,f (xs[i]?.getD d)):=by
 simp [getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(xs.map f).length by simp;exact hi)]
theorem getN (xs:List Nat)(i:Nat)(hi:i<xs.length):
 getEvent (nv xs) (.nat i)=(.known .getInside (2+bits i) 0,.nat (atN xs i)):=getMap Value.nat xs i 0 hi
theorem getP (xs:List (Nat×Nat))(i:Nat)(hi:i<xs.length):
 getEvent (pvs xs) (.nat i)=(.known .getInside (2+bits i) 0,pv (atP xs i)):=getMap pv xs i _ hi
theorem getE (xs:List Edges.Edge)(i:Nat)(hi:i<xs.length):
 getEvent (gv xs) (.nat i)=(.known .getInside (2+bits i) 0,evv (atE xs i)):=getMap evv xs i _ hi
theorem from_eval {P:Program}{env:List Value}{e:Expr}{v:Value}{b:Pair}{t:Tariff}{o:Oracle}{fuel:Nat}
 {a:Out}(h:eval t o env fuel e=some a)(hc:Checks P a.asks)(hv:a.v=v)(hb:a.b≤b):BExpr P env e v b:=by
 subst v;exact (eval_sound P t o env fuel e a h hc).weaken hb
theorem from_call {f vs v b e}(hd:program.defs[f]?.map Def.body=some (.plain e))(h:BExpr program vs e v b):BCall program f vs v b:=by
 cases he:program.defs[f]? with
 | none=>simp [he] at hd
 | some d=>simp [he] at hd;exact ⟨d,e,vs,he,Or.inl ⟨hd,rfl⟩,h⟩
#print axioms cmp_bound
#print axioms add_bound
#print axioms sub_bound
end LoomE3.Walk650
