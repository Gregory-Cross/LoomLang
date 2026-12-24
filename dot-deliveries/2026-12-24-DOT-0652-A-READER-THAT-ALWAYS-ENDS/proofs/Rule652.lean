import Tree652
import Pattern652
namespace LoomE4.Document652
open LoomE4.Decode
inductive ActualPatterns (cx:Ctx) : St→List J→List (Pattern×List String)→St→Prop where
 | nil : ActualPatterns cx st [] [] st
 | cons (h:PatternTree cx (patternDepth p+1) st p q xs s1)
    (t:ActualPatterns cx s1 ps qs sf) :
    ActualPatterns cx st (p::ps) ((q,xs)::qs) sf
theorem ActualPatterns.sound (h:ActualPatterns cx st ps qs sf) :
    (ps.mapM (Decode.pattern cx)).run st=.ok (qs,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>
    have head := h.sound
    simp [List.mapM_cons,Decode.pattern,head,ih]

theorem ruled_body_tree
   (cx:Ctx)(d:DefDoc)(i:Nat)(j patData body:J)(l:List (String×J))
   (psJ:List J)(ps:List (Pattern×List String))(xs:List String)(e:Expr)(st s1 s2:St)
   (closed:j.closed "rule" ["patterns","body"]=.ok l)
   (gp:Decode.get "rule" l "patterns"=.ok patData)(pl:patData.list "patterns"=.ok psJ)
   (gb:Decode.get "rule" l "body"=.ok body)
   (hp:ActualPatterns cx st psJ ps s1)
   (arity:ps.length=d.params.length)
   (names:xs=(ps.map (·.2)).flatten)
   (undup:xs.eraseDups=xs)
   (hb:Tree cx d (d.sites.length+2) (xs.map fun x=>s!"{d.name}.r{i}.{x}") s1 body e s2) :
   (Decode.rule cx d i j).run st=.ok (⟨ps.map (·.1),e⟩,s2) :=
  rule_scope cx d i j patData body l psJ ps xs e st s1 s2 closed gp pl gb hp.sound
    arity names undup hb.sound

inductive DefForest (cx:Ctx) : St→List DefDoc→List Def→St→Prop where
 | nil : DefForest cx st [] [] st
 | plain (hbody:d.body=.inl root)
    (tree:Tree cx d (d.sites.length+2) (d.params.map fun p=>s!"{d.name}.{p}") {st with seen:=[]} root e s1)
    (allSeen:s1.seen.length=d.sites.length)
    (tail:DefForest cx s1 ds es sf) :
    DefForest cx st (d::ds) (⟨d.name,d.params.length,.plain e⟩::es) sf
theorem DefForest.sound (h:DefForest cx st ds es sf) :
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf) := by
  induction h with
  | nil=>rfl
  | plain hb ht ha tail ih => simp [List.mapM_cons,plain_document_tree _ _ _ _ _ _ hb ht ha,ih]
#print axioms ActualPatterns.sound
#print axioms ruled_body_tree
#print axioms DefForest.sound
end LoomE4.Document652
