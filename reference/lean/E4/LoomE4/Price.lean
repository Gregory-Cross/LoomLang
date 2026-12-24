import Borrow
import LoomE4.Program
/-
The price of each event: work and construction, one row for one row of the table in E3-b.
-/

namespace LoomE4

/-- The priced rows of the table in E3-b. Rows of class structural have no event and so no name here;
`choice.admission` lies before entry. -/
inductive Row where
  | addNatural | addWrongKind | callOrdinary | caseForm
  | compareDifferentWidth | compareSameWidth | compareWrongKind
  | getInside | getOutside | getWrongKind | lengthTuple | lengthWrongKind
  | literalRead | localRead | subNatural | subWrongKind | topEntry | tupleForm
  | andNatural | andWrongKind | orNatural | orWrongKind | xorNatural | xorWrongKind
  | shlZero | shlNatural | shlWrongKind | shrNatural | shrWrongKind
  | mulNatural | mulWrongKind | divmodZero | divmodShort | divmodFunded | divmodWrongKind
deriving DecidableEq, Repr

borrow "E3/LoomE3/Price.lean" from Row.ifRefused until Quote

/-- What an event asks for. `lo` and `hi` bound the construction as far as the headers show it; they
are equal to `cons` on every row but `add.natural` and `sub.natural`, and the rows of the bitwise operations, the shifts, the product and `divmod.funded`. `operands` are the obtained
children in order; `Op.event` fills them in, and entry and reads have none.
SOURCE compiler/m2/editions/E3/EDITION.md: "Quote w from headers."
SOURCE compiler/m2/editions/E3/EDITION.md: "Bind the symbolic max(0,bits(result)−C) to descriptor, row, event, ordered operands and effective C." -/
structure Quote where
  row : Row
  work : Nat
  cons : Nat
  lo : Nat
  hi : Nat
  operands : List Value := []
deriving Repr

borrow "E3/LoomE3/Price.lean" from Quote.known until addQuote

/-- Possible widths of a conjunction and of an exclusive or, from the operands' widths (rows further down). -/
def andLo (a b : Nat) : Nat := if a = b then a else 1

@[inherit_doc andLo] def xorLo (a b : Nat) : Nat := if a = b then 1 else max a b

@[inherit_doc andLo] def xorHi (a b : Nat) : Nat := if a = b then max 1 (a - 1) else max a b

borrow "E3/LoomE3/Price.lean" from addQuote until primEvent

/-! ### The bitwise operations and the shifts

The source is table E4-b of the page of edition 4. a and b are the widths of x and y in this order, m the larger. Work is
a + b + R + T + γ: the operands, room for the result, working space, steps.
SOURCE compiler/m2/editions/E4/EDITION.md: "For two numbers **w = a + b + R + T + γ**. R reserves the result, T the working space, γ counts the steps of the step schedule" -/

/-- The steps of a bitwise operation whose result has at most R digits. `bitwise_steps_enough` proves that they are enough.
SOURCE compiler/m2/editions/E4/EDITION.md: "together R+1 steps" -/
def bitSteps (R : Nat) : Nat := R + 1

/-- Row `and.natural`: R = min(a,b), T = 4p. Possible widths: {a} if a = b, otherwise 1 to min(a,b).
SOURCE compiler/m2/editions/E4/EDITION.md: "| `and.natural` | two numbers | min(a,b) | bits(2(a+b+2)) | 4p | R+1 | bits of the result |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `and.natural` | set {a} if a = b, else interval 1..min(a,b) |" -/
def andQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let R := min a b
  { row := .andNatural, work := a + b + R + 4 * pw a b + bitSteps R, cons := bits (x &&& y), lo := andLo a b, hi := min a b }

/-- Row `or.natural`: R = m, T = 4p. The only possible width is m.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `or.natural`, `xor.natural` | two numbers | m | bits(2(a+b+2)) | 4p | R+1 | bits of the result |" -/
def orQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let R := max a b
  { row := .orNatural, work := a + b + R + 4 * pw a b + bitSteps R, cons := bits (x ||| y), lo := R, hi := R }

/-- Row `xor.natural`: R = m, T = 4p. Possible widths: {m} if a ≠ b, otherwise 1 to max(1, a−1).
SOURCE compiler/m2/editions/E4/EDITION.md: "| `xor.natural` | set {m} if a ≠ b, else interval 1..max(1,a−1) |" -/
def xorQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let R := max a b
  { row := .xorNatural, work := a + b + R + 4 * pw a b + bitSteps R, cons := bits (x ^^^ y), lo := xorLo a b, hi := xorHi a b }

