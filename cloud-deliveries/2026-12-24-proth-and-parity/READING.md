# The programs as something to read, and program 13

## A (program 16)

- **A definition that could go: `mul`.** Nothing calls it (carried over from the helpers of 0593). Removed in the shelf's program and in the proofs; every proved price and every run price is unchanged. 11 definitions, 225 sites.
- `pow` only calls `powbin` with 1; `powbin` has arms that can't be reached (the order 0 of a comparison with 0, and the arms 0 and 1 of `(e and 1)` against 0 do the same). Left: the helpers are those of program 08 on edition 4, proved there, and the program's price is proved as it is. A shorter `powbin` would need its price proof again (PROPOSED, not worth it now).
- `check` tests `eq(x[i], x[i])` to see that a field is a number. Odd to read, right in effect (a non-number gives 0, proved). Left.
- Names: fine; the Lean names `prothYes` → `prothRun`, like `primeRun` of 08.
- **Inputs a user would get wrong:** k even (17 = 2·2^3 + 1 gets 0); a prime not of the form (7, 11); a = 2 when n ≡ ±1 mod 8 (2 is then a square). The page says all three, `find.py` makes the input from k and e.

## B (program 17)

- No definition could go without a new proof. `le(0, x)` three times in `main` reads as "0 ≤ x", which is always true; it is there to turn a non-number into none early. Without it a non-number still gives none later (INFERENCE), but `main_sound` was proved through these tests: PROPOSED, with the price of a new frame proof.
- **Names that mislead:** `linear.0` is a yes, `truth.0` a no; the page says it first. In Lean, `Rows596`, `packed_run_sound`, `admitted596` named a ticket and a phase of the work; now `ShelfRows`, `rowsRun`, `program_admitted`. The helpers `tr` and `ask` stood in the namespace `LoomE4` of the whole folder; now in `LoomE4.ShelfRows`.
- **Inputs a user would get wrong:** the right side on the wrong digit (3 instead of 11 for x0 + x1 = 1 with n = 3) is a valid row of another equation, and nothing can notice; the order of the bits (x0 is the lowest); w of kind 1 choosing rows, not unknowns. The page gives a worked row, says what a misplaced right side means, and `find.py` takes n and the rows.
- The answers to malformed input differ: a row, kind or w out of range gives `truth.0(⟨⟩)`, a non-number `option.0(⟨⟩)` (SOURCE, tried). The page says so.

## The pages

[shelf/01-program-16.patch](shelf/01-program-16.patch) and [shelf/02-program-17.patch](shelf/02-program-17.patch). A fresh subagent that knew nothing of Loom read both pages and nothing else, and answered from them alone (SOURCE, its report in this session): the meaning of each answer right; inputs for 41, 13 and two systems of its own, all right, with every number worked out; 7 and 2 rejected and why; "0 for 97 doesn't mean composite". It named about twenty unclear sentences and unexplained claims. Mended: the proof of Proth's theorem (where −1 and Fermat come in, why k < 2^e is needed, that k odd isn't), "only primes of this form", why half of all a work, `find.py` now from a = 2, the limit of `run.py` as a number, "added up" as xor, what v is in the fold, the argument order of `find.py`, W and C named, what each rejection means. Left: words of Loom that its other pages define (allowance, construction, edition 4). Nobody new has read the mended pages.

Each page is now about 30 lines, 480 and 530 words, one screen at the shelf's width; the other pages of the shelf have about 250. What made them longer is what the reader asked for: why the yes is right.

## Program 13's cheaper count of ones (question 8)

0596 measured a count of ones by SWAR (adding neighbouring groups of bits with masks) in a packed program 13 on edition 4 (SOURCE, its TABLE.md, not run here): against its packed scan it loses at 4 to 32 bits and wins from 64 (483,162 against 1,675,751 work at 256); against the tuple program on edition 4 it pays 0.6 to 0.77 of the work but more construction.

**Lean: no change of program 13 on edition 4 now.**
- Cost: program 13 on edition 4 is already proved, in the series of proofs-joined (`e4/03-program-13`, eight files under `Shelf4/Code`, with `same_yes` against edition 3). A SWAR program would need that proof again, plus a proof that the masks, made at run time for any width, count right: 0596 has only 8,191 finite cases. Several hundred lines. The page, the answers and the comparison with edition 3 change too.
- Gain: none on the shelf, whose inputs for 13 have 3 bits a word, where SWAR is dearer (9,720 against 5,902 work at 4 bits). Two programs 13 that answer alike but cost differently, one per edition, would also have to be explained.
- Revisit when an example of the shelf needs codes of 64 bits or more, or when a proved count of ones exists for another program (B's fold could use the same, but B needs parity only, which folding gives more cheaply).
