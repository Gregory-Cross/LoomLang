# The choices, worked out

**PROPOSED.** [PAGE.md](PAGE.md) is written for the first answer to each. Words as there. Runs: [programs.tsv](model/programs.tsv), [guards.txt](model/guards.txt), start documents in [model/starts](model/starts) (SOURCE for all prices of programs below).

## 1. One kind of number, or two

| | **One kind** | **Two kinds** |
|---|---|---|
| Values | the numbers of today go on below 0. 5 is 5 | a new kind beside the numbers of today, here called *naturals*. The natural 5 and the integer +5 are two values, and `compare` of them gives none |
| How it is written | pool: `-5` or `["negative",w,s]`. Text: `-5` | pool: `["integer",mark,w,s]`, also for +5. Text: always with a sign, `+5`, `-5`, `+0`. A whole result `+5` has to be a JSON text, since a JSON number can't have a plus |
| Operations | those of today, and `minus` | those of today take two integers too, and then `sub` is the true difference, so `minus` isn't needed. One of each kind: none. A shift takes its amount as a natural. New: `int` (natural to integer) and `nat` (integer to natural, none below 0) |
| `length`, `get`, tuples | the index is a number like any other; below 0 it finds nothing | the length is a natural, the index must be one. Sums with either need `int` or `nat` |
| Prices | PAGE, section 3 | the same formulas. `int` and `nat` copy the digits: [3a+4p, a] with p = bits(2(a+2)), so 25, 332 and 3,044 of work for 3, 100 and 1,000 digits. A refused conversion [h+1, 0] |
| Names | one zero | two: +0 needs a fixed name of its own for ⟨+0, x⟩ |
| **Programs of editions 1 to 4** | unchanged under their own profile. Under the new one the same results and prices (PAGE, section 5) | the same: no integer arises unless one is written |
| **Records of editions 1 to 4** | not touched. Under the new profile only the profile's name differs | the same |
| New records | two new words (`negative`, `row-mark`), one member renamed | a third kind in every place where a value's kind stands, two new operations, a second fixed zero |

**In Lean** (SOURCE for the counts: the Lean text of edition 4, patch 7. NOT RUN: Lean isn't on this machine, so nothing here was compiled. What I say of Lean's library is from memory).
- *One kind:* the constructor `nat (n : Nat)` of `Value` becomes `num (z : Int)`. `.nat` stands in 206 places in 17 files, and the 271 theorems are proved again, most by the same steps. Lean's `Int` is made of just the two rows: `ofNat n` and `negSucc n`, which is −1−n. So width, turning over and marks are definitions by two cases. One new theorem carries the old ones over: a run whose numbers are all ≥ 0 stays so (PAGE, section 5). In a user's proof a number that counts something needs the hypothesis 0 ≤ n, and an induction on it goes over `Int.toNat`.
- *Two kinds:* `Value` gets one constructor more, `int (z : Int)`. Old statements stay; every definition by cases gets a case, and proofs by cases with it. In a user's proof induction on naturals stays easy, and each `int(...)` leaves a cast ↑n in the formulas.
- The steps of a division and a product must be proved for the marks in both, about as much as [STEPS.md](STEPS.md) adds.

**Two small programs**

| | One kind | Two kinds |
|---|---|---|
| **The mean of a list:** `divmod(sum(t), length(t))`, for 3, −4, −6 | −3, for [401,36] | **none**, without a message, for [338,29]. With `divmod(sum(t), int(length(t)))`: −3, for [423,38] |
| **A power by counting down:** xⁿ is 1 if n = 0, else x·x^(n−1), for 2^(−2) by mistake | **2, a wrong number**, if one counts by `sub`, since −2 becomes 0. With `minus` it counts down until the allowance is spent, here 999,948. With a branch "less than 0: none": none for [37,2], and 2⁵ costs 667 in place of 662 | none at once, for [17,0]: the −2 is an integer and the 0 a natural |

*Which way back is easier?* From two to one later: what gave none gets an answer. From one to two later: working programs stop working. That speaks for two. *Which is dearer until then?* Every program that mixes a count with a signed number needs conversions, and all conversions stay in all those programs. **Lean: one.**

## 2. x divided by 0

Today, for numbers ≥ 0, it is ⟨0, x⟩ (decided for edition 4). With *one* kind of number 7 has only one division, so an answer other than ⟨0, x⟩ changes it for 7 too under the new profile: **18 of the 631 runs of edition 4's test set would end otherwise or pay otherwise** ([replay.txt](model/replay.txt)). "⟨0, x⟩ for x ≥ 0 and something else below 0" would be a third rule that nobody can remember. With two kinds the integers can have their own rule.

