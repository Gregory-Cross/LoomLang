# REVIEW, reader 6: result 0339, prime certificates in Loom with better tests

Written 2026-12-23T09:32:42Z. Paths and lines are those of dot-deliveries/2026-12-23-DOT-0339-PRIMES-CORRECTED/.

## Verdict: PASS WITH NITS

The program is right and unchanged; the eight corrections asked for in the tests are in. The nits:

1. **FIRST-PRIME.md:59** names `capture-p2.jsonl.gz`. The folder has only `capture-p2.jsonl.gz.000.b64`. A reader who follows the page doesn't find the file.
2. **FIRST-PRIME.md:33-34, 50, 57-58.** "Work" has no meaning given, "logical cells" is still there although N5 asked to drop it, the evaluator is "built by the bound 0302 workshop", and the total price is not in the final line but in the line before it.
3. **REPORT.md:25** promises a proof of 1 < g < n "below"; there is none. **REPORT.md:29** calls the bound g < n necessary. That holds for draft edition 4 only. In edition 3 its loss alone accepts no composite (section 2).
4. **REPORT.md:23, the rule for a strong test set.** Right for definitions, not sufficient for a program. 51 damaged copies of the real program pass all 320 tests and accept a false statement (section 3). This is a gap in the tests, no fault of the program.

`0339.patch` corrects 1 to 3, adds a warning to 4, and adds a better bound to GROWTH.md. `EXTRA-TESTS.jsonl` has 30 inputs that close the gap of 4. The patch changes files that OUTPUT_BINDINGS.json binds; those digests must be made again.

**Can we use it?** The program: yes, as a checker of prime certificates in edition 3 and as a public example. The page: I would show it after the patch, not before. The 320 tests: good for the guards; for the arithmetic only together with the 30 more. **"PARTIAL" is justified**: the report itself says that no damaged Loom program was run, no draft of edition 4, no larger example, and it claims nothing of these.

## 1. The earlier corrections

| | Asked | Done, place | Right? |
|---|---|---|---|
| N1 | eight false claims, expected `refused` | TESTS.jsonl:308-315, ACTUAL.jsonl:10-17 | Yes. Same eight inputs, all refused in my runs. Every single guard whose loss accepts a false statement is now seen (models.txt). |
| N2 | say why g < n is needed | REPORT.md:29 | The example n=4, t=1, g=5 is right. "Necessary" is wrong for edition 3. Not taken into the page. |
| N3 | a prime is greater than 1 | FIRST-PRIME.md:3-4 | Yes |
| N4 | general rule, children, whole product, finding against checking | FIRST-PRIME.md:10-18, 21-30 | Yes, each sentence of the proof holds. |
| N5 | explain or drop the internal words; a start that exists | FIRST-PRIME.md:33-35, 50-60; p2.json | Partly. The command exists and works; see nits 1 and 2. |
| N6 | name `compat.ml` and the two missing functions | RUN.md:2, REPORT.md:4 | Yes |
| N7 | optional constant `refused.0` | not done, said so in REPORT.md:34 and FIRST-PRIME.md:38-39 | Fine |

**Same program as 0319?** INPUT_BINDINGS.json (commit 005ffbbb) and OUTPUT_BINDINGS.json name the same digest `ba9b090c…5a`, and the delivered file has it. INFERENCE limited to that: the branch of 0319 is not in this repository, and the earlier review names no digest of the program, so I could not compare the bytes with the original. In support: the damaged sites, guards and prices that the earlier review lists are those of this file.

**The 17 fresh rows** (fresh.txt). My own start documents, the reference evaluator and my walk of the graph: 17 of 17 agree in answer, W, C and number of paid events. Input bytes and output bytes also have the author's digests. The eight: W/C/events 906/66/163, 1025/72/180, 2833/201/456, 3081/221/528, 3904/281/719, 298/22/58, 161/12/35, 709/54/121, all `truth.0`.

## 2. The bound g < n

In edition 3 `addmod(a,b,n)` subtracts n once. If g >= n, then u, v >= n give u+v-n >= n. No shortcut for 0 or 1 applies. So every value stays >= n, and the last power is never 1. The guard is therefore not needed for soundness in edition 3; it keeps the helpers inside their contract. In draft edition 4 a true remainder is taken, and without the guard 4 is accepted (SOURCE: earlier review; NOT RUN here).

## 3. Which damaged checker passes all tests?

