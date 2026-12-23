# The table of dot/0431, read again

D = docs/design/DESIGN.md, E = compiler/m2/editions/E3/EDITION.md, DEC = docs/design/DECISIONS.md, all at commit 93fdc265. Numbers are lines.

## Result

- INFERENCE · **No slip of edition 3's page was found.** Nothing here is urgent as a fault of the page.
- SOURCE · **One owner question falls due at the freeze.** D 2037 `[open]` and DEC 182: whether `else` also takes subjects outside the choice "returns to the project owner before either design or implementation closes". E 33 and 77 use the answer "no". The contract of the edition (descriptor, entry 28) calls its case treatment independent of a later language-wide rule. So the page is not wrong. INFERENCE · I found no line that says the question went back to the owner. Smallest program: `f(x) = case x of truth.0(y) => y; else => 7` on the number 0. E3 gives none and pays (2,0). The other rule gives 7 and pays (3,0).
- INFERENCE · 40 rows read: 33 right, 7 with the wrong class. One of the 7 matters (D230). The other six say NARROWER where the contributor's own definition gives LATER.
- INFERENCE · One sentence in the table and in contrast 5 is false. It says that E3's "Reading A" is the old option B with the letter turned round. The two letters answer different questions (below).

## How the 40 rows were chosen

Rule, fixed before I read the class of these rows: every row whose number leaves 5 on division by 9 (36 rows). Then all rows of the two rarest classes that make a claim (WIDER 3, OPEN 1). One row, D248, was in both sets, so the next number, D249, came in. I had already seen the differences between TABLE-R0 and TABLE, which name D280 among others.

The 10 rows DIFFERENT were read as well, outside the 40, because the contrasts rest on them.

## Checks by script over all 327 rows

| Check | Result |
|---|---|
| Lines 1 to 3025 covered once, without gap or overlap | holds |
| The quoted opening is the start of the named line | holds in 327 |
| Named lines of E exist | hold. One, D051 to E 14, is an empty line |
| Classes | 129 NARROWER, 115 LATER, 50 SAME, 18 META, 10 DIFFERENT, 3 WIDER, 1 DECL, 1 OPEN, as reported |
| TABLE-R0 against TABLE | 22 rows changed. Two classes changed: D025 WIDER to NARROWER, D096 SAME to NARROWER. The rest are citations and wording |

A row is a block of lines, not a sentence. D327 has 342 lines, D308 188 and D170 130. In such rows a single differing sentence can't be seen. SOURCE · The contributor's report says the same.

## The 40 rows

"Right" means that class and reason hold on both texts.

