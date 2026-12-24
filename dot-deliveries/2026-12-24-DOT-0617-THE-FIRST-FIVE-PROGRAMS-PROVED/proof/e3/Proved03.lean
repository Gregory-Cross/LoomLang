import Program03
namespace LoomE3.First03
def total : Nat → Nat
 | 0=>0
 | n+1=>n+1+total n
theorem twice_total (n:Nat): 2*total n=n*(n+1) := by
 induction n with
 | zero=>rfl
 | succ n ih=>simp [total,Nat.mul_add,Nat.add_mul] at ih ⊢;omega
def answer : Value → Value
 | .nat n => .nat (total n)
 | _ => .none
theorem sum_nat (n:Nat):program.value 1 [.nat n]=some (.nat (total n)) := by
 induction n with
 | zero=>rw [sum_value];rfl
 | succ n ih=>
   rw [sum_value]
   simp [body_sum,ev,evs,evArms,evElse,primEvent,orderOf,order,total,ih]
theorem sum_any (x:Value):program.value 1 [x]=some (answer x) := by
 cases x with
 | nat n=>exact sum_nat n
 | tuple vs=>rw [sum_value];rfl
 | case c j v=>rw [sum_value];rfl
theorem answer_value (x:Value):program.value 0 [x]=some (answer x) := by
 rw [main_value]
 exact sum_any x
theorem answer_run {σ x k o v}(h:Runs program σ x k o)(hr:o.result=.returned v):v=answer x :=
 Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
def numericPrice : Nat → Pair
 | 0 => (localQuote.price+literalQuote.price+(compareQuote 0 0).price)+literalQuote.price
 | n+1 => (localQuote.price+literalQuote.price+(compareQuote (n+1) 0).price)+
     (localQuote.price + ((localQuote.price + literalQuote.price + (subQuote (n+1) 1).price + ⟨0,0⟩)+callQuote.price+numericPrice n) + (addQuote (n+1) (total n)).price)
def bodyPrice (x:Value):Pair := match x with
 | .nat n=>numericPrice n
 | _=>localQuote.price+literalQuote.price+(primEvent .compare x (.nat 0)).1.price
def price (x:Value):Pair := entryQuote.price+(localQuote.price+⟨0,0⟩+callQuote.price+bodyPrice x)
def testExpr : Expr := .prim ⟨"sum","test"⟩ .compare (.loc ⟨"sum","a"⟩ 0) (.lit ⟨"sum","b"⟩ (.nat 0))
def decExpr : Expr := .prim ⟨"sum","dec"⟩ .sub (.loc ⟨"sum","n2"⟩ 0) (.lit ⟨"sum","one"⟩ (.nat 1))
def stepExpr : Expr := .prim ⟨"sum","step"⟩ .add (.loc ⟨"sum","head"⟩ 0) (.call ⟨"sum","tail"⟩ 1 [decExpr])
def doneExpr : Expr := .lit ⟨"sum","done"⟩ (.nat 0)
theorem sum_compute (x:Value):Computes program [x] body_sum (answer x) (bodyPrice x) := by
 cases x with
 | tuple vs => exact computes_caseOf_outside (computes_prim (computes_loc rfl) computes_lit) rfl
 | case c j v => exact computes_caseOf_outside (computes_prim (computes_loc rfl) computes_lit) rfl
 | nat n =>
   have test (n:Nat) : Computes program [.nat n] testExpr (orderOf n 0) (localQuote.price+literalQuote.price+(compareQuote n 0).price) :=
     computes_compare (computes_loc rfl) computes_lit
   induction n with
   | zero =>
     have h : Computes program [.nat 0] (.caseOf ⟨"sum","look"⟩ testExpr order [(1,doneExpr)] (some stepExpr)) (.nat 0) _ :=
       computes_caseOf (test 0) (by rfl) computes_lit
     exact h
   | succ n ih =>
     have ha:analyse [.nat (n+1)] order [(1,doneExpr)] (some stepExpr) (orderOf (n+1) 0)=some (.eval [.nat (n+1)] stepExpr) := by simp [orderOf,order,analyse,findArm]
     have hd:Computes program [.nat (n+1)] decExpr (.nat n) (localQuote.price+literalQuote.price+(subQuote (n+1) 1).price) := by
       have h : Computes program [.nat (n+1)] decExpr (.nat ((n+1)-1)) (localQuote.price+literalQuote.price+(subQuote (n+1) 1).price) :=
         computes_sub (computes_loc rfl) computes_lit
       simpa using h
     have htail:Computes program [.nat (n+1)] (.call ⟨"sum","tail"⟩ 1 [decExpr]) (.nat (total n)) _ :=
       computes_call (obtains_cons hd obtains_nil) rfl rfl ih
     have hstep : Computes program [.nat (n+1)] stepExpr (.nat ((n+1)+total n)) _ :=
       computes_add (computes_loc rfl) htail
     exact computes_caseOf (test (n+1)) ha hstep
theorem whole (x:Value):Returns program x (answer x) (price x) :=
 program_returns_whole rfl rfl (computes_call (obtains_cons (computes_loc rfl) obtains_nil) rfl rfl (sum_compute x))
#print axioms twice_total
#print axioms answer_run
#print axioms whole
end LoomE3.First03
