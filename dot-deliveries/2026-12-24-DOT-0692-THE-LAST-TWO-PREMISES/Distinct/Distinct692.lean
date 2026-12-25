import Validation689
namespace LoomE4.Poly682.Distinct692
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Subsets LoomE4.Poly682.Guards
open LoomE4.Poly682.Main LoomE4.Poly682.Valid LoomE4.Poly682.Missing LoomE4.Poly682.Appearance689
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def residue (g:Nat×Nat)(p T:Nat):Nat:=subCode g.2 0 T p (g.1+1)

theorem distinct_step (fs:List (Nat×Nat))(i j g p T:Nat)(hji:j<i)(hjl:j<fs.length):
 program.value 11 [fsval fs,.nat i,.nat j,.nat g,.nat p,.nat T]=
 if residue (fs[j]?.getD (0,0)) p T=g then some (.nat 0)
 else program.value 11 [fsval fs,.nat i,.nat (j+1),.nat g,.nat p,.nat T]:=by
 let f:=fs[j]'hjl
 have hl:fs[j]?=some f:=List.getElem?_eq_getElem hjl
 have hg:(getEvent (fsval fs) (.nat j)).2=fval f:=by simp [fsval,getEvent,List.getElem?_map,hl]
 rw [value_plain (d:=def_distinct) rfl rfl]
 simp [body_distinct,ev_branch,rlet,rget,rprim,rloc,rlit,rcall,evs,branch_nat,ord1,show i≠j by omega,
   hg,fsval,List.getElem?_map,fval,getEvent,primEvent,normValue,residue,hl]

theorem distinctSound (fs:List (Nat×Nat))(i j g p T:Nat)(hi:i≤fs.length)(hj:j≤i)
 (h:program.value 11 [fsval fs,.nat i,.nat j,.nat g,.nat p,.nat T]=some (.nat 1)):
 ∀ t:Nat,j≤t→t<i→residue (fs[t]?.getD (0,0)) p T≠g:=by
 intro t ht hti
 have hji:j<i:=by omega
 have hjl:j<fs.length:=by omega
 have hstep:=distinct_step fs i j g p T hji hjl
 rw [hstep] at h
 by_cases hbad:residue (fs[j]?.getD (0,0)) p T=g
 · simp [hbad] at h
 · simp only [hbad,ite_false] at h
   by_cases he:t=j
   · simpa [he] using hbad
   · exact distinctSound fs i (j+1) g p T hi (by omega) h t (by omega) hti
termination_by i-j
decreasing_by omega

theorem norm_eq_from_cong (P Q T p k:Nat)
 (h:Cong (p:Int) (coeffs (lowDigits P T k)) (coeffs (lowDigits Q T k))):
 subCode P 0 T p k=subCode Q 0 T p k:=by
 induction k generalizing P Q with
 | zero=>rfl
 | succ k ih=>
   have hh:=h 0
   change (p:Int)∣((P%T:Nat):Int)-((Q%T:Nat):Int) at hh
   have he:=Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr (Int.dvd_iff_emod_eq_zero.mp hh)
   have hc:((P%T)%p)=((Q%T)%p):=Int.natCast_inj.mp (by simpa [Int.natCast_emod] using he)
   have ht:Cong (p:Int) (coeffs (lowDigits (P/T) T k)) (coeffs (lowDigits (Q/T) T k)):=by
     intro i
     exact h (i+1)
   simp [subCode,hc,ih _ _ ht]

theorem residue_congr (p T M:Nat)(hp:1<p)(hT:1<T)(x y:Nat×Nat)
 (hx:digitsCode x.2 T M 1 x.1=1)(hy:digitsCode y.2 T M 1 y.1=1)
 (h:Cong (p:Int) (liftPoly T x) (liftPoly T y)):
 residue x p T=residue y p T:=by
 obtain ⟨dx,P⟩:=x
 obtain ⟨dy,Q⟩:=y
 have hxm:=monic_lift T M dx P hT hx
 have hym:=monic_lift T M dy Q hT hy
 have he:=Poly689.monic_degree_unique (by omega:1<(p:Int)) hxm hym h
 subst dy
 exact norm_eq_from_cong P Q T p (dx+1) h

theorem valid_digit_all (raw:List Value)(n p M T target:Nat)(gs:List (Nat×Nat))(i d P:Nat)
 (hv:validFacts raw n p M T target gs i d P):
 ∀ g∈gs,digitsCode g.2 T M 1 g.1=1:=by
 induction gs generalizing i d P with
 | nil=>simp
 | cons g gs ih=>
   intro x hx
   rcases List.mem_cons.mp hx with rfl|hh
   · exact hv.2.2.1
   · exact ih _ _ _ hv.2.2.2.2.2 x hh

theorem valid_distinct_at (raw:List Value)(n p M T target:Nat)(gs:List (Nat×Nat))(i d P:Nat)
 (hv:validFacts raw n p M T target gs i d P)(j:Nat)(hj:j<gs.length):
 program.value 11 [.tuple raw,.nat (i+j),.nat 0,.nat (residue (gs[j]?.getD (0,0)) p T),.nat p,.nat T]=some (.nat 1):=by
 induction gs generalizing i d P j with
 | nil=>simp at hj
 | cons g gs ih=>
   cases j with
   | zero=>simpa [residue] using hv.2.2.2.2.1
   | succ j=>
     have hj':j<gs.length:=by simpa using hj
     have h:=ih (i+1) (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1)) hv.2.2.2.2.2 j hj'
     have he:(g::gs)[j+1]?=gs[j]?:=List.getElem?_cons_succ
     rw [he,show i+(j+1)=i+1+j by omega]
     exact h

theorem valid_pairwise (n p M T target:Nat)(gs:List (Nat×Nat))(hp:1<p)(hT:1<T)
 (hv:validFacts (gs.map fval) n p M T target gs 0 0 1):
 gs.Pairwise (fun x y=>¬Cong (p:Int) (liftPoly T x) (liftPoly T y)):=by
 rw [List.pairwise_iff_getElem]
 intro i j hi hj hij hcon
 have hd:=valid_distinct_at (gs.map fval) n p M T target gs 0 0 1 hv j hj
 have hd':program.value 11 [fsval gs,.nat j,.nat 0,.nat (residue (gs[j]?.getD (0,0)) p T),.nat p,.nat T]=some (.nat 1):=by simpa [fsval] using hd
 have hn:=distinctSound gs j 0 _ p T (by omega) (by omega) hd' i (by omega) hij
 have hx:=valid_digit_all (gs.map fval) n p M T target gs 0 0 1 hv gs[i] (List.getElem_mem hi)
 have hy:=valid_digit_all (gs.map fval) n p M T target gs 0 0 1 hv gs[j] (List.getElem_mem hj)
 have he:=residue_congr p T M hp hT gs[i] gs[j] hx hy hcon
 simp [List.getElem?_eq_getElem hi,List.getElem?_eq_getElem hj,he] at hn

#print axioms distinct_step
#print axioms distinctSound
#print axioms norm_eq_from_cong
#print axioms residue_congr
#print axioms valid_pairwise
end LoomE4.Poly682.Distinct692