| Row | D | Class given | My reading | Evidence |
|---|---|---|---|---|
| D005 | 72–119 | META | right | list of chapters |
| D014 | 154–163 | NARROWER | **LATER** | D: meaning of laws. E has no laws. E 67 is about equal contents only |
| D023 | 182–183 | NARROWER | right | D 183 is a rule on lowerings. E 126 fixes one comparison |
| D032 | 200–201 | LATER | right | residue, not in E |
| D041 | 237–242 | LATER | right | predicates on structures |
| D050 | 299–303 | NARROWER | right | E 144 has a meaning manifest with two members only |
| D059 | 345–349 | LATER | right | open choice |
| D068 | 430–433 | LATER | right | tests of the foundation |
| D077 | 518–523 | LATER | right | hashes of groups of definitions |
| D086 | 586–593 | LATER | right | tracking of configurations |
| D095 | 648–654 | NARROWER | **LATER** | D: one side takes steps alone. E 128, 136–138 are about stops of one run |
| D104 | 746–751 | NARROWER | right | E 172: the records prove no more than themselves |
| D113 | 811–814 | LATER | right | assumptions of a use |
| D122 | 874–878 | NARROWER | **LATER** | D: reuse of a cached check. E has no cache |
| D131 | 946–948 | NARROWER | right | E 85–122 fixes the checks before entry |
| D140 | 1056–1060 | NARROWER | **LATER** | conditions of a signature. The row itself says "not in E3 syntax" |
| D149 | 1140–1147 | SAME | right | left to right, by value: E 29, 45–47 |
| D158 | 1218–1223 | SAME | right | refusal, none, failure and cut are kept apart: E 85, 128, 136–138 |
| D160 | 1226–1227 | WIDER | right | D leaves the form of a refusal open. E 85–120 fixes it |
| D167 | 1272–1282 | NARROWER | right | E 128, 174: a physical stop is never agreement |
| D176 | 1472–1496 | NARROWER | **LATER** | a low-level form. E has none. The cited self tail rule (E 81) answers D 1497–1499, which is the next row |
| D185 | 1544–1546 | NARROWER | **LATER** | a lock with a plan. E binds files, it has no plan |
| D194 | 1592–1605 | LATER | right | choice of build modes |
| D203 | 1672–1674 | LATER | right | replaced justification |
| D212 | 1778–1799 | LATER | right | tables for finite systems |
| D221 | 1869–1870 | SAME | right | two balances, `q ≤ k` on both: E 23, 55 |
| D230 | 1887–1888 | DIFFERENT | **SAME** | D: a new value and a value met before cost the same. E 65: every formation counts, "also if an equal value is alive". The price rule is one |
| D239 | 1917–1918 | META | right | the table that follows is the old profile |
| D248 | 1946–1947 | WIDER | right | D asks for no line per debit. E 195–225 gives one per event |
| D249 | 1948–1949 | SAME | right | D: S, D, "undetermined". E 57 and 274 have the same. Multiplication is absent |
| D257 | 1971–1972 | LATER | right | sequences |
| D266 | 1987 | SAME | right | the formula of E 27 |
| D275 | 2013–2018 | SAME | right | nothing is paid back after a Commit. E has no refund. The cited lines are weak |
| D278 | 2029–2030 | WIDER | right, not complete | E is also narrower: E 19 forbids `.`, `(`, `)`, `,`, `⟨`, `⟩` in declared names |
| D280 | 2037–2040 | OPEN | right as class | the note on the letters A and B is false, see contrast 5 |
| D284 | 2062–2078 | NARROWER | right, not complete | the word "bare", see "Missed" |
| D293 | 2178–2187 | LATER | right | going back |
| D302 | 2252–2260 | LATER | right | slice 2 |
| D311 | 2500–2502 | SAME | right | let: E 42, 75, 154 |
| D320 | 2585–2592 | LATER | right | finding laws |

## The 10 rows DIFFERENT

INFERENCE · They hold no rule of the design that E3 breaks.

- D075, D153, D220, D230, D309 are one matter: names of formed values against equality of contents. D 2007 already keeps the two apart: two blocks, one node.
- D247 is the same matter and the exact bytes, which D 1944 leaves open.
- D225 is detail only. D gives one charge, E shows its phases.
- D163 is a difference of purpose (contrast 7).
- D172 is a real narrowing (contrast 11).
- D285 is **wrong**. It says that the old rule "arguments and one" differs from E's prices. D 2079 speaks of edge results only. E 38, 39, 41, 28, 36 and 49 all ask for the contributions plus 1. Only a hit inside the tuple has another formula (E 37), and that is no edge.

## The 11 contrasts

I computed every price in them again by hand from E 23–59. All are right.

