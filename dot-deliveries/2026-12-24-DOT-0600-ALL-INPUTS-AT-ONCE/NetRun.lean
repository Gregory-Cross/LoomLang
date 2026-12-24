import NetInput
import FindMath
namespace LoomE4.Net600
open _root_.Net600
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem get_net (cs:List _root_.Net600.Cmp) (i:Nat) (hi:i<cs.length):
    (getEvent (netVal cs) (.nat i)).2=cmpVal cs[i] := by
  simp [netVal,get_nat,hi]

theorem apply_from (n:Nat) (cs:List _root_.Net600.Cmp) (k:Nat) (xs:List Nat)
 (hv:_root_.Net600.valid n cs) (hx:xs.length=n) (hk:k≤cs.length):
  program.value 11 [linked xs,netVal cs,.nat cs.length,.nat k]=some (linked (runPacked (cs.drop k) xs)) := by
  body sem_apply frame_apply
  by_cases he:k=cs.length
  · subst k
    simp [runPacked]
  · have hkl:k<cs.length:=by omega
    simp only [he,if_false,Nat.reduceEqDiff,Option.bind_some,get_net cs k hkl]
    have hmem:cs[k]∈cs:=List.getElem_mem _
    obtain ⟨hi,hj⟩:=hv _ hmem
    have hi':cs[k].1<xs.length:=by omega
    have hj':cs[k].2<xs.length:=by omega
    simp only [cmpVal,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
    rw [step_sem xs _ _ hi' hj']
    simp only [Option.bind_some]
    rw [apply_from n cs (k+1) _ hv (by simp;exact hx) (by omega)]
    rw [List.drop_eq_getElem_cons hkl]
    rfl
termination_by cs.length-k
decreasing_by omega

theorem bad_sem (xs:List Nat) (m a:Nat):
  program.value 12 [linked xs,.nat xs.length,.nat (2^m-1),.nat a] =
    some (.nat (a|||badAll m xs)) := by
  induction xs generalizing a with
  | nil=>body sem_bad frame_bad; simp [badAll]
  | cons x xs ih=>
    cases xs with
    | nil=>body sem_bad frame_bad; simp [badAll]
    | cons y ys=>
      body sem_bad frame_bad
      simp only [List.length_cons,show ¬ys.length+1+1<2 by omega,if_false,Nat.reduceEqDiff,Option.bind_some,
        linked_head,linked_tail,Nat.add_sub_cancel,bxor_nat,band_nat,bor_nat]
      rw [← show (y::ys).length=ys.length+1 by rfl]
      rw [ih]
      simp [badAll,Nat.or_assoc]

theorem div_half (k:Nat):2^(k+1)>>>1=2^k := by
 rw [Nat.pow_succ,Nat.shiftRight_eq_div_pow]
 simp

theorem find_value (k mask lo:Nat):
    program.value 13 [.nat mask,.nat (2^k),.nat lo] = some (.nat (Find600.findMask k mask lo)) := by
  induction k generalizing mask lo with
  | zero=>
    body sem_find frame_find
    rfl
  | succ k ih=>
    have hp:2^(k+1)≠1:=by have hh:=Nat.two_pow_pos k;rw [Nat.pow_succ];omega
    body sem_find frame_find
    simp only [hp,if_false,Nat.reduceEqDiff,Option.bind_some,div_half,shl_nat,one_shl,
        sub_nat,band_nat,Nat.and_two_pow_sub_one_eq_mod,ebit,shr_nat,add_nat]
    rw [Find600.findMask,Nat.and_two_pow_sub_one_eq_mod]
    by_cases h:mask%2^(2^k)=0 <;> simp [h,ih]

theorem find_sem (k mask lo:Nat) (hn:0<mask) (hb:mask<2^(2^k)):
 ∃ j,j<2^k∧mask.testBit j=true∧
     program.value 13 [.nat mask,.nat (2^k),.nat lo]=some (.nat (lo+j)) := by
 obtain ⟨j,hj,he,ht⟩:=Find600.findMask_correct k mask lo hn hb
 exact ⟨j,hj,ht,by rw [find_value,he]⟩

theorem starts_init (n:Nat):_root_.Net600.initial n (starts n) := by
 refine ⟨by simp [starts],fun j hj=>?_⟩
 simp only [_root_.Net600.bitAt,_root_.Net600.inputBits,starts,List.map_map]
 apply List.map_congr_left
 intro i hi
 have hin:i<n:=by simpa using hi
 simp [_root_.Net600.bit,Function.comp_apply,Mask600.makeColumn_correct n i hin j,hj]

theorem starts_bound (n:Nat):_root_.Net600.bounded (2^n) (starts n) := by
 intro i
 by_cases hi:i<n
 · have hh:(_root_.Net600.read (starts n) i)=Mask600.makeColumn n i:=by
     rw [_root_.Net600.read,starts,List.getD_eq_getElem?_getD,List.getElem?_map,List.getElem?_range hi]
     rfl
   rw [hh]
   exact Mask600.column_bounded (Mask600.makeColumn_correct n i hi)
 · have hh:(_root_.Net600.read (starts n) i)=0:=by
     have hn:(List.range n)[i]?=none:=List.getElem?_eq_none (by simpa using Nat.le_of_not_gt hi)
     rw [_root_.Net600.read,starts,List.getD_eq_getElem?_getD,List.getElem?_map,hn]
     rfl
   rw [hh];exact Nat.two_pow_pos _

theorem run_sem (n:Nat) (cs:List _root_.Net600.Cmp) (hv:_root_.Net600.valid n cs):
 program.value 15 [.nat n,netVal cs,.nat cs.length] =
   program.value 14 [.nat (badAll (2^n) (runPacked cs (starts n))),.nat (2^n)] := by
 body sem_run frame_run
 have hb:=build_sem n n []
 change program.value 6 [.nat n,.nat (2^n),.tuple []]=some (linked ((List.range n).map (Mask600.makeColumn n)++[])) at hb
 rw [hb]
 simp only [List.append_nil,Option.bind_some,show (List.range n).map (Mask600.makeColumn n)=starts n by rfl]
 rw [apply_from n cs 0 (starts n) hv (by simp [starts]) (Nat.zero_le _)]
 simp only [List.drop_zero,Option.bind_some,shl_nat,one_shl,sub_nat]
 have hlen:(runPacked cs (starts n)).length=n:=by simp [starts]
 have hbad:=bad_sem (runPacked cs (starts n)) (2^n) 0
 rw [hlen] at hbad
 rw [hbad]
 simp
#print axioms apply_from
#print axioms bad_sem
#print axioms find_sem
#print axioms starts_init
#print axioms run_sem
end LoomE4.Net600
