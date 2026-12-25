import Refutes24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
theorem ref_zero_cap (H b m n:Nat)(goal:Bool)(p:Pair)(h3:3≤H)
 (hp:p≤scale (m+1) (signsBill H b)):refZeroPrice p≤refutesCap H b m n goal:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have hc:=cmp_cap h0 h0
 simp [refZeroPrice,refutesCap,refutesBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
theorem ref_pos_cap (H b m n z u v:Nat)(goal:Bool)(p ps pd pc:Pair)(h3:3≤H)
 (hz:bits z≤H)(hu:bits u≤H)(hv:bits v≤H)
 (hp:p≤scale (m+1) (signsBill H b))(hcol:ps+pd≤columnCap H b m goal)(hcan:pc≤cancelCap H b m n goal):
 refPosPrice z u v p ps pd pc≤refutesCap H b m n goal:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have hc0:=cmp_cap hz h0
 have hc1:=cmp_cap hz h1
 have hcu:=cmp_cap hu hv
 unfold refPosPrice
 split
 · simp [refBasePrice,refutesCap,refutesBill,bill,scale,pickCost,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
 · split
   · split <;> simp [refBasePrice,refutesCap,refutesBill,bill,scale,pickCost,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at * <;> omega
   · simp [refBasePrice,refutesCap,refutesBill,bill,scale,pickCost,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
theorem refutes_budget24 (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n H b:Nat)(g:Value)(F:Nat)(goal:Bool)
 (hR:R.length=A.length)(hy:y.length=A.length)(hrt:∀ r∈R,r<3)(hyb:∀ v∈y,bits v.2≤b)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H)(hF:F<2^(2*b))
 (hcol:RefColumn A y n H b g goal)(hcan:RefCancel A y n H b g goal):
 ∃ flag p,Call program 9 (refutesEnv A R y n g F) (truthV flag) p ∧ p≤refutesCap H b A.length n goal:=by
 have hm:bits A.length≤H:=Nat.le_trans (bits_mono (by omega : A.length≤max A.length n+1)) (by omega)
 have hroom0:=initial_room24 (s:=F) (k:=A.length) hF (show A.length+1≤max A.length n+1 by omega) hH
 have hroom:F+A.length*2^b<2^H:=by
   have hc:2^b≤2^(2*b):=Nat.pow_le_pow_right (by decide:0<2) (by omega)
   have hh:=Nat.mul_le_mul_left A.length hc
   omega
 obtain ⟨z,p,hs,hz,hp⟩:=signs_budget R y A.length F H b (by omega) (by omega) hrt hyb h3 hb (by omega) hm hroom
 by_cases h:z=0
 · subst z
   exact ⟨false,refZeroPrice p,ref_zero A R y n g F p hs,ref_zero_cap H b A.length n goal p h3 hp⟩
 · obtain ⟨a,d,u,v,ps,pd,hstart,hdown,hu,hv,hcp⟩:=hcol
   obtain ⟨flag,pc,hc,hpc⟩:=hcan
   have hzB:bits z≤H:=(lt_two_pow_iff_bits_le (by omega:1≤H)).1 (by omega)
   exact ⟨if u<v ∨ (u=v ∧ 1<z) then flag else false,refPosPrice z u v p ps pd pc,
    ref_pos A R y n g F z a d u v p ps pd pc flag (by omega) hs hstart hdown hc,
    ref_pos_cap H b A.length n z u v goal p ps pd pc h3 hzB hu hv hp hcp hpc⟩
#print axioms refutes_budget24
end LoomE4.Inequalities