**How.** `faults.py` makes one change at one site of the real graph. The program has 795 sites in 11 definitions. Kinds: the site becomes each of the 12 written constants; x becomes x+1 or x-1; an analysis becomes one of its arms; arms exchanged; add, sub, compare exchanged; operands exchanged; a node becomes one of its operands (a recursion or helper is skipped); a name becomes each other name in scope; a call goes to another definition. Equal results count once: **13,499 damaged programs**. Each ran on all 320 inputs until the first wrong label (screen.txt).

| | Number |
|---|---:|
| (a) noticed by the 320 labels | 10,983 |
| unnoticed | 2,516 |
| (c) unsound: accepts a false statement | **51** |
| (d) incomplete: refuses a right claim | 17 |
| loose: accepts a wrong certificate of a true statement, or answers `unknown` to a malformed input | 65 |
| odd: refuses with a value that the page doesn't name | 49 |
| (b)+(e) no difference in the answer | 2,334 |
| … of these with another price on the 17 fresh rows (e) | 794 |
| … of these with the same price there | 1,540 |

With the old 307 inputs 2,554 were unnoticed; the 13 new ones catch 38 more. So the eight added claims do what N1 asked, but the arithmetic remains thinly tested.

**The 51 unsound ones** are at 27 sites. For every one, confirm.txt has an accepted false statement, and the reference evaluator gives the same answer. For 49 the statement is about a number >= 2; the other two call 0 prime or composite. The clearest:

| Damage | Accepted |
|---|---|
| prime.s136: the last test `g^(n-1) = 1` also passes when the power is greater than 1 | 9 is prime: `[2,[[2,3,4,L]]]`, since 2^8 = 4 mod 9 |
| prime.s130: the last power is taken of n-1 instead of g | the same |
| powstep.s7: the doubling 2p is compared as 2p-1 | 4 is prime: `[3,[[3,1,1,c3]]]` |
| pow.s20: the shortcut for exponent 2 is used for exponent 3 | the same |
| pow.s31: g·g mod n becomes g+g | 35 is prime |
| addmod.s9: a+b = n gives 1 instead of 0 | 6 is prime: `[3,[[5,1,1,c5]]]` |
| mmul.s58: 1·b gives b+1 | 190 is prime, with g = 11 |

L is the leaf, c3 and c5 are the right certificates of 3 and 5. By definition: addmod 5, mmul 12, powstep 2, pow 9, rows 6, prime 4, check 13.

Why the tests miss them: a composite reaches the last power only in review5 and review6, and there that power is 0 or not computed. No input has a last power greater than 1. No input with a zero or a one in the middle of a power decides the answer.

**The author's "eight of eight models"** (REPORT.md:24). I wrote the eight wrong definitions again: the lists of MATH-MODELS.json are right, 9 of 9 (models.txt). They are independent of the program: powers and products are Python's. So they test the list of inputs against the definition, but no helper of the program. 28 of the 51 unsound faults lie in the helpers, and 18 in the way a refusal is passed on; no such model can point there.

**Is the rule of REPORT.md:23 sufficient?** Not for a program. PROPOSED addition: damage each site of the program itself; every damaged program must be seen by a test, proved equivalent, or listed as open.

**The further inputs.** EXTRA-TESTS.jsonl, 30 lines in the format of TESTS.jsonl. They see all 182 unnoticed programs that differ. 30 is the least possible number within my pool of 40,037 inputs (all cases tried, cover.txt); a cleverer input outside the pool could save some. For the 51 unsound ones alone 21 inputs suffice. All 30 expected answers are right on the undamaged program: reference evaluator, my walk with W, C and events, and the definition agree (confirm.txt). With them exactly the 2,334 without a difference stay unnoticed (before_after.txt).

**Why the 2,334 make no difference.** No difference was found on 38,088 aimed inputs, on 615 right certificates of the primes below 1500, and for modular helpers on 2,550 more. The reasons, by group (numbers from reasons.py, before the last 8 finds, all from the last group, were taken out):

- *The site is never reached* (643; 50 sites). A natural is not < 0; after the cases 0 and 1 it is not < 2; t >= 1 and n-1 >= 1, so exponent 0 doesn't occur; q, d, e >= 2 in `mul`; in `mmul(a,b,n)` b = 0 forces a = 0 and b = 1 forces a = 1, since a is a power of b; `rows` counts up by one and stops at the length; `prod` cuts above n-1.
- *Condition of a guard that is not needed* (824; 24 guards). The guard follows from the others: q < n, 1 <= t <= n-1 from q·t = n-1; e >= 1 and e <= n-1 from the product; g > 1 from the powers; n > 1, n > 2 from the branches; d, e by d·e = n; kinds by the next comparison. A changed condition can then only refuse a right certificate. I read each changed condition: all hold for right certificates. Example: e <= t, since t >= q^(e-1) >= 2^(e-1) >= e.
- *Another word for no* (514). `false` becomes another value that is not `truth.1`.
- *The rest* (353 after the finds): operands exchanged in symmetric places; shortcuts of `mul`, `mmul`, `pow` switched off, or replaced where the answer can't be 1; zero minus one, which is zero. helpers.py checks which of the helpers still compute right: 523 do on all small arguments, 75 do not. These 75 are harmless since the wrong value can only appear when g is no unit or when a smaller power of g is 1, and it then ends as a refusal.

