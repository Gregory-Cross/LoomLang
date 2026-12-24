import FullComplete666
import Definition661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 6000000
set_option maxRecDepth 100000
inductive FullPlain666 (cx:Ctx)(d:DefDoc) : St→Def→St→Prop where
 | plain (body:d.body=.inl root)
    (tree:FullTree666 cx d (d.sites.length+2) (d.params.map fun p=>s!"{d.name}.{p}") {st with seen:=[]} root e sf)
    (allSeen:sf.seen.length=d.sites.length) :
    FullPlain666 cx d st ⟨d.name,d.params.length,.plain e⟩ sf
theorem FullPlain666.sound {cx d st e sf}(h:FullPlain666 cx d st e sf):
  (Decode.definition cx d).run st=.ok (e,sf):= by
  cases h with
  | plain hb ht ha=>exact plain_root _ _ _ _ _ _ hb ht.sound ha
theorem FullPlain666.complete {cx d st e sf} (root:J)(hbody:d.body=.inl root)
  (h:(Decode.definition cx d).run st=.ok (e,sf)):
  FullPlain666 cx d st e sf := by
  simp [Decode.definition,hbody] at h
  cases hr:(Decode.expr cx d (d.params.map fun p=>s!"{d.name}.{p}") root).run {st with seen:=[]} with
  | error msg=>simp [hr] at h
  | ok pair=>
    rcases pair with ⟨body,s1⟩
    simp [hr] at h
    by_cases hall:s1.seen.length=d.sites.length
    · simp [hall] at h
      rcases h with ⟨rfl,rfl⟩
      exact .plain hbody (FullTree666.complete666 _ _ _ _ _ _ _ _ hr) hall
    · simp [hall,bad] at h
inductive FullRule666 (cx:Ctx)(d:DefDoc)(i:Nat) : St→J→Rule→St→Prop where
 | node (hl:j.closed "rule" ["patterns","body"]=.ok fields)
    (hp:Decode.get "rule" fields "patterns"=.ok patterns)
    (hps:patterns.list "patterns"=.ok psJ)
    (hb:Decode.get "rule" fields "body"=.ok body)
    (pc:ActualPatterns cx st psJ ps s1)
    (pr:(rulePrep661 d ps).run s1=.ok ((),s2))
    (tree:FullTree666 cx d (d.sites.length+2) (ruleScope661 d i ps) s2 body e sf) :
    FullRule666 cx d i st j ⟨ps.map (·.1),e⟩ sf

theorem FullRule666.sound {cx d i st j r sf}(h:FullRule666 cx d i st j r sf):
    (Decode.rule cx d i j).run st=.ok (r,sf) := by
  cases h with
  | node hl hp hps hb pc pr tree =>
    rw [rule_equation661]
    have ht:=tree.sound
    simp [hl,hp,hps,hb,pc.sound,pr,Decode.expr,ht]

theorem FullRule666.complete {cx d i st j r sf}
   (h:(Decode.rule cx d i j).run st=.ok (r,sf)):
   FullRule666 cx d i st j r sf := by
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
                exact .node hl hp hps hb (ActualPatterns.complete661 hpc) hprep (FullTree666.complete666 _ _ _ _ _ _ _ _ ht)
inductive FullRules666 (cx:Ctx)(d:DefDoc):St→List (J×Nat)→List Rule→St→Prop where
 | nil : FullRules666 cx d st [] [] st
 | cons (h:FullRule666 cx d n st j r s1)(t:FullRules666 cx d s1 js rs sf):
    FullRules666 cx d st ((j,n)::js) (r::rs) sf

theorem FullRules666.sound {cx d st js rs sf}(h:FullRules666 cx d st js rs sf):
  (js.mapM fun (r,i)=>Decode.rule cx d i r).run st=.ok (rs,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound,ih]

theorem FullRules666.complete {cx d st js rs sf}
  (h:(js.mapM fun (r,i)=>Decode.rule cx d i r).run st=.ok (rs,sf)):FullRules666 cx d st js rs sf:=by
  induction js generalizing st rs sf with
  | nil=>have he:([],st)=(rs,sf):=Except.ok.inj h;cases he;exact .nil
  | cons pair js ih=>
    rcases pair with ⟨j,i⟩
    cases hr:(Decode.rule cx d i j).run st with
    | error msg=>simp [List.mapM_cons,hr] at h
    | ok pair=>
      rcases pair with ⟨r,s1⟩
      cases ht:(js.mapM fun (r,i)=>Decode.rule cx d i r).run s1 with
      | error msg=>simp [List.mapM_cons,hr,ht] at h
      | ok pair=>
        rcases pair with ⟨rs',s2⟩
        simp [List.mapM_cons,hr,ht] at h
        rcases h with ⟨rfl,rfl⟩
        exact .cons (FullRule666.complete hr) (ih ht)

