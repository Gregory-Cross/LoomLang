import Whole581
namespace LoomE4.Cost581
open Generated LoomE4.ShelfPrime
theorem whole_returns (x:Value) (hx:x.ok Generated.program=true) :
    ∃ v p,Returns Generated.program x v p ∧ p≤bound x := by
  obtain ⟨v,p,hp⟩:=check_returns x hx
  let k:=p+bound x
  have hk:p≤k:=by constructor <;> simp [k,Pair.add_W,Pair.add_C]
  have hb:bound x≤k:=by constructor <;> simp [k,Pair.add_W,Pair.add_C]
  obtain ⟨o,ho,hu,hr,ht,hbal⟩:=covered_run hp hk
  obtain ⟨v',p',o',ho',hr',ht',hpb,hbal',hu'⟩:=whole x hx k hb
  have he:o'=o:=hu _ ho'
  rw [he,ht] at ht'
  cases ht'
  exact ⟨v,p,hp,hpb⟩
#print axioms whole_returns
end LoomE4.Cost581
