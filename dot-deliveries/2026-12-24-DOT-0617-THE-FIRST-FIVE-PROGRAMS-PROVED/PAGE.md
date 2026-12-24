# The first proved program: add 2
Program 01 (the exact shelf resolved graph):
```
main(x) = x + 2
```
**Sentence:** Whatever the input, allowance or interruption schedule, if this program returns a value, a natural number n gives n+2; every other kind gives the admitted constant option.0(empty). A stopped run hasn't returned either answer.

The Lean definition of the desired answer is:
```lean
def answer : Value → Value
 | .nat n => .nat (n+2)
 | _ => .none
```
The statement and proof, on the exact shelf graph with name main, site sum, left local and right literal 2:
```lean
theorem answer_value (x : Value) :
    program.value 0 [x] = some (answer x) := by
  rw [main_value]
  cases x <;> rfl

theorem answer_run {σ x k o v}
    (h : Runs program σ x k o)
    (hr : o.result = .returned v) : v = answer x :=
  Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
```
Here Value has natural, tuple and case forms; .none is an actual value (option.0), not the absence of a mathematical function result. program.value says the result in the logical evaluator, with some enclosing a value. main_value replaces the definition by its exact body, cases splits the three possible input forms, rfl checks the resulting equality by the definition of addition. Runs is the formal execution relation, σ the schedule, k the two allowances, o the outcome. The last line uses the existing theorem that any returned run agrees with its logical value and equality of the payloads of some.

The price is 3 work for entry and two reads, plus the exact addition tariff: for x=3, 32 work/3 construction. For wrong kinds the wrong-kind quote is paid instead, yielding option.0 only if the run completes. The proof whole establishes exact paired cost and every ordinary unmarked run with sufficient allowance returns the answer (below adequate grant the run refuses, not an answer). Neither the statement nor a theorem for it says arbitrary interrupted runs finish.

**Kernel:** Lean4.34 core checked both answer_run and whole, only standard axioms propext, Classical.choice, Quot.sound. A changed program adding 3 instead of 2 needs another theorem: the same proof on that changed program cannot establish this statement, because at input 0 its result would be 3 rather than 2. A changed or deliberately weakened statement that says nothing might still type-check; inspect the full unfolded theorem and source binding. This is logical evaluator evidence, not a new native compilation or proof of the compiler.
