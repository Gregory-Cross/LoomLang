import SquareProof
open LoomE3 Generated Square
example {x v σ k o} (h : Runs program σ x k o) (hr:o.result=.returned v) :
    program.value program.entry [x]=some v := by
  exact h