inductive FullDef666 (cx:Ctx)(d:DefDoc):St→Def→St→Prop where
 | plain (h:FullPlain666 cx d st e sf):FullDef666 cx d st e sf
 | ruled (hbody:d.body=.inr rs)
    (pr:(defPrep661 cx rs).run {st with seen:=[]}=.ok ((),s1))
    (rules:FullRules666 cx d s1 rs.zipIdx es sf)
    (allSeen:sf.seen.length=d.sites.length):
    FullDef666 cx d st ⟨d.name,d.params.length,.ruled es⟩ sf

theorem FullDef666.sound {cx d st e sf}(h:FullDef666 cx d st e sf):
    (Decode.definition cx d).run st=.ok (e,sf) := by
  cases h with
  | plain h=>exact h.sound
  | ruled hb pr ht ha=>
    rw [ruled_def_eq661 cx d _ hb]
    simp [pr,ht.sound,ha]

theorem FullDef666.complete {cx d st e sf}
   (h:(Decode.definition cx d).run st=.ok (e,sf)):FullDef666 cx d st e sf := by
  cases hb:d.body with
  | inl root=>exact .plain (FullPlain666.complete root hb h)
  | inr rs=>
    rw [ruled_def_eq661 cx d rs hb] at h
    simp only [StateT.run_bind,StateT.run_modify] at h
    simp at h
    cases hp:(defPrep661 cx rs).run {st with seen:=[]} with
    | error msg=>simp [hp] at h
    | ok pair=>
      rcases pair with ⟨u,s1⟩
      cases u
      cases ht:(rs.zipIdx.mapM fun (r,i)=>Decode.rule cx d i r).run s1 with
      | error msg=>simp [hp,ht] at h
      | ok pair=>
        rcases pair with ⟨rules,s2⟩
        by_cases ha:s2.seen.length=d.sites.length
        · simp [hp,ht,ha] at h
          rcases h with ⟨rfl,rfl⟩
          exact .ruled hb hp (FullRules666.complete ht) ha
        · simp [hp,ht,ha,bad] at h

inductive FullDefs666 (cx:Ctx):St→List DefDoc→List Def→St→Prop where
 | nil:FullDefs666 cx st [] [] st
 | cons (h:FullDef666 cx d st e s1)(t:FullDefs666 cx s1 ds es sf):
    FullDefs666 cx st (d::ds) (e::es) sf
theorem FullDefs666.sound {cx st ds es sf}(h:FullDefs666 cx st ds es sf):
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound,ih]
theorem FullDefs666.complete {cx st ds es sf}
    (h:(ds.mapM (Decode.definition cx)).run st=.ok (es,sf)):FullDefs666 cx st ds es sf := by
  induction ds generalizing st es sf with
  | nil=>have he:([],st)=(es,sf):=Except.ok.inj h;cases he;exact .nil
  | cons d ds ih=>
    cases hr:(Decode.definition cx d).run st with
    | error msg=>simp [List.mapM_cons,hr] at h
    | ok pair=>
      rcases pair with ⟨e,s1⟩
      cases ht:(ds.mapM (Decode.definition cx)).run s1 with
      | error msg=>simp [List.mapM_cons,hr,ht] at h
      | ok pair=>
        rcases pair with ⟨es',s2⟩
        simp [List.mapM_cons,hr,ht] at h
        rcases h with ⟨rfl,rfl⟩
        exact .cons (FullDef666.complete hr) (ih ht)
theorem full_defs_iff666 {cx st ds es sf}:
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf)↔FullDefs666 cx st ds es sf:=
  ⟨FullDefs666.complete,FullDefs666.sound⟩
#print axioms FullPlain666.sound
#print axioms FullPlain666.complete
#print axioms FullRule666.sound
#print axioms FullRule666.complete
#print axioms FullRules666.sound
#print axioms FullRules666.complete
#print axioms FullDef666.sound
#print axioms FullDef666.complete
#print axioms FullDefs666.sound
#print axioms FullDefs666.complete
#print axioms full_defs_iff666
end LoomE4.Document652
