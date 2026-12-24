# Sources on integers, signs, zero and digits

Read at the content of commit 4f07c55f. Places searched: `docs/design/DESIGN.md` and everything under `docs/spec` (with `evaluator/` and the `.json` files). Each quote is exact and is checked by `checks/quotes.py`.

Tags: the tag that governs the sentence in DESIGN or DECISIONS (a tag covers the sentences before it). Spec pages use SOURCE / INFERENCE / PROPOSED instead; they are shown here as [proposed] and none of them is a new owner decision. “no tag” where the text has none. `ell(x)`, `β(x)`, `bits(x)` all mean the number of binary digits.

## 1. Integers

- `docs/design/DESIGN.md:2060` [decided] — “An integer is written in one of two rows of numbers, one for $0,1,2,\ldots$ and one for $-1,-2,-3,\ldots$ The remainder of a division of integers is never negative. `[decided]`” — the only decided text on the form of an integer and on remainders
- `docs/design/DESIGN.md:126` [decided] — “The integers, a mutable store, a logic, an instruction set and a file format are all theories. `[decided]`” — integers are a theory, not a kind of the evaluator by this sentence
- `docs/design/DESIGN.md:2019` [decided] — “The project owner adopted four basic kinds now: an exact natural number, bytes, a tuple and a case. The set waits” — no integer kind among the four
- `docs/design/DESIGN.md:2019` [decided] — “This adopts the kinds only; each rule text still needs its review. `[decided]` Before adopting sets, bring the first slice 1 definition needing one to the project owner, or ask whether to wait if none does. `[proposed]`” — closes the four-kinds sentence; a fifth kind would be a new decision
- `docs/design/DESIGN.md:1858` no tag — “prim ::= add | sub | mul | divmod | compare | shift | bit operations -- naturals” — every number primitive is declared for naturals
- `docs/design/DESIGN.md:449` [open] — “interpret Monoid in ℤ with M = ℤ, (·) = (+)          -- assoc: a claim at this instance” — laws over ℤ are claims, not given (same example)
- `docs/design/DESIGN.md:451` [open] — “def total (xs : Seq ℤ) : ℤ = sum xs                     -- no entry from source (i): a function” — ℤ as a sort of a definition (same example)
- `docs/design/DESIGN.md:453` [open] — “represent ℤ in Machine.Word64 + Big as I64              -- a holding; a sum of two name sorts” — ℤ as meaning with word holdings; invented syntax, surface syntax open (line 440)
- `docs/design/DESIGN.md:2253` [decided] — “Done when a fold over the integers is split, the same fold over floating point is left alone, and the refusal names the law that failed” — a slice-2 finish check already relies on integer addition
- `docs/design/DESIGN.md:2340` [proposed] — “Review exact arithmetic when the first SRE stage’s requirements are written. `[decided]` If integers do not suffice, bring the rational model with that stage. `[proposed]`” — first client need: integers, else rationals (first sentence is [decided])
- `docs/design/DESIGN.md:2868` [open] — “When the first SRE stage’s requirements are written, do integers suffice for its exact arithmetic, or must a rational model come with it? (§20.9)” — whether integers suffice is listed open

Outside the two places:
- `docs/design/DECISIONS.md:660` no tag — “The 11-10 report favoured integers as the meaning and machine words as holdings because that better fits a mathematics-first language and removes a mode.” — R-57: a report's judgment, not an owner decision: integers as meaning, words as holdings
- `docs/about/IDEAS.md:144` no tag — “*Meaning*: the mathematical integers, exact, with no overflow. *Representation*: a machine word when the integer fits, a big number otherwise” — the explanation reads the ℤ example as exact meaning

Other uses of the word with no bearing on a number sort: `docs/design/DESIGN.md:1687` (integer matrices), `:2257` (integer-fold example), `:2658`, `:2661`; in `docs/spec` most hits are “integer” as arithmetic on prices and sizes (e.g. `evaluator/SUB.md:28`, `RULES-EVALUATOR.md:1812`).

## 2. Sign and negative numbers

