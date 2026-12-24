import Step3
import Names3
import Choices3
namespace LoomE3.Document648
open LoomE3.Decode
-- A coherent map of the written binder strings at this scope (may be chosen
-- separately for each scope), and actual mapped site and state premises.
theorem local_renamed (eqn:ExprEquation)(r:Names635.Rename)
    (rho:String→String)(inj:Function.Injective rho)
    (cx cy:Ctx)(d d':DefDoc)(scope:List String)(o b:String)(st st':St)(i:Nat)
    (hs:d.sites.lookup o=some (.arr [.str "local",.str b]))
    (hs':d'.sites.lookup (r.occ o)=some (.arr [.str "local",.str (rho b)]))
    (hn:d'.name=r.defn d.name)
    (hf:st.seen.contains o=false)(hf':st'.seen.contains (r.occ o)=false)
    (hi:localIndices scope b=[i]) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.loc ⟨d.name,o⟩ i,seenAt st o) ∧
    (Decode.expr cy d' (scope.map rho) (.str (r.occ o))).run st'=
      .ok (Names635.expr r (.loc ⟨d.name,o⟩ i),seenAt st' (r.occ o)) := by
  constructor
  · exact local_step eqn _ _ _ _ _ _ hs hf hi
  · have hi' : localIndices (scope.map rho) (rho b)=[i] := by rw [indices_rename rho inj,hi]
    simpa [Names635.expr,Names635.site,hn] using local_step eqn cy d' (scope.map rho) (r.occ o) (rho b) st' hs' hf' hi'
-- Simultaneous definition/site and choice rename join. The remaining
-- full-document correspondence is a stated premise, not proved here.
theorem document_run_rename (r:Names635.Rename)(c:Choices640.Rename)
    (a b:Decode.Start)
    (hp:b.program=Choices640.program c (Names635.program r a.program))
    (hx:b.input=Choices640.val c a.input)
    (hk:b.allowance=a.allowance)(hs:b.schedule=Names635.schedule r a.schedule)
    {o}(h:Runs a.program a.schedule a.input a.allowance o):
    Runs b.program b.schedule b.input b.allowance (Choices640.outcome c (Names635.outcome r o)) := by
  rw [hp,hx,hk,hs]
  exact Choices640.runs_rename c (Names635.runs_rename r h)
theorem document_run_back (r:Names635.Rename)(c:Choices640.Rename)
    (a b:Decode.Start)
    (hp:b.program=Choices640.program c (Names635.program r a.program))
    (hx:b.input=Choices640.val c a.input)
    (hk:b.allowance=a.allowance)(hs:b.schedule=Names635.schedule r a.schedule)
    {o}(h:Runs b.program b.schedule b.input b.allowance o):
    ∃ v, Runs a.program a.schedule a.input a.allowance v ∧
       o=Choices640.outcome c (Names635.outcome r v) := by
  rw [hp,hx,hk,hs] at h
  obtain ⟨m,hm,ho⟩ := Choices640.runs_back c h
  obtain ⟨v,hv,he⟩ := Names635.runs_back r hm
  exact ⟨v,hv,ho.trans (congrArg (Choices640.outcome c) he)⟩
#print axioms local_renamed
#print axioms document_run_rename
#print axioms document_run_back
end LoomE3.Document648
