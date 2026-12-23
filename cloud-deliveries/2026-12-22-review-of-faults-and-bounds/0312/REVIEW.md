PASS WITH NITS. No bound was broken and no certificate with a false number was accepted. The exact faults: the checker's caps don't hold (a 3.7 KB admitted start ends in a MemoryError, not UNKNOWN), and the checks named in the report say almost nothing about the interval rules, whose code proposer and checker share.

# 0312 · Review of the bounds on a program's price

**Use it for:** upper and lower bounds on committed work, construction, event count and result width of a start *that the evaluator's reader and admission have accepted*, under the `ordinary` observer, and of a definition over a finite domain that the caller vouches for.

**Correct first**
1. Bound the size of the abstract values, in `checker.py` too. Nothing does so today, and the time doubles with each `let` that pairs a value with itself (section 4).
2. Let "PASS" say what it assumes. The checker passes starts that never run (section 3), where even the lower bound is false because nothing is paid.
3. Restate "27 of 27 faults noticed by the checker". It holds by construction: the checker recomputes with the unfaulted kernel and refuses every difference. Of 8 faults that I put into the shared kernel itself it noticed none (section 5).
4. State that none of the 3,000 random starts tests an interval: each ideal price and each result width there is a single point. Seven of the 100 hand starts have an interval wider than a point.

**Still open:** a kernel written by somebody else as the standing checker (one is here, 91 lines of code, PROPOSED); the reader and admission; the abstract rules under bounds other than those listed below.

SOURCE = I read or ran it. The delivered `certify`, `check` and `bounds` were called on purpose from my harness (`checks/author.py`). All outputs: `RESULTS.txt`. My expectations: `EXPECTED.md`, written before I opened proofs and code.

## 1. Each rule and its proof

| Rule | Verdict | The hypothesis or remark |
|---|---|---|
| add, work, construction, result | right | exact on all 29,241 boxes of intervals with ends below 18. Zero at width 1 and the carry are right: widths 1+1 give 1 or 2 |
| sub | right | same boxes, exact. The low end of the result rightly takes the high end of y |
| compare | right, loose at both ends | the equal-width term 2m is taken at the corner, not on the diagonal. Upper work is not tight on 11,536 of 29,241 boxes, lower on 5,976. Smallest: x=0, y in [0,2] gives [22,27], true [23,24]. The report's list of slack causes omits it |
| wrong kinds of add, sub, compare | right | pairs of shapes are priced one by one, so a natural and a compound in one union don't mix |
| get inside, outside | right | the two rows cost the same on a tuple, so only the result needs the case split; it is made |
| length, tuple, case, reads, entry, let | right | a repeated position pays each time |
| call | right | paid after the last argument, by the caller; a failing argument drops the call, the later arguments and the enclosing row, and keeps the price so far |
| rules | right, loose | a head stops the search only if it alone is sure. Heads that cover the domain only together leave a spurious unmatched outcome: `f(compare(p,1))` with the heads order.0, .1, .2 returns always, yet is said to fail at (28,2,5). In my 4,000 programs over domains, 786 of 1,143 claimed failure outcomes never occur |
| nested heads | right | a constructor without child wants exactly the empty tuple, as E3-c does |
| analysis | right, loose | foreign subject gives none and skips else; an unmapped number runs else without a binder. The analysed binder isn't narrowed in the arm: largest looseness found, upper work 140 against 25 (seed 11805) |
| none in later operations | right | none is the case option.0(⟨⟩) and matches such arms and heads |
| joining outcomes | right | returns and failures stay apart; payloads stay with their tag inside a shape |
| stop by grant or schedule | right, with a gap | [0, min(grant, upper)] holds because the ideal run is finite. That needs the certificate also for runs that are cut early |
| funded run | right, with a gap | "admitted" must include profile, selection and observer. See section 3 |
| recursion, ranks | right | strictly falling ranks make a finite acyclic table. "Finitely many abstract states" is sufficient, not necessary: a counter in a natural, or a list of unknown length, is UNKNOWN |

