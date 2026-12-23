# Supplemental statement-only reading — Loom 0416

Scope: theorem signatures and definitions necessary to interpret them in `Counts.lean`, `Faults.lean`, and `Buffer.lean` under `q0416/delivery/`. No proof bodies, evaluator/C sources, author report, or Lean execution were inspected. The findings below describe the claims asserted, not independent verification that those claims were proved.

## Counts: relationship between modeled actual and reserve

- `boolean_price` takes 1≤R, asserts canonical result length ≤R and evaluates `booleanCount R` at that result's length to R+1. The hypothesis makes room for canonical zero; without it, scanning R=0 can still output the single zero bit.
- `left_price` assumes canonical x, and bounds y.length+1+actual output length above by y.length+1+(x.length+value y). This uses the *numerical* shift amount. `left_width_reserve` additionally bounds output length by x.length+2^y.length−1, a reserve based on the shift argument's digit length, not its value. Neither is a bounded-machine arithmetic or allocation proof. `right_price` bounds y.length+actual output length by y.length+x.length under canonical x. `far_right` is a useful saturation criterion: if y is canonical with positive value and x.length<2^(y.length−1), output is [false]. `canonical_shift_zero` says both shifts of any zero-valued list yield [false], with no canonical-input premise.
- `ones` counts true quotient bits and is bounded by its input length. Let K be the length of raw quotient vector qs, H=ones(qs), B be buffer width, b divisor width. The defined `actualLongCount B b qs` is
  2(B+K(2B+1)+BH+b)+3.
  The formula charges a fixed part per round plus an extra B in the inner count for each true quotient bit (conditional-subtraction rounds). Calling this “actual” is meaningful only as a model count definition; no theorem identifies these terms with a C execution or records actual buffer operations. The theorem `actual_long_bound` proves the upper bound
  2(B+K(3B+1)+b)+3
  by allowing all K bits to be true. The difference between the two formulas is 2B(K−H). The instantiated `actual_long_price` assumes canonical positive divisor y and b≤a, substitutes B=b+1 and the raw `divPass` quotient digits, and gives the same long-path reserve formula as the original count theorem. It is an inequality against the model reserve, not equality with a measured run, exact charging of failure paths, proof of least reserve, or a resource account refinement.
- `guess_correction` assumes s<d and asserts z=2s+bit b<2d, z<d iff emitted quotient bit is false, and 1−bit(quotientBit)≤1. Thus the quotient digit of the next restoring round is either 0 or 1, and the hypothetical initial guess 1 differs by at most one. The final bound alone is automatic for a bit. There is no defined speculative quotient estimation/correction routine, no correction-loop transition/count, no tentative subtract-and-add-back implementation, and no proof about trial multidigit quotient estimates or Knuth Algorithm D. It is one-bit arithmetic/decision scope, not an estimated-quotient algorithm theorem.

## Buffer: bit-level fixed-width bridge

`cmp` traverses equal-width little-endian lists from the most significant end by first recursing on tails. `compare_fixed` requires equal lengths and states all three exact comparison equivalences with mathematical values. The definition defaults to equality when lists run out; the theorem does not promise numerical comparison for unequal lengths.

`subDigit` computes a difference bit using parity of u+2−v where u is the minuend bit and v the subtrahend plus incoming borrow, and sets outgoing borrow iff u<v. `borrow_digit` gives the local identity:
  x + 2×outBorrow = y + inBorrow + differenceBit.
`subtract` processes from least significant digit, carrying this borrow. With equal widths N, the statements assert:
  value(xs)+2^N×outBorrow = value(ys)+inBorrow+value(result);
  length(result)=N.
Thus subtraction can express modulo-2^N difference with its exact borrow indicator. `no_final_borrow` adds value(ys)≤value(xs) and a false incoming borrow; it then guarantees outgoing borrow false and exact natural subtraction.

`bufferedStep` explicitly encodes z=2s+bit b and d in B low bits using `emitBits`, compares the fixed-length lists, and conditionally subtracts the buffer (without incoming borrow). `buffered_step` proves equivalence of the resulting (quotient bit,remainder value) to the original natural-valued `step`, subject to z<2^B and d<2^B. Unlike the remainder invariant theorem, this equality itself does not need s<d; the original step and the buffer model agree even outside that invariant when both values fit. To obtain restoring invariants one still needs s<d, and the original `step_buffer` provides room B=bwidth+1 when d<2^bwidth. This is a genuine additional mathematical bridge from finite digit-list comparison/subtraction to the original restoring step. It is still not a C simulation: B is a mathematical width, no physical size/address, aliasing or allocation is modeled, no C comparison code or mutation order is connected, and no theorem links `actualLongCount` to these recursive operations.

## Faults: exact, narrowly targeted finite cases

The assertions cover three deliberately defective model definitions:
- `badAnd` uses OR instead of AND. `wrongAnd` says its result on [false],[true] has nonzero value instead of 0; by the definitions the wrong value is 1.
- `badMul` truncates coefficient parity independently without a carry pass. `wrongMul` says on [true,true]×[true,true] (3×3) its result is not 9. The columns are [1,2,1,0] and dropped carry leaves value 5, so this is a separating input for the parity-only mutation.
- `badStep` conditions subtraction on d<z rather than d≤z. On s=1,d=3,b=true, z=3; `wrongStep` says the bad remainder is not <3 (the definition leaves remainder 3). This directly violates the normal remainder invariant.

The positive controls are `correction19`: 19/3 returns canonical quotient six [false,true,true] and remainder one [true]; `equality_restored`: at z=d the healthy step returns (true,0); `zero_divisor`: 5/0 returns ([false],[true,false,true]) under the model's totalization. The 19/3 theorem is a result check, not a witness of quotient-guess correction or of a particular C route. The wrong-case theorems show that these three named algebraic mutations violate exact expected properties on the chosen inputs. They do not establish general mutation detection, independently observed C faults, exhaustive correctness, or that a checker detects any runtime fault.

## Standing

These signatures strengthen the original mathematical model with further count/reserve formulas, a finite-width buffer refinement at the *digit-list step* level, and selected explicit defect witnesses. They do not change the status of native/C agreement, machine storage or physical work claims: none is a theorem of C execution. No Lean acceptance or independence of proofs is claimed by this reader.
