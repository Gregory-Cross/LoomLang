import Shelf4.Colours.Price.MainBudget
import Shelf4.Colours.Price.OuterTyped
import Shelf4.Colours.Price.ColoursMember
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
theorem evidenceBound (n k:Nat)(rs cs qs:List Nat)(h:Evidence n k rs cs qs):
 Bound program (.enter (enc n k rs cs qs)) (.nat 1) (nKGrant n k) := by
 obtain ⟨hr,hc,hq,hkn,hrange,hdiag,hsym,hcr,hproper,hmr,hclique⟩:=h
 have hW:∀ c∈cs,c≤max 5 n:=by
   intro c hm
   have := hcr c hm
   omega
 exact main_bound n k rs cs qs ⟨hr,hc,hq,hkn,hrange,hdiag,hsym,hcr,hproper,hmr,hclique⟩
   (rows_bound n rs hr hrange n (by omega))
   (graph_bound n rs hr hrange hdiag hsym n (by omega))
   (colours_bound n k cs (by omega) hkn hcr n (by omega))
   (colourGraph_bound n rs cs hr hrange hc hW hproper n (by omega))
   (members_bound n n qs (by omega) (by omega) hmr k (by omega))
   (cliqueGraph_bound n k rs qs hr hrange hq hkn hmr hclique k (by omega))
theorem valid_allowance (n k:Nat)(rs cs qs:List Nat)(h:Evidence n k rs cs qs):
 ∃ o,Runs program none (enc n k rs cs qs) (nKGrant n k) o ∧ o.result=.returned (.nat 1) ∧ total o.trace≤nKGrant n k := by
 obtain ⟨p,hp,hb⟩:=evidenceBound n k rs cs qs h
 obtain ⟨o,ho,_,hgood,_⟩:=priced_returns hp (nKGrant n k)
 obtain ⟨hr,hp',_⟩:=hgood hb
 exact ⟨o,ho,hr,by rw [hp'];exact hb⟩
theorem any_valid_allowance (n k:Nat)(rs cs qs:List Nat)(h:Evidence n k rs cs qs)
 (o:Outcome)(ho:Runs program none (enc n k rs cs qs) (nKGrant n k) o):
 o.result=.returned (.nat 1) ∧ total o.trace≤nKGrant n k := by
 obtain ⟨p,hp,hr,hb⟩:=valid_allowance n k rs cs qs h
 have he:=runs_unique ho hp
 rw [he]
 exact ⟨hr,hb⟩
end LoomE4.ColourBound639