- `docs/design/DESIGN.md:2060` [decided] — “The remainder of a division of integers is never negative. `[decided]` (Owner record `owner-record-2026-12-22-multiplication-edition-and-integers.json`.)” — fixes the remainder's sign, not the quotient rule or the upper bound
- `docs/spec/RULES-EVALUATOR.md:1145` [proposed] — “A negative natural, modular wraparound, ordinary none or primitive failure for this admitted natural underflow.” — natural subtraction must not produce a negative; an integer subtraction is a different operation
- `docs/spec/RULES-EVALUATOR.md:266` [proposed] — “Both operands must be admitted arbitrary finite naturals; there is no cap, negative natural or host-width restriction.” — the draft arithmetic rows shut negatives out
- `docs/spec/RULES-EVALUATOR.md:242` [proposed] — “Decimal naturals are uncapped, unsigned and without leading zero; bytes-token notation has paired lower-case hex digits.” — candidate source syntax has no minus sign
- `docs/spec/evaluator/SHIFT.md:21` [proposed] — “The right-shift value follows from the equation: for n ≥ a the result is 0, which still occupies one digit.” — shift is floor division by 2^n for naturals; on negatives floor would give -1, not 0
- `docs/spec/GAPS-EVALUATOR.md:102` [proposed] — “No ordinary none fallback, cap, signed shift, rotation or complement is added.” — signed shift and complement left out of that draft
- `docs/spec/RULES-EVALUATOR.md:1752` [proposed] — “complement, signed shifts, rotations, a bit-length word or fixed host width” — same, as an exclusion of one entry
- `docs/spec/RULES-EVALUATOR.md:1169` [proposed] — “Returning none solely because k exceeds or equals the operand length, a signed/host-width shift, truncating k to a host word” — a right shift must not be read as signed
- `docs/spec/RUNTIME-C-INTERFACE.md:64` [proposed] — “representation reads, signed arithmetic, `/`, `%`, `<<`, `>>`, nested calls, uninitialized locals and nonconstant globals remain excluded.” — generated C may not do signed arithmetic itself
- `docs/spec/RUNTIME-C-INTERFACE.md:267` [proposed] — “No faster-algorithm crossover or signed family is chosen.” — no signed primitive family in the runtime interface

Outside:
- `docs/design/DECISIONS.md:930` [decided] — “They are written as two rows of numbers, one for 0, 1, 2, ... and one for -1, -2, -3, ... The remainder of a division is never negative. `[decided]`” — the register's copy of the same decision

The example at `docs/design/DESIGN.md:460` (`reaches edges = − coeff p 2`, in the open invented syntax) is the one minus sign used on a value there.

## 3. Zero

Width of zero (one reading everywhere for prices):
- `docs/design/DESIGN.md:1960` [proposed] — “| Natural $n$ | $\mathrm{bits}(n)$ with $\mathrm{bits}(0)=1$ |” — the construction table: zero costs one cell; an integer needs its own row
- `docs/design/DESIGN.md:1921` no tag — “For this profile take $\mathrm{bits}(0)=1$ and $\mathrm{bits}(x)=\lfloor\log_2 x\rfloor+1$ for $x>0$. A natural's argument part is its bit length; a tuple or the built-in `none` contributes one.” — width formula used by the milestone-B prices
- `docs/spec/evaluator/CASE.md:81` [proposed] — “For a natural use its validated binary width, with bits(0) = 1. For a tuple or any case use one.” — argument part: zero is 1; any case (a likely integer form) is also 1
  Also: `docs/spec/evaluator/ADD.md:7`, `B8-RECORDS.md:17`, `BITWISE.md:3`, `SUB.md:11`, `MUL.md:3`, `SHIFT.md:3`, `TURN.md:9`, `LENGTH.md:3`, `FUELED-RUN.md:19`, `BYTE-GET.md:5`, `BYTE-LENGTH.md:15`, `GET.md:9`, `CASES-BYTES.md:248`, `CASES-GET-LENGTH.md:203`; `docs/spec/RULES-EVALUATOR.md:266,296,1468,1684,1838`; `docs/spec/evaluator/WRONG-KIND.md:7` (“zero has width one”)
- `docs/design/DESIGN.md:1991` [proposed] — “A zero result occupies one logical digit. Quote arithmetic, including forming or capping $ab$, is separately bounded in the meter's own frame.” — no discount for a zero result
- `docs/design/DESIGN.md:2072` [proposed] — “For nonzero $x$ shifted left by $n$ the result width is $\mathrm{bits}(x)+n$. For zero it is one. A failed check builds no shifted value.” — zero keeps width one under shifts

