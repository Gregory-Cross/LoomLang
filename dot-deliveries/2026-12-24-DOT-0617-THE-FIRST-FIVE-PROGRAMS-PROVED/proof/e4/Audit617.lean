import Proved01
import Proved02
import Proved03
import Proved05
import Proved04
import Lean.Elab.Command
open Lean Elab Command LoomE4
set_option linter.unusedSimpArgs false
namespace Check617
-- Statements written independently of the proof body, and their local meanings expanded.
example (x : Value) (σ:Schedule) (k:Pair) (o:Outcome) (v:Value)
 (h:Runs First01.program σ x k o)(hr:o.result=.returned v):
 v=(match x with | .nat n=>.nat (n+2) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := by rw [First01.answer_run h hr];cases x <;> rfl
example (x : Value) : Returns First01.program x (match x with | .nat n=>.nat (n+2) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) (entryQuote.price+(localQuote.price+literalQuote.price+(primEvent .add x (.nat 2)).1.price)) := First01.whole x
example (n : Nat) : (First01.price (.nat n)).W=3+(addQuote n 2).work := by
 simp [First01.price,Pair.add_W,entryQuote,localQuote,literalQuote,Quote.price,Quote.known,primEvent];omega
example (n : Nat) : (First01.price (.nat n)).C=bits (n+2) := by
 simp [First01.price,Pair.add_C,entryQuote,localQuote,literalQuote,Quote.price,Quote.known,primEvent,addQuote]
example (x : Value) (σ:Schedule) (k:Pair) (o:Outcome) (v:Value)
 (h:Runs First02.program σ x k o)(hr:o.result=.returned v):
 v=(match x with | .nat n=>.nat (max n 6) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := by rw [First02.answer_run h hr];cases x <;> rfl
example (x : Value) : Returns First02.program x (First02.answer x)
 (match x with | .nat n=>entryQuote.price+(localQuote.price+literalQuote.price+(compareQuote n 6).price+literalQuote.price) | _=>entryQuote.price+(localQuote.price+literalQuote.price+(primEvent .compare x (.nat 6)).1.price)) := First02.whole x
example (n : Nat) : (First02.price (.nat n)).W=4+(compareQuote n 6).work := by
 simp [First02.price,Pair.add_W,entryQuote,localQuote,literalQuote,Quote.price,Quote.known,primEvent];omega
example (n:Nat): (First02.price (.nat n)).C=2 := by
 simp [First02.price,Pair.add_C,entryQuote,localQuote,literalQuote,Quote.price,Quote.known,primEvent,compareQuote];split <;> rfl
example (x : Value) (σ:Schedule) (k:Pair) (o:Outcome) (v:Value)
 (h:Runs First03.program σ x k o)(hr:o.result=.returned v):
 v=(match x with | .nat n=>.nat (First03.total n) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := by rw [First03.answer_run h hr];cases x <;> rfl
example : First03.total 0=0 := rfl
example (n:Nat): First03.total (n+1)=n+1+First03.total n := rfl
example (n:Nat): 2*First03.total n=n*(n+1) := First03.twice_total n
example (x:Value):Returns First03.program x (First03.answer x) (entryQuote.price+(localQuote.price+⟨0,0⟩+callQuote.price+First03.bodyPrice x)) := First03.whole x
example (n:Nat): First03.bodyPrice (.nat n)=First03.numericPrice n := rfl
example : First03.numericPrice 0=localQuote.price+literalQuote.price+(compareQuote 0 0).price+literalQuote.price := rfl
example (n:Nat): First03.numericPrice (n+1)=(localQuote.price+literalQuote.price+(compareQuote (n+1) 0).price)+
 (localQuote.price+((localQuote.price+literalQuote.price+(subQuote (n+1) 1).price+⟨0,0⟩)+callQuote.price+First03.numericPrice n)+(addQuote (n+1) (First03.total n)).price) := rfl
example (x:Value) (h:∀ n,x≠.nat n): First03.bodyPrice x=localQuote.price+literalQuote.price+(primEvent .compare x (.nat 0)).1.price := by cases x with | nat n=>exact absurd rfl (h n) | _=>rfl
example (x : Value) (σ:Schedule) (k:Pair) (o:Outcome) (v:Value)
 (h:Runs First05.program σ x k o)(hr:o.result=.returned v):
 v=(match x with | .case c j p=>if c=⟨"option",2⟩ ∧ j=1 then p else .nat 0 | _=>.nat 0) := by rw [First05.answer_run h hr];cases x <;> rfl
example (x:Value):Returns First05.program x (First05.answer x) ⟨4,0⟩ := First05.whole x
-- Concrete natural controls anchored to the printed shelf.
example : First01.answer (.nat 3)=.nat 5 ∧ First01.price (.nat 3)=⟨32,3⟩ := ⟨rfl,rfl⟩
example : First02.answer (.nat 3)=.nat 6 ∧ First02.price (.nat 3)=⟨29,2⟩ := ⟨rfl,rfl⟩
example : First02.answer (.nat 9)=.nat 9 ∧ First02.price (.nat 9)=⟨35,2⟩ := ⟨rfl,rfl⟩
example : First03.answer (.nat 0)=.nat 0 ∧ First03.price (.nat 0)=⟨30,2⟩ := ⟨rfl,rfl⟩
example : First03.answer (.nat 3)=.nat 6 ∧ First03.price (.nat 3)=⟨276,18⟩ := ⟨rfl,rfl⟩
example : First05.answer (.case ⟨"option",2⟩ 1 (.nat 7))=.nat 7 := rfl
example : First05.answer (.case ⟨"option",2⟩ 0 (.tuple []))=.nat 0 := rfl
-- Admission is explicit and separate from raw value semantics.
example : First01.program.admitted=true := by decide +kernel
example : First02.program.admitted=true := by decide +kernel
example : First03.program.admitted=true := by decide +kernel
example : First05.program.admitted=true := by decide +kernel
example (x : Value) (σ:Schedule) (k:Pair) (o:Outcome) (v:Value)
 (h:Runs First04.program σ x k o)(hr:o.result=.returned v):
 v=(match x with | .tuple vs=>First04.sumFields vs | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := by rw [First04.answer_run h hr];cases x <;> rfl
example : First04.sumFields []=.nat 0 := rfl
example (x:Value)(xs:List Value): First04.sumFields (x::xs)=(primEvent .add x (First04.sumFields xs)).2 := rfl
example (ns:List Nat): First04.sumFields (ns.map Value.nat)=.nat ns.sum := First04.natural_sum ns
example (vs:List Value)(h:¬∃ ns:List Nat,vs=ns.map Value.nat):First04.sumFields vs=.case ⟨"option",2⟩ 0 (.tuple []) := First04.nonnatural_none vs h
example (x:Value):Returns First04.program x (First04.answer x) (entryQuote.price+(localQuote.price+literalQuote.price+⟨0,0⟩+callQuote.price+First04.walkPrice x)) := First04.whole x
example (x:Value)(i:Nat): First04.testPrice x i=localQuote.price+(localQuote.price+(lengthEvent x).1.price)+(primEvent .compare (.nat i) (lengthEvent x).2).1.price := rfl
example (vs:List Value)(i:Nat): First04.suffixPrice vs i []=First04.testPrice (.tuple vs) i+literalQuote.price := rfl
example (vs:List Value)(i:Nat)(v:Value)(xs:List Value): First04.suffixPrice vs i (v::xs)=First04.testPrice (.tuple vs) i+
 ((localQuote.price+localQuote.price+(getEvent (.tuple vs) (.nat i)).1.price)+
  (localQuote.price+(localQuote.price+literalQuote.price+(addQuote i 1).price)+⟨0,0⟩+callQuote.price+First04.suffixPrice vs (i+1) xs)+
  (primEvent .add v (First04.sumFields xs)).1.price) := rfl
example (vs:List Value):First04.walkPrice (.tuple vs)=First04.suffixPrice vs 0 vs := rfl
example (x:Value)(h:∀ vs,x≠.tuple vs):First04.walkPrice x=First04.testPrice x 0 := by cases x with | tuple vs=>exact absurd rfl (h vs) | _=>rfl
example : First04.answer (.tuple [])=.nat 0 ∧ First04.price (.tuple [])=⟨33,3⟩ := ⟨rfl,rfl⟩
example : First04.answer (.tuple [.nat 2,.nat 5,.nat 2])=.nat 9 ∧ First04.price (.tuple [.nat 2,.nat 5,.nat 2])=⟨325,30⟩ := ⟨rfl,rfl⟩
example : First04.program.admitted=true := by decide +kernel
end Check617
run_cmd do
 let env ← getEnv
 let allowed := [``propext, ``Classical.choice, ``Quot.sound]
 let mut count := 0
 for (nm,info) in env.constants.toList do
   let some idx:=env.getModuleIdxFor? nm | continue
   let root:=env.header.moduleNames[idx.toNat]!.getRoot
   if [`LoomE4,`Shelf4,`Program01,`Program02,`Program03,`Program04,`Program05,`Proved01,`Proved02,`Proved03,`Proved04,`Proved05].contains root then
    if info matches .axiomInfo _ then throwError "unexpected axiom {nm}"
    let bad:=(← collectAxioms nm).filter (!allowed.contains ·)
    if !bad.isEmpty then throwError "{nm}: {bad}"
    if info matches .thmInfo _ then count:=count+1
 logInfo m!"audited theorems: {count}; only {allowed}"
