# Integers for a later edition

| Part | Verdict |
|---|---|
| **Design** ([PAGE.md](PAGE.md)) | **Complete, PROPOSED.** The naturals stay, and −1, −2, … come besides as one new kind. One zero in the whole language, no conversions, the sign is free. Seven operations: `iadd`, `isub`, `imul`, `idivmod`, `icompare`, `ineg`, `iabs` |
| **Evaluator** ([patch](patches/11-integers.patch)) | **Works, on Linux.** It agrees with a second evaluator, written from the page alone, in 104,940 runs of 10,000 drawn programs: **0 different** |
| **Older tests** | Same bytes as before: 13 suites, the full sets of editions 3 and 4 |
| **Lean** | Quotient and remainder are right for all four combinations of signs, and unique. The digit schedule is right too |
| **What it is worth** | **Less than expected.** Programs get much shorter, but save little work (part 4) |
| **Windows, compiled programs** | **NOT RUN.** The compiler has a list of places only: about 1,700 to 2,900 lines |

## Still open: questions to the owner

1. **What does −7 divided by 0 give?** An answer of its own that says "undefined" (our lean), the pair of 0 and −7, or does the run end? The pair would have a negative remainder, which you ruled out. An ending would break "no primitive fails", also decided. [More](4-DIVISION-BY-ZERO.md)
2. **What did you decide about "two rows"?** Our task says: two rows of *operations*, one for naturals and one for integers. The repository records two rows of *numbers*, one for 0, 1, 2, … and one for −1, −2, −3, … (`docs/design/DECISIONS.md:930`). The design fits both, so nothing waits for this.
3. **May there be a fifth kind of value?** You adopted four: natural, bytes, tuple, case (`docs/design/DESIGN.md:2019`). Negative numbers need one more.
4. **Do integers belong in the language at all, now?** Without them a program can write −5 as a case around 5. Our lean is yes: programs and proofs about them get simpler, and the work saved is a small extra. But nothing presses.

## 1. The design

- **Form.** −5 is `["negative",5]` in a start and `-5` in a record. Its width is that of 5. The other design, integers as a kind apart, is worked out in [2-FORMS.md](2-FORMS.md). It has a second zero, and each length or index would need a paid conversion.
- **Prices** come from counted steps on digits. Sum and product cost what they cost for naturals. A difference takes 2m steps, for m digits of the longer number: one upward pass keeps both differences, since nobody knows yet which number is larger. A division with a negative dividend takes one step more than the natural one, one result cell more in reserve and two more fields.
- **Weak point:** `sub` written for `isub` goes unnoticed as long as no operand is negative.
- **Bitwise on negatives:** none. The low digits and a shift of a negative number go by −1−x, for 5,085 work where a division takes 102,068. [More](5-BITWISE.md)

## 2. Evaluator and comparison

SOURCE: own runs, Linux, OCaml 4.14.1.

| What | Runs | Different |
|---|---:|---:|
| 10,000 drawn programs: with ample grant, at the price, one below on each axis, cut in the middle, stops from outside | 104,940 | 0 |
| every operation on all operands from −7 to 7 and some up to 40, in the same way | 31,021 | 0 |
| the programs of part 4 | 30 | 0 |
| 26 documents to refuse or to accept, two observers | 52 | 0 |
| edition 4's set, plain, renamed, probe image | 3 × 1,104 | 0 |
| edition 3's set, plain, renamed, probe image | 3 × 868 | 0 |

- All rows were reached paid, refused and stopped ([counts](results/drawn.txt)).
- **20 planted faults, all noticed.** Two were missed by 120 drawn programs and seen only by the grid; that is why there is a grid. A third needs 120 programs; 60 don't show it.
- The second evaluator had the pages and an evaluator for edition 4 that an earlier reader wrote from edition 4's page. So its old part isn't new. Its integer part comes from our page alone, and it agreed at the first try.
- Under `linked-exact` fifteen starts of part 4 first seemed to differ. They select a site without a price, and the second evaluator says that it doesn't check this. With another selection they agree.

## 3. The page and its questions

Its author had 20 [questions](second/QUESTIONS.md). One was a must: a sentence on which widths a product can have was wrong. No rule, price or record depended on it. All but the smallest are answered in the second text of the page. **Nobody has read this second text blind.**

## 4. Three programs

Work and size without integers, in relation to with integers. Without them, −5 is written as a case around 5.

| Program | More work without | More sites without |
|---|---|---|
| extended Euclid | 16 to 44 % on small numbers, 3 to 4 % on long ones | 73 % |
| determinant by exact elimination | 0 to 8 % | 37 % |
| shortest walks, negative costs | 0 to 11 % | 15 % |
| the checker of example 09, which uses pairs | 20 to 36 % | 8 % |

INFERENCE: products and divisions cost the same either way and outgrow the rest. What integers save is the comparison before a subtraction. Part of Euclid's gain comes from "undefined", which a rule finds for free, and not from the sign. [All prices](programs/README.md)

## 5. Lean

Built again here from nothing in 9 seconds: no `sorry`, no axiom added. Proved besides the main theorem: one zero; no pair can keep the promise for y = 0; with "undefined" the theorem needs no condition; the reserved result cells suffice. **Not proved:** that the reserved fields suffice, the price as a whole, the multiplication schedule, and any link to the evaluator's code. [More](lean/README.md)

## 6. Compiler

[7-COMPILER.md](7-COMPILER.md), by reading only. The greatest risk is the division of a negative number: new arithmetic on words, and a fourth range of digits in an array with room for three. The most hidden one: three printers would show a negative as a natural, a case or `⟨⟩`, already in *old* operations.

## NOT RUN

- Windows, the pinned toolchain, the source gate. The new code has no guard marks, so the gate will show more open rows.
- `run.py` still names the images of the old evaluator. Their new digests can only be made on Windows.
- Lack of storage, and the limit of 8,000,000 digits on an integer result.
- The checker of example 09 with cases in place of pairs.
- A descriptor for the profile. The trial has none.

Lessons: a random draw misses faults that sit at one pair of small numbers, so put a complete grid of small operands beside it; and measure the programs before praising a feature, since here the gain was in length and not in work.
New ideas: (1) let the compiler's own arithmetic be tested against big integers directly, which nothing does today for edition 4 either (compiler tests); (2) a warning when the result of an integer operation goes into `sub` (checker of programs); (3) `checks/repin.py` moves digests and byte offsets after any change of the evaluator's source (evaluator tools); (4) offer the case around a natural as a ready-made library for signs, whatever is decided about integers (examples).