Zero as a value and its names:
- `docs/design/DESIGN.md:1967` [proposed] — “Computing an arithmetic result constructs a natural even if zero is in the pool. The tuple in an expression pays for every slot, including two references to the same child.” — computed zero is built and paid
- `docs/design/DESIGN.md:1967` [decided] — “A zero that a run computes has no fixed name. It is value $k$, like any other number. When a natural $n$ is divided by 0, the quotient in the result $(0,n)$ is the standing zero, a constant with a fixed name. `[decided]`” — two zeros by name; one value. Integer 0 and -x in the second row must be settled against this
- `docs/spec/evaluator/B8-RECORDS.md:19` [proposed] — “the quote compares a bounded number of bits of the divisor's admitted identity encoding with the canonical zero identity that the descriptor fixes, which exists even when no zero node was admitted or built” — a zero divisor is found by identity, not by reading digits
- `docs/design/DESIGN.md:1895` [proposed] — “A zero bound has no turn or index construction. The case above and the rule for a bound outside the naturals keep their original scope. `[proposed]`” — loop bounds are naturals; a negative bound needs a rule
Outside:
- `docs/design/DECISIONS.md:927` [decided] — “A zero that a run computes is value k, like any other number. Only the zero in the result (0, n) of n divided by 0 is a standing constant with a fixed name. `[decided]`” — register copy of the naming rule

## 4. Digits

- `docs/design/DESIGN.md:1956` [decided] — “Count one construction cell per binary digit of a number, per byte, per header and per slot. `[decided]`” — digits are the unit of construction
- `docs/design/DESIGN.md:1956` [proposed] — “The first digit includes the natural's tag. A case header refers to the admitted declaration and alternative as one identified tag.” — a sign or row mark could be a tag in the first digit, or a case header costing 2
- `docs/design/DESIGN.md:1979` [proposed] — “For naturals use their digit counts. For the argument contribution of an obtained tuple or the built-in none use one. `[proposed]`” — argument price by digit count; nothing said for integers
- `docs/design/DESIGN.md:1979` [decided] — “A case other than the built-in none contributes one work unit wherever a step charges for that argument.” — if an integer is a case, its argument price is 1 however long the number
- `docs/spec/evaluator/SHIFT.md:3` [proposed] — “A *width* is the number of canonical binary digits, with β(0)=1.” — canonical digits define width
- `docs/spec/RULES-EVALUATOR.md:1890` [proposed] — “PROPOSED P0 writes N(n), for a natural n, as minimal big-endian payload preceded by its byte length L” — candidate bytes of a natural; no tag for an integer
- `docs/spec/RULES-EVALUATOR.md:1890` [proposed] — “Zero has L=0 and N(0)=00. Refuse leading-zero payloads and escaped lengths below255.” — encoded zero has no payload byte
- `docs/spec/RUNTIME-C-INTERFACE.md:198` [proposed] — “Natural storage follows A/B's proposed 64-bit least-significant-first limbs, no high zero limb, empty magnitude for zero; semantic ell(0)=1 remains distinct.” — stored zero is empty, priced zero is one digit
- `docs/design/DESIGN.md:1946` [decided] — “In the edition with multiplication, division and the bitwise operations, a record shows the digits that were read as ranges. `[decided]`” — records name digits read; a sign or row read would have to appear
- `docs/design/DESIGN.md:2007` [decided] — “Multiplication, division and the five bitwise operations come in one edition, and the bitwise ones are built first. `[decided]`” — integer work falls after or beside this edition
Also: `docs/design/DESIGN.md:1895` (index digits of a turn), `:1965` (digits of a fresh ordinal), `:1975` (size read before shifting), `:2001`, `:2003` (integer digits of coefficients).
Outside:
- `docs/design/DECISIONS.md:924` [decided] — “**SOURCE · Unit of price.** It stays the binary digit of a number. `[decided]`” — price unit stays the binary digit
- `docs/design/DECISIONS.md:957` [decided] — “Construction counts one unit for each binary digit of a number, each byte, each header and each slot. Each construction pays, even if equal contents already exist.” — two allowances; every construction pays
- `docs/design/DECISIONS.md:926` [decided] — “In the edition with multiplication, division and the bitwise operations, a record shows the digits that were read as ranges. `[decided]`” — register copy
- `docs/design/DECISIONS.md:939` [decided] — “Edition 3 is frozen: its rules, its test set and all its prices as they stand. Any later change to a rule or a price means a new edition.” — integers need a later edition

## 5. Division and remainder, division by zero

