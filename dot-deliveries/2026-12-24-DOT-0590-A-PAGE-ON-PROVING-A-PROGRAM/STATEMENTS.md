# Mathematical and operational statements

Program square: one plain unary definition, one syntactically written recursion. Its resolved source is page/prove/square.json. The generated value equation is from the exact prior 0567 generator and checked by existing independent source loader.

~~~lean
def answer : Value → Value
  | .nat n => .nat (n*n)
  | _ => .none

theorem atZero : program.value 0 [.nat 0] = some (.nat 0)
theorem atSucc (n : Nat) :
    program.value 0 [.nat (n+1)] =
      (program.value 0 [.nat n]).map (fun v => (primEvent .add v (.nat (2*n+1))).2)
theorem valueNat (n : Nat) : program.value 0 [.nat n] = some (.nat (n*n))
theorem valueAll (x : Value) : program.value 0 [x] = some (answer x)

theorem everyReturn {x v σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned v) : v = answer x
theorem squareReturnsNat {x r σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned (.nat r)) : ∃ n,x=.nat n ∧ r=n*n
theorem enough (x : Value) : ∃ p, Returns program x (answer x) p
~~~

No grant sufficiency assumption in everyReturn; only actual returned result. enough establishes attainable return with finite logical price under unmarked schedule, not physical machine/admission. Non-natural raw Value yields built-in none, which is a Value rather than Option.none.

A similar but vacuous proof obligation:
~~~lean
theorem emptyClaim {x v σ k o} (_ : Runs program σ x k o)
    (_ : o.result=.returned v) (already : v=answer x) : v=answer x
~~~
It posits the promised result as an extra premise, and cannot derive the answer from Runs alone.

Price recurrences use the exact edition tariff functions.
~~~lean
def bodyPrice : Nat → Pair
  | 0 => ⟨3,0⟩ + (compareQuote 0 0).price
  | n+1 => ⟨8,0⟩ + (compareQuote (n+1) 0).price +
      (subQuote (n+1) 1).price + bodyPrice n +
      (addQuote (n+1) (n+1)).price + (subQuote ((n+1)+(n+1)) 1).price +
      (addQuote (n*n) (2*n+1)).price
def price (n : Nat) : Pair := entryQuote.price + bodyPrice n
theorem computesSquare (n : Nat) : Computes program [.nat n] body_square (.nat (n*n)) (bodyPrice n)
theorem exactPrice (n : Nat) : Returns program (.nat n) (.nat (n*n)) (price n)
~~~
This Returns is for schedule none: every coordinatewise covering grant gives this result/spent pair; a deficient grant cuts. Not a physical runtime/stack bound.
