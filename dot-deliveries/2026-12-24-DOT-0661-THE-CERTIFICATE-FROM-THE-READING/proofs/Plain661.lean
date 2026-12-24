import Rule652
import TreeComplete661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 4000000
-- A one-definition certificate records the actual selected root, reset
-- state, actual expression scope, and the full site's coverage equation.
inductive PlainCertificate (cx:Ctx)(d:DefDoc) : St→Def→St→Prop where
 | plain (body:d.body=.inl root)
    (tree:Tree cx d (d.sites.length+2) (d.params.map fun p=>s!"{d.name}.{p}") {st with seen:=[]} root e sf)
    (allSeen:sf.seen.length=d.sites.length) :
    PlainCertificate cx d st ⟨d.name,d.params.length,.plain e⟩ sf
theorem PlainCertificate.sound {cx d st e sf}(h:PlainCertificate cx d st e sf):
  (Decode.definition cx d).run st=.ok (e,sf):= by
  cases h with
  | plain hb ht ha=>exact plain_document_tree _ _ _ _ _ _ hb ht ha
theorem PlainCertificate.complete {cx d st e sf} (root:J)(hbody:d.body=.inl root)
  (hna:NoAnalysis d)(h:(Decode.definition cx d).run st=.ok (e,sf)):
  PlainCertificate cx d st e sf := by
  simp [Decode.definition,hbody] at h
  cases hr:(Decode.expr cx d (d.params.map fun p=>s!"{d.name}.{p}") root).run {st with seen:=[]} with
  | error msg=>simp [hr] at h
  | ok pair=>
    rcases pair with ⟨body,s1⟩
    simp [hr] at h
    by_cases hall:s1.seen.length=d.sites.length
    · simp [hall] at h
      rcases h with ⟨rfl,rfl⟩
      exact .plain hbody (Tree.complete661 _ _ _ _ _ _ _ _ hna hr) hall
    · simp [hall,bad] at h
def OrdinaryPlain (ds:List DefDoc):Prop := ∀ d ∈ ds, NoAnalysis d ∧ ∃ root,d.body=.inl root
theorem DefForest.complete661 {cx ds st es sf}(hna:OrdinaryPlain ds)
  (h:(ds.mapM (Decode.definition cx)).run st=.ok (es,sf)):DefForest cx st ds es sf := by
  induction ds generalizing st es sf with
  | nil=>
    have he:([],st)=(es,sf):=Except.ok.inj h
    cases he;exact .nil
  | cons d ds ih=>
    obtain ⟨hno,root,hroot⟩:=hna d (by simp)
    have htail:OrdinaryPlain ds:=fun a ha=>hna a (by simp [ha])
    cases hr:(Decode.definition cx d).run st with
    | error msg=>simp [List.mapM_cons,hr] at h
    | ok pair=>
      rcases pair with ⟨body,s1⟩
      cases ht:(ds.mapM (Decode.definition cx)).run s1 with
      | error msg=>simp [List.mapM_cons,hr,ht] at h
      | ok pair=>
        rcases pair with ⟨es',s2⟩
        simp [List.mapM_cons,hr,ht] at h
        rcases h with ⟨rfl,rfl⟩
        have hc:=PlainCertificate.complete root hroot hno hr
        cases hc with
        | plain hb tree ha=>exact .plain hb tree ha (ih htail ht)
theorem plain_definitions_iff661 {cx ds st es sf}(hna:OrdinaryPlain ds):
  (ds.mapM (Decode.definition cx)).run st=.ok (es,sf)↔DefForest cx st ds es sf:=
  ⟨DefForest.complete661 hna,DefForest.sound⟩
#print axioms PlainCertificate.complete
#print axioms DefForest.complete661
#print axioms plain_definitions_iff661
end LoomE4.Document652
