import Square25
import TightPoly
namespace LoomE4.Squares
open Refute ExactBody687 SOSWidth
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
def squareCapTight (B b0 E:Nat)(W:List Weight25)(i:Nat):Pair:=
 scale (i+1) (squareBill B)+scale (termCount (W.take i)+i) (polyBill (b0+E) b0 E)+
 scale (weightExpSum (W.take i)+termCount (W.take i)) (placeBill b0)

theorem squares_budget_tight (W:List Weight25)(i h t sig A D C K E b0 B N J:Nat)
 (hb0:3≤b0)(hB:B=b0+2*E)(ht:1≤t)(hi:i≤W.length)
 (hK:bits K≤b0)(hI:bits J≤b0)(hE:sig*J≤E)(hEb:bits E≤b0)(hN:bits N≤b0)
 (hwl:bits W.length≤b0)(hh:bits h≤b0)(htb:bits t≤b0)(hsb:bits sig≤b0)
 (hW:∀ w∈W,bits w.2.2.length≤b0 ∧ (coeffSum w.2.2)^2≤K ∧ w.1+w.2.1≤K ∧
   (∀ u∈w.2.2,u.2.2.length≤N ∧ actualIndex u.2.2 t≤J ∧ ∀ d∈u.2.2,d<h ∧ d<t))
 (hroom:A+D+weightMass (W.take i)*2^(2*E)≤K*2^(2*E))(hCr:C+weightMass (W.take i)≤K):
 ∃ z p,Call program 2 (envSquares W i h t sig A D C) (.nat z) p ∧ p≤squareCapTight B b0 E W i:=by
 have wide:∀ x,x≤K*2^(2*E)→bits x≤B:=by
   intro x hx; rw [hB];exact small_room (by omega) hK hx
 have hKbig:K≤K*2^(2*E):=by
   have h:=Nat.mul_le_mul_left K (show 1≤2^(2*E) by have:=Nat.two_pow_pos (2*E);omega)
   simpa using h
 have hX:3≤B:=by omega
 induction i generalizing A D C with
 | zero =>
   have ha:=wide A (by omega)
   have hd:=wide D (by omega)
   have hc:=wide C (by omega)
   have hz:=wide (C>>>sig) (by have:=Nat.shiftRight_le C sig;omega)
   refine ⟨_,squareEndPrice sig A D C,square_end W h t sig A D C,?_⟩
   simpa [squareCapTight,termCount,weightExpSum,scale,Pair.le_def,Pair.add_W,Pair.add_C] using square_end_cap B sig A D C hX (Nat.le_trans hsb (by omega)) ha hd hc hz
 | succ i ih =>
   have hil:i<W.length:=by omega
   let item:=W[i]'hil
   let w:=item.1
   let v:=item.2.1
   let P:=item.2.2
   have hitem:item=(w,v,P):=rfl
   have he:W[i]?=some (w,v,P):=by rw [List.getElem?_eq_getElem hil]
   have hmemb:(w,v,P)∈W:=by rw [←hitem];exact List.getElem_mem hil
   obtain ⟨hpL,hG,hWV,hdigits⟩:=hW _ hmemb
   simp only at hpL hG hWV hdigits
   rw [Nat.pow_two] at hG
   have hwi:bits (i+1)≤B:=Nat.le_trans (bits_mono hi) (Nat.le_trans hwl (by omega))
   have hv:=wide v (by omega)
   by_cases hn:v=0
   · have he0:W[i]?=some (w,0,P):=by simpa [hn] using he
     let G:=coeffSum P
     have hg:G≤K:=Nat.le_trans (Nat.le_mul_self G) hG
     have hg1:G*2^E≤K*2^E:=Nat.mul_le_mul_right _ hg
     have hzero1:0+0+coeffSum (P.take P.length)*2^E≤K*2^E:=by simpa [G] using hg1
     have hzero2:0+coeffSum (P.take P.length)≤K:=by simpa [G] using hg
     obtain ⟨a,b,c,p,hp,hab,hc,hpc⟩:=poly_budget_tight P P.length h t sig 0 0 0 K E b0 (b0+E) N J hb0 rfl ht (by omega) hK hI hE hEb hpL hN hh htb hsb hdigits hzero1 hzero2
     simp only [Nat.zero_add,List.take_length] at hab hc
     have hwg:weightMass (W.take (i+1))=weightMass (W.take i)+w*(G*G):=by
       have hx:=weight_take_step W i hil
       change weightMass (W.take (i+1))=weightMass (W.take i)+(w+v)*(G^2) at hx
       simpa [hn,Nat.pow_two] using hx
     have hM:w*(G*G)≤weightMass (W.take (i+1)):=by omega
     obtain ⟨hwidth,hnroom,hnC⟩:=square_widths B b0 E K (weightMass (W.take (i+1))) G i P.length w a b c A D C hb0 hB hK hwi (Nat.le_trans hpL (by omega)) hG (by omega) hc hab hM hroom hCr
     have hsub:weightMass (W.take (i+1))-w*(G*G)=weightMass (W.take i):=by omega
     rw [hsub] at hnroom hnC
     obtain ⟨z,r,hr,hrc⟩:=ih (A+w*(a*b+a*b)) (D+w*(a*a+b*b)) (C+w*(c*c)) (by omega) hnroom hnC
     have hcap:=square_step_cap B i P.length w a b c A D C p r hX hwidth
     refine ⟨z,_,square_step W i h t sig A D C w a b c z P p r he0 hp hr,?_⟩
     have hterms:termCount (W.take (i+1))=termCount (W.take i)+P.length:=by
       simpa [P,item] using term_take_step W i hil
     have hexps:weightExpSum (W.take (i+1))=weightExpSum (W.take i)+expSum P:=by
       simpa [P,item] using weightExp_take_step W i hil
     unfold squareCapTight at hrc ⊢
     unfold polyCapTight at hpc
     rw [hterms,hexps]
     simp only [List.take_length] at hpc
     have h1:termCount (W.take i)+P.length+(i+1)=termCount (W.take i)+i+(P.length+1):=by omega
     have h2:weightExpSum (W.take i)+expSum P+(termCount (W.take i)+P.length)=weightExpSum (W.take i)+termCount (W.take i)+(expSum P+P.length):=by omega
     rw [h1,h2]
     simp only [scale,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul] at *
     omega
   · refine ⟨2,squareNegPrice i v,square_neg W i h t sig A D C w v P he hn,?_⟩
     have hc:=square_neg_cap B i v hX hwi hv
     unfold squareCapTight
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *
     omega
#print axioms squares_budget_tight
end LoomE4.Squares
