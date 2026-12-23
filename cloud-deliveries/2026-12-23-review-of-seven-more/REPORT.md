# Seven results reviewed

Written 2026-12-23T12:17:06Z, after everything else was pushed. Base: 3208040f034c5e68302cc7f29de4a9c4fd25dd5a.

**All seven: PASS WITH NITS. None has to go back.** We got no false claim accepted by a real program and found no price bound that was too low. The faults are in pages, in one proof sentence and, above all, in the tests: the authors' inputs would not notice if many of the checks were lost.

| Result | Rely on it for | Correct first | Patch |
|---|---|---|---|
| **0359** drawn flat | `planar.0`: the graph can be drawn flat. `planar.1`, `planar.2`: it can't (a subdivided K5 or K3,3 inside). Prices exact | Nothing in the program. Add 39 test inputs | [patch](0359/0359-tests-and-text.patch) |
| **0360** polynomials | Every positive answer, for integer polynomials with leading coefficient 1. A refusal says nothing | **The page's main example.** It says one prime isn't enough, but 7 alone is. Add 34 test inputs | [patch](0360/corrections.patch), [inputs](0360/added-inputs.json) |
| **0361** library of numbers | All 24 public definitions, and `extract.py` as a copier | **The page's advice to copy by hand.** It can change numbers without a warning. Add 26 test inputs | [tool](0361/0001-extract-into.patch), [page](0361/0002-page.patch), [inputs](0361/scripts/proposed.py) |
| **0362** price bound | Upper limits on work, construction, paid events and result width, for one document that the evaluator admits | **The first page.** It says "conditional" but not on what | [patch](0362/first-page.patch) |
| **0363** codes | `code.0`, `code.2`, `code.4`: the minimum distance is exactly d. `code.1`: it is smaller than d. No answer states the dimension | **One false proof sentence**, before anyone reuses `strong` alone. Add 52 test inputs | [erratum](0363/corrections.patch), [inputs](0363/ADDED-TESTS.json) |
| **0364** neighbours | A fair page: no sentence found false | Two omissions, on Ethereum and CakeML. A shorter page is ready | [patch](0364/0364-corrections.patch), [short page](0364/NEIGHBOURS-SHORT.md) |
| **0366** words as names | "No collision" for six kinds of name in one program shape | Say so in the headline. Install our 58 starts, not its 2,661 | [headline](0366/report-headline.patch), [suite](0366/suite-a3b-names.patch) |

## Still open

Decisions for the owner:
1. **Install the 58 starts of 0366?** We recommend yes: 48 as suite `a3b-names` in `reference/ocaml/`, and 10 refusals beside E3's `byte-cases.json`.
2. **Publish the neighbours page?** First someone must open the two papers that the patch links anew (RAML 2017, CakeML 2020). We saw only search excerpts of them.
3. **Two sentences for PROGRAM-INPUT.md** (PROPOSED). One record can show the same binder text for two different binders. And a batch or start name of 200,000 bytes can't be purchased here, because the key is a command argument.

Not settled by this review:
- 0362 has no formal proof that the two kernels match the edition. We read them against it and tested them.
- Everything ran on a Linux build of the reference evaluator. Windows, the installed evaluator and compiled programs: NOT RUN.
- The patches change files that the authors' OUTPUT_BINDINGS.json binds, except in 0363, whose patch adds a file. AGENTS.md says a delivered folder is never edited, so apply them in an `-R1` folder with new bindings.

## 0359 · Can a graph be drawn flat?

- **Attack.** All values of the certificate were tried for small graphs, in the boxes stated in the review: evidence wholly free up to 3 vertices and 1 edge, drawings with true row lengths up to 4 vertices and 2 edges, and K5/K3,3 evidence on 11 graphs. Accepted certificates equal our own count. Another 290,640 forged drawings of graphs that can't be drawn flat were all refused.
- **Honest certificates** were accepted for all 33,868 simple graphs with up to 6 vertices.
- **Tests (medium).** The author's 310 inputs miss the loss of 87 of 98 checks, and 3 changes of a branch. Of these 90 changes, 23 let a false claim through, 29 let bad evidence or a malformed input through, and 38 change nothing. Example: without one check on root labels, K3,3 plus two isolated vertices passes as flat. The 39 new inputs notice all 52 that matter.
- **An open item closed.** With 10,000,000 work, the largest path has 1,672 vertices and the largest cycle 1,701. This holds for the author's certificate families and uses the author's proved ceilings.
- **Limits.** The boxes were partly capped, and larger graphs were only drawn at random. [Review](0359/REVIEW.md)

