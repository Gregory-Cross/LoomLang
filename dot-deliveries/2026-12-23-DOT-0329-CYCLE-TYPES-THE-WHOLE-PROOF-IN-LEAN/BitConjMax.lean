import BitPeak
namespace Construct

theorem bit_conjugate_max (bs:List Bool) (ih:BitConjugate (intervalWord bs) (bitPeak bs)) :
    BitConjugate (intervalWord (false::bs)) (bitPeak (false::bs)) := by
  intro i hi
  let w:=intervalWord bs
  let p:=bitPeak bs
  have hl:p.length=w.length := by simp [p,w,bitPeak_length,intervalWord_length]
  change i < (w ++ [w.length+1]).length at hi
  rw [List.length_append] at hi
  change i<w.length+1 at hi
  change (1::p.map Nat.succ)[(w ++ [w.length+1]).length-(w ++ [w.length+1])[i]?.getD 0]?=some ((w ++ [w.length+1]).length-i)
  rw [List.length_append]
  by_cases he:i<w.length
  · have hw:=old_word_bounds bs i he
    change 1≤w[i]?.getD 0 ∧ w[i]?.getD 0≤w.length at hw
    rw [List.getElem?_append_left he,List.getElem?_eq_getElem he]
    rw [List.getElem?_eq_getElem he] at hw
    change 1≤w[i] ∧ w[i]≤w.length at hw
    change (1::p.map Nat.succ)[w.length+1-w[i]]?=some (w.length+1-i)
    have hx : w.length+1-w[i]=w.length-w[i]+1 := by omega
    rw [hx,List.getElem?_cons_succ,List.getElem?_map]
    have hprev := ih i he
    rw [List.getElem?_eq_getElem he] at hprev
    change p[w.length-w[i]]?=some (w.length-i) at hprev
    rw [hprev]
    change some (w.length-i+1)=some (w.length+1-i)
    congr 1
    omega
  · have eq:i=w.length := by omega
    subst i
    rw [List.getElem?_append_right (Nat.le_refl _),Nat.sub_self]
    simp
    omega
#print axioms bit_conjugate_max
end Construct
