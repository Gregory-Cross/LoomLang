import OldBridge686
namespace OldBridge686
open BothEditions
set_option maxRecDepth 100000
set_option maxHeartbeats 12000000

theorem event_none686 {o:LoomE3.Op}{vs:List LoomE3.Value}
    (h:LoomE3.Op.event o vs=none):
    LoomE4.Op.event (operation o) (vs.map lift)=none := by
  cases o with
  | call f=>simp [LoomE3.Op.event,LoomE3.Op.priced] at h
  | tup=>simp [LoomE3.Op.event,LoomE3.Op.priced] at h
  | cas c j=>rcases vs with _|⟨v,_|⟨w,vs⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h <;> rfl
  | prim o=>rcases vs with _|⟨x,_|⟨y,_|⟨z,vs⟩⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h <;> rfl
  | len=>rcases vs with _|⟨v,_|⟨w,vs⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h <;> rfl
  | get=>rcases vs with _|⟨x,_|⟨y,_|⟨z,vs⟩⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h <;> rfl

theorem gives_down686 {P:LoomE3.Program}(hp:Plain P) {c4:LoomE4.Control}{v4:LoomE4.Value}
    (h:LoomE4.Gives (program P) c4 v4) :
    ∀ c3,ctrl c3=c4→LoomE3.Gives P c3 (lower v4) := by
  induction h with
  | ret =>
    intro c3 he
    cases c3 <;> simp [ctrl] at he
    subst_vars
    rw [lower_lift]
    exact .ret
  | enter _ ih =>
    intro c3 he
    cases c3 <;> simp [ctrl] at he
    subst_vars
    exact .enter (ih _ rfl)
  | loc he =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,_,rfl⟩:=hc
    rw [List.getElem?_map] at he
    have hh:=congrArg (Option.map lower) he
    simp [Option.map_map,Function.comp_def,lower_lift] at hh
    exact .loc hh
  | lit =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,_,rfl⟩:=hc
    rw [lower_lift]
    exact .lit
  | letIn _ _ ih1 ih2 =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,_,rfl,rfl⟩:=hc
    exact .letIn (ih1 _ rfl) (ih2 _ (by simp [ctrl,lift_lower]))
  | call _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl,rfl⟩:=hc
    exact .call (ih _ rfl)
  | tup _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl⟩:=hc
    exact .tup (ih _ rfl)
  | cas _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl,rfl,rfl⟩:=hc
    exact .cas (ih _ rfl)
  | prim _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl,rfl,rfl⟩:=hc
    exact .prim (ih _ rfl)
  | len _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl⟩:=hc
    exact .len (ih _ rfl)
  | get _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env e
    cases e <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl,rfl⟩:=hc
    exact .get (ih _ rfl)
  | @caseOf env s e ch as els w next v _ han _ ih1 ih2 =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env3 e3
    cases e3 <;> simp [expr] at hc
    obtain ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩:=hc
    rw [←lift_lower w,analyse_lift] at han
    cases h3:LoomE3.analyse env3 _ _ _ (lower w) <;> simp [h3] at han
    exact .caseOf (ih1 _ rfl) h3 (ih2 _ han)
  | @child env s o done e es w v _ _ ih1 ih2 =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env3 s3 o3 done3 todo3
    cases todo3 <;> simp [exprs] at hc
    obtain ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩:=hc
    exact .child (ih1 _ rfl) (ih2 _ (by simp [ctrl,List.map_append,lift_lower]))
  | @event env s o done q c v he _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    rename_i env3 s3 o3 done3 todo3
    cases todo3 <;> simp [exprs] at hc
    obtain ⟨rfl,rfl,rfl,rfl⟩:=hc
    cases h3:LoomE3.Op.event o3 done3 with
    | none=>rw [event_none686 h3] at he;contradiction
    | some pair=>
      obtain ⟨q3,k3⟩:=pair
      obtain ⟨q4,h4⟩:=event_lift h3
      rw [h4] at he
      cases he
      exact .event h3 (ih _ rfl)
  | @plain f vs d e v he hb _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    obtain ⟨rfl,rfl⟩:=hc
    simp [program,List.getElem?_map] at he
    obtain ⟨d3,hd,he'⟩:=he
    subst d
    cases hb3:d3.body <;> simp [defn,hb3,body] at hb
    subst e
    exact .plain hd hb3 (ih _ rfl)
  | @ruled f vs d rs bs e v he hb hm _ ih =>
    intro c3 hc
    cases c3 <;> simp [ctrl] at hc
    obtain ⟨rfl,rfl⟩:=hc
    simp [program,List.getElem?_map] at he
    obtain ⟨d3,hd,he'⟩:=he
    subst d
    obtain ⟨e3,he3⟩:=hp _ (List.mem_of_getElem? hd)
    simp [defn,body,he3] at hb

theorem old_value_back {P:LoomE3.Program}{f:Nat}{vs:List LoomE3.Value}{v:LoomE4.Value}
    (hp:Plain P)(h:(program P).value f (vs.map lift)=some v):
    P.value f vs=some (lower v) :=
  LoomE3.value_iff.mpr (gives_down686 hp (LoomE4.value_iff.mp h) _ rfl)

#print axioms old_value_back
end OldBridge686
