import Shelf4.Prime.Tree
import Shelf4.Cost.Size
namespace LoomE4.Cost
open LoomE4.ShelfPrime
set_option maxRecDepth 30000
set_option maxHeartbeats 25000000
set_option linter.unusedSimpArgs false

def goodD (n:Nat):Nat:=max 3 (bits n)
theorem goodD_mono {q n:Nat}(h:q≤n):goodD q≤goodD n:=by
 unfold goodD
 exact Nat.max_le.mpr ⟨Nat.le_max_left _ _,Nat.le_trans (bits_mono h) (Nat.le_max_right _ _)⟩
theorem goodD_num {q n:Nat}(h:q≤n):bits q≤goodD n:=
 Nat.le_trans (bits_mono h) (Nat.le_max_right _ _)
theorem goodD_three (n:Nat):3≤goodD n:=Nat.le_max_left _ _
theorem good_n {n c}(h:Good n c):1<n:=by cases h <;> omega

theorem widths_le_all {vs:List Value}{b:Nat}(hb:1≤b)(h:∀ v∈vs,width v≤b):widths vs≤b:=by
 induction vs with
 | nil=>simpa [widths] using hb
 | cons v vs ih=>
   rw [widths]
   exact Nat.max_le.mpr ⟨h v (by simp),ih (fun w hw=>h w (by simp [hw]))⟩

/-- Width and increasing row count, jointly by the actual Good/GoodRows recursor. -/
theorem good_math_width {n c}(h:Good n c):1<n ∧ width c≤goodD n:=by
 refine Good.rec
   (motive_1:=fun n c _=>1<n ∧ width c≤goodD n)
   (motive_2:=fun n g fs i prev acc _=>1<n→0<acc→prev≤n→
     fs.length≤i+(n-prev) ∧ ∀ j v,i≤j→fs[j]?=some v→width v≤goodD n)
   ?_ ?_ ?_ ?_ h
 · constructor
   · decide
   · simp [width,widths,show bits 0=1 by decide,goodD,show bits 2=2 by decide]
 · intro n g fs hn hg1 hgn hlen hrows hmod hrow
   have hh:=hrow (by omega) (by omega) (by omega)
   have hlenw:bits fs.length≤goodD n:=goodD_num (by omega)
   have hgw:bits g≤goodD n:=goodD_num (by omega)
   have h3:=goodD_three n
   have hfs:widths fs≤goodD n:=widths_le_all (by omega) (fun v hv=>by
     obtain ⟨j,hj⟩:=List.mem_iff_getElem?.1 hv
     exact hh.2 j v (Nat.zero_le _) hj)
   refine ⟨by omega,?_⟩
   simp [width,widths,show bits 2=2 by decide]
   omega
 · intro n g fs prev hn ha hp
   refine ⟨by omega,?_⟩
   intro j v hj hh
   have hlt:j<fs.length:=(List.getElem?_eq_some_iff.1 hh).1
   omega
 · intro n g fs i prev acc q k t c hget hprev hk ht hgt hgood hprod hnext hq htail hn ha hp
   obtain ⟨hqn,hkn,htt,htn,hacc⟩:=row_bounds hn hq.1 ha ht hprod
   have hres:=htail hn hacc (by omega)
   refine ⟨by omega,?_⟩
   intro j v hj hh
   by_cases he:j=i
   · subst j
     have he':v=.tuple [.nat q,.nat k,.nat t,c]:=Option.some.inj (hh.symm.trans hget)
     subst v
     have hwc:=Nat.le_trans hq.2 (goodD_mono (by omega : q≤n))
     have hqW:=goodD_num (by omega : q≤n)
     have hkW:=goodD_num (by omega : k≤n)
     have htW:=goodD_num (by omega : t≤n)
     have h3:=goodD_three n
     simp [width,widths,show bits 4=3 by decide]
     omega
   · exact hres.2 j v (by omega) hh

theorem good_width (n:Nat)(c:Value)(h:Good n c):width c≤goodD n:=(good_math_width h).2
theorem good_question_D {n c}(h:Good n c):D (.tuple [.nat n,.case claimChoice 0 c])=goodD n:=by
 have hc:=good_width n c h
 unfold D goodD at *
 simp [width,widths,show bits 2=2 by decide]
 omega
#print axioms good_width
#print axioms good_question_D
end LoomE4.Cost
