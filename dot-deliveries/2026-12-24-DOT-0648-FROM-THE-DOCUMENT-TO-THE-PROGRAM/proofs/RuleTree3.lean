import Tree3
import Patterns648_3
namespace LoomE3.Document648
open LoomE3.Decode
theorem ruled_body_tree
   (cx:Ctx)(d:DefDoc)(i:Nat)(j patData body:J)(l:List (String×J))
   (psJ:List J)(ps:List (Pattern×List String))(xs:List String)(e:Expr)(st s1 s2:St)
   (eqn:ExprEquation)(peq:PatternEquation)
   (closed:j.closed "rule" ["patterns","body"]=.ok l)
   (gp:Decode.get "rule" l "patterns"=.ok patData)(pl:patData.list "patterns"=.ok psJ)
   (gb:Decode.get "rule" l "body"=.ok body)
   (hp:PatternForest cx st psJ ps s1)
   (arity:ps.length=d.params.length)
   (names:xs=(ps.map (·.2)).flatten)
   (undup:xs.eraseDups=xs)
   (hb:Tree cx d (xs.map fun x=>s!"{d.name}.r{i}.{x}") s1 body e s2) :
   (Decode.rule cx d i j).run st=.ok (⟨ps.map (·.1),e⟩,s2) :=
  rule_scope cx d i j patData body l psJ ps xs e st s1 s2 closed gp pl gb
    (hp.sound peq) arity names undup (hb.sound eqn)

-- Combining plain definitions into a whole context is exactly the StateT
-- traversal done by document (after parsing and context construction).
inductive DefForest (cx:Ctx) : St→List DefDoc→List Def→St→Prop where
 | nil : DefForest cx st [] [] st
 | plain (hbody:d.body=.inl root)
    (tree:Tree cx d (d.params.map fun p=>s!"{d.name}.{p}") {st with seen:=[]} root e s1)
    (allSeen:s1.seen.length=d.sites.length)
    (tail:DefForest cx s1 ds es sf) :
    DefForest cx st (d::ds) (⟨d.name,d.params.length,.plain e⟩::es) sf
theorem DefForest.sound (eqn:ExprEquation) (h:DefForest cx st ds es sf) :
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf) := by
  induction h with
  | nil=>rfl
  | plain hb ht ha tail ih =>
    simp [List.mapM_cons,plain_document_tree _ _ _ _ _ _ eqn hb ht ha,ih]
#print axioms ruled_body_tree
#print axioms DefForest.sound
end LoomE3.Document648
