import WholeSolution24
import MainNoneCaps24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

theorem typed_wide24 (A:List (List (Bool×Nat)))(n H b:Nat)(h3:3≤H)
 (hm:bits A.length≤H)(hn:bits (n+1)≤H)(hcols:∀ r∈A,bits r.length≤H):
 ∃ wf p, Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV wf) p ∧
 (wf=true → ∀ r∈A,r.length=n+1) ∧ p≤scale (A.length+1) (wideBill H b):=by
 let W := A.map (fun row => row.map (fun z=>sV z.1 z.2))
 have hW:widthRows W=signedRows A:=by simp [W,widthRows,signedRows,signedList,List.map_map,Function.comp_def]
 have hWl:W.length=A.length:=by simp [W]
 have hWcols:∀ r∈W,bits r.length≤H:=by
   intro row hmem
   have hm' : row ∈ A.map (fun r=>r.map (fun z=>sV z.1 z.2)) := hmem
   obtain ⟨orig,horig,heq⟩:=List.mem_map.1 hm'
   rw [← heq,List.length_map]
   exact hcols orig horig
 obtain ⟨wf,p,hw,hwf,hwp⟩:=wide_budget W A.length (n+1) H b (by omega) h3 hm hn hWcols
 rw [hW] at hw
 refine ⟨wf,p,hw,?_,hwp⟩
 intro flag r hr
 obtain ⟨i,hi,hir⟩:=List.mem_iff_getElem.1 hr
 have hz:W[i]'(by omega) = r.map (fun z=>sV z.1 z.2):=by simp [W,hir]
 have hh:=(hwf.1 flag) i hi
 rw [hz,List.length_map] at hh
 exact hh

/-- Exact bounded callback for the single still-separate refutes function in no-goal mode. -/
def RefNoneCallback (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n H b:Nat):Prop:=
 R.length=A.length → y.length=A.length → (∀ r∈A,r.length=n+1) →
 ∃ flag p,Call program 9 (refEnv A R y n A.length Value.none 1) (truthV flag) p ∧ p≤refutesCap H b A.length n false

theorem whole_none_join24 (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n H b:Nat)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H)
 (hRlen:bits R.length≤H)(hYlen:bits y.length≤H)
 (hcols:∀ r∈A,bits r.length≤H)(href:RefNoneCallback A R y n H b):
 ∃ v p, Returns program (mainEnv A R n (noneOffer y)) v p ∧ p≤wholeCap H b A.length n 1:=by
 let m:=A.length
 have hm:bits m≤H:=Nat.le_trans (bits_mono (by omega : m≤max A.length n+1)) (by omega)
 have hn:bits (n+1)≤H:=Nat.le_trans (bits_mono (by omega : n+1≤max A.length n+1)) (by omega)
 by_cases hR:R.length=m
 · obtain ⟨wf,p,hw,hwf,hwp⟩:=typed_wide24 A n H b h3 hm hn hcols
   cases wf with
   | false=>
     have hc:=main_wide_fail A R n (noneOffer y) hR p hw
     have hcap:=main_row_cap m n H b 1 p h3 hm hn
     refine ⟨truthV false,entryQuote.price+rowFailPrice m n p,call_returns _ _ _ hc,?_⟩
     simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *;omega
   | true=>
     by_cases hY:y.length=m
     · obtain ⟨flag,q,hq,hqb⟩:=href hR hY (hwf rfl)
       have hc:=main_none A R n y hR hY p q flag hw hq
       have hcap:=main_none_cap m n H b p q h3 hm hn
       refine ⟨shownV 1 flag,entryQuote.price+noneMainPrice m n p q,call_returns _ _ _ hc,?_⟩
       simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *;omega
     · have hc:=main_none_bad A R n y hR hY p hw
       have hcap:=main_none_bad_cap m n y.length H b p h3 hm hn hYlen
       refine ⟨truthV false,entryQuote.price+noneBadPrice m n y.length p,call_returns _ _ _ hc,?_⟩
       simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *;omega
 · have hc:=main_rel_fail A R n (noneOffer y) hR
   have hcap:=main_rel_cap m R.length H b 1 h3 hm hRlen
   refine ⟨truthV false,entryQuote.price+relFailPrice m R.length,call_returns _ _ _ hc,?_⟩
   simp [wholeCap,Pair.le_def,Pair.add_W,Pair.add_C,m] at *;omega

#print axioms whole_none_join24
end LoomE4.Inequalities