## 0360 · Polynomials that do not factor

- **Attack.** All polynomials of degree up to 4 with coefficients from −2 to 2, with 234,476 certificates in stated ranges, and 243,252 random runs up to degree 6. No false claim was accepted.
- **Page (medium).** 1+5x²+3x³+x⁴ is shown as needing two primes, but it doesn't factor modulo 7, which the checker accepts. The patch uses 1−7x²+3x³+x⁴ instead: no single prime settles it, because its discriminant is 183².
- **Tests (medium).** The author's inputs miss the loss of 29 of 92 checks. Three of these let a false claim through, for example x = (x)(1) as a factorization. The 34 new inputs notice 28; the last check is redundant.
- **Price (low).** The exact figures are right. The proof of the bound forgets the width of the prime, and the bound is some 10^195 times the real work, so it can't be used to choose a grant.
- **Limits.** For 3 at degree 4, and for 5 and 7, not every wrong factor list was tried. [Review](0360/REVIEW.md)

## 0361 · One library of numbers

- **Comparisons.** 14,290 calls (11,037 distinct) against our own arithmetic, with zeros, signs, unreduced fractions and numbers up to 1,000 bits: 0 wrong. A further 2,586 calls ran on the evaluator itself: 0 wrong.
- **Copying by hand (high for users).** The library brings private names without a prefix. A user who keeps their own `diff(x,y) = zrow.0(x−y)` gets `zrow.0(0)`, which is 0, from `sub(2,5)`. Right is `zrow.1(2)`, which is −3. The patch adds `--into`, which refuses such a clash.
- **Testing for refusal (medium).** Answers come in three shapes. The obvious test turns a good answer of `frac_gcdpublic` or `add` into a refusal. The patch adds a table.
- **`extract.py`** gave the same result for 400 random selections, whatever the order.
- **Input that isn't allowed.** Only `div(a,0) = (0,a)` looks like a right answer, and the page says so. The three checkers answer 0 both for "false" and for "malformed".
- **Tests (medium).** 17 lost checks go unnoticed. The 26 new inputs notice them. The older 0332 inputs aren't in the folder, so some of these may be covered there.
- **Price (low).** The bound for `fromnat` alone has about 10^273 digits. The patch gives measured work instead.
- **A program from the page alone** worked at the first run, though its writer had to guess the number of arguments. [Review](0361/REVIEW.md)

## 0362 · The price bound

This result has the most weight, so it was attacked hardest.

- **Proof.** Every form of the edition was read against the proof and both kernels, rules and jumps too. No false line and no missing form. The [review](0362/REVIEW.md) has the table.
- **Bounds.** 6,700 programs of our own, 941,542 inputs tried in our model, 41,918 runs on the evaluator. No bound was broken. For 4,575 of the 5,000 main programs, some input reaches the upper limit on work exactly, so the test is sharp.
- **Would we have noticed?** 66 of 67 planted faults were caught, among them all 41 wrong prices. The one missed is harmless.
- **False certificates.** None was accepted.
- **What is assumed.** Whoever uses a bound must know that:
  1. the evaluator admits exactly these bytes. Both checkers also answer CONDITIONAL for some documents that it refuses, such as one with an unused site;
  2. the run follows the edition without a storage, transport or internal fault. Nothing is claimed for compiled programs;
  3. the prices in the kernels are those of the edition, which is read and tested but not proved.
- **Is this said clearly on the first page? No.** The patch puts it below all three titles.
- **One document only.** A certificate covers one input's shape and widths. It can't say "for all inputs up to 8 bits".
- **PROPOSED.** Let the command use `dual.py`, which refused every such document we tried except those with string escapes, and let it print the bounds.

## 0363 · Codes that correct errors