Lemmas that the proofs use and don't state (INFERENCE; each is true):
- the value of a root lies in `widths_only` of its shape (`start_args`);
- binder names such as `f.r0.b0` are unambiguous. That holds only because the reader refuses an ambiguous local, so it is a hypothesis on the document;
- the caps bound time and memory. This one is false (section 4).

## 2. My own programs

| Run | Programs | Evaluator runs | Outside a bound |
|---|---:|---:|---:|
| `campaign.py` 1000–4999: ample grant, two short grants, one scheduled stop each | 4,000 | 16,000: 5,939 returns, 352 unmatched, 3,654 work stops, 2,055 construction stops, 4,000 scheduled stops | 0 |
| `domains.py` 10000–13999: one certificate for a finite domain, **all** 46,334 members on my own model (42,168 returns, 4,166 unmatched) | 4,000 | 16,357 of the members | 0 |

- Shapes: nested tuples and cases, unions of kinds, tags and arities, the empty tuple, repeated labels, naturals to 40 bits, indexes from the input, nested heads, recursion and mutual recursion over the input's structure. My model (`own.py`) agrees with the evaluator on every run above.
- Tightness over the domains: of 1,642 programs whose work when they return is a true interval, both ends are reached by some member in 1,447 (88 %). All result sets are covered.
- In `campaign.py` 3,908 of 4,000 ample starts are exact in all three numbers. This is mostly a fact about starts: their input widths are known.
- My checks fail when they should: five planted faults, last section of `RESULTS.txt`.

## 3. Forged certificates and odd documents (`forge.py`)

Refused: each number moved by one, in the top or in every row; a missing, renamed, doubled or unused row; another domain; ranks all equal, reversed, negative, strings, floats, booleans, NaN, null, 10^30; a self loop with one row or two; the certificate of another program.

| Accepted | Harm |
|---|---|
| an extra member at the top, such as `"proved":"price is 0"` | misleads a reader, not a bound |
| a repeated member name, the first with false bounds (command line) | the same; Python keeps the last |
| `true` for 1, `1.0` for 1, `funded: 1`; ranks with gaps; rows in another order | none |
| the same certificate for a start with other names but the same rules | none, the bounds are true there. The certificate names no document |
| a looser but true upper bound | refused, by design |

`UNKNOWN` is an exception from `certify` and exit 3 from the command line, and no file is written. The string "UNKNOWN" as a certificate is refused by `check`; the command line ends with a Python error and exit 1 on a file that isn't JSON.

Starts for which the evaluator pays nothing, all passed by the checker with a lower bound above zero:
- pre-entry reports (exit 0): a structural selection under `linked-exact`, claimed (3,0,3) and paid (0,0,0); rules under `a3a-pair`; an undeclared choice.
- document errors (exit 2): an analysis as an operand (B14); a site on no path; a site with two parents; a parameter named `entry`; a local that names two binders; two labels for one value.

The report states this condition ("not a complete reader/admission checker"); the program's "PASS" doesn't. A domain given by hand with the impossible shape `option.7` is accepted as well. Reversed or negative intervals are not.

## 4. Cost: the caps don't cap

Program: `let x1=⟨p,p⟩ in let x2=⟨x1,x1⟩ in … 0`. Admitted, returns 0.

| lets | document | evaluator | `certify.py make` |
|---:|---:|---|---|
| 14 | 2,255 bytes | 0.02 s | 0.1 s |
| 18 | 2,727 | 0.02 s | 1.1 s |
| 22 | 3,199 | 0.01 s | 18 s |
| 26 | 3,671 | 0.02 s | MemoryError at its own 1 GB limit, 38 s |

SOURCE: `bounds.dom` sorts by `repr`, which writes a shared value out in full. `check()` alone does the same on a right certificate written by hand (`check_cost.py`): 6.6 s at 22 lets, an uncaught MemoryError at 26. So REPORT.md's "the calculator says UNKNOWN rather than inventing a limit" fails in its first half here; no false bound results. My kernel needs 0.002 s for 60 such lets, since a frozen set keeps its hash. PROPOSED: number the abstract values once each, or count nodes against a cap.