/-- The least and the greatest number of width b. -/
def leastOf (b : Nat) : Nat := if b = 1 then 0 else 2 ^ (b - 1)

@[inherit_doc leastOf] def mostOf (b : Nat) : Nat := 2 ^ b - 1

/-- The two rows of x·2^y, with p = bits(2(R+2)) and T = 4p.
* x = 0, row `shl.zero`: R = 1, γ = 1, construction 1, whatever the amount is. Paired. `shl_zero` proves that this is (b + 15, 1).
* x > 0, row `shl.natural`: R = a + U with U the greatest number of width b, γ = b + R, construction a + y. Sized. `shl_width` proves
  that this is the width of the result. Possible widths: a + L to a + U.

The page lets the quote of a hopeless shift name no price. Here every shift has its price; `shl_certified` proves that nothing else
follows from that, and `certified_stop` that no such stop is one of 0.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `shl.zero` | two numbers, x = 0 | 1 | bits(2(R+2)) | 4p | 1 | 1 |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `shl.natural` | two numbers, x > 0 | a+u | bits(2(R+2)) | 4p | b+R | a+y |"
SOURCE compiler/m2/editions/E4/EDITION.md: "If it is 0, the row is `shl.zero`, whatever the amount and W are."
SOURCE compiler/m2/editions/E4/EDITION.md: "| `shl.natural` | interval a+l..a+u |" -/
def shlQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  if x = 0 then .known .shlZero (a + b + 1 + 4 * bits (2 * (1 + 2)) + 1) 1
  else
    let R := a + mostOf b
    { row := .shlNatural, work := a + b + R + 4 * bits (2 * (R + 2)) + (b + R), cons := a + y, lo := a + leastOf b, hi := R }

/-- Row `shr.natural`: ⌊x/2^y⌋. Near, that is b ≤ bits(a): R = max(1, a−L), γ = b + R. Far: R = 1, γ = 1. In both p = bits(2(a+2)),
T = 4p, and the construction is max(1, a−y), by `shr_width` the width of the result. Possible widths: max(1, a−U) to
max(1, a−L); far only 1.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `shr.natural`, near | b ≤ bits(a) | max(1, a−l) | bits(2(a+2)) | 4p | b+R | max(1, a−y) |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `shr.natural`, far | b > bits(a) | 1 | bits(2(a+2)) | 4p | 1 | 1 |" -/
def shrQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let R := if b ≤ bits a then max 1 (a - leastOf b) else 1
  { row := .shrNatural, work := a + b + R + 4 * bits (2 * (a + 2)) + (if b ≤ bits a then b + R else 1), cons := max 1 (a - y),
    lo := if b ≤ bits a then max 1 (a - mostOf b) else 1, hi := R }

/-! ### The product -/

/-- Possible widths of a product, from the operands' widths: {1, m} if one of them has a single digit, otherwise {a+b−1, a+b}. -/
def mulLo (a b : Nat) : Nat := if min a b = 1 then 1 else a + b - 1

@[inherit_doc mulLo] def mulHi (a b : Nat) : Nat := if min a b = 1 then max a b else a + b

/-- Row `mul.natural`: R = a + b, T = R + 8p, γ = ab + 2R, construction the width of the product. `LongProduct.product_steps` proves that γ is
the number of steps and that they do the job. Of the set of widths `lo` and `hi`
are the two ends; between 1 and m nothing occurs.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `mul.natural` | two numbers | a+b | bits(2(a+b+2)) | R+8p | ab+2R | bits(xy) |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `mul.natural` | set {1, m} if min(a,b) = 1, else set {a+b−1, a+b} |" -/
def mulQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let R := a + b
  { row := .mulNatural, work := a + b + R + (R + 8 * pw a b) + (a * b + 2 * R), cons := bits (x * y), lo := mulLo a b, hi := mulHi a b }

/-! ### Quotient with remainder -/

/-- The four rows of `divmod`, with p = bits(2(a+b+2)).
* y = 0, row `divmod.zero`: R = 3, T = 0, γ = 1, construction 3, a header and two slots. Paired.
* y > 0 and a < b, row `divmod.short`: R = a + 4, T = 8p, γ = R, construction a + 4. Paired. `div_short` proves that the quotient is 0
  and the remainder x, so that this is 3 and the two widths. `short_steps_enough` proves that R steps are enough.
