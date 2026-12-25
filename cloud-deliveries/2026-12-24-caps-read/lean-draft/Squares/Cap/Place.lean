import Shelf4.Squares.Cap.Data
import Shelf4.Squares.Cap.WidthMath
namespace LoomE4.SquaresCap
open Caps Squares ExactBody
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def placeZeroPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def placeStepPrice (j n t b d:Nat)(r:Pair):Pair:=
 ⟨16,0⟩+(compareQuote (j+1) 0).price+(subQuote (j+1) 1).price+
 pickPrice j+(compareQuote d b).price+(mulQuote n t).price+
 (addQuote (n*t) d).price+r
theorem place_zero (e:List Nat)(b t n:Nat):
 Call program 0 (envPlace e 0 b t n) (.nat n) placeZeroPrice:=by
 exact Or.inl ⟨def_place,body_place,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩
theorem place_step (e:List Nat)(j b t n d z:Nat)(r:Pair)
 (hd:e[j]?=some d)(hlt:d<b)
 (hc:Call program 0 (envPlace e j b t (n*t+d)) (.nat z) r):
 Call program 0 (envPlace e (j+1) b t n) (.nat z) (placeStepPrice j n t b d r):=by
 let o:=extendO NoCalls 0 (envPlace e j b t (n*t+d)) (.nat z) r
 have ho:=extendO_ok noCalls_ok hc
 have hs:j+1-1=j:=by omega
 have hg:=exp_get e j d hd
 refine Or.inl ⟨def_place,body_place,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,body_place,envPlace,hs,hg,primEvent,analyse,findArm,orderOf,order,option,hlt,o,extendO_hit,placeStepPrice,pickQ,pickPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem place_zero_cap (b:Nat)(hb:3≤b):placeZeroPrice≤placeEnd b:=by
 have h0:bits 0≤b:=Nat.le_trans (by decide:bits 0≤3) hb
 have hc:=cmp_cap h0 h0
 simp [placeZeroPrice,placeEnd,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem place_step_cap (B j n t b d:Nat)(r:Pair)(hB:3≤B)
 (hj:bits (j+1)≤B)(hn:bits n≤B)(ht:bits t≤B)(hb:bits b≤B)(hd:bits d≤B)
 (hm:bits (n*t)≤B)(ha:bits (n*t+d)≤B):
 placeStepPrice j n t b d r≤placeBill B+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤3) hB
 have hi:bits j≤B:=Nat.le_trans (bits_mono (Nat.le_succ j)) hj
 have c1:=cmp_cap hj h0
 have c2:=cmp_cap hd hb
 have su:=sub_cap hj h1
 have ad:=add_cap hm hd ha
 have mu:=mul_cap hn ht hm
 have ge:=pick_cap hi
 simp [placeStepPrice,placeBill,qCmp,qSub,qAdd,qMul,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega


theorem place_budget (e:List Nat)(j b t n r N B c:Nat)
 (hB:3≤B)(hc:1≤c)(ht:1≤t)(hje:j≤e.length)(hrj:r+j≤N)
 (hStart:c*n+1≤t^r)(hI:bits (t^N-1)≤B)(hj:bits j≤B)(hb:bits b≤B)(htb:bits t≤B)
 (hdigits:∀ d∈e,d<b ∧ c*d+1≤t):
 ∃ z p,Call program 0 (envPlace e j b t n) (.nat z) p ∧ c*z+1≤t^(r+j) ∧ p≤scale j (placeBill B)+placeEnd B:=by
 induction j generalizing n r with
 | zero=>
   exact ⟨n,placeZeroPrice,place_zero e b t n,by simpa using hStart,by simpa [scale,Pair.le_def,Pair.add_W,Pair.add_C] using place_zero_cap B hB⟩
 | succ j ih=>
   have hje':j<e.length:=by omega
   let d:=e[j]'hje'
   have he:e[j]?=some d:=by rw [List.getElem?_eq_getElem hje']
   have hdb:d<b ∧ c*d+1≤t:=hdigits d (List.getElem_mem hje')
   have hnext:=SOSWidth.place_step hStart hdb.2
   have hj0:bits j≤B:=Nat.le_trans (bits_mono (Nat.le_succ j)) hj
   have hsum:r+1+j≤N:=by omega
   obtain ⟨z,p,hcall,hz,hpc⟩:=ih (n*t+d) (r+1) (by omega) hsum hnext hj0
   have htp1:t^(r+1)≤t^N:=Nat.pow_le_pow_right (by omega) (by omega)
   have hc1:n*t+d≤c*(n*t+d):=Nat.le_mul_of_pos_left _ hc
   have hc2:d≤c*d:=Nat.le_mul_of_pos_left _ hc
   have hnt:n≤n*t:=Nat.le_mul_of_pos_right _ ht
   have hcap:=place_step_cap B j n t b d p hB hj (Nat.le_trans (bits_mono (show n≤t^N-1 by omega)) hI) htb hb
     (Nat.le_trans (bits_mono (by omega:d≤t)) htb) (Nat.le_trans (bits_mono (show n*t≤t^N-1 by omega)) hI) (Nat.le_trans (bits_mono (show n*t+d≤t^N-1 by omega)) hI)
   refine ⟨z,placeStepPrice j n t b d p,place_step e j b t n d z p he hdb.1 hcall,?_,?_⟩
   · rw [show r+(j+1)=r+1+j by omega];exact hz
   · rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem place_from_zero (e:List Nat)(b t N B c:Nat)(hB:3≤B)(hc:1≤c)(ht:1≤t)
 (hN:e.length≤N)(hI:bits (t^N-1)≤B)(he:bits e.length≤B)
 (hb:bits b≤B)(htb:bits t≤B)(hd:∀ d∈e,d<b ∧ c*d+1≤t):
 ∃ z p,Call program 0 (envPlace e e.length b t 0) (.nat z) p ∧ c*z+1≤t^N ∧ p≤scale e.length (placeBill B)+placeEnd B:=by
 obtain ⟨z,p,hcall,hz,hp⟩:=place_budget e e.length b t 0 0 N B c hB hc ht (by omega) (by omega) (by simp) hI he hb htb hd
 have hpow:t^e.length≤t^N:=Nat.pow_le_pow_right (by omega) hN
 simp only [Nat.zero_add] at hz
 exact ⟨z,p,hcall,by omega,hp⟩
end LoomE4.SquaresCap
