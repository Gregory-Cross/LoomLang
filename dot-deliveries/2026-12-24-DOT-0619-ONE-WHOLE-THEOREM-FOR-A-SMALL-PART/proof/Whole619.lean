import LoomE4.Total
namespace LoomE4.SmallText619
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000

-- The source grammar and the separately decoded text's ordered macro operands.
inductive Leaf where
 | input (site : Site)
 | literal (site : Site) (n : Nat)
def Leaf.site : Leaf → Site | .input s => s | .literal s _ => s
def Leaf.value (x : Nat) : Leaf → Nat | .input _ => x | .literal _ n => n
def Leaf.expr : Leaf → Expr | .input s => .loc s 0 | .literal s n => .lit s (.nat n)
def Leaf.quote : Leaf → Quote | .input _ => localQuote | .literal _ _ => literalQuote
structure Source where
 name : String
 root : Site
 left : Leaf
 right : Leaf
def Source.body (p : Source) : Expr := .prim p.root .add p.left.expr p.right.expr
def Source.program (p : Source) : Program := ⟨[],[⟨p.name,1,.plain p.body⟩],0⟩
structure Text where
 entry : Site
 left : Leaf
 right : Leaf
 add : Site
def Source.text (p : Source) : Text := ⟨⟨p.name,"entry"⟩,p.left,p.right,p.root⟩
def Related (p : Source) (t : Text) : Prop :=
 t.entry = ⟨p.name,"entry"⟩ ∧ t.left = p.left ∧ t.right = p.right ∧ t.add = p.root
theorem text_unique (p : Source) (t : Text) (h : Related p t) : t=p.text := by
 cases p;cases t;rcases h with ⟨he,hl,hr,ha⟩;simp [Source.text] at *;subst_vars;simp

-- A local macro transaction; deliberately no reference configuration or continuation.
structure Ledger where
 bal : Pair
 trace : List Event
inductive Tx where
 | stopped (o : Outcome)
 | paid (l : Ledger)
def refused (s : Site) (v : Nat) (q : Quote) (l : Ledger) (axis : Axis) (lo hi : Nat) : Tx :=
 .stopped ⟨.cut ⟨s,v,q.row.ifRefused,axis,q.work,lo,hi,l.bal,q.operands⟩,l.bal,l.trace⟩
def stopped (σ : Schedule) (a : After) (out : Pair) (l : Ledger) : Tx :=
 match σ with
 | some i => .stopped ⟨.interrupted {i with after := a} out,l.bal,l.trace⟩
 | none => .stopped ⟨.malformed,l.bal,l.trace⟩
def charge (σ : Schedule) (s : Site) (q : Quote) (l : Ledger) : Tx :=
 let v := l.trace.countP (fun e=>decide (e.site=s)) + 1
 if σ.hits s v .beforeQuote then stopped σ .beforeQuote ⟨0,0⟩ l
 else if l.bal.W < q.work then refused s v q l .work q.lo q.hi
 else if l.bal.C < q.cons then refused s v q l .construction q.cons q.cons
 else if σ.hits s v .hold then stopped σ .hold ⟨q.work,q.cons⟩ l
 else
   let l' : Ledger := ⟨⟨l.bal.W-q.work,l.bal.C-q.cons⟩,⟨s,v,q.row,q.work,q.cons⟩::l.trace⟩
   if σ.hits s v .commit then stopped σ .commit ⟨0,0⟩ l' else .paid l'
def Tx.thenDo (tx : Tx) (f : Ledger→Outcome) : Outcome :=
 match tx with | .stopped o=>o | .paid l=>f l
def invoice (a b : Nat) : Quote := {addQuote a b with operands := [.nat a,.nat b]}
def Text.run (t : Text) (σ : Schedule) (x : Nat) (k : Pair) : Outcome :=
 (charge σ t.entry entryQuote ⟨k,[]⟩).thenDo fun l0=>
 (charge σ t.left.site t.left.quote l0).thenDo fun l1=>
 (charge σ t.right.site t.right.quote l1).thenDo fun l2=>
 (charge σ t.add (invoice (t.left.value x) (t.right.value x)) l2).thenDo fun l3=>
 ⟨.returned (.nat (t.left.value x+t.right.value x)),l3.bal,l3.trace⟩

-- Local macro contract against actual E4 reference pay, including every stop.
def Tx.attach (c : Control) (ks : List Frame) : Tx → Next
 | .stopped o=>.stop o
 | .paid l=>.go ⟨c,ks,l.bal,l.trace⟩
theorem local_contract (σ : Schedule) (s : Site) (q : Quote) (l : Ledger) (c : Control) (ks : List Frame):
 pay σ s q c ks l.bal l.trace = (charge σ s q l).attach c ks := by
 cases l with
 | mk b trace =>
   unfold pay charge visitOf
   simp only
   split <;> try rfl
   · cases σ <;> rfl
   split <;> try rfl
   split <;> try rfl
   split <;> try rfl
   · cases σ <;> rfl
   split <;> try rfl
   cases σ <;> rfl

