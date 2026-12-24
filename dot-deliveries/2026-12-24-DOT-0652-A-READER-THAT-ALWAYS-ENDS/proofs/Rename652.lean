import Step652
namespace LoomE4.Document652
open LoomE4.Decode

-- Corresponding written local sites and coherent scope renaming are sufficient.
theorem actual_local_rename (rho:String→String) (inj:Function.Injective rho)
  (cx cy:Ctx)(d d':DefDoc)(scope:List String)(o o' b:String)(st st':St)(i:Nat)
  (hs:d.sites.lookup o=some (.arr [.str "local",.str b]))
  (hs':d'.sites.lookup o'=some (.arr [.str "local",.str (rho b)]))
  (hf:st.seen.contains o=false)(hf':st'.seen.contains o'=false)
  (hi:localIndices scope b=[i]) :
  (Decode.expr cx d scope (.str o)).run st=.ok (.loc ⟨d.name,o⟩ i,seenAt st o) ∧
  (Decode.expr cy d' (scope.map rho) (.str o')).run st'=.ok (.loc ⟨d'.name,o'⟩ i,seenAt st' o') := by
  constructor
  · exact local_step (Decode.exprFuel (d.sites.length+1)) cx d scope o b st hs hf hi
  · have hi' : localIndices (scope.map rho) (rho b)=[i] := by rw [indices_rename rho inj,hi]
    exact local_step (Decode.exprFuel (d'.sites.length+1)) cy d' (scope.map rho) o' (rho b) st' hs' hf' hi'
#print axioms actual_local_rename
end LoomE4.Document652