| No. | Kind | My reading |
|---|---|---|
| 1 names and contents | no contradiction | D 1867 `[decided]` is about equality of contents, D 2007 separates block and node. (8,5) and (9,4) are right |
| 2 form before grounds | decided: DEC 878. Which fault is named first stays open: DEC 876 | One gap. "Two grounds, exit 2" holds for linked-exact only. For ordinary, E 112 ignores a zero visit, so one report and exit 0 follow |
| 3 analysis as an operand | decided: DEC 895. D 2061 has it | no difference. (24,1) and (29,1) are right |
| 4 unmatched call | decided: DEC 895 | no difference. (3,0) is right |
| 5 else outside the choice | open in D 2037; DEC 178–182 chose the same behaviour "for now" | The behaviour is described right. The remark on the letters is false. "Reading A" says that an analysis is no event of its own and costs nothing (docs/spec/evaluator/ANALYSIS.md 27 and 39). Options A and B of DEC 180–181 ask whom `else` serves |
| 6 charges | no difference on the shared rows. For compare, get and length D has no row in its table (D 1983–1989) | All amounts are right. The warning that "contributions plus 1" is not the exact edge price is wrong, see D285 |
| 7 equal records, agreement | no contradiction. D 1257–1261 `[decided]` | Two equal records of a cut show no agreement of whole programs. E 172 claims none |
| 8 observers and schedule | no contradiction | amounts are right. D lets a published function ask the caller for limits, and E does |
| 9 stack and living values | decided: DEC 895 (self tail call), D 2007 (third limit after E3) | no difference. Three activations for W = 5 is right |
| 10 what E lacks | scope | no difference in a shared program |
| 11 coverage | E is narrower than D 1450 `[decided]`, with a reason | D also accepts one rule for each constructor. E has no sorts, so a number can reach such rules. "coverage-unestablished" is the true answer there. "Any head" for "last head" is harmless: one all-variable head covers every call wherever it stands |

INFERENCE · Counted: decided later 0 (2, 3, 4 and 9 rest on decisions that the design already has); slips of the page 0; slips of the design 0; a deliberate narrowing 1 (no. 11); open for the owner 1 (no. 5); no difference in a rule 9.

## How far to trust the other 287 rows

| Class | Read in the 40 | Wrong | INFERENCE for the rest |
|---|---|---|---|
| LATER, 115 | 14 | 0 | Good. With 0 of 14, up to 19 in 100 could still be wrong (95 %). I also read the notes and openings of the 34 LATER rows of chapters 1, 8, 10, 15 and 16. None hides a rule that E3 has |
| SAME, 50 | 7 | 0 | Good for the rule. The cited lines are sometimes weak |
| NARROWER, 129 | 12 | 6 | **Don't count with this class.** About half may be LATER. The error is harmless for E3: it calls an absent thing a small one |
| DIFFERENT, 10 | all read | 2 (D230, D285) | see above |
| WIDER 3, OPEN 1 | all read | 0 | |
| META, 18 | 2 | 0 | |

INFERENCE · The table is a sound map: which passage speaks about what, and where to look. It is no proof that no sentence differs. The number 129 should not be quoted.

## Differences that the table misses

1. SOURCE · **"Bare none" has two meanings.** D 2066 gives "a bare `none`" for reading a tuple outside its range, and D 1967 speaks of "the bare wrong-kind answer". In E 9, 73 and 186–187 a bare none is only the unpaid none of an analysis, which has an origin and no payment. A get outside the range is paid and hands on the admitted none (E 38). Smallest program: `f(x) = get(tuple(), 0)`. A builder who takes the word from the design writes `origin` where E 187 wants `paid_event`. INFERENCE · Slip of neither, a clash of words. PROPOSED · D says "the admitted `none`" in both places. The meaning stays.
2. SOURCE · **Declared names.** E 19 forbids six marks. D 2029 leaves the byte form open. A narrowing that no row names.
3. SOURCE · **The run record.** D 1944 `[decided]`: "Every run record holds the program, the input, the output, the fuel and the build". The lines of E3 hold labels of program, input and build, not their contents (E 144). The contents are bound on the receipts (E 126). INFERENCE · It agrees if "run record" means lines and receipt together. PROPOSED · Say so once in D §15.9.
4. SOURCE · **The question on `else` falls due at the closing** (top of this page). Contrast 5 names it as open but doesn't say that a freeze is its date.

## Checked besides

- INFERENCE · The sets S of E 57 for Add and Sub: right for all pairs of numbers up to 6 digits, 72 pairs of widths (widths.py). With a planted fault in the row a = b the script reports 5 mismatches.
- The digest of descriptor.json is the one that E 11 names.
- The price table of E3 has 25 rows, as E 11 says.

NOT RUN: the evaluator. The owner's records themselves, which DECISIONS.md only names. A reading of the 287 rows one by one.
