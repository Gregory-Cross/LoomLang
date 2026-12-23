import BitPeak
namespace Construct

theorem bit_conjugate_min (bs:List Bool) (ih:BitConjugate (intervalWord bs) (bitPeak bs)) :
    BitConjugate (intervalWord (true::bs)) (bitPeak (true::bs)) := by
  intro i hi
  let w:=intervalWord bs
  let p:=bitPeak bs
  have hl:p.length=w.length := by simp [p,w,bitPeak_length,intervalWord_length]
  change i < (w.map Nat.succ ++ [1]).length at hi
  rw [List.length_append,List.length_map] at hi
  change i<w.length+1 at hi
  change (p.map Nat.succ ++ [1])[(w.map Nat.succ ++ [1]).length-(w.map Nat.succ ++ [1])[i]?.getD 0]?=some ((w.map Nat.succ ++ [1]).length-i)
  rw [List.length_append,List.length_map]
  by_cases he:i<w.length
  · have hm:i<(w.map Nat.succ).length := by rwa [List.length_map]
    have hw:=old_word_bounds bs i he
    change 1≤w[i]?.getD 0 ∧ w[i]?.getD 0≤w.length at hw
    rw [List.getElem?_append_left hm,List.getElem?_map,List.getElem?_eq_getElem he]
    -- avoid rewriting the whole context; actual index is now just an arithmetic shift
    rw [List.getElem?_eq_getElem he] at hw
    change 1≤w[i] ∧ w[i]≤w.length at hw
    change (p.map Nat.succ ++ [1])[w.length+1-(w[i]+1)]?=some (w.length+1-i)
    have hx : w.length+1-(w[i]+1)=w.length-w[i] := by omega
    rw [hx]
    have hidx:w.length-w[i]<(p.map Nat.succ).length := by rw [List.length_map,hl]; omega
    rw [List.getElem?_append_left hidx,List.getElem?_map]
    have hprev := ih i he
    rw [List.getElem?_eq_getElem he] at hprev
    change p[w.length-w[i]]?=some (w.length-i) at hprev
    rw [hprev]
    change some (w.length-i+1)=some (w.length+1-i)
    congr 1
    omega
  · have eq:i=w.length := by omega
    subst i
    have hm:(w.map Nat.succ).length≤w.length := by simp
    rw [List.getElem?_append_right hm, List.length_map, Nat.sub_self]
    simp only [List.getElem?_cons_zero,Option.getD_some,List.length_cons,List.length_nil]
    have hx : w.length+1-1=(p.map Nat.succ).length := by simp [hl]
    rw [hx,List.getElem?_append_right (Nat.le_refl _),Nat.sub_self]
    simp
    omega
#print axioms bit_conjugate_min
end Construct
