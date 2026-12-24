import Rule652
import PatternComplete652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 3000000
theorem ActualPatterns.complete661 {cx:Ctx}{st sf:St}{ps:List J}{qs:List (Pattern×List String)}
    (h:(ps.mapM (Decode.pattern cx)).run st=.ok (qs,sf)):ActualPatterns cx st ps qs sf:=by
  induction ps generalizing st sf qs with
  | nil=>
    have he:([],st)=(qs,sf):=Except.ok.inj h
    cases he;exact .nil
  | cons p ps ih=>
    cases hp:(Decode.pattern cx p).run st with
    | error msg=>simp [List.mapM_cons,hp] at h
    | ok pair=>
      rcases pair with ⟨⟨pat,xs⟩,s1⟩
      cases ht:(ps.mapM (Decode.pattern cx)).run s1 with
      | error msg=>simp [List.mapM_cons,hp,ht] at h
      | ok pair=>
        rcases pair with ⟨qs',s2⟩
        simp [List.mapM_cons,hp,ht] at h
        rcases h with ⟨rfl,rfl⟩
        exact .cons (PatternTree.complete cx (patternDepth p+1) st s1 p pat xs hp) (ih ht)
theorem actual_patterns_iff661 {cx:Ctx}{st sf:St}{ps:List J}{qs:List (Pattern×List String)}:
    (ps.mapM (Decode.pattern cx)).run st=.ok (qs,sf) ↔ ActualPatterns cx st ps qs sf :=
  ⟨ActualPatterns.complete661,ActualPatterns.sound⟩
#print axioms ActualPatterns.complete661
#print axioms actual_patterns_iff661
end LoomE4.Document652
