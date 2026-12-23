# Statement-only reading — Loom 0416

Scope: public theorem signatures and definitions necessary to interpret them in `q0416/delivery/BitDigits.lean`, `Product.lean` and `Division.lean`. I did not inspect theorem proof bodies, tests, the author's report or C code, and did not run Lean. This is an assessment of the *claims made by the statements*, not independent confirmation that Lean accepts them.

## Common representation

A digit string is a little-endian `List Bool`, with natural value `bit b + 2 * value bs`, where false denotes 0 and true 1. Arbitrary lists may have redundant high false digits or be empty. `Normal` allows the empty list and lists whose final (most significant) digit is true. `Canonical` instead allows [false] for zero and nonempty Normal lists. `strip` removes redundant high zero digits; `canon` additionally gives zero a single false digit. The statements assert value preservation, normality/canonicality as appropriate, and canonical length at most max(1, original length). The read operation zero-extends beyond the list and agrees with Nat.testBit. Every list has value strictly below 2 raised to its length. Division.lean adds canonical minimum width, the lower bound 2^(length-1) for positive canonical values, and injectivity of both Normal and Canonical encodings. These are list-level facts over mathematical naturals, not physical representations.

## Seven algorithm claims

| Operation | Claimed result | Domain and room |
|---|---|---|
| AND | `band_correct`: output value = Nat bitwise AND of input values | Arbitrary digit lists. `band` scans R=min(length x,length y). Generic `boolean_room`: canonical output length ≤ max(1,R). |
| OR | `bor_correct`: output value = Nat bitwise OR of input values | Arbitrary digit lists; R=max(length x,length y); same room bound. |
| XOR | `bxor_correct`: output value = Nat bitwise XOR of input values | Arbitrary digit lists; same R and room bound as OR. |
| Left shift | `shl_correct`: output value = Nat left shift of value x by value y | Arbitrary digit lists; prepend value y false digits, then canon. `shl_room`: canonical output length ≤ max(1,length x+value y). |
| Right shift | `shr_correct`: output value = Nat right shift of value x by value y | Arbitrary digit lists; drop value y digits, then canon. `shr_room`: canonical output length ≤ max(1,length x-value y), truncated natural subtraction. |
| Product | `product_correct`: output value = value x × value y | Arbitrary digit lists. `product_room`: canonical output length ≤ max(1,length x+length y). |
| Division/remainder | `euclidean`: value x = value y × quotient value + remainder value, and remainder value < value y | Canonical divisor y, positive divisor value. No canonical dividend premise in this numerical theorem. `division_room` takes *both* x and y canonical: both outputs canonical, quotient length ≤ max(1,length x-length y+1), remainder length ≤ max(1, if value y=0 then length x else min(length x,length y)). |

### Bitwise and shifts

`boolean` scans a fixed number R of low digits, applying a Boolean function to zero-extended operands and canonicalizing. The general `boolean_bits` theorem requires a specific tail premise: for every i≥R the Boolean function applied to the two extended reads returns false. This is important: it does not claim finite representation for arbitrary Boolean functions without that premise. AND admits the shorter range, OR and XOR the longer range. `boolean_count` proves R-c+1+c = R+1 under c≤R; this is an arithmetic identity for the defined count, not a theorem tying it to actual visits, Nat operations or binary digit instructions. The shift correctness statements are mathematical equalities with Nat shift operations. Their room statements bound output lengths, not intermediate storage or representability of a shift amount in bounded machine words. I see no separate shift step-count theorem in these statement signatures.

### Product

`columns` accumulates weighted natural coefficient rows by scaling and shifting, and `columns_len`/`columns_val` establish length a+b and the product of mathematical coefficient values. `carryPass` propagates a natural carry: each position emits parity of total and forwards total/2. `carry_val` asserts
  value(emitted digits) + 2^(coefficient length) × final carry = initial carry + coefficient value.
`carry_len` gives exact emitted length, and `product_carry` asserts final carry zero for binary inputs. Hence the final canonical product has exact arithmetic value and stated room. This is a schoolbook coefficient/convolution-and-carry model with natural (unbounded) intermediate coefficients, not a proof bounding any physical accumulator or demonstrating the actual C multiply's instruction order, layout or overflow behaviour. `pairs_exact` gives a×b and `product_count` proves its defined count equals 2(a×b+a+b). Again, this is an exact formula for the explicitly defined count, rather than a refinement from a measured evaluator trace or a machine-step theorem.

### Division: restoring, not quotient-guess correction

`step` takes prior remainder s, divisor d and next input bit b. It forms z=2s+bit b and returns (1,z-d) if d≤z and (0,z) otherwise. `step_equation` is conditional on s<d: z=d×emittedBit+newRemainder and newRemainder<d. `step_buffer` adds d<2^bwidth and bounds z<2^(bwidth+1). `restore` recursively processes the tail before the head, thus processes the input from most to least significant bit; its output quotient retains little-endian order. `restore_len` gives exactly one quotient digit per processed input digit. Under s<d, `restore_inv` preserves the identity
  s×2^(input length) + input value = d×quotient value+remainder,
  with remainder<d.
For dividend length a≥divisor length b, `divPass` sets K=a-b+1, preloads the upper suffix as its starting remainder, and processes the K low digits. `long_width` requires canonical positive divisor and b≤a, and establishes K≤a and that the starting remainder is below d. `divPass_eq` then asserts the Euclidean identity and the strict remainder bound. If a<b, `short_correct` shows x<d given the canonical positive divisor. `divmod` short-circuits to ([false],x) either for zero divisor or the short-length case; otherwise it canonicalizes the quotient and emits/canonicalizes the remainder using divisor length. `div_zero` states the zero-divisor result for any x when divisor value is zero; it does **not** extend the positive-divisor Euclidean remainder inequality to zero. This is an explicit totalization at this model level. If x is not canonical, the fast path may return a noncanonical remainder; the room theorem's canonical dividend premise is accordingly significant.

This is binary restoring-style division (conditional subtraction, not literally a subtract-then-undo implementation). It establishes a one-bit quotient digit chosen exactly by comparison per round. There is no speculative multidigit quotient estimate, trial quotient overshoot, normalization of an estimated divisor, add-back correction, or proof of bounds on the number of estimate corrections. It cannot by itself justify an Algorithm D or other quotient-guess/correction implementation.

The count claims are `rounds_count B xs = xs.length×(3B+1)` and, when a=xs.length, 1≤b≤a,
  divCount a b xs = 2(b+1)+2(a-b+1)(3(b+1)+1)+2b+3.
That is an exact arithmetic simplification of the defined model count on the long path, not a measured instruction count or meter/evaluator trace. No analogous count for short or zero-divisor execution is asserted by this signature.

## Evidential limit

The signatures express useful extensional correctness, invariants, canonical output and logical width bounds, and algebraic count formulas. They do **not**, alone, establish that Lean elaborated these declarations, that their proofs use no external axioms, or that the models refine a particular C routine. No stated simulation relation connects a C concrete buffer/state to these lists; there are no stated premises about machine word widths, allocation, aliasing, mutation, address arithmetic, finite intermediate carry bounds, C undefined behaviour, error/interrupt/refusal paths, exact execution records or resource-meter agreement. There is no theorem of executable C equivalence, observational agreement or actual physical storage/time. The positive-divisor Euclidean identity and normal form injectivity are strong enough to characterize canonical mathematical quotient/remainder, but proving a different implementation conforms to those results requires separate verification. No independent claims about any actual C routine are made here.