- **Attack.** 228,536,138 runs over stated boxes of small codes, and 1,054,839 inputs with wrong kinds or shapes. No false claim was accepted and no honest certificate refused.
- **Proof (medium).** EXTENSION-PROOF.md says that `strong` alone proves every nonzero weight is at least d+1. For the code {0000, 1111}, `strong` accepts 6, but the least weight is 4. The complete checker is safe, because it also checks a word of weight d.
- **Tests (medium).** 77 lost checks that matter go unnoticed, and 38 of them let a false claim through. One is the check that the parity table belongs to the code. The 52 new inputs notice all 77.
- **Wording (low).** The strong method has no certificate when d is even and some word has odd weight. The report doesn't say so.
- **Price.** Right, and loose. We finished four runs that the author had to cut off for their output size, and all equal the author's figures. Golay 23 plain, which the author stopped at 10 million work, returns `code.0` for 20,543,341.
- **Limits.** One box (forged tables, 2 rows, length 4) hit its time limit and has no result. [Review](0363/REVIEW.md)

## 0364 · Our neighbours on one page

- **Fairness.** Of 28 sentences on other people's work, 19 are true and fair, 5 mislead by leaving something out, 3 are out of date, and 1 isn't in its source. None was found false.
- **Would the authors agree?** Mostly. Two groups would object:
  - **Ethereum:** the page doesn't say that its rules also price each operation and refuse one that can't be paid.
  - **CakeML:** its current theorem excludes an early stop for programs shown safe for space. The delivery's own table says so, but the page doesn't.
- **Loom itself.** No sentence claims too much. The worked example is exact.
- **Shorter page.** 649 words instead of 984, with the corrections.
- **Limits.** Only sources on GitHub could be opened. The papers and the project sites were seen as search excerpts, and the review marks each sentence accordingly. [Review](0364/REVIEW.md)

## 0366 · Words of the record as names

- **Its set, run again.** All 5,322 records are identical to the author's.
- **What it leaves out (medium).** Pool labels, handles, batch, start and context texts are never varied, and no name has two roles at once. An evaluator that confuses the pool label `none` with the built-in none passes the whole set.
- **Forgotten names.** We found 14 groups, for example the label `['formed', 1]`, the label `7`, the empty batch, a trailing blank, and é written in two ways. Together with 36,338 purchases of our own, they show no confusion in the evaluator.
- **Does it belong in the tests?** Not as delivered, since all its starts share one key. Our 58 starts notice 39 of 39 planted faults, the author's set 19. We chose the faults knowing both sets, so this comparison favours ours. [Review](0366/REVIEW.md)

## How this was checked

- One reader for each result, apart from the others. Each wrote EXPECTED.md before opening the author's proofs and checks. The readers of 0361 and 0363 had by then seen more of the author's report than its headline, and say so.
- The evaluator was built here. It reproduces the pinned records of all 13 suites and 196 of E3's predicted prices ([log](evaluator/VALIDATION.log)).
- Repeated by the coordinator, SOURCE:
  - 0359: the 39 new inputs on the evaluator, and their 52 lost checks.
  - 0360: the page's polynomial modulo 7, and the discriminant of its replacement.
  - 0361: the `sub(2,5)` example.
  - 0362: 400 fresh programs with 65,201 inputs. No bound broke. A price fault that we planted broke 1,100.
  - 0363: the `strong` example.
  - 0364: the Ethereum and CakeML sources.
  - 0366: the new suite, installed in a scratch copy, gives its pinned digest.
  - All nine patches apply to the authors' trees.
- The other figures are the readers' own (SOURCE in their reviews). The verdicts and the general statements are INFERENCE.
- The readers and the coordinator are AI sessions of one kind, so they may share blind spots.
- NOT RUN: the authors' check scripts, except where the script is itself the result.

Lessons: A panel with hundreds of false claims can test very little; in all three checkers most were stopped by a few checks, so count the checks whose loss is noticed, not the inputs.
New ideas: Make "remove each check once and list what goes unnoticed" a standard step for every checker (0359/scripts/engine.cpp can also search for the smallest input that exposes a lost check); let a price certificate name its own input domain, which would give bounds "for all inputs up to k bits" (0362).
