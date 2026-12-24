import Whole619
namespace LoomE4.SmallText619
def s (o:String):Site := ⟨"d",o⟩
def exampleSource : Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def swapped : Text := ⟨s "entry",.literal (s "b") 2,.input (s "a"),s "r"⟩
def changedLiteral : Text := ⟨s "entry",.input (s "a"),.literal (s "b") 3,s "r"⟩
def full : Pair := ⟨100,20⟩
def interrupt (a:After) : Schedule := some ⟨s "r",1,a,"mathematical test"⟩
def code (e:End):Nat := match e with
 | .returned (.nat n)=>n+1
 | _=>0
def cutCode (e:End):Nat := match e with
 | .cut r=>match r.axis with | .work=>1 | .construction=>2
 | _=>0
def endCode (e:End):Nat := match e with
 | .returned _=>1
 | .interrupted _ _=>2
 | .cut _=>3
 | _=>0
-- Six discriminating mathematical observations; no altered implementation.
theorem input_binding_necessary :
 code (exampleSource.text.run none 4 full).result ≠ code (exampleSource.text.run none 5 full).result := by decide +kernel
theorem leaf_order_necessary :
 (exampleSource.text.run none 5 full).trace.map Event.site ≠ (swapped.run none 5 full).trace.map Event.site := by decide +kernel
theorem literal_binding_necessary :
 code (exampleSource.text.run none 5 full).result ≠ code (changedLiteral.run none 5 full).result := by decide +kernel
theorem addition_invoice_necessary :
 total (exampleSource.text.run none 5 full).trace = ⟨36,3⟩ ∧
 total (exampleSource.text.run none 5 full).trace ≠ ⟨35,3⟩ := by decide +kernel
theorem primary_axis_necessary :
 cutCode (exampleSource.text.run none 5 ⟨35,2⟩).result=1 ∧
 cutCode (exampleSource.text.run none 5 ⟨36,2⟩).result=2 := by decide +kernel
theorem paid_commit_necessary :
 (exampleSource.text.run (interrupt .beforeQuote) 5 full).trace.length =3 ∧
 (exampleSource.text.run (interrupt .hold) 5 full).trace.length =3 ∧
 (exampleSource.text.run (interrupt .commit) 5 full).trace.length =4 := by decide +kernel
#print axioms input_binding_necessary
#print axioms leaf_order_necessary
#print axioms literal_binding_necessary
#print axioms addition_invoice_necessary
#print axioms primary_axis_necessary
#print axioms paid_commit_necessary
end LoomE4.SmallText619
