import LoomE3.Program
/-
The price of each event: work and construction, one row for one row of the table in E3-b.
-/
namespace LoomE3

/-- The priced rows of the table in E3-b. Rows of class structural have no event and so no name here;
`choice.admission` lies before entry. -/
inductive Row where
  | addNatural | addWrongKind | callOrdinary | caseForm
  | compareDifferentWidth | compareSameWidth | compareWrongKind
  | getInside | getOutside | getWrongKind | lengthTuple | lengthWrongKind
  | literalRead | localRead | subNatural | subWrongKind | topEntry | tupleForm
deriving DecidableEq, Repr

/-- The rows that a refused event leaves possible: its own row, but for a tuple and a natural in `get` both the
inside and the outside row, since the position is not looked at before the payment (CHOICE 7, settled).
SOURCE docs/spec/evaluator/GET.md: "A refused get has not established its route, so its two fragments are the same on every route."
SOURCE compiler/m2/editions/E3/EDITION.md: "For get, fund the common request before deciding the position." -/
def Row.ifRefused : Row → List Row
  | .getInside | .getOutside => [.getInside, .getOutside]
  | r => [r]

theorem Row.mem_ifRefused (r : Row) : r ∈ r.ifRefused := by cases r <;> simp [Row.ifRefused]

/-- What an event asks for. `lo` and `hi` bound the construction as far as the headers show it; they
are equal to `cons` on every row but `add.natural` and `sub.natural`. `operands` are the obtained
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

/-- A quote whose construction the headers show exactly. -/
def Quote.known (row : Row) (work cons : Nat) : Quote := { row, work, cons, lo := cons, hi := cons }

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Write a,b for operand widths, m=max(a,b), p=bits(2(a+b+2))" -/
def pw (a b : Nat) : Nat := bits (2 * (a + b + 2))

/-- Possible widths of a sum.
SOURCE compiler/m2/editions/E3/EDITION.md: "Possible construction widths S for Add are {a+1} if a=b≥2, otherwise {m,m+1}." -/
def addLo (a b : Nat) : Nat := if a = b ∧ 2 ≤ a then a + 1 else max a b
@[inherit_doc addLo] def addHi (a b : Nat) : Nat := max a b + 1

/-- Possible widths of a truncated difference.
SOURCE compiler/m2/editions/E3/EDITION.md: "For Sub use {1} if a<b, [1,max(1,a−1)] if equal, [1,a] if a=b+1 and {a−1,a} otherwise. Intervals are inclusive." -/
def subLo (a b : Nat) : Nat := if a ≤ b + 1 then 1 else a - 1
@[inherit_doc subLo] def subHi (a b : Nat) : Nat :=
  if a < b then 1 else if a = b then max 1 (a - 1) else a

/-- Row `add.natural`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| add.natural | a+b+(m+1)+4p+2(m+1) / bits(x+y) | Two obtained naturals x,y." -/
def addQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let m := max a b
  { row := .addNatural, work := a + b + (m + 1) + 4 * pw a b + 2 * (m + 1), cons := bits (x + y),
    lo := addLo a b, hi := addHi a b }

/-- Row `sub.natural`. Subtraction on `Nat` is the truncated one.
SOURCE compiler/m2/editions/E3/EDITION.md: "| sub.natural | a+b+a+4p+2(m+1) / bits(max(x−y,0)) | Two obtained naturals in order." -/
def subQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  let m := max a b
  { row := .subNatural, work := a + b + a + 4 * pw a b + 2 * (m + 1), cons := bits (x - y),
    lo := subLo a b, hi := subHi a b }

/-- Rows `compare.different-width` and `compare.same-width`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| compare.different-width | a+b+3+4p+1 / 2 | Unequal widths decide by header."
SOURCE compiler/m2/editions/E3/EDITION.md: "| compare.same-width | a+b+3+4p+1+2m / 2 | Equal widths." -/
def compareQuote (x y : Nat) : Quote :=
  let a := bits x
  let b := bits y
  if a = b then .known .compareSameWidth (a + b + 3 + 4 * pw a b + 1 + 2 * max a b) 2
  else .known .compareDifferentWidth (a + b + 3 + 4 * pw a b + 1) 2

/-- The three answers of a comparison.
SOURCE docs/spec/evaluator/COMPARE.md: "Use ordinals 0, 1 and 2 for x<y, x=y and x>y, respectively. Its payload is the empty tuple." -/
def orderOf (x y : Nat) : Value :=
  .case order (if x < y then 0 else if x = y then 1 else 2) .empty

