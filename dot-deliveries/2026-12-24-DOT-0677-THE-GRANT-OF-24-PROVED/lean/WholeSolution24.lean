import MainSolution24
import Room24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

theorem enough_room24 (b J H k:Nat)(hk:k≤J)(hH:2*b+bits J≤H):
 k*2^(2*b)<2^H:=by
 have hJB:=lt_two_pow_bits J
 have hm: k*2^(2*b)<2^(bits J+2*b):=by
   rw [Nat.pow_add]
   exact Nat.mul_lt_mul_of_pos_right (Nat.lt_of_le_of_lt hk hJB) (Nat.two_pow_pos _)
 exact Nat.lt_of_lt_of_le hm (Nat.pow_le_pow_right (by decide) (by omega))

/-- Whole normal E4 return for solution-mode input. No correctness premise on evidence;
the raw tuples may have wrong lengths, provided every field is of the declared mathematical kind.
H's explicit width hypotheses are supplied by the 0675 formula. -/
theorem whole_solution24 (A:List (List (Bool×Nat)))(R:List Nat)(x:List (Bool×Nat))(n D H b:Nat)
 (hrt:∀ r∈R,r<3)
 (hA:∀ r∈A,∀ v∈r,bits v.2≤b)
 (hX:∀ v∈x,bits v.2≤b)
 (hD:bits D≤b)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H)
 (hRlen:bits R.length≤H)(hXlen:bits x.length≤H)
 (hcols:∀ r∈A,bits r.length≤H):
 ∃ v p, Returns program (mainEnv A R n (solOffer x D)) v p ∧ p≤wholeCap H b A.length n 0:=by
 let m:=A.length
 have hm:bits m≤H:=Nat.le_trans (bits_mono (by omega : m≤max A.length n+1)) (by omega)
 have hn:bits (n+1)≤H:=Nat.le_trans (bits_mono (by omega : n+1≤max A.length n+1)) (by omega)
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hroom:=enough_room24 b (max A.length n+1) H (n+1) (by omega) hH
 have hbH:2*b≤H:=by omega
 let env:=mainEnv A R n (solOffer x D)
 by_cases he:R.length=m
 · let W := A.map (fun row => row.map (fun z=>sV z.1 z.2))
   have hW:widthRows W=signedRows A:=by simp [W,widthRows,signedRows,signedList,List.map_map,Function.comp_def]
   have hWl:W.length=m:=by simp [W,m]
   have hWcols:∀ r∈W,bits r.length≤H:=by
     intro row hmem
     have hm' : row ∈ A.map (fun r=>r.map (fun z=>sV z.1 z.2)) := hmem
     obtain ⟨orig,horig,heq⟩:=List.mem_map.1 hm'
     rw [← heq,List.length_map]
     exact hcols orig horig
   obtain ⟨wf,p,hw,hwf,hwp⟩:=wide_budget W m (n+1) H b (by omega) h3 hm hn hWcols
   rw [hW] at hw
   cases wf with
   | false =>
     let price:=rowFailPrice m n p
     have hcall:=main_wide_fail A R n (solOffer x D) he p hw
     have hcap:=main_row_cap m n H b 0 p h3 hm hn
     refine ⟨truthV false,entryQuote.price+price,call_returns _ _ _ hcall,?_⟩
     simp [price,wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *
     omega
   | true =>
     have hnrow:∀ r∈A,n<r.length:=by
       intro r hr
       obtain ⟨i,hi,hir⟩:=List.mem_iff_getElem.1 hr
       have hwi:i<m:=by omega
       have hz:W[i]'(by omega) = r.map (fun z=>sV z.1 z.2):=by simp [W,hir]
       have hh:=(hwf.1 rfl) i hwi
       rw [hz,List.length_map] at hh
       omega
     obtain ⟨flag,q,hp,hqp⟩:=point_budget A R x n D m H b (by omega) (by omega) hnrow hrt hA hX hD h3 hb hbH hm hn0 hXlen hroom
     have hc:=main_solution A R n x D he p q flag hw hp
     have hbound:=main_sol_cap m n H b p q h3 hm hn
     refine ⟨shownV 0 flag,entryQuote.price+solMainPrice m n p q,call_returns _ _ _ hc,?_⟩
     simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *
     omega
 · have hc:=main_rel_fail A R n (solOffer x D) he
   have hbound:=main_rel_cap m R.length H b 0 h3 hm hRlen
   refine ⟨truthV false,entryQuote.price+relFailPrice m R.length,call_returns _ _ _ hc,?_⟩
   simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *;omega
#print axioms enough_room24
#print axioms whole_solution24
end LoomE4.Inequalities