- `docs/spec/RULES-EVALUATOR.md:431` [proposed] — “For admitted naturals x,d with d>0, divmod(x,d)=Row(q,r), the unique natural pair satisfying x=q*d+r and 0<=r<d.” — the natural law; an integer law needs a bound on r and a sign rule for q
- `docs/spec/evaluator/DIVMOD.md:7` [proposed] — “ordinary divmod gives the pair (q,r) uniquely determined by n=dq+r and 0≤r<d.” — SOURCE/INFERENCE: the judgment for d>0
- `docs/design/DESIGN.md:1991` [decided] — “The price of dividing naturals is the exact count of Dot 0293, which depends on both widths. `[decided]`” — decided price rule for naturals; none for integers
- `docs/design/DESIGN.md:1991` [proposed] — “For a positive divisor and $a\ge b$ its work is $a+b+R+T+\gamma$, with $B=b+1$, $K=a-b+1$, $R=a+4$, $T=B+8p$ and $\gamma=2B+2K(3B+1)+2b+3$ (Dot 0293).” — the formula
- `docs/design/DESIGN.md:1991` [proposed] — “For two operands of 100 digits that is 1,490. The construction is $3$ and the widths of quotient and remainder.” — worked figure and construction
- `docs/spec/evaluator/DIVMOD.md:9` [proposed] — “Let a=bits(n), b=bits(d), K=max(1,a−b+1), L=min(a,b), and p=bits(2(a+b+2)). Use R=3+K+L.” — and another result bound
- `docs/spec/evaluator/DIVMOD.md:13` [proposed] — “Use α=a+b, result R, workspace T=b+1+8p, and work schedule γ=8a(b+1)+2R. Quote w=α+R+T+γ.” — the spec page still has another schedule
- `docs/spec/RULES-EVALUATOR.md:431` [proposed] — “Under N15 use (A,R,T,W)=(a+b,Rq+Rr+3,0,Rq*b). Rq bounds the quotient, Rr the remainder and 3 the two-field row;” — a third, older price
- `docs/design/DESIGN.md:2060` [decided] — “For naturals $\mathtt{sub}(a, b) = \max(a - b, 0)$ and $\mathtt{divmod}(a, 0) = \langle 0, a \rangle$.” — the natural edges: stop at 0; divide by 0 gives (0,a)
- `docs/spec/evaluator/DIVMOD-ZERO.md:7` [proposed] — “For a natural dividend n and zero divisor, the result is (0,n). Select the zero field from the canonical zero fixed by the descriptor and the remainder field from the obtained dividend.” — page text: SOURCE/INFERENCE; quotient is the descriptor's canonical zero
- `docs/spec/RULES-EVALUATOR.md:1155` [proposed] — “Division by zero returns the immutable row Row(0,x), quotient first and remainder second; this ordinary row result introduces no sequence mutation or write entry.” — "row" here means a two-field tuple (labelled SOURCE)
- `docs/spec/RULES-EVALUATOR.md:1157` [proposed] — “In a sufficiently paid invocation, ordinary none, a wrapped option, a sequence holding 0 and x, reversed fields, an ordinary divide-by-zero failure or a zero-divisor-specific stop.” — for naturals a failure or stop on zero divisor is excluded
- `docs/spec/evaluator/DIVMOD-ZERO.md:15` [proposed] — “| Selection, tuple and argument widths | The obtained tags, the zero divisor classified by the identity route, and the validated widths a,b. | a+b+4 = (a+b)+3+0+1 | 3 |” — trial price of a zero divisor: a+b+4 work, 3 construction
- `docs/spec/RULES-EVALUATOR.md:1155` [proposed] — “PROPOSED Let a=ell(x). After wrong-kind classification, the zero branch uses (A,R,T,W)=(a+1,a+4,0,1)” — older price of a zero divisor: total 2a+6
- `docs/design/DESIGN.md:2060` [open] — “Open: what the division of an integer by zero gives. With $(0,\text{number})$, as for the naturals, a negative number would have a negative remainder. `[open]`” — integer division by zero is not decided
- `docs/design/DESIGN.md:2060` [proposed] — “Proposed: an answer of its own, undefined. `[proposed]`” — the only proposal on the table
- `docs/design/DESIGN.md:2832` [open] — “What invalid ranges does byte slicing recognize, given its specified `none` edge result? (§§15.8, 16.6) What does the division of an integer by zero give? (§16.6)” — listed among open questions
- `docs/design/DESIGN.md:1201` [decided] — “an exact division under a test that its divisor is not zero. Inside the branch the claim on the divisor is yes, and the division's manifest holds no effect.” — exact division with guard is a standing example
Also: `docs/design/DESIGN.md:2065` (`divmod(7, 0)` → `⟨0, 7⟩`), `:2081` (that tuple still pays header and slots); `docs/spec/GAPS-EVALUATOR.md:59-61`.
Outside:
- `docs/design/DECISIONS.md:950` [decided] — “Subtraction of naturals stops at 0. Dividing the natural n by 0 gives (0, n).” — register: first edge decision
- `docs/design/DECISIONS.md:930` [open] — “The record also says that division by zero gives (0, number), as for the naturals. The questions put to the owner did not say this for integers, and a negative number would then have a negative remainder. So for integers it is `[open]`.” — why the register treats it as open
- `docs/design/DECISIONS.md:928` [decided] — “which depends on both widths. The change is made before the page of that edition is frozen. `[decided]`” — the page must change before that edition freezes

