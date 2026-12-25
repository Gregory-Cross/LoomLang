import AccStep24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 50000
set_option maxHeartbeats 25000000
set_option linter.unusedSimpArgs false
theorem mul_room24 {b x y:Nat}(hb:1≤b)(hx:bits x≤b)(hy:bits y≤b):
 x*y<2^(2*b):=by
 have hx':x<2^b:=(lt_two_pow_iff_bits_le hb).2 hx
 have hy':y<2^b:=(lt_two_pow_iff_bits_le hb).2 hy
 have h1:=Nat.mul_le_mul_left x (Nat.le_of_lt hy')
 have h2:=Nat.mul_lt_mul_of_pos_right hx' (Nat.two_pow_pos b)
 have hh:2^b*2^b=2^(2*b):=by rw [←Nat.pow_add];congr 1;omega
 omega
theorem sum_next24 (P N:Nat)(x y:Bool×Nat):posNext P x y+negNext N x y=P+N+x.2*y.2:=by
 unfold posNext negNext
 split <;> omega
theorem get_inside_cap24 {H i:Nat}(hi:bits i≤H):insideGetPrice i≤qGet H:=by
 simp [insideGetPrice,qGet,Quote.price,Quote.known,Pair.le_def];omega
theorem base_along_cap (P N H b:Nat)(hH:3≤H)(hP:bits P≤H)(hN:bits N≤H):accBasePrice P N≤alongBill H b:=by
 have hz:bits 0≤H:=by rw [show bits 0=1 by decide];omega
 have hc:=cmp_cap hz hz
 have ht:=tuple2_cap (x:=.nat P) (y:=.nat N) hP hN
 simp [accBasePrice,alongBill,bill,Pair.le_def] at *
 omega
theorem base_down_cap (P N H b:Nat)(hH:3≤H)(hP:bits P≤H)(hN:bits N≤H):accBasePrice P N≤downBill H b:=by
 have hz:bits 0≤H:=by rw [show bits 0=1 by decide];omega
 have hc:=cmp_cap hz hz
 have ht:=tuple2_cap (x:=.nat P) (y:=.nat N) hP hN
 simp [accBasePrice,downBill,bill,Pair.le_def] at *
 omega
theorem along_step_cap (H b k P N:Nat)(x y:Bool×Nat)
 (hH:3≤H)(hk:bits k≤H)(hP:bits P≤H)(hN:bits N≤H)
 (hx:bits x.2≤b)(hy:bits y.2≤b)(hprod:bits (x.2*y.2)≤H)
 (hPN:bits (posNext P x y)≤H)(hNN:bits (negNext N x y)≤H):
 alongStepPrice k P N x y≤alongBill H b:=by
 have hz:bits 0≤H:=by rw [show bits 0=1 by decide];omega
 have ho:bits 1≤H:=by rw [show bits 1=1 by decide];omega
 have hc:=cmp_cap hk hz
 have hs:=sub_cap hk ho
 have hg:=get_inside_cap24 (H:=H) (Nat.le_trans (bits_mono (Nat.sub_le k 1)) hk)
 have hm:=mul_cap hx hy
 have ha:accAdd P N x y≤qAdd H:=by
   by_cases h:x.1=y.1
   · simp [posNext,h] at hPN
     simp [accAdd,h]
     exact add_cap hP hprod hPN
   · simp [negNext,h] at hNN
     simp [accAdd,h]
     exact add_cap hN hprod hNN
 simp [alongStepPrice,alongBill,bill,Pair.le_def] at *
 omega
theorem down_step_cap (H b col k P N:Nat)(x y:Bool×Nat)
 (hH:3≤H)(hk:bits k≤H)(hcol:bits col≤H)(hP:bits P≤H)(hN:bits N≤H)
 (hx:bits x.2≤b)(hy:bits y.2≤b)(hprod:bits (x.2*y.2)≤H)
 (hPN:bits (posNext P x y)≤H)(hNN:bits (negNext N x y)≤H):
 downStepPrice col k P N x y≤downBill H b:=by
 have hz:bits 0≤H:=by rw [show bits 0=1 by decide];omega
 have ho:bits 1≤H:=by rw [show bits 1=1 by decide];omega
 have hc:=cmp_cap hk hz
 have hs:=sub_cap hk ho
 have hg:=get_inside_cap24 (H:=H) (Nat.le_trans (bits_mono (Nat.sub_le k 1)) hk)
 have hgc:=get_inside_cap24 hcol
 have hm:=mul_cap hx hy
 have ha:accAdd P N x y≤qAdd H:=by
   by_cases h:x.1=y.1
   · simp [posNext,h] at hPN
     simp [accAdd,h]
     exact add_cap hP hprod hPN
   · simp [negNext,h] at hNN
     simp [accAdd,h]
     exact add_cap hN hprod hNN
 simp [downStepPrice,downBill,bill,Pair.le_def] at *
 omega
theorem room_step24 (P N r H b:Nat)(x y:Bool×Nat)
 (hb:1≤b)(hx:bits x.2≤b)(hy:bits y.2≤b)
 (hroom:P+N+(r+1)*2^(2*b)<2^H):
 posNext P x y+negNext N x y+r*2^(2*b)<2^H ∧
 posNext P x y+negNext N x y+r*2^(2*b)≤P+N+(r+1)*2^(2*b) ∧
 x.2*y.2<2^H:=by
 have hm:=mul_room24 hb hx hy
 rw [sum_next24, Nat.add_mul, Nat.one_mul] at *
 omega
theorem price_add_scale24 {r:Nat}{loc p q:Pair}(hl:loc≤q)(hp:p≤scale (r+1) q):
 loc+p≤scale (r+1+1) q:=by
 rw [scale_succ]
 simp only [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem along_budget (L R:List (Bool×Nat)) (k P N H b:Nat)
 (hkL:k≤L.length)(hkR:k≤R.length)(hH:3≤H)(hb:1≤b)(hkb:bits k≤H)
 (hL:∀ x∈L,bits x.2≤b)(hR:∀ x∈R,bits x.2≤b)
 (hroom:P+N+k*2^(2*b)<2^H):
 ∃ u v p,Call program 1 [snListV L,snListV R,.nat k,.nat P,.nat N] (accV u v) p ∧
 u+v≤P+N+k*2^(2*b) ∧ p≤scale (k+1) (alongBill H b):=by
 have hH1:1≤H:=by omega
 have hP:bits P≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
 have hN:bits N≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
 cases k with
 | zero=>
   exact ⟨P,N,accBasePrice P N,along_base L R P N,by simp,by simpa [scale] using base_along_cap P N H b hH hP hN⟩
 | succ r=>
   have hri:r<L.length:=by omega
   have hrj:r<R.length:=by omega
   let x:=L[r]
   let y:=R[r]
   have hx:L[r]?=some x:=by simp [x,List.getElem?_eq_getElem hri]
   have hy:R[r]?=some y:=by simp [y,List.getElem?_eq_getElem hrj]
   have hxb:=hL x (List.getElem_mem hri)
   have hyb:=hR y (List.getElem_mem hrj)
   obtain ⟨hr,hrle,hprod⟩:=room_step24 P N r H b x y hb hxb hyb hroom
   have hrb:bits r≤H:=Nat.le_trans (bits_mono (by omega : r≤r+1)) hkb
   obtain ⟨u,v,p,hcall,hsum,hp⟩:=along_budget L R r (posNext P x y) (negNext N x y) H b (by omega) (by omega) hH hb hrb hL hR hr
   have hPB:bits (posNext P x y)≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
   have hNB:bits (negNext N x y)≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
   have hpB:bits (x.2*y.2)≤H:=(lt_two_pow_iff_bits_le hH1).1 hprod
   have hlocal:=along_step_cap H b (r+1) P N x y hH hkb hP hN hxb hyb hpB hPB hNB
   have hactual:=along_step L R (r+1) P N x y (accV u v) p (by omega) (by simpa using hx) (by simpa using hy) (by simpa using hcall)
   exact ⟨u,v,alongStepPrice (r+1) P N x y+p,hactual,by omega,price_add_scale24 hlocal hp⟩
termination_by k
decreasing_by omega
theorem down_budget (A:List (List (Bool×Nat))) (Y:List (Bool×Nat)) (col k P N H b:Nat)
 (hkA:k≤A.length)(hkY:k≤Y.length)(hcols:∀ row∈A,col<row.length)
 (hH:3≤H)(hb:1≤b)(hkb:bits k≤H)(hcol:bits col≤H)
 (hA:∀ row∈A,∀ x∈row,bits x.2≤b)(hY:∀ x∈Y,bits x.2≤b)
 (hroom:P+N+k*2^(2*b)<2^H):
 ∃ u v p,Call program 2 [snRowsV A,snListV Y,.nat col,.nat k,.nat P,.nat N] (accV u v) p ∧
 u+v≤P+N+k*2^(2*b) ∧ p≤scale (k+1) (downBill H b):=by
 have hH1:1≤H:=by omega
 have hP:bits P≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
 have hN:bits N≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
 cases k with
 | zero=>
   exact ⟨P,N,accBasePrice P N,down_base A Y col P N,by simp,by simpa [scale] using base_down_cap P N H b hH hP hN⟩
 | succ r=>
   have hri:r<A.length:=by omega
   have hrj:r<Y.length:=by omega
   let row:=A[r]
   have hrow:row∈A:=List.getElem_mem hri
   have hci:col<row.length:=hcols row hrow
   let x:=row[col]
   let y:=Y[r]
   have hrr:A[r]?=some row:=by simp [row,List.getElem?_eq_getElem hri]
   have hx:row[col]?=some x:=by simp [x,List.getElem?_eq_getElem hci]
   have hy:Y[r]?=some y:=by simp [y,List.getElem?_eq_getElem hrj]
   have hxb:=hA row hrow x (List.getElem_mem hci)
   have hyb:=hY y (List.getElem_mem hrj)
   obtain ⟨hr,hrle,hprod⟩:=room_step24 P N r H b x y hb hxb hyb hroom
   have hrb:bits r≤H:=Nat.le_trans (bits_mono (by omega : r≤r+1)) hkb
   obtain ⟨u,v,p,hcall,hsum,hp⟩:=down_budget A Y col r (posNext P x y) (negNext N x y) H b (by omega) (by omega) hcols hH hb hrb hcol hA hY hr
   have hPB:bits (posNext P x y)≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
   have hNB:bits (negNext N x y)≤H:=(lt_two_pow_iff_bits_le hH1).1 (by omega)
   have hpB:bits (x.2*y.2)≤H:=(lt_two_pow_iff_bits_le hH1).1 hprod
   have hlocal:=down_step_cap H b col (r+1) P N x y hH hkb hcol hP hN hxb hyb hpB hPB hNB
   have hactual:=down_step A Y col (r+1) P N row x y (accV u v) p (by omega) (by simpa using hrr) hx (by simpa using hy) (by simpa using hcall)
   exact ⟨u,v,downStepPrice col (r+1) P N x y+p,hactual,by omega,price_add_scale24 hlocal hp⟩
termination_by k
decreasing_by omega
#print axioms along_budget
#print axioms down_budget
end LoomE4.Inequalities