Certificates repeat shapes too: a chain of 119 in a 5 KB document gives 9.4 MB.

## 5. What a small checker must trust

| Must be right | Where | Shared with the proposer |
|---|---|---|
| tariff, transfer rules, matching, joins, order of evaluation, failure | `bounds.py` `prim`, `getop`, `lengthop`, `matches`, `Engine` | **yes, all of it** |
| reading the pool, blurring the input, equality of domains | `values`, `widths_only`, `dom` | yes |
| entry fee, grant, schedule, what "funded" means | `overall` | yes |
| table replay, rank order, root row | `checker.py`, 37 lines of code | no |
| the document is admitted, for this observer | the evaluator's reader | outside both |
| the caller's domain contains the arguments (isolated definitions only) | the caller | outside both |
| Python: integers, equality of tuples, the JSON reader | | yes |

Not trusted, rightly: the search, the ranks proposed, the call graph and every stated number (`calculator.py`).
`bounds.py` has 213 lines of code. It also holds the hooks `policy` and `fault` of the fault trials, which don't belong in a trusted file.

Faults planted one at a time in a copy of `bounds.py` (`kernel_faults.py`, 6,000 programs, 49,553 concrete runs). Each cell counts programs or starts that notice:

| Fault | Delivered checker | Own checker | Concrete runs | Author's 121 kept starts |
|---|---:|---:|---:|---:|
| 1 compare: upper end without 2m when widths may differ | 0 | 107 | 94 | 0 |
| 2 sub: low end from the low end of y | 0 | 33 | 18 | 0 |
| 3 get: none forgotten when the index may pass the end | 0 | 2 | 1 | 0 |
| 4 analysis: foreign subject runs else | 0 | 1,574 | 1,488 | 0 |
| 5 head without child matches any payload | 0 | 7 | 5 | 0 |
| 6 a possible head taken as sure | 0 | 1,263 | 1,262 | 0 |
| 7 tuple: upper end from low widths | 0 | 351 | 296 | 0 |
| 8 failure in a later argument loses the price before it | 0 | 568 | 85 | 1 |

The 121 kept starts hold all 100 hand starts. The other 2,979 random documents aren't delivered, so whether they notice a fault is NOT RUN. Faults 1, 2, 3 and 7 are invisible to them (INFERENCE: every interval there is a point).

PROPOSED: use the abstract part of `checks/own.py` (122 lines of code with maker and checker; the kernel alone 91) as the second kernel. It prices each arithmetic row by a loop over all pairs of widths, so it needs no lemma on monotonicity, and it accepts a claim that is looser than its own. It accepted the delivered table on all 16,000 starts and 4,000 domains; its bounds were never wider, and tighter on 9 and 45, all but surely through compare (INFERENCE). It is as young as the other one and unreviewed.

## 6. The author's numbers (`report_numbers.py`)

All confirmed from the delivered tables: 3,100 starts, all inside; each status count; 2,671 / 2,710 / 2,671 / 2,523 exact intervals; 2,754 / 2,792 / 2,750 / 2,525 exact upper ends; 2,666 exact triples; ratios 77/3, 5, 4; 10,800 fault trials, 26 of 27 separated by native prices, F24 with 232 refusals; at most 8 rows and rank 7. All 289 bound files have the stated hashes, and the kernel, calculator and checker those of the freeze. I ran the 121 kept starts again: price, width and the hash of the whole output agree, 121 of 121. The edition's sets of result widths hold for add and sub on all 128 width pairs up to 8.

Overclaim: "checker.py independently replays each row". The replay is independent of the search, not of the rules. The report says so two sentences later; the headline and HANDOFF.md don't.

## NOT RUN

The author's scripts, as ordered. The 2,979 undelivered random starts. Compiled programs. `linked-exact` beyond the one case above. Widths above 48 bits in my row checks, and naturals near the 1,024-bit cap. The later rows (multiply, divide, shift). Any statement about memory.