## 6. Wrong kind and “no primitive fails”

- `docs/design/DESIGN.md:2060` [decided] — “**§16.6 Edges.** No primitive fails. `[decided]` In A-3, if an operand fails, its failure goes outward before the primitive’s event (§15.3). An uncaught failure ends the run. `[decided]`” — an integer primitive may not fail; failure is something else
- `docs/spec/RULES-EVALUATOR.md:445` [proposed] — “An ordinary wrong-argument primitive exception or a numeric zero replacing none; out of fuel remains the distinct resource outcome.” — no exception, no zero fallback
- `docs/design/DESIGN.md:2077` [decided] — “| A primitive given a value of the wrong kind | `none` | `[decided]`” — an integer handed to a natural primitive gives none if it is not a natural
- `docs/design/DESIGN.md:1986` [proposed] — “| Binary arithmetic on a wrong kind | sum of argument contributions plus $1$ | $0$, returning the admitted none |” — price of that none
- `docs/spec/evaluator/WRONG-KIND.md:3` [proposed] — “This paired descriptor prices only obtained naturals, obtained tuples and the built-in `option.none` for this dispatch.” — its kinds do not include a case
- `docs/spec/RULES-EVALUATOR.md:1311` [proposed] — “A paid wrong-kind primitive invocation returns ordinary none and makes no primitive contents/trail change.” — same answer in the rule file
- `docs/design/DESIGN.md:2052` [proposed] — “A program sees it only in the order of `members`; `compare` takes naturals only. `[proposed]`” — compare gives none on anything but naturals; integers need their own comparison
- `docs/design/DESIGN.md:2041` [proposed] — “Kinds rank natural $<$ bytes $<$ tuple $<$ case $<$ set $<$ sequence.” — no place for an integer in the order of kinds
- `docs/design/DESIGN.md:335` [proposed] — “The slice 1 bound admits the possible failure of a call no rule matches: slice 1 accepts such a program (§10.1)” — a run can end by a failure of a call, not of a primitive
- `docs/design/DESIGN.md:194` [decided] — “A run stops without returning in three ways: a failure nothing answers, a stop for a resource, running out of fuel.” — the three ways a run ends without a value
Outside:
- `docs/design/DECISIONS.md:950` [decided] — “No primitive fails. Subtraction of naturals stops at 0.” — register

## 7. What the shelf does today (all outside the two places)

- `docs/start/MODEL.md:61` no tag — “Whole numbers from 0, of any size; tuples; cases of a choice. There are no negative numbers, fractions, texts or truth values.” — start document: no negatives
- `docs/start/WRITE.md:87` no tag — “Subtraction stops at 0: 3 − 5 is 0. There are no negative numbers, fractions, texts, input during a run or imports.” — same
- `docs/start/MESSAGES.md:27` no tag — “| `unexpected byte at byte …` | No value begins like this: a minus sign, `true`, single quotes, or a comment. |” — a minus sign in a file is refused
- `examples/README.md:60` no tag — “a number may have a minus sign where its page allows it; `run.py` turns it into a pair or a case, because Loom itself has no negative numbers.” — the runner translates signs
- `examples/run.py:92` no tag — “return tag('zrow', 0, integer(x)) if integer(x) >= 0 else tag('zrow', 1, -x-1)” — exactly the two rows: case 0 holds n, case 1 holds -n-1 (program 12)
- `docs/start/RUN.md:79` no tag — “The numbers in the left sides, in the right sides and among the multipliers have a sign: `["case", "signed", 2, 0, "two"]` is 2, and with 1 in place of 0 it is −2. Zero is `["case", "signed", 2, 0, "zero"]`. Multiply fractions away first.” — sign-and-magnitude as a case "signed"; the encoding leaves room for a second zero
- `examples/run.py:74` no tag — “require(type(x) is int and abs(x).bit_length() <= 4096, 'expected bounded integer')” — the runner caps signed inputs at 4096 bits
- `examples/07-exact-difference/README.md:5` no tag — “`sub` alone gives 0 for 3 − 5, and nobody could tell this 0 from that of 5 − 5.” — the cost of having no negatives
- `examples/09-shortest-walk/README.md:5` no tag — “An edge [u, v, w] leads from u to v and costs w, which may be negative.” — negative costs are wanted by an example
- `docs/start/RECORD.md:37` no tag — “only a pool entry with the value 0 is always called `["canonical","natural-zero"]`.” — record name of zero

