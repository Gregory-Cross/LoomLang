import Data25
namespace LoomE4.Squares
open ExactBody687 Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def mainPrice (h m k:Nat)(p r:Pair):Pair:=
 ⟨36,0⟩+lenPrice 4+(compareQuote 4 4).price+pickPrice 0+pickPrice 1+
 (compareQuote 0 h).price+(addQuote h h).price+(subQuote (h+h) 1).price+
 scale 2 (pickPrice 2)+lenPrice m+p+scale 2 (pickPrice 3)+lenPrice k+
 pickPrice 0+pickPrice 1+pickPrice 2+r
theorem main_actual (h sig:Nat)(P:Poly25)(W:List Weight25)(A D C:Nat)(v:Value)(p r:Pair)
 (hh:0<h)
 (hp:Call program 1 (envPoly P P.length (h+h-1) (h+h-1) sig 0 0 0) (tripleV A D C) p)
 (hw:Call program 2 (envSquares W W.length h (h+h-1) sig A D C) v r):
 Returns program (inputV h sig P W) v (entryQuote.price+mainPrice h P.length W.length p r):=by
 let op:=extendO NoCalls 1 (envPoly P P.length (h+h-1) (h+h-1) sig 0 0 0) (tripleV A D C) p
 let o:=extendO op 2 (envSquares W W.length h (h+h-1) sig A D C) v r
 have ho:=extendO_ok (extendO_ok noCalls_ok hp) hw
 apply program_returns_whole (d:=def_main) (e:=body_main) rfl rfl
 apply eval_sound ho _ 140 _ _ _
 simp [eval,args,body_main,inputV,envPoly,envSquares,polyV,weightsV,tripleV,getEvent,lengthEvent,Value.h,primEvent,analyse,findArm,orderOf,order,option,hh,o,op,extendO_hit,extendO_miss,mainPrice,pickPrice,lenPrice,scale,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem main_price_cap (B h m k:Nat)(p r:Pair)(hB:3≤B)
 (hh:bits h≤B)(h2h:bits (h+h)≤B)(hm:bits m≤B)(hk:bits k≤B):
 entryQuote.price+mainPrice h m k p r≤mainBill B+p+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤3) hB
 have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤3) hB
 have h3:bits 3≤B:=Nat.le_trans (by decide:bits 3≤3) hB
 have h4:bits 4≤B:=Nat.le_trans (by decide:bits 4≤3) hB
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 have g2:=pick_cap h2
 have g3:=pick_cap h3
 have l4:=len_cap h4
 have lm:=len_cap hm
 have lk:=len_cap hk
 have c4:=cmp_cap h4 h4
 have c0:=cmp_cap h0 hh
 have ad:=add_cap hh hh h2h
 have su:=sub_cap h2h h1
 simp [mainPrice,mainBill,qCmp,qGet,qLen,qAdd,qSub,scale,entryQuote,Quote.known,Quote.price,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms main_actual
#print axioms main_price_cap
end LoomE4.Squares
