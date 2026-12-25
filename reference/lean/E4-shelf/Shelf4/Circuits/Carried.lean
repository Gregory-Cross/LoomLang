import Shelf4.Network.Answered
/-
What a definition returns in one program, it returns in every program that has the same definitions in the same places, and more behind.
So the theorems on program 18's definitions hold here.
-/
namespace LoomE4.Circuits
def NotEntry (c:Control):Prop := ∀ x,c≠.enter x
theorem analyseNotEntry {env c arms els v next} (h:analyse env c arms els v=some next):NotEntry next := by
 cases v <;> simp only [analyse] at h
 all_goals try (cases h;intro x hx;cases hx)
 repeat' split at h
 all_goals try contradiction
 all_goals cases h;intro x hx;cases hx
theorem eventNotEntry {op:Op} {done:List Value} {q:Quote} {c:Control} (h:op.event done=some (q,c)):NotEntry c := by
 unfold Op.event at h
 cases op <;> simp [Op.priced] at h
 all_goals try (rcases h with ⟨_,rfl⟩;intro x hx;cases hx)
 all_goals repeat' split at h
 all_goals try contradiction
 all_goals simp at h
 all_goals intro x hx;subst c; simp at h
theorem liftGives {P Q:Program}(hdefs:∀ (f:Nat) (d:Def),P.defs[f]?=some d→Q.defs[f]?=some d)
 {c v}(h:Gives P c v):NotEntry c→Gives Q c v := by
 induction h with
 | ret=>intro _;exact .ret
 | enter h ih=>intro hn;exact False.elim (hn _ rfl)
 | loc h=>intro _;exact .loc h
 | lit=>intro _;exact .lit
 | letIn h1 h2 ih1 ih2=>intro _;exact .letIn (ih1 (by intro x hx;cases hx)) (ih2 (by intro x hx;cases hx))
 | call h ih=>intro _;exact .call (ih (by intro x hx;cases hx))
 | tup h ih=>intro _;exact .tup (ih (by intro x hx;cases hx))
 | cas h ih=>intro _;exact .cas (ih (by intro x hx;cases hx))
 | prim h ih=>intro _;exact .prim (ih (by intro x hx;cases hx))
 | len h ih=>intro _;exact .len (ih (by intro x hx;cases hx))
 | get h ih=>intro _;exact .get (ih (by intro x hx;cases hx))
 | caseOf h1 ha h2 ih1 ih2=>intro _;exact .caseOf (ih1 (by intro x hx;cases hx)) ha (ih2 (analyseNotEntry ha))
 | child h1 h2 ih1 ih2=>intro _;exact .child (ih1 (by intro x hx;cases hx)) (ih2 (by intro x hx;cases hx))
 | event he h ih=>intro _;exact .event he (ih (eventNotEntry he))
 | plain hd hb h ih=>intro _;exact .plain (hdefs _ _ hd) hb (ih (by intro x hx;cases hx))
 | ruled hd hb hm h ih=>intro _;exact .ruled (hdefs _ _ hd) hb hm (ih (by intro x hx;cases hx))
theorem liftValue {P Q:Program}(hdefs:∀ (f:Nat) (d:Def),P.defs[f]?=some d→Q.defs[f]?=some d)
 {f vs v}(h:P.value f vs=some v):Q.value f vs=some v :=
 value_iff.mpr (liftGives hdefs (value_iff.mp h) (by intro x hx;cases hx))
end LoomE4.Circuits