/-- The wrong-kind row of a binary operation.
SOURCE compiler/m2/editions/E3/EDITION.md: "| add.wrong-kind | h(x)+h(y)+1 / 0 | At least one non-natural. Retain admitted none."
SOURCE compiler/m2/editions/E3/EDITION.md: "| sub.wrong-kind | h(x)+h(y)+1 / 0 |"
SOURCE compiler/m2/editions/E3/EDITION.md: "| compare.wrong-kind | h(x)+h(y)+1 / 0 |" -/
def wrongQuote (row : Row) (x y : Value) : Quote := .known row (x.h + y.h + 1) 0

/-- Quote and answer of the three `prim` operations. -/
def primEvent : PrimOp → Value → Value → Quote × Value
  | .add, .nat x, .nat y => (addQuote x y, .nat (x + y))
  | .sub, .nat x, .nat y => (subQuote x y, .nat (x - y))
  | .compare, .nat x, .nat y => (compareQuote x y, orderOf x y)
  | .add, x, y => (wrongQuote .addWrongKind x y, .none)
  | .sub, x, y => (wrongQuote .subWrongKind x y, .none)
  | .compare, x, y => (wrongQuote .compareWrongKind x y, .none)

/-- Quote and answer of `length`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| length.tuple | 1+bits(j) / bits(j) | Count j positions, including aliases. Construct natural j even at j=0."
SOURCE compiler/m2/editions/E3/EDITION.md: "| length.wrong-kind | h(t)+1 / 0 | Natural or any case. Retain none." -/
def lengthEvent : Value → Quote × Value
  | .tuple vs => (.known .lengthTuple (1 + bits vs.length) (bits vs.length), .nat vs.length)
  | t => (.known .lengthWrongKind (t.h + 1) 0, .none)

/-- Quote and answer of `get`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| get.inside | 2+bits(i) / 0 | Tuple t with natural i < j. Select zero-based field i after the funded position check."
SOURCE compiler/m2/editions/E3/EDITION.md: "| get.outside | h(t)+h(i)+1 / 0 | Tuple t with natural i ≥ j."
SOURCE compiler/m2/editions/E3/EDITION.md: "| get.wrong-kind | h(t)+h(i)+1 / 0 | Natural or case subject, or tuple with non-natural index." -/
def getEvent : Value → Value → Quote × Value
  | .tuple vs, .nat i =>
    match vs[i]? with
    | some v => (.known .getInside (2 + bits i) 0, v)
    | none => (.known .getOutside ((Value.tuple vs).h + (Value.nat i).h + 1) 0, .none)
  | t, i => (.known .getWrongKind (t.h + i.h + 1) 0, .none)

/-- Row `tuple.form`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| tuple.form | s+j+1 / j+1 | j obtained positions in written order, repetitions included."
SOURCE compiler/m2/editions/E3/EDITION.md: "j counts tuple positions and s sums h with repetitions." -/
def tupleQuote (vs : List Value) : Quote :=
  .known .tupleForm ((vs.map Value.h).sum + vs.length + 1) (vs.length + 1)

/-- Row `case.form`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| case.form | h(v)+2 / 2 | Stage resolved tag and one slot, also if an equal case exists." -/
def caseQuote (v : Value) : Quote := .known .caseForm (v.h + 2) 2

/-- Row `call.ordinary`.
SOURCE compiler/m2/editions/E3/EDITION.md: "| call.ordinary | 1 / 0 | One committed written call after obtaining all k arguments, k ≥ 1. Includes callee entry." -/
def callQuote : Quote := .known .callOrdinary 1 0
/-- SOURCE compiler/m2/editions/E3/EDITION.md: "| local.read | 1 / 0 | Each reached written local selects its resolved binding, including repeated reads." -/
def localQuote : Quote := .known .localRead 1 0
/-- SOURCE compiler/m2/editions/E3/EDITION.md: "| literal.read | 1 / 0 | Each reached written literal selects its pooled reference." -/
def literalQuote : Quote := .known .literalRead 1 0
/-- SOURCE compiler/m2/editions/E3/EDITION.md: "| top.entry | 1 / 0 | First event of the admitted unary entry. Bind the input once at Commit." -/
def entryQuote : Quote := .known .topEntry 1 0

end LoomE3
