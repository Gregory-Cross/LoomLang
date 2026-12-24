import PlanScalar667
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
/-- Content bound, not merely top-level header width. -/
inductive Within (M:Nat):Value→Prop
 | nat {n}: n≤M → Within M (.nat n)
 | tuple {vs}: vs.length≤M → (∀ v∈vs,Within M v) → Within M (.tuple vs)
 | cas {c j v}: Within M v → Within M (.case c j v)
theorem within_none (M:Nat):Within M .none:=.cas (.tuple (by simp) (by simp))
theorem within_header {M v}(h:Within M v):v.h≤bits M:=by
 cases h with
 | nat h=>exact bits_mono h
 | tuple _ _=>exact bits_pos _
 | cas _=>exact bits_pos _
theorem within_length {M v}(h:Within M v):Within M (lengthEvent v).2:=by
 cases h with
 | nat _=>exact within_none _
 | tuple h _=>exact Within.nat h
 | cas _=>exact within_none _
theorem within_get {M t i}(ht:Within M t)(hi:Within M i):Within M (getEvent t i).2:=by
 cases ht <;> cases hi <;> try exact within_none _
 rename_i vs hl hv n hn
 cases h:vs[n]? with
 | none=>simp [getEvent,h];exact within_none _
 | some v=>simp [getEvent,h];exact hv v (List.mem_of_getElem? h)
theorem within_add {M x y:Nat}(h:x+y≤M):Within M (primEvent .add (.nat x) (.nat y)).2:=.nat h
theorem within_sub {M x y:Nat}(h:x≤M):Within M (primEvent .sub (.nat x) (.nat y)).2:=.nat (Nat.le_trans (Nat.sub_le _ _) h)
theorem get_width_quote {M t i}(ht:Within M t)(hi:Within M i):
 (getEvent t i).1.price≤cap (bits M):=get_cap (within_header ht) (within_header hi)
#print axioms within_header
#print axioms within_length
#print axioms within_get
#print axioms within_add
#print axioms within_sub
#print axioms get_width_quote
end LoomE3.Plan667