| | **⟨0, x⟩** | **"undefined"** | **A stop** |
|---|---|---|---|
| What it is | the tuple of 0 and x itself | a value `undefined.0(⟨⟩)`, of a new built-in choice with one case, with a fixed name | the run ends at the division |
| Price | [a+5, 3], since b = 1: E4's a+b+4 | [a+2, 0], as for a wrong kind | [a+2, 0] is paid, then the run ends |
| What operations do with it | they take it apart as any tuple | it must be **handed on**: every operation, `length` and `get` with it as an operand gives undefined, at the price of a wrong kind, and a `case_of` of another choice gives undefined in place of none. Inside a tuple it is a part like others. If it isn't handed on, `get(undefined, 0)` is none, and one step later nobody can tell it from none | nothing: no value comes back |
| How a program asks for it | compares y with 0 | the same, or a `case_of` on the choice `undefined` | compares y with 0 before |
| Record | as today | a row `….undefined` for each operation; the name `["builtin","undefined"]`; a program that declares a choice `undefined` itself is refused | a new ending `{"stop":{"cause":"division by zero","site":…}}`, and lines that end the open parts, as at a refusal |
| Decided lines it departs from | "the remainder is never negative" needs the words "for y ≠ 0" | ⟨0, x⟩ for 7, with one kind | the same, and "No primitive fails" (DESIGN §16.6) |
| In Lean | x = yq + r holds for all y without a condition. Lean's own ÷ and % on `Int` give 0 and x too | the result is a pair or not; each theorem on a quotient needs y ≠ 0 or a case more | "each run with enough allowance has a result" gets the condition that no divisor is 0 |

**The five programs.** None of them tests its divisor, except Euclid, which has to.

| Program and input | ⟨0, x⟩ | undefined, handed on | undefined, not handed on | a stop |
|---|---|---|---|---|
| P1 Bézout, 240 and −46 | ⟨2, −9, −47⟩ | the same | the same | the same |
| P1, −7 and 0 | ⟨7, −1, 0⟩ | the same | the same | the same |
| P2 2x+3y = 1, x−y = 3 | ⟨2, −1⟩ | the same | the same | the same |
| P2 x+2y = 3, 2x+4y = 6: many solutions | **⟨0, 0⟩, false** | undefined | **none, which here says "no whole solution": false** | stop |
| P2 x+2y = 3, 2x+4y = 7: no solution | none, right | undefined | none, right | stop |
| P3 whole roots of x³−2x²−5x+6 in −6..6 | 3, 1, −2, right | **undefined: right program spoilt** by the candidate 0 | none, spoilt | stop, spoilt |
| P3 of x²−x in −2..2 | 1, 0, right: 0 divides 0 | undefined, spoilt | none, spoilt | stop, spoilt |
| P4 x ≡ 2 mod 3, x ≡ −2 mod 5 | 8 | the same | the same | the same |
| P4 x ≡ 2 mod 3, x ≡ 8 mod 0, so x = 8 | 8, right | undefined, spoilt | none, spoilt | stop, spoilt |
| P5 mean of 3, −4, −6 | −3 | the same | the same | the same |
| P5 mean of the empty list | **0, false** | undefined | none, "no mean", right | stop |

**Which mistake does each let through unnoticed?**
- **⟨0, x⟩:** a quotient without a test. In P2 even checking both remainders doesn't help: both numerators are 0. One test of the determinant mends it, for [26,2].
- **Undefined, handed on:** no false number. But a right program with a harmless 0 ends without its answer, and one looks for the place backwards from the end: the value doesn't say where it arose. The test in P3 costs [317,23] over 13 candidates.
- **Undefined, not handed on:** it passes for any other none.
- **A stop:** no false number, and it names the place. But all that the run had found is lost.
- All four: a division that isn't reached, or whose result nobody uses.

In short: questions about *divisibility and remainders* want ⟨0, x⟩, questions about *quotients* want one of the others. **Lean: ⟨0, x⟩**, because it changes no old program, spoils no right one, and its mistake can be found by reading: a quotient whose divisor nobody compared with 0.

## 3. `sub`

- **It stays:** sub(3, 5) = 0, and `minus(3, 5)` = −2. No old program changes. Who writes `sub` and means the difference gets 0 without a warning.
- **It becomes the difference:** one name less. But results can now be as long as y, so `sub` needs more room: its price and its possible constructions change also for 5 − 3. In edition 4's set one of 631 runs gets another result, and each run with a `sub` pays 1 more or, where y is longer than x, more than that. A program copied from an older edition can change its result silently.

**Lean: it stays.**

## 4. How −8 is kept

- **By its place in the row −1, −2, …:** −8 is number 7 there, three digits. A second zero can't be written at all. A sum costs the same with all marks, and a division of a number below 0 too.
- **As a sign and 8:** four digits, those that one reads. −0 has to be forbidden. −x always costs what x costs. A division of a number below 0 needs one sweep more over the quotient, since it depends on whether the remainder is 0 (INFERENCE, no steps written out).

58 of the 180 questions get another price. No result changes. "Written in two rows of numbers, one for 0, 1, 2, … and one for −1, −2, −3, …" (decided) fits the first better, but doesn't rule out the second. **Lean: the place.**

## 5. Digits and shifts below 0

- **They work,** by endless digits 1 in front: −1 `and` 6 = 6. shr(−7, 1) = ⌊−7/2⌋ = −4. An amount below 0 turns the shift round.
- **They give none** below 0, at the price of a wrong kind. 44 of the 180 answers change. Adding them later gives answers where there was none.
- Between the two: only the amount below 0 gives none. Then a wrong sign in an amount shows. Without it, `shl(5, -1)` is 2.

The decided sentence "a shift right by more than the length gives 0" needs the words "for numbers from 0 on"; below 0 it gives −1. **Lean: they work.** If the owner wants less to begin with, this is the part to leave out.
