import AccBudget24
import Room24
import Start24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def ColumnCallback24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(g:Value)(n H b:Nat)(goal:Bool):Prop:=
 ∀ i, i<n+1 →
 ∃ a d u v ps pd, Call program 7 [g,.nat i] (pairV a d) ps ∧
 Call program 2 [signedRows A,signedList Y,.nat i,.nat A.length,.nat a,.nat d] (pairV u v) pd ∧
 bits u≤H ∧ bits v≤H ∧ ps+pd≤columnCap H b A.length goal

theorem column_none24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(n H b:Nat)
 (hY:A.length≤Y.length)(hcols:∀ r∈A,n<r.length)
 (hH:3≤H)(hb:1≤b)(hHb:2*b+bits (max A.length n+1)≤H)
 (hA:∀ row∈A,∀ x∈row,bits x.2≤b)(hYw:∀ x∈Y,bits x.2≤b):
 ColumnCallback24 A Y Value.none n H b false:=by
 intro i hi
 let m:=A.length
 have hm:bits m≤H:=Nat.le_trans (bits_mono (show m≤max A.length n+1 by omega)) (by omega)
 have hiB:bits i≤H:=Nat.le_trans (bits_mono (show i≤max A.length n+1 by omega)) (by omega)
 have hci:∀ row∈A,i<row.length:=by intro row hr;have:=hcols row hr;omega
 obtain ⟨ps,hps,hpsc⟩:=start_none_cap i H b hH
 have hroom:0+0+m*2^(2*b)<2^H:=zeros_room24 (J:=max A.length n+1) (by omega) hHb
 obtain ⟨u,v,pd,hpd,hsum,hpdc⟩:=down_budget A Y i m 0 0 H b (by omega) (by omega) hci hH hb hm hiB hA hYw hroom
 have hu:bits u≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 have hv:bits v≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 refine ⟨0,0,u,v,ps,pd,hps,hpd,hu,hv,?_⟩
 simp only [columnCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *
 omega
theorem column_goal24 (A:List (List (Bool×Nat)))(Y G:List (Bool×Nat))(K n H b:Nat)
 (hY:A.length≤Y.length)(hcols:∀ r∈A,n<r.length)(hGsize:n+1≤G.length)
 (hH:3≤H)(hb:1≤b)(hHb:2*b+bits (max A.length n+1)≤H)
 (hA:∀ row∈A,∀ x∈row,bits x.2≤b)(hYw:∀ x∈Y,bits x.2≤b)
 (hG:∀ x∈G,bits x.2≤b)(hK:bits K≤b):
 ColumnCallback24 A Y (goalV G K) n H b true:=by
 intro i hi
 let m:=A.length
 have hm:bits m≤H:=Nat.le_trans (bits_mono (show m≤max A.length n+1 by omega)) (by omega)
 have hiB:bits i≤H:=Nat.le_trans (bits_mono (show i≤max A.length n+1 by omega)) (by omega)
 have hci:∀ row∈A,i<row.length:=by intro row hr;have:=hcols row hr;omega
 have hgi:i<G.length:=by omega
 obtain ⟨a,d,ps,hps,hsinit,hpsc⟩:=start_goal_cap G K i H b hgi hiB hG hK hH (by omega)
 have hprod:G[i].2*K<2^(2*b):=mul_room24 hb (hG G[i] (List.getElem_mem hgi)) hK
 have hs:a+d<2^(2*b):=by rw [hsinit];exact hprod
 have hroom:a+d+m*2^(2*b)<2^H:=initial_room24 (J:=max A.length n+1) hs (by omega) hHb
 obtain ⟨u,v,pd,hpd,hsum,hpdc⟩:=down_budget A Y i m a d H b (by omega) (by omega) hci hH hb hm hiB hA hYw hroom
 have hu:bits u≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 have hv:bits v≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 refine ⟨a,d,u,v,ps,pd,hps,hpd,hu,hv,?_⟩
 simp only [columnCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *
 omega
#print axioms column_none24
#print axioms column_goal24
end LoomE4.Inequalities