* y > 0 and a ≥ b, row `divmod.funded`: R = a + 4, T = B + K + 8p, γ = B + K(B+1) + b + R with B = b + 1 and K = a − b + 1, construction
  3 and the two widths. Sized. `LongDivision.division_steps` proves that γ is the number of steps and that they do the job. Possible constructions: a + 4 if b = 1, else max(5, a − b + 4) to a + 4; each occurs, but 7 for the widths 3 and 2
  (`div_exact`). The B digits are a buffer, the K digits a store for the quotient. A machine that has no room for them ends the run as incomplete. No run in this text is incomplete:
  it has no machine, and every division that is paid gives its answer here.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `divmod.zero` | y = 0 | 3 | bits(2(a+b+2)), shown but not used | 0 | 1 | 3 |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `divmod.short` | y > 0, a < b | a+4 | bits(2(a+b+2)) | 8p | R | a+4 |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `divmod.funded` | y > 0, a ≥ b | a+4 | bits(2(a+b+2)) | B+K+8p | B + K(B+1) + b + R | 3+bits(q)+bits(r) |"
SOURCE compiler/m2/editions/E4/EDITION.md: "| `divmod.funded` | interval a+4..a+4 if b = 1, else interval max(5, a−b+4)..R |"
SOURCE compiler/m2/editions/E4/EDITION.md: "If there is no room, the hold is released and the run is incomplete, as at any lack of storage in E3-b." -/
def divmodQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  if y = 0 then .known .divmodZero (a + b + 3 + 1) 3
  else if a < b then .known .divmodShort (a + b + (a + 4) + 8 * pw a b + (a + 4)) (a + 4)
  else
    let B := b + 1
    let K := a - b + 1
    { row := .divmodFunded, work := a + b + (a + 4) + (B + K + 8 * pw a b) + (B + K * (B + 1) + b + (a + 4)),
      cons := 3 + bits (x / y) + bits (x % y), lo := if b = 1 then a + 4 else max 5 (a - b + 4), hi := a + 4 }

/-- The answer of `divmod` on two naturals. Lean's x / 0 is 0 and its x % 0 is x, which is what the page asks for a zero divisor. -/
def divmodOf (x y : Nat) : Value := .tuple [.nat (x / y), .nat (x % y)]

/-- Quote and answer of the `prim` operations. -/
def primEvent : PrimOp → Value → Value → Quote × Value
  | .add, .nat x, .nat y => (addQuote x y, .nat (x + y))
  | .sub, .nat x, .nat y => (subQuote x y, .nat (x - y))
  | .compare, .nat x, .nat y => (compareQuote x y, orderOf x y)
  | .band, .nat x, .nat y => (andQuote x y, .nat (x &&& y))
  | .bor, .nat x, .nat y => (orQuote x y, .nat (x ||| y))
  | .bxor, .nat x, .nat y => (xorQuote x y, .nat (x ^^^ y))
  | .shl, .nat x, .nat y => (shlQuote x y, .nat (x <<< y))
  | .shr, .nat x, .nat y => (shrQuote x y, .nat (x >>> y))
  | .mul, .nat x, .nat y => (mulQuote x y, .nat (x * y))
  | .divmod, .nat x, .nat y => (divmodQuote x y, divmodOf x y)
  | .add, x, y => (wrongQuote .addWrongKind x y, .none)
  | .sub, x, y => (wrongQuote .subWrongKind x y, .none)
  | .compare, x, y => (wrongQuote .compareWrongKind x y, .none)
  | .band, x, y => (wrongQuote .andWrongKind x y, .none)
  | .bor, x, y => (wrongQuote .orWrongKind x y, .none)
  | .bxor, x, y => (wrongQuote .xorWrongKind x y, .none)
  | .shl, x, y => (wrongQuote .shlWrongKind x y, .none)
  | .shr, x, y => (wrongQuote .shrWrongKind x y, .none)
  | .mul, x, y => (wrongQuote .mulWrongKind x y, .none)
  | .divmod, x, y => (wrongQuote .divmodWrongKind x y, .none)

borrow "E3/LoomE3/Price.lean" from lengthEvent
