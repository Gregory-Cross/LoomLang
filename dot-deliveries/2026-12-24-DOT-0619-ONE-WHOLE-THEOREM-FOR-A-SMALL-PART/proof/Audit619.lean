import TextContract619
import Panel6190
import Panel6191
import Panel6192
import Lean.Elab.Command
open Lean Elab Command LoomE4 LoomE4.SmallText619
example (p:Source)(t:Text)(σ:Schedule)(x:Nat)(k:Pair)
 (h:t.entry=⟨p.name,"entry"⟩ ∧ t.left=p.left ∧ t.right=p.right ∧ t.add=p.root):
 Runs p.program σ (.nat x) k (t.run σ x k) ∧ ∀ o,Runs p.program σ (.nat x) k o→o=t.run σ x k :=
 whole_text p t σ x k h
example (p:Source)(ts:List SmallText619.Macro)(t:Text)(r:Runtime)(σ:Schedule)(x:Nat)(k:Pair)
 (hd:decode ts=some t)
 (hr:t.entry=⟨p.name,"entry"⟩ ∧ t.left=p.left ∧ t.right=p.right ∧ t.add=p.root)
 (hl:(∀ x l,r.read x l=l.value x) ∧ r.entryInvoice=entryQuote ∧ (∀ l,r.leafInvoice l=l.quote) ∧
 (∀ a b,r.addInvoice a b=invoice a b) ∧ (∀ a b,r.addValue a b=a+b) ∧
 (∀ σ s q l,r.transact σ s q l=charge σ s q l)):
 ts=[.enter ⟨p.name,"entry"⟩,.read p.left,.read p.right,.add p.root,.returnResult] ∧
 Runs p.program σ (.nat x) k (t.runWith r σ x k) ∧ ∀ o,Runs p.program σ (.nat x) k o→o=t.runWith r σ x k :=
 emitted_macro_theorem p ts t r σ x k hd hr hl
example (t:Text)(σ:Schedule)(x:Nat)(k:Pair):t.run σ x k =
 (charge σ t.entry entryQuote ⟨k,[]⟩).thenDo fun l0=>
 (charge σ t.left.site t.left.quote l0).thenDo fun l1=>
 (charge σ t.right.site t.right.quote l1).thenDo fun l2=>
 (charge σ t.add {addQuote (t.left.value x) (t.right.value x) with operands := [.nat (t.left.value x),.nat (t.right.value x)]} l2).thenDo fun l3=>
 ⟨.returned (.nat (t.left.value x+t.right.value x)),l3.bal,l3.trace⟩ := rfl
run_cmd do
 let env ← getEnv
 let allowed := [``propext,``Classical.choice,``Quot.sound]
 let mut count := 0
 for (nm,info) in env.constants.toList do
  let some idx:=env.getModuleIdxFor? nm | continue
  let root:=env.header.moduleNames[idx.toNat]!.getRoot
  if [`LoomE4,`Whole619,`TextContract619,`Controls619,`Panel6190,`Panel6191,`Panel6192].contains root then
   if info matches .axiomInfo _ then throwError "unexpected assumption declaration {nm}"
   let bad:=(←collectAxioms nm).filter (!allowed.contains ·)
   if !bad.isEmpty then throwError "{nm}: {bad}"
   if info matches .thmInfo _ then count:=count+1
 logInfo m!"audited {count} theorem declarations, only {allowed}"
