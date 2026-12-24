import Choices3
import LoomE3.Decode
namespace LoomE3.Choices640
open LoomE3.Decode
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
@[simp] theorem name_eq (r:Rename)(a b:String):r.name a=r.name b ↔ a=b :=
 ⟨r.inj,fun h=>congrArg r.name h⟩
def entryMap (r:Rename):Decode.Entry→Decode.Entry
 | .nat n=>.nat n
 | .tuple refs=>.tuple refs
 | .case c j ref=>.case (choice r c) j ref
def ctx (r:Rename)(cx:Ctx):Ctx:=
 {cx with choices:=cx.choices.map (choice r),
          pool:=cx.pool.map (fun (s,v)=>(s,entryMap r v)),
          values:=cx.values.map (fun (s,v)=>(s,val r v))}

-- Actual reader: name filter retains the same declaration positions and multiplicity.
theorem filter_choice (r:Rename)(xs:List Choice)(n:String):
 (xs.map (choice r)).filter (fun c=>c.name == r.name n)=
 (xs.filter (fun c=>c.name == n)).map (choice r) := by
 induction xs with
 | nil=>rfl
 | cons c cs ih=>
   by_cases h:c.name=n <;> simp [choice,h,ih,beq_iff_eq]
theorem resolve_eq (r:Rename)(cx:Ctx)(n:String):
 (ctx r cx).resolve (r.name n)=(cx.resolve n).map (Option.map (choice r)) := by
 unfold Ctx.resolve ctx
 rw [filter_choice]
 cases (cx.choices.filter fun c=>c.name==n) with
 | nil=>rfl
 | cons c cs=>cases cs <;> rfl

-- Actual reader: descriptor/count and ordinal ground strings preserved.
theorem caseGrounds_eq (r:Rename)(cx:Ctx)(c:Choice)(j:Nat):
 caseGrounds (ctx r cx) (choice r c) j=caseGrounds cx c j := by
 unfold caseGrounds
 change (match (ctx r cx).resolve (r.name c.name) with
 | none=>["choice-descriptor-outside-program"]
 | some (some d)=>if d≠choice r c then ["choice-descriptor-outside-program"] else []
 | some none=>[]) ++ (if c.count≤j then ["root-case-number-out-of-range"] else []) = _
 rw [resolve_eq]
 cases h:cx.resolve c.name with
 | none=>rfl
 | some a=>cases a <;> simp [choice_eq]

-- Actual reader: constructing a choice descriptor from a case pool entry.
theorem entry_case (r:Rename)(n ref:String)(k j:Nat):
 Decode.entry (.arr [.str "case",.str (r.name n),.num k,.num j,.str ref])=
 .ok (entryMap r (.case ⟨n,k⟩ j ref)) := rfl

-- Local lemma checks the tag site of the real reader.
theorem tag_eq (r:Rename)(cx:Ctx)(n:String)(j:Nat)(undeclared range:String)(s:Decode.St):
 (Decode.tag (ctx r cx) (r.name n) j undeclared range).run s =
 (Decode.tag cx n j undeclared range |>.run s).map (fun (c,s)=>(choice r c,s)) := by
 unfold Decode.tag
 rw [resolve_eq]
 cases h:cx.resolve n with
 | none=>rfl
 | some a=>
   cases a with
   | none=>rfl
   | some c=>
     simp only [Option.map_some,choice]
     split <;> rfl
#print axioms filter_choice
#print axioms resolve_eq
#print axioms caseGrounds_eq
#print axioms entry_case
#print axioms tag_eq
-- Conditional document-level bridge: these are the exact unresolved reader obligations.
-- Catalogue and byte/record identity are not claims of the content model.
theorem decoded_runs (r:Rename)(a b:Decode.Start)
    (hp:b.program=program r a.program)(hx:b.input=val r a.input)
    (hk:b.allowance=a.allowance)(hs:b.schedule=a.schedule)
    {o}(h:Runs a.program a.schedule a.input a.allowance o):
    Runs b.program b.schedule b.input b.allowance (outcome r o) := by
  rw [hp,hx,hk,hs]
  exact runs_rename r h
theorem decoded_runs_back (r:Rename)(a b:Decode.Start)
    (hp:b.program=program r a.program)(hx:b.input=val r a.input)
    (hk:b.allowance=a.allowance)(hs:b.schedule=a.schedule)
    {o}(h:Runs b.program b.schedule b.input b.allowance o):
    ∃ old,Runs a.program a.schedule a.input a.allowance old ∧ o=outcome r old := by
  rw [hp,hx,hk,hs] at h
  exact runs_back r h
#print axioms decoded_runs
#print axioms decoded_runs_back
end LoomE3.Choices640
