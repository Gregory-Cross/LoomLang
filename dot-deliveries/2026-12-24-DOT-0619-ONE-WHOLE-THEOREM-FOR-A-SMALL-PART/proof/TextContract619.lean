import Whole619
namespace LoomE4.SmallText619
-- Canonical decoded macro tokens. This is not a C lexer or runtime implementation.
inductive Macro where
 | enter (site : Site)
 | read (leaf : Leaf)
 | add (site : Site)
 | returnResult
def Text.emit (t : Text) : List Macro := [.enter t.entry,.read t.left,.read t.right,.add t.add,.returnResult]
def decode : List Macro → Option Text
 | [.enter e,.read l,.read r,.add s,.returnResult]=>some ⟨e,l,r,s⟩
 | _=>none
theorem decode_emit (t:Text):decode t.emit=some t := rfl
theorem decode_exact (ts:List Macro)(t:Text)(h:decode ts=some t):ts=t.emit := by
 unfold decode at h
 split at h
 · cases h;rfl
 · contradiction

-- Independently specified runtime functions. The assumptions are local calls,
-- not complete runs. Physical C/ABI/IO requires a separate interpretation.
structure Runtime where
 read (x : Nat) (l : Leaf) : Nat
 entryInvoice : Quote
 leafInvoice : Leaf → Quote
 addInvoice : Nat → Nat → Quote
 addValue : Nat → Nat → Nat
 transact : Schedule → Site → Quote → Ledger → Tx
def LocalLaws (r:Runtime):Prop :=
 (∀ x l,r.read x l=l.value x) ∧
 r.entryInvoice=entryQuote ∧
 (∀ l,r.leafInvoice l=l.quote) ∧
 (∀ a b,r.addInvoice a b=invoice a b) ∧
 (∀ a b,r.addValue a b=a+b) ∧
 (∀ σ s q l,r.transact σ s q l=charge σ s q l)
def Text.runWith (r : Runtime) (t : Text) (σ : Schedule) (x : Nat) (k : Pair) : Outcome :=
 (r.transact σ t.entry r.entryInvoice ⟨k,[]⟩).thenDo fun l0=>
 (r.transact σ t.left.site (r.leafInvoice t.left) l0).thenDo fun l1=>
 (r.transact σ t.right.site (r.leafInvoice t.right) l1).thenDo fun l2=>
 (r.transact σ t.add (r.addInvoice (r.read x t.left) (r.read x t.right)) l2).thenDo fun l3=>
 ⟨.returned (.nat (r.addValue (r.read x t.left) (r.read x t.right))),l3.bal,l3.trace⟩
theorem local_laws_compose (r : Runtime) (t : Text) (σ : Schedule) (x : Nat) (k : Pair) (h : LocalLaws r):
 t.runWith r σ x k=t.run σ x k := by
 obtain ⟨hread,hentry,hleaf,hquote,hadd,htrans⟩:=h
 simp [Text.runWith,Text.run,hread,hentry,hleaf,hquote,hadd,htrans]
theorem emitted_macro_theorem (p : Source) (ts : List Macro) (t : Text) (r : Runtime) (σ : Schedule) (x : Nat) (k : Pair)
 (hd : decode ts=some t) (hr : Related p t) (hl : LocalLaws r):
 ts=p.text.emit ∧ Runs p.program σ (.nat x) k (t.runWith r σ x k) ∧
 ∀ o,Runs p.program σ (.nat x) k o→o=t.runWith r σ x k := by
 rw [local_laws_compose r t σ x k hl]
 exact ⟨(decode_exact ts t hd).trans (congrArg Text.emit (text_unique p t hr)),whole_text p t σ x k hr⟩
#print axioms decode_exact
#print axioms local_laws_compose
#print axioms emitted_macro_theorem
end LoomE4.SmallText619