So there are three signed forms in use: a two-case choice `zrow` (program 12; same split as the decided two rows), a pair of naturals `(max(0,x), max(0,-x))` meaning a−b (`examples/run.py`, `pair_sign`, program 09; a difference pair, so a value has many such pairs), and sign-and-magnitude `signed` (`docs/start/RUN.md`, `no-solution.json`).

## Where two places differ

### A. Real differences

1. **Price of dividing naturals: the page is behind the decision.** DESIGN decides the count of Dot 0293; `evaluator/DIVMOD.md` has another schedule, and `RULES-EVALUATOR.md` a third. `0293` occurs nowhere under `docs/spec`.
- `docs/design/DESIGN.md:1991` [decided] — “The price of dividing naturals is the exact count of Dot 0293, which depends on both widths. `[decided]`” — decided price rule for naturals; none for integers
- `docs/design/DESIGN.md:1991` [proposed] — “For a positive divisor and $a\ge b$ its work is $a+b+R+T+\gamma$, with $B=b+1$, $K=a-b+1$, $R=a+4$, $T=B+8p$ and $\gamma=2B+2K(3B+1)+2b+3$ (Dot 0293).” — the formula
- `docs/spec/evaluator/DIVMOD.md:13` [proposed] — “Use α=a+b, result R, workspace T=b+1+8p, and work schedule γ=8a(b+1)+2R. Quote w=α+R+T+γ.” — the spec page still has another schedule
- `docs/spec/RULES-EVALUATOR.md:431` [proposed] — “Under N15 use (A,R,T,W)=(a+b,Rq+Rr+3,0,Rq*b). Rq bounds the quotient, Rr the remainder and 3 the two-field row;” — a third, older price
   For two operands of 100 digits (this note's arithmetic, p=9): DESIGN 1490; DIVMOD.md `w=200+104+173+81008=81485` (γ=8·100·101+208); RULES-EVALUATOR EV-011, total of A+R+T+W, 404. Construction agrees between DESIGN and DIVMOD.md (3 plus both widths). DESIGN's formula is stated for a≥b only; DIVMOD.md also prices a<b. The pages are labelled PROPOSED/trial and EV-011 DRAFT.

2. **Price of a zero divisor: two spec texts.** `a+b+4` with b=1 is `a+5`; the rule file gives `2a+6` (it reserves a digits for the copied dividend). `divmod(0,0)`: 6 against 8.
- `docs/spec/evaluator/DIVMOD-ZERO.md:15` [proposed] — “| Selection, tuple and argument widths | The obtained tags, the zero divisor classified by the identity route, and the validated widths a,b. | a+b+4 = (a+b)+3+0+1 | 3 |” — trial price of a zero divisor: a+b+4 work, 3 construction
- `docs/spec/RULES-EVALUATOR.md:1155` [proposed] — “PROPOSED Let a=ell(x). After wrong-kind classification, the zero branch uses (A,R,T,W)=(a+1,a+4,0,1)” — older price of a zero divisor: total 2a+6

3. **DECISIONS 930 against DESIGN §16.6 on integer division by zero.** Both say open. They record different things: DECISIONS says the owner's record *also says* (0, number) as for naturals, and why that was not taken for integers; it does not mention the proposal. DESIGN gives the remainder argument and a proposal, “undefined”; it does not say that the record says (0, number). The word “undefined” as an answer has no other support: no value of that name in either place.
- `docs/design/DECISIONS.md:930` [open] — “The record also says that division by zero gives (0, number), as for the naturals. The questions put to the owner did not say this for integers, and a negative number would then have a negative remainder. So for integers it is `[open]`.” — why the register treats it as open
- `docs/design/DESIGN.md:2060` [open] — “Open: what the division of an integer by zero gives. With $(0,\text{number})$, as for the naturals, a negative number would have a negative remainder. `[open]`” — integer division by zero is not decided
- `docs/design/DESIGN.md:2060` [proposed] — “Proposed: an answer of its own, undefined. `[proposed]`” — the only proposal on the table

4. **“Two rows of numbers” against “two rows of operations”.** The task's phrase “The operations are two rows, one for naturals and one for integers” is **not found** in DESIGN, `docs/spec` or DECISIONS. What is decided is about how a number is written: one row of numerals `0,1,2,…` and one `-1,-2,-3,…`. Nothing says there are two sets of operations. “Row” also means a price-table row (DESIGN §15) and, in `RULES-EVALUATOR.md`, a tuple (`Row(0,x)`).
- `docs/design/DESIGN.md:2060` [decided] — “An integer is written in one of two rows of numbers, one for $0,1,2,\ldots$ and one for $-1,-2,-3,\ldots$ The remainder of a division of integers is never negative. `[decided]`” — the only decided text on the form of an integer and on remainders
- `docs/design/DECISIONS.md:930` [decided] — “They are written as two rows of numbers, one for 0, 1, 2, ... and one for -1, -2, -3, ... The remainder of a division is never negative. `[decided]`” — the register's copy of the same decision
- `docs/spec/RULES-EVALUATOR.md:1155` [proposed] — “Division by zero returns the immutable row Row(0,x), quotient first and remainder second; this ordinary row result introduces no sequence mutation or write entry.” — "row" here means a two-field tuple (labelled SOURCE)
   What points towards separate operations is only indirect: the number primitives are “naturals”, compare takes naturals only, and `sub`/division by zero are stated “for naturals”.
- `docs/design/DESIGN.md:1858` no tag — “prim ::= add | sub | mul | divmod | compare | shift | bit operations -- naturals” — every number primitive is declared for naturals
- `docs/design/DESIGN.md:2052` [proposed] — “A program sees it only in the order of `members`; `compare` takes naturals only. `[proposed]`” — compare gives none on anything but naturals; integers need their own comparison
- `docs/design/DESIGN.md:2060` [decided] — “For naturals $\mathtt{sub}(a, b) = \max(a - b, 0)$ and $\mathtt{divmod}(a, 0) = \langle 0, a \rangle$.” — the natural edges: stop at 0; divide by 0 gives (0,a)

5. **Names of zero: a start page says more than the decision.** DECISIONS says only the quotient zero of a division by 0 is a standing constant; DESIGN says so for that zero and that a computed zero has no fixed name (silent on a zero of the pool). `docs/start/RECORD.md` gives a pool zero the fixed name `canonical natural-zero`; the spec pages speak of a “canonical” or “admitted” zero of the descriptor. These fit if the “standing zero” is that pool constant; “Only” in DECISIONS reads more narrowly.
- `docs/design/DECISIONS.md:927` [decided] — “A zero that a run computes is value k, like any other number. Only the zero in the result (0, n) of n divided by 0 is a standing constant with a fixed name. `[decided]`” — register copy of the naming rule
- `docs/design/DESIGN.md:1967` [decided] — “A zero that a run computes has no fixed name. It is value $k$, like any other number. When a natural $n$ is divided by 0, the quotient in the result $(0,n)$ is the standing zero, a constant with a fixed name. `[decided]`” — two zeros by name; one value. Integer 0 and -x in the second row must be settled against this
- `docs/spec/evaluator/B8-RECORDS.md:19` [proposed] — “the quote compares a bounded number of bits of the divisor's admitted identity encoding with the canonical zero identity that the descriptor fixes, which exists even when no zero node was admitted or built” — a zero divisor is found by identity, not by reading digits
- `docs/start/RECORD.md:37` no tag — “only a pool entry with the value 0 is always called `["canonical","natural-zero"]`.” — record name of zero

### B. Looked at, no real difference (or a gap, not a clash)

- **Width of zero.** 1 in every price rule. Encodings differ on purpose: no payload byte (P0) and empty storage (runtime), stated as distinct.
- `docs/spec/RULES-EVALUATOR.md:1890` [proposed] — “Zero has L=0 and N(0)=00. Refuse leading-zero payloads and escaped lengths below255.” — encoded zero has no payload byte
- `docs/spec/RUNTIME-C-INTERFACE.md:198` [proposed] — “Natural storage follows A/B's proposed 64-bit least-significant-first limbs, no high zero limb, empty magnitude for zero; semantic ell(0)=1 remains distinct.” — stored zero is empty, priced zero is one digit
- **What a wrong kind returns.** `none` everywhere, never a zero or a failure. The price differs by profile only: `RULES-EVALUATOR.md:1336` counts `parts(Bytes(ab cd))=3`, DESIGN §15.12 counts a tuple or built-in none as one and (decided) any other case as one. `WRONG-KIND.md` does not admit a case at all, `CASE.md:81` does. This matters if an integer is a case.
- `docs/design/DESIGN.md:2077` [decided] — “| A primitive given a value of the wrong kind | `none` | `[decided]`” — an integer handed to a natural primitive gives none if it is not a natural
- `docs/design/DESIGN.md:1979` [decided] — “A case other than the built-in none contributes one work unit wherever a step charges for that argument.” — if an integer is a case, its argument price is 1 however long the number
- `docs/spec/evaluator/WRONG-KIND.md:3` [proposed] — “This paired descriptor prices only obtained naturals, obtained tuples and the built-in `option.none` for this dispatch.” — its kinds do not include a case
- **Shifts on signed numbers.** Excluded only as limits of draft entries in `docs/spec`; DESIGN says nothing either way. No decision forbids or defines a shift of an integer.
- `docs/spec/GAPS-EVALUATOR.md:102` [proposed] — “No ordinary none fallback, cap, signed shift, rotation or complement is added.” — signed shift and complement left out of that draft
- `docs/spec/RULES-EVALUATOR.md:1752` [proposed] — “complement, signed shifts, rotations, a bit-length word or fixed host width” — same, as an exclusion of one entry
- **“Integers as meaning, words as holdings” (R-57)** against the two rows: R-57 is a report's judgment on meaning versus machine holding; §16.6 is on writing numbers. Compatible. Neither says whether an integer is a fifth basic kind, a case over naturals, or a library theory; the four-kinds decision has no integer.
- `docs/design/DECISIONS.md:660` no tag — “The 11-10 report favoured integers as the meaning and machine words as holdings because that better fits a mathematics-first language and removes a mode.” — R-57: a report's judgment, not an owner decision: integers as meaning, words as holdings
- `docs/design/DESIGN.md:2019` [decided] — “The project owner adopted four basic kinds now: an exact natural number, bytes, a tuple and a case. The set waits” — no integer kind among the four
- `docs/design/DESIGN.md:126` [decided] — “The integers, a mutable store, a logic, an instruction set and a file format are all theories. `[decided]`” — integers are a theory, not a kind of the evaluator by this sentence
- **ℤ in DESIGN lines 449–458** uses ℤ as a sort with `+`, `·`, `signed`, `−`, in invented syntax that has not run. It defines no operation and clashes with nothing.
- **Would “the run ends” fit “no primitive fails” as the answer to integer division by zero?** Not without changing a decided sentence or its reading: “An uncaught failure ends the run” is about failures, and a primitive has none. It could be reached outside the primitive (a test, then a call no rule matches, as example 07 does), or as a stop, which the texts keep for fuel and resources. For naturals the rule file also excludes a stop on a zero divisor. An “undefined” value would be a returned answer, so it fits; its kind, price, order and behaviour in later primitives are all unstated.
- `docs/design/DESIGN.md:2060` [decided] — “**§16.6 Edges.** No primitive fails. `[decided]` In A-3, if an operand fails, its failure goes outward before the primitive’s event (§15.3). An uncaught failure ends the run. `[decided]`” — an integer primitive may not fail; failure is something else
- `docs/design/DESIGN.md:335` [proposed] — “The slice 1 bound admits the possible failure of a call no rule matches: slice 1 accepts such a program (§10.1)” — a run can end by a failure of a call, not of a primitive
- `docs/design/DESIGN.md:194` [decided] — “A run stops without returning in three ways: a failure nothing answers, a stop for a resource, running out of fuel.” — the three ways a run ends without a value
- `docs/spec/RULES-EVALUATOR.md:1157` [proposed] — “In a sufficiently paid invocation, ordinary none, a wrapped option, a sequence holding 0 and x, reversed fields, an ordinary divide-by-zero failure or a zero-divisor-specific stop.” — for naturals a failure or stop on zero divisor is excluded
- `examples/07-exact-difference/README.md:5` no tag — “`sub` alone gives 0 for 3 − 5, and nobody could tell this 0 from that of 5 − 5.” — the cost of having no negatives

## Not found (searched in DESIGN and docs/spec)

- No price, construction row or argument part for an integer anywhere.
- No bytes, value tag, literal syntax or record spelling of an integer; no input form in a start document (they use their own cases or pairs).
- No integer add, subtract, multiply, divide, compare, shift or bitwise rule.
- No rule for the quotient's rounding with a negative dividend or divisor, and no upper bound on an integer remainder (only “never negative”).
- No place for integers in the order of kinds (§16.4); no conversion between naturals and integers.
- No statement in the words “one zero” or “canonical zero” for integers. The two rows give zero one place (inference: the second row starts at −1).
- No answer to integer division by zero; no value “undefined” defined.
- No statement on loop bounds, positions or lengths given a negative integer beyond “not a natural”.
- `S-CASES.json`, `CONTRACTS-ROW1.json` and `evaluator/B21-COVERAGE-REGISTER.md`: nothing on integers or negative numbers (hits are “negative control”, “nonnegative cost”).
- The B21 register and the coverage files were searched by pattern, not read through. This is a pattern search plus reading of the hit lines, not a full reading of every page.
