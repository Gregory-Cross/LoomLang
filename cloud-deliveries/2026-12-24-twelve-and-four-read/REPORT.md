# Program 12, edition 4's proofs, the cost limit: read

- **A, program 12: PASS WITH NITS.** A yes of either kind means irreducible over the rationals, for every input, schedule and allowance.
- **B, edition 4's folder: PASS WITH NITS.** The programs are those of the files; the statement on primes is word for word edition 3's.
- **C, the cost limit: PASS WITH NITS.** The theorem says that the run really ends with its own answer. As delivered it can't be built: two of its files are missing.

**What can go in now: A**, after the eleven patches of way A. **B and C wait for edition 4's freeze.** Order and commands: [INSTALL.md](INSTALL.md).

**Still open**
1. **Owner:** yes or no to the two sentences in `public/`.
2. **A reader for my own lines:** `Proved.lean` of A (269 lines), `Answer.lean` of C, the mended checks and pages. A fresh reader checked the pages before my last mends, not after.
3. If the freeze changes a rule or a price of edition 4, B and C must be fitted again.
4. NOT RUN: Windows; an evaluator on the edition 4 programs.

Written 2026-12-24T11:52:31Z. SOURCE, run here with Lean 4.34.0, unless marked.

## 1. Expected and found

[01-expected.md](01-expected.md) was pushed before I opened a proof; [02-compared.md](02-compared.md) compares. No theorem that I count as main was missing.

- **A.** The word `IrreducibleQ` alone would have called 5 and 0 irreducible. The theorem was right all the same, because it also says that the list has two places or more and ends in 1. Now the definition says it as a mathematician would, over real rational numbers: not a constant, and in every product one factor is a constant. Leading coefficients other than 1 and zeros at the end are covered, with examples.
- **B.** Pell is stronger than in edition 3: it holds for every input.
- **C.** The theorem didn't say *which* answer the run ends with. Added: with the formula's allowance the yes comes exactly for right certificates. It holds without a schedule, for every input that the edition lets in. I recomputed the page's table: all 14 lines agree.

## 2. Can a definition be emptied unseen?

Every try below builds, with all proofs mended ([A](logs/attacks-a.txt), [B and C](logs/attacks-bc.txt)).

| | Unnoticed as delivered | Unnoticed now |
|---|---|---|
| A | 4 of 5 | 0 of 6 |
| B | 3 of 4 | 0 of 4 |
| C | came without a check | 0 of 4 |

- "As delivered" leaves out the byte pins of A and B. Those notice any change, a comment too, but say nothing about meaning, and they already fail on this base. I replaced them with statements about what each word means.
- **B's check compared one program with the file while the theorems could speak of another.** Mended.
- **The check of the base folder had a gap too:** a proof file could make Lean skip the check's examples. Mended in A's patch 07, for all eight programs.

## 3. The kernel's word

Both folders, from nothing, one thread: only the three axioms, no `sorry`, `leanchecker` passed on 54 files each. Each took 5 min 9 s, with other checks beside it ([A](logs/fresh-a.txt), [B and C](logs/fresh-bc.txt)). Planted faults noticed: 46 of 46 ([A](logs/faults-a.txt)), 18 of 18 ([B and C](logs/faults-bc.txt)). Every commit builds without a warning, with modules kept from earlier builds ([log](logs/each-commit.txt)).

## 4. The pages

- **A:** the delivered sentence was true. Mine is shorter and stands where the answer is explained.
- **B:** true, but written for insiders; rewritten.
- **C:** "It is enough" was true. The instructions for counting are now shorter, and a fresh reader got the allowance right from them for the nested case 11 (20409 / 1464).

## 5. Size

| Lean text, bytes | Delivered | Now |
|---|---|---|
| A | 352,157 | 346,990, with 15,782 new |
| B | 188,855 | 179,045 |
| C | 209,714, without the 2 missing files | 178,059 |

- **Not done: leaving out the printed program of 12.** It is 119 KB, 34% of A. Lean could read `program.json` itself; that would save about a third. The cost to a reader: the program of the theorem could no longer be read in the repository, and the comparison with the file would be one reader compared with itself. PROPOSED: keep it.
- Shorter names for its places would save about 10%.
- INFERENCE: the arithmetic of polynomials stands three times in A (whole numbers twice, modulo p once). One version would save less than a third, for much work.

## 6. What I left out

- A: its script and byte pins, and about 500 lines that no theorem needs.
- B: its byte pins, own runner, measured cases, the proposal for `run.py`, and two more Pell prices.
- C: the exact prices of 06 and 07 on edition 4 (their programs are in no file of the repository), and the logs.
- The patches of A don't apply with `git apply` as delivered; mine do.

Lessons: a check must compare the program that the theorem names, not one that merely has the expected name.
New ideas: PROPOSED · give edition 3's program 08 the same kind of cost formula (reference/lean/E3-shelf); state the theorem on program 10 in E3-shelf for every input too, since the proof now stands in E4-shelf.