**Open: 3 of the 2,334.** mmul.s60, where 0·b gives 2, 3 or 4 instead of 0. A composite n could be accepted only if p² divides n for a prime p with u^(p-1) = 1 mod p², u = 2 or 3 (so p = 1093, 3511 or 11 below 10^6), and some conditions more. No such n was found: up to 7·10^10 for p = 1093, 7·10^11 for 3511, 4.8·10^7 for 11 (open_cases.txt). I can't exclude one.

My first sorting by hand was too quick: `mmul.s3: a := a-1` and `mmul.s58: b := b+1` looked harmless to me and are unsound. A test input found them. So "equivalent" for the rest is an argument plus finite checks, no formal proof.

**Is my evaluator right?** 255 runs of random damaged programs of all kinds agree with the reference evaluator in answer, W, C and events; in 98 the answer differed from the healthy one, so the comparison can fail (compare.txt). All 182 decisive ones were run there too.

## 4. A composite accepted by the undamaged program?

None found (attack.txt).

- Box: every n < 26, g in 0..n+2, lists of rows of any length with q, t in 0..n+1, e in 0..5, child = leaf or an accepted certificate: 5,527,800 rows tried, no composite, no prime lost. Planted: without the last power test 4, 6, 8 and 9 are accepted.
- Aimed: 65,534 certificates for 9 Carmichael numbers, 29 pseudoprimes to base 2 or 3, 36 prime powers, 111 products of a prime with factors of its own certificate, and all composites below 300. In more than 46,000 of them g^(n-1) = 1 holds. All refused.
- The proof in EXPECTED.md covers all n.

## 5. The pages

**FIRST-PRIME.md.** The definition, the certificate for 7 (remainders 1, 6, 2) and the proof are right. I followed the commands literally in a copy: exit 0, 70 lines, `prime.0`, 189 and 15 as promised, and the record has the promised digest. What fails: line 59 (nit 1), and lines 57-58 let the reader look for the price in the last line. The words SOURCE and INFERENCE at the head of paragraphs are for us, not for a public reader.

**RUN.md:8** needs `eight.txt` and a lock file that are not in the folder; it says so. I did not run it (author's script).

**GROWTH.md.** The bounds are right: B³ for one power, B⁴ for one node, B⁵ for the tree, 329 to 333 bits for 100 digits, 0.86 and 11 thousand million. I checked the auxiliary statements for all primes up to 200,000 (growth.txt). B⁵ is not sharp. The tree of p has at most 2·log2(p) - 1 nodes: p = 2 has 1; otherwise count p, the child 2, and by induction at most 2·log2((p-1)/2) - s for the s odd factors. So fewer than 4·log2(p) powers are taken in the whole tree, and **B⁴ holds for the whole certificate**. In PRICE-TABLE.tsv, W/B³ lies between 24 and 319.

**PRICE-TABLE.tsv:2-6** says "model only" for 2, 3, 7, 17, which were also run. Harmless.

## NOT RUN

- The author's scripts (read only); the compiler; edition 4 (no program of it in this delivery); the two large examples of the table.
- Two faults at once; faults that need a new definition; damaged entry data.
- Damaged programs on numbers above 1500, except where named.
- A comparison with the 0319 file itself (its branch is missing here).

Lessons: a set of tests that sees every lost guard can still miss faults in the arithmetic below the guards; include false claims whose decisive value is neither 0 nor 1. Where a hand argument says "equivalent", compare the helper's values too: it found two errors of mine.
New ideas: `faults.py` works on any written Loom program with other constants, so each public checker could get such a table; `reach.py` (run a damaged program only on inputs that come to the damaged site) made this about five times cheaper.

## Files

EXPECTED.md (before reading), 0339.patch, EXTRA-TESTS.jsonl; faults.py, quick.py, reach.py (tools); screen, judge, second, helpers, reasons, cover, confirm, before_after, prices2, open_cases (section 3); fresh, compare (reference evaluator); models, attack, growth, corpus. interp.py, spec.py, start.py are the earlier reviewer's.