-- Prefix composition uses real Reach/Ends; no whole result premise.
theorem move_end {P σ c c' o} (h : step P σ c = .go c') (ho : Ends P σ c' o):Ends P σ c o := by
 obtain ⟨last,reach,finish⟩:=ho
 exact ⟨last,Reach.step h reach,finish⟩
theorem free_end (P : Program) (σ : Schedule) (l : Ledger) (c c' : Control) (ks ks' : List Frame) (o : Outcome)
 (h : plan P c ks = .move c' ks') (ho : Ends P σ ⟨c',ks',l.bal,l.trace⟩ o):
 Ends P σ ⟨c,ks,l.bal,l.trace⟩ o := move_end (by unfold step;rw [h]) ho
theorem paid_end (P : Program) (σ : Schedule) (l : Ledger) (c c' : Control) (ks ks' : List Frame)
 (s : Site) (q : Quote) (f : Ledger→Outcome)
 (h : plan P c ks = .pay s q c' ks')
 (hf : ∀ next,Ends P σ ⟨c',ks',next.bal,next.trace⟩ (f next)):
 Ends P σ ⟨c,ks,l.bal,l.trace⟩ ((charge σ s q l).thenDo f) := by
 have hs : step P σ ⟨c,ks,l.bal,l.trace⟩ = (charge σ s q l).attach c' ks' := by
   unfold step;rw [h];exact local_contract σ s q l c' ks'
 cases ht:charge σ s q l with
 | stopped o =>
   rw [ht] at hs
   exact ⟨_,Reach.refl _,hs⟩
 | paid next =>
   rw [ht] at hs
   exact move_end hs (hf next)
theorem finish_end (P : Program) (σ : Schedule) (l : Ledger) (v : Value):
 Ends P σ ⟨.ret v,[],l.bal,l.trace⟩ ⟨.returned v,l.bal,l.trace⟩ :=
 ⟨_,Reach.refl _,rfl⟩
theorem leaf_plan (P : Program) (x : Nat) (l : Leaf) (ks : List Frame):
 plan P (.eval [.nat x] l.expr) ks = .pay l.site l.quote (.ret (.nat (l.value x))) ks := by cases l <;> rfl

def Source.frameLeft (p : Source) (x : Nat) : Frame :=
 .child [.nat x] p.root (.prim .add) [] [p.right.expr]
def Source.frameRight (p : Source) (x : Nat) : Frame :=
 .child [.nat x] p.root (.prim .add) [.nat (p.left.value x)] []
theorem whole_source (p : Source) (σ : Schedule) (x : Nat) (k : Pair):
 Runs p.program σ (.nat x) k (p.text.run σ x k) := by
 unfold Runs start Text.run Source.text
 apply paid_end p.program σ ⟨k,[]⟩ (.enter (.nat x)) (.transfer 0 [.nat x]) [] [] ⟨p.name,"entry"⟩ entryQuote _ rfl
 intro l0
 apply free_end p.program σ l0 (.transfer 0 [.nat x]) (.eval [.nat x] p.body) [] [] _ rfl
 apply free_end p.program σ l0 (.eval [.nat x] p.body) (.obtain [.nat x] p.root (.prim .add) [] [p.left.expr,p.right.expr]) [] [] _ rfl
 apply free_end p.program σ l0 (.obtain [.nat x] p.root (.prim .add) [] [p.left.expr,p.right.expr]) (.eval [.nat x] p.left.expr) [] [p.frameLeft x] _ rfl
 apply paid_end p.program σ l0 (.eval [.nat x] p.left.expr) (.ret (.nat (p.left.value x))) [p.frameLeft x] [p.frameLeft x] p.left.site p.left.quote _ (leaf_plan p.program x p.left _)
 intro l1
 apply free_end p.program σ l1 (.ret (.nat (p.left.value x))) (.obtain [.nat x] p.root (.prim .add) [.nat (p.left.value x)] [p.right.expr]) [p.frameLeft x] [] _ rfl
 apply free_end p.program σ l1 (.obtain [.nat x] p.root (.prim .add) [.nat (p.left.value x)] [p.right.expr]) (.eval [.nat x] p.right.expr) [] [p.frameRight x] _ rfl
 apply paid_end p.program σ l1 (.eval [.nat x] p.right.expr) (.ret (.nat (p.right.value x))) [p.frameRight x] [p.frameRight x] p.right.site p.right.quote _ (leaf_plan p.program x p.right _)
 intro l2
 apply free_end p.program σ l2 (.ret (.nat (p.right.value x))) (.obtain [.nat x] p.root (.prim .add) [.nat (p.left.value x),.nat (p.right.value x)] []) [p.frameRight x] [] _ rfl
 apply paid_end p.program σ l2 (.obtain [.nat x] p.root (.prim .add) [.nat (p.left.value x),.nat (p.right.value x)] []) (.ret (.nat (p.left.value x+p.right.value x))) [] [] p.root (invoice (p.left.value x) (p.right.value x)) _ rfl
 intro l3
 exact finish_end p.program σ l3 _
theorem whole_text (p : Source) (t : Text) (σ : Schedule) (x : Nat) (k : Pair) (ht : Related p t):
 Runs p.program σ (.nat x) k (t.run σ x k) ∧
 ∀ o, Runs p.program σ (.nat x) k o → o=t.run σ x k := by
 rw [text_unique p t ht]
 have h:=whole_source p σ x k
 exact ⟨h,fun o ho=>(runs_iff.mp ho).symm.trans (runs_iff.mp h)⟩
#print axioms local_contract
#print axioms whole_source
#print axioms whole_text
end LoomE4.SmallText619
