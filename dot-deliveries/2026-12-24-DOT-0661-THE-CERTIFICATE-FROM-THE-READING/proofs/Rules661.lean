import Patterns661
import TreeComplete661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 6000000
-- Ground-state checking remains the actual computation, not a claim of
-- zero grounds. Exact syntactic correspondence with the reader is needed.
def rulePrep661 (d:DefDoc)(ps:List (Pattern×List String)) : M Unit := do
  if ps.length ≠ d.params.length then ground "rule-head-arity"
  let xs := (ps.map (·.2)).flatten
  for _ in [xs.eraseDups.length : xs.length] do ground "duplicate-pattern-variable"

def ruleScope661 (d:DefDoc)(i:Nat)(ps:List (Pattern×List String)):List String :=
  ((ps.map (·.2)).flatten).eraseDups.map fun x=>s!"{d.name}.r{i}.{x}"

theorem rule_equation661 (cx:Ctx)(d:DefDoc)(i:Nat)(j:J):
  Decode.rule cx d i j = (do
    let l ← j.closed "rule" ["patterns","body"]
    let ps ← (← (← Decode.get "rule" l "patterns").list "patterns").mapM (Decode.pattern cx)
    rulePrep661 d ps
    let body ← Decode.expr cx d (ruleScope661 d i ps) (← Decode.get "rule" l "body")
    return ⟨ps.map (·.1),body⟩) := by
  simp [Decode.rule,rulePrep661,ruleScope661]
  congr 1
  funext l
  congr 1
  funext p
  congr 1
  funext psJ
  congr 1
  funext ps
  by_cases he:ps.length=d.params.length <;> simp [he,bind_assoc]

inductive RuleCertificate661 (cx:Ctx)(d:DefDoc)(i:Nat) : St→J→Rule→St→Prop where
 | node (hl:j.closed "rule" ["patterns","body"]=.ok fields)
    (hp:Decode.get "rule" fields "patterns"=.ok patterns)
    (hps:patterns.list "patterns"=.ok psJ)
    (hb:Decode.get "rule" fields "body"=.ok body)
    (pc:ActualPatterns cx st psJ ps s1)
    (pr:(rulePrep661 d ps).run s1=.ok ((),s2))
    (tree:Tree cx d (d.sites.length+2) (ruleScope661 d i ps) s2 body e sf) :
    RuleCertificate661 cx d i st j ⟨ps.map (·.1),e⟩ sf

theorem RuleCertificate661.sound {cx d i st j r sf}(h:RuleCertificate661 cx d i st j r sf):
    (Decode.rule cx d i j).run st=.ok (r,sf) := by
  cases h with
  | node hl hp hps hb pc pr tree =>
    rw [rule_equation661]
    have ht:=tree.sound
    simp [hl,hp,hps,hb,pc.sound,pr,Decode.expr,ht]

theorem RuleCertificate661.complete {cx d i st j r sf}(hna:NoAnalysis d)
   (h:(Decode.rule cx d i j).run st=.ok (r,sf)):
   RuleCertificate661 cx d i st j r sf := by
  rw [rule_equation661] at h
  cases hl:j.closed "rule" ["patterns","body"] with
  | error msg=>simp [hl] at h
  | ok fields=>
    cases hp:Decode.get "rule" fields "patterns" with
    | error msg=>simp [hl,hp] at h
    | ok patterns=>
      cases hps:patterns.list "patterns" with
      | error msg=>simp [hl,hp,hps] at h
      | ok psJ=>
        cases hpc:(psJ.mapM (Decode.pattern cx)).run st with
        | error msg=>simp [hl,hp,hps,hpc] at h
        | ok pp=>
          rcases pp with ⟨ps,s1⟩
          cases hprep:(rulePrep661 d ps).run s1 with
          | error msg=>simp [hl,hp,hps,hpc,hprep] at h
          | ok pp=>
            rcases pp with ⟨u,s2⟩
            cases u
            cases hb:Decode.get "rule" fields "body" with
            | error msg=>simp [hl,hp,hps,hpc,hprep,hb] at h
            | ok body=>
              cases ht:(Decode.expr cx d (ruleScope661 d i ps) body).run s2 with
              | error msg=>simp [hl,hp,hps,hpc,hprep,hb,ht] at h
              | ok pair=>
                rcases pair with ⟨e,s3⟩
                simp [hl,hp,hps,hpc,hprep,hb,ht] at h
                rcases h with ⟨rfl,rfl⟩
                exact .node hl hp hps hb (ActualPatterns.complete661 hpc) hprep (Tree.complete661 _ _ _ _ _ _ _ _ hna ht)
#print axioms rule_equation661
#print axioms RuleCertificate661.sound
#print axioms RuleCertificate661.complete
end LoomE4.Document652
