import Shelf4.Squares.Cap.Square
import Shelf4.Squares.Cap.Poly
namespace LoomE4.SquaresCap
open Caps Squares ExactBody SOSWidth
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
def squareCap (b S E:Nat)(W:List Weight25)(i:Nat):Pair:=
 scale i (squareBill b S E+polyEnd b S)+scale (termCount (W.take i)) (polyBill b S)+scale (weightExpSum (W.take i)) (placeBill b)+squareEnd b E

theorem squares_budget (W:List Weight25)(i h t sig A D C K S E b N:Nat)
 (hb:3≤b)(hSE:2*S≤E)(ht:1≤t)(hi:i≤W.length)
 (hK:bits K≤b)(hI:bits (t^N-1)≤b)(hS:∀ z,2*z+1≤t^N→sig*z≤S)(hSb:bits S≤b)(hN:bits N≤b)
 (hwl:bits W.length≤b)(hh:bits h≤b)(htb:bits t≤b)(hsb:bits sig≤b)
 (hW:∀ w∈W,bits w.2.2.length≤b ∧ (coeffSum w.2.2)^2≤K ∧ w.1+w.2.1≤K ∧
   (∀ u∈w.2.2,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<h ∧ 2*d+1≤t))
 (hroom:A+D+weightMass (W.take i)*2^E≤K*2^E)(hCr:C+weightMass (W.take i)≤K):
 ∃ z p,Call program 2 (envSquares W i h t sig A D C) (.nat z) p ∧ p≤squareCap b S E W i:=by
 have wide:∀ x,x≤K*2^E→bits x≤b+E:=fun x hx=>room hx hK
 have near:∀ x,x≤K→bits x≤b:=fun x hx=>Nat.le_trans (bits_mono hx) hK
 induction i generalizing A D C with
 | zero =>
   refine ⟨_,squareEndPrice sig A D C,square_end W h t sig A D C,?_⟩
   have hc:=square_end_cap b E sig A D C hb hsb (wide A (by omega)) (wide D (by omega)) (near C (by omega))
   simpa [squareCap,termCount,weightExpSum,scale,Pair.le_def,Pair.add_W,Pair.add_C] using hc
 | succ i ih =>
   have hil:i<W.length:=by omega
   let item:=W[i]'hil
   let w:=item.1
   let v:=item.2.1
   let P:=item.2.2
   have he:W[i]?=some (w,v,P):=by rw [List.getElem?_eq_getElem hil]
   have hmemb:(w,v,P)∈W:=List.getElem_mem hil
   obtain ⟨hpL,hG,hWV,hdigits⟩:=hW _ hmemb
   simp only at hpL hG hWV hdigits
   rw [Nat.pow_two] at hG
   have hwi:bits (i+1)≤b:=Nat.le_trans (bits_mono hi) hwl
   by_cases hn:v=0
   · have he0:W[i]?=some (w,0,P):=by simpa [hn] using he
     let G:=coeffSum P
     have hg:G≤K:=Nat.le_trans (Nat.le_mul_self G) hG
     have hzero1:0+0+coeffSum (P.take P.length)*2^S≤K*2^S:=by simpa [G] using Nat.mul_le_mul_right (2^S) hg
     have hzero2:0+coeffSum (P.take P.length)≤K:=by simpa [G] using hg
     obtain ⟨x,y,c,p,hp,hab,hc,hpc⟩:=poly_budget P P.length h t sig 0 0 0 K S b N 2 hb (by omega) ht (by omega) hK hI hS hSb hpL hN hh htb hsb hdigits hzero1 hzero2
     simp only [Nat.zero_add,List.take_length] at hab hc
     have hwg:weightMass (W.take (i+1))=weightMass (W.take i)+w*(G*G):=by
       have hx:=weight_take_step W i hil
       change weightMass (W.take (i+1))=weightMass (W.take i)+(w+v)*(G^2) at hx
       simpa [hn,Nat.pow_two] using hx
     obtain ⟨hn1,hm1,hw1,hnroom,hnC⟩:=square_widths b S E K (weightMass (W.take (i+1))) G i P.length w x y c A D C hb hSE hK hwi hpL hG (by omega) hc hab (by omega) hroom hCr
     have hsub:weightMass (W.take (i+1))-w*(G*G)=weightMass (W.take i):=by omega
     rw [hsub] at hnroom hnC
     obtain ⟨z,r,hr,hrc⟩:=ih (A+w*(x*y+x*y)) (D+w*(x*x+y*y)) (C+w*(c*c)) (by omega) hnroom hnC
     have hcap:=square_step_cap b S E i P.length w x y c A D C p r hb hn1 hm1 hw1
     refine ⟨z,_,square_step W i h t sig A D C w x y c z P p r he0 hp hr,?_⟩
     have hterms:termCount (W.take (i+1))=termCount (W.take i)+P.length:=term_take_step W i hil
     have hexps:weightExpSum (W.take (i+1))=weightExpSum (W.take i)+expSum P:=weightExp_take_step W i hil
     unfold squareCap at hrc ⊢
     unfold polyCap at hpc
     rw [hterms,hexps]
     simp only [List.take_length] at hpc
     simp only [scale,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul] at *
     omega
   · refine ⟨2,squareNegPrice i v,square_neg W i h t sig A D C w v P he hn,?_⟩
     have hc:=square_neg_cap b S E i v hb hwi (near v (by omega))
     unfold squareCap
     simp only [scale_succ,Pair.le_def,Pair.add_W,Pair.add_C] at *
     omega
end LoomE4.SquaresCap
