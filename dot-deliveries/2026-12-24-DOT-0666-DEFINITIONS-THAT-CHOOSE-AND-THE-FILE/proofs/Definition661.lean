import Plain661
import Rules661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 6000000

inductive RuleForest661 (cx:Ctx)(d:DefDoc):St→List (J×Nat)→List Rule→St→Prop where
 | nil : RuleForest661 cx d st [] [] st
 | cons (h:RuleCertificate661 cx d n st j r s1)(t:RuleForest661 cx d s1 js rs sf):
    RuleForest661 cx d st ((j,n)::js) (r::rs) sf

theorem RuleForest661.sound {cx d st js rs sf}(h:RuleForest661 cx d st js rs sf):
  (js.mapM fun (r,i)=>Decode.rule cx d i r).run st=.ok (rs,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound,ih]

theorem RuleForest661.complete {cx d st js rs sf}(hna:NoAnalysis d)
  (h:(js.mapM fun (r,i)=>Decode.rule cx d i r).run st=.ok (rs,sf)):RuleForest661 cx d st js rs sf:=by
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
        exact .cons (RuleCertificate661.complete hna hr) (ih ht)

def defPrep661 (cx:Ctx)(rs:List J):M Unit := do
  if !cx.rows then ground "missing-operation-row"
  if rs.isEmpty then ground "empty-rule-definition"

theorem ruled_def_eq661 (cx:Ctx)(d:DefDoc)(rs:List J)(hr:d.body=.inr rs):
    Decode.definition cx d = (do
      modify fun s=>{s with seen:=[]}
      defPrep661 cx rs
      let rules ← rs.zipIdx.mapM fun (r,i)=>Decode.rule cx d i r
      if (← MonadState.get).seen.length ≠ d.sites.length then bad s!"site of {d.name} not reached"
      return ⟨d.name,d.params.length,.ruled rules⟩) := by
  cases hrows:cx.rows <;> cases rs <;> simp [Decode.definition,hr,defPrep661,hrows,bind_assoc]

inductive DefinitionCertificate661 (cx:Ctx)(d:DefDoc):St→Def→St→Prop where
 | plain (h:PlainCertificate cx d st e sf):DefinitionCertificate661 cx d st e sf
 | ruled (hbody:d.body=.inr rs)
    (pr:(defPrep661 cx rs).run {st with seen:=[]}=.ok ((),s1))
    (rules:RuleForest661 cx d s1 rs.zipIdx es sf)
    (allSeen:sf.seen.length=d.sites.length):
    DefinitionCertificate661 cx d st ⟨d.name,d.params.length,.ruled es⟩ sf

theorem DefinitionCertificate661.sound {cx d st e sf}(h:DefinitionCertificate661 cx d st e sf):
    (Decode.definition cx d).run st=.ok (e,sf) := by
  cases h with
  | plain h=>exact h.sound
  | ruled hb pr ht ha=>
    rw [ruled_def_eq661 cx d _ hb]
    simp [pr,ht.sound,ha]

theorem DefinitionCertificate661.complete {cx d st e sf}(hna:NoAnalysis d)
   (h:(Decode.definition cx d).run st=.ok (e,sf)):DefinitionCertificate661 cx d st e sf := by
  cases hb:d.body with
  | inl root=>exact .plain (PlainCertificate.complete root hb hna h)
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
          exact .ruled hb hp (RuleForest661.complete hna ht) ha
        · simp [hp,ht,ha,bad] at h

inductive Definitions661 (cx:Ctx):St→List DefDoc→List Def→St→Prop where
 | nil:Definitions661 cx st [] [] st
 | cons (h:DefinitionCertificate661 cx d st e s1)(t:Definitions661 cx s1 ds es sf):
    Definitions661 cx st (d::ds) (e::es) sf
theorem Definitions661.sound {cx st ds es sf}(h:Definitions661 cx st ds es sf):
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound,ih]
theorem Definitions661.complete {cx st ds es sf}(hna:∀ d∈ds,NoAnalysis d)
    (h:(ds.mapM (Decode.definition cx)).run st=.ok (es,sf)):Definitions661 cx st ds es sf := by
  induction ds generalizing st es sf with
  | nil=>have he:([],st)=(es,sf):=Except.ok.inj h;cases he;exact .nil
  | cons d ds ih=>
    have hd:=hna d (by simp)
    have htail:∀ a∈ds,NoAnalysis a:=fun a ha=>hna a (by simp [ha])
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
        exact .cons (DefinitionCertificate661.complete hd hr) (ih htail ht)
theorem definitions_iff661 {cx st ds es sf}(hna:∀ d∈ds,NoAnalysis d):
    (ds.mapM (Decode.definition cx)).run st=.ok (es,sf)↔Definitions661 cx st ds es sf:=
  ⟨Definitions661.complete hna,Definitions661.sound⟩
#print axioms RuleForest661.sound
#print axioms RuleForest661.complete
#print axioms ruled_def_eq661
#print axioms DefinitionCertificate661.sound
#print axioms DefinitionCertificate661.complete
#print axioms Definitions661.sound
#print axioms Definitions661.complete
#print axioms definitions_iff661
end LoomE4.Document652
