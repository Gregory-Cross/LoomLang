import Mod693
namespace Cover693
open CoverFib690
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000

theorem scan_complete (a b M:Nat)(rs:List CoverFib690.Row)(k:Nat)(hk:k≤rs.length)
 (h:∀ r∈rs,RowGood a b M r):scanRows a b M rs k=true:=by
 induction k with
 | zero=>rfl
 | succ k ih=>
   have hi:k<rs.length:=by omega
   let r:=rs[k]
   have he:rs[k]?=some r:=List.getElem?_eq_getElem hi
   have hr:RowGood a b M r:=h r (List.mem_of_getElem? he)
   simp only [scanRows,he,(rowB_good a b M r).mpr hr,ih (by omega),Bool.true_and]

theorem has_complete (rs:List CoverFib690.Row)(i j k:Nat)(r:CoverFib690.Row)
 (hjk:j<k)(hk:k≤rs.length)(hr:rs[j]?=some r)(he:i%r.s=r.r):
 hasRest rs i k=true:=by
 induction k with
 | zero=>omega
 | succ k ih=>
   have hi:k<rs.length:=by omega
   let t:=rs[k]
   have ht:rs[k]?=some t:=List.getElem?_eq_getElem hi
   rw [hasRest,ht]
   by_cases h:j=k
   · subst j;rw [hr] at ht;have hrt:r=t:=Option.some.inj ht;simp [←hrt,he]
   · have hh:=ih (by omega) (by omega)
     simp [hh]

theorem cover_complete (rs:List CoverFib690.Row)(M:Nat)
 (hc:∀ i,i<M→∃ r∈rs,i%r.s=r.r):
 cover rs rs.length M=true:=by
 induction M with
 | zero=>rfl
 | succ M ih=>
   obtain ⟨r,hr,he⟩:=hc M (by omega)
   obtain ⟨j,hj,ht⟩:=List.getElem_of_mem hr
   have hget:rs[j]?=some r:=List.getElem?_eq_some_iff.mpr ⟨hj,ht⟩
   have hass:=has_complete rs M j rs.length r hj (Nat.le_refl _) hget he
   simp only [cover,hass,ih (fun i hi=>hc i (by omega)),Bool.true_and]

theorem generalCheck_complete {a b M rs}(h:Accepted a b M rs):generalCheck a b M rs=true:=by
 obtain ⟨hM,hr,hc⟩:=h
 simp [generalCheck,hM,scan_complete a b M rs rs.length (Nat.le_refl _) hr,cover_complete rs M hc]
theorem generalCheck_iff {a b M rs}: generalCheck a b M rs=true↔Accepted a b M rs :=
 ⟨generalCheck_sound,generalCheck_complete⟩

theorem concrete_general:generalCheck a b M rows=true :=
 generalCheck_complete (tableCheck_sound concrete_checked)
#print axioms generalCheck_iff
#print axioms concrete_general
end Cover693
