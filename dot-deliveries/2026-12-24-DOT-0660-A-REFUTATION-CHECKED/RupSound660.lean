import RupWalk660
namespace LoomE4.Rup660
open RupGraph660 Refutation660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000

theorem runs_refutation (n init:Nat)(cs hs:List (List Nat)) {k:Pair}{o:Outcome}
 (run:Runs program none (inputV n init cs hs) k o)(ret:o.result=.returned (.nat 1)):
 ¬∃ a:Assignment, Model a (cs.take init) := by
 have hv:=value_of_run run ret
 change program.value 6 [inputV n init cs hs]=some (.nat 1) at hv
 have h:mainCode n init cs hs=1:=by simpa using (main_value n init cs hs).symm.trans hv
 have hi:init<cs.length:=by by_cases hi:init<cs.length;exact hi;simp [mainCode,hi] at h
 intro hm
 obtain ⟨a,hm⟩:=hm
 apply (main_sound n init cs hs h)
 refine ⟨a,?_⟩
 intro i hix
 apply hm
 apply List.mem_of_getElem? (i:=i)
 rw [List.getElem?_take_of_lt hix,List.getElem?_eq_getElem (show i<cs.length by omega)]
 simp [atR,List.getD_eq_getElem?_getD,List.getElem?_eq_getElem (show i<cs.length by omega)]
#print axioms runs_refutation
end LoomE4.Rup660
