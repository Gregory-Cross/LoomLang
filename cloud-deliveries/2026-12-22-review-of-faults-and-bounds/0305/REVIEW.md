PASS WITH NITS. All 19,004 agreements of the drawn programs came out again here, on both sides, with the recorded digests. The headline must say what they cover: one narrow family of programs.

# Review of 0305 · Compiler against evaluator on random programs

**Use it for:** compiled programs without rules give exactly the evaluator's bytes on small expressions (median 6 sites) in all 11 price rows, with stops and cuts, both observers. This is no longer author evidence only.
**Correct first:** (1) Put the coverage beside the number: 4,751 programs, one offered value, one declared choice, and 56 of 211 listed forms never reached (table below). (2) Section 1 says that E3-a excludes the "ruled lane". It doesn't: `a3b-pair` has rules. The compiler refuses them ("rules not supported yet"). (3) Say that W−1, W, W+1 (and C) are counted at a chosen event, not at the end of the run. That is why "W0" is a stop in 822 of 1,056 cases.
**Still open:** rules in compiled programs; sanitizers; the author's stopped arm; the exact documents of the 12 special numbers 6000 to 6011 (16 agreements).

## 1. Can it be repeated?
SOURCE. The delivery has no documents, and `generate.py` (SHA-256 `b29c19e9…`, ORIGINAL-FREEZE-SEAL.txt) is on none of the branches 0294, 0299, 0302, 0303, 0304, 0305, 0308, 0309 (by digest, over the files named like a generator). Of its two companions, `maker.py` and `model.py` are those of 0299.
But the logs give a digest for each start, and the frozen plan gives the seed rule. So I searched for the missing rules, small programs first, and wrote them as my own generator, `documents.py`. It needs no file of the author.

| Rebuilt, whole document, SHA-256 as recorded | Number |
|---|---|
| fully funded starts, numbers 0 to 4955 | 4,956 of 4,956 |
| their variants (grant or stop) | 4,751 of 4,956 |
| variants not rebuilt: the program has an analysis as operand and both sides refuse it (B14) | 205 |
| loops and call chains 6000 to 6011 | 0 of 12 |

INFERENCE: with equal SHA-256 these are the author's documents, not similar ones.

## 2. The draw of 300, and then all
SOURCE. `repeat_300.py`, seed 20261223, 300 of 19,004 pairs, 298 programs: **300 equal, and all 300 with the author's digest and length** (176 returns, 42 cuts for work, 23 for construction, 25 / 22 / 12 stops before the quote / under the hold / after the commit). Output: `repeat_300.out`.
It took 8 seconds, so I ran all of them: **19,004 of 19,004 equal, digests as recorded** (`repeat_all.out`: 11,254 returns, 4,578 cuts, 3,172 stops). My build is gcc 13 with -O0; the author's was gcc 14.2 with -O2. So the bytes don't depend on that either.
The evaluator alone also refuses the 205 funded B14 programs, for both observers (410 runs).

## 3. The report's counts
SOURCE, `counts.py`, output `counts.out`. All ten logs decode to their digests. 4,969 / 4,968 build rows / programs, 19,849 / 19,848 run rows / observations, 11,270 + 7,750 = 19,020 agreements, 820 refusals, 4 + 4 limits: all as reported.
- **Are they real endings?** Yes. All 19,020 have exit 0 on both sides, equal digest and length, a return or a stop, and no message. The 820 joint refusals are not among them. The paper model's paid pair equals the record in all 9,502 runs of the ordinary observer.
- **How many are distinct?** 19,020 observations = 9,510 starts = 4,759 programs. Without names and numbers these are about 1,129 trees, and 887 when lets that only pass a value on are dropped too (4,751 programs).
- **How concentrated?** 40% of all events are literal reads, 14% local reads, 16% the entry. The dear rows (add, sub, compare, length, get, call) are 2 to 3% each, but that still means over 1,500 events each. 43% of the stops are at a literal or a local, and none is at the entry. "Nearly all literals" is thus too harsh, "19,020 cases" too generous.
- **Does the unexplained end harm the claim?** No. The numbers 0 to 4955 have no gap, the last has all 4 rows, and nothing unusual stands before the end. I ran the missing 4956 to 5999 (`missing.py`): 3,996 comparisons equal, 90 joint refusals, none different. The cause stays unknown.

## 4. Forms that the drawn programs never reached
SOURCE: measured on the records of all 19,004 agreeing runs (`forms.py`, `replay_evaluator.py`; all 211 forms in `REACH.tsv`). "Here" = runs of my own programs that reached it (`OWN-REACH.tsv`), all equal on both sides.

| Never reached by the numbers 0 to 4955 | Here |
|---|---|
| **Rules**: a head matches; none matches; a failure as result | NOT RUN, compiler refuses |
| **Report before entry** | 10 |
| **The entry event stopped**: cut for work; before quote; hold; commit | 730; 214; 262; 526 |
| **Refusal**: work and construction both short | 354 |
| Arithmetic refused for work with an open width (E3-b's set of deficits): undetermined; short | 10; 42 |
| Stop inside 2 or more open analyses; a stop asked for and never reached | 126; 368 |
| **Choices**: option / order\* / truth as the analysed choice; option / order / truth formed by a case | 510 / 1,514 / 530; 568 / 676 / 638 |
| Outside analysis with an else written | 1,066 |
| Analysed subject is a call / analysis / primitive\* / let; analysis in a called definition\* | 170 / 124 / 1,624 / 170; 1,124 |
| **Bare none** as argument / payload / subject / result / let's initializer | 158 / 188 / 68 / 200 / 262 |
| **Wrong kind** at the right operand only, or at both (add, sub, compare); index of get not a natural | 130 to 484 each |
| **Let** in a let's body, as a subject, in a called definition; binder never read, or read twice | 128 to 2,078 each |
| **Calls**: in a called definition\*, depth 3 or more\*, from two sites\*, as a subject | 874, 316, 826, 122 |
| Self tail call at the root / in a branch or else\* / below a let / below both | 36 / 94 / 32 / 172 |
| Recursion that isn't a tail call; through two definitions | 252; 144 |
| Second visit of an analysis\*; visit 65 or later of an analysis\* or a site\* | 720; 4; 4 |
| **Offer and document**: offered value not 1; compound; zero | 5,924; 2,898; 504 |
| `builtin_pool` other than [empty, none]; a label that nothing roots; profile `a3a-pair` | 8,640; 9,344; 756 |
| 2 or more declared choices; a count of 0 or 1; names or causes outside ASCII | 5,472; 2,916; 8,798 |
| Tuple of 4 or more fields; case payload over 64 bits | 194; 264 |

66 forms in all. INFERENCE: the ten marked \* are probably reached by the author's loops and chains (I ran programs of the same description, not the author's own), so 56 remain for the whole panel.

Reached, against my prediction: repeated operand (172 runs), interned hits (1,778), operands over 64 bits (1,002), computed naturals over 64 bits (372), over 128 bits (14, five programs), else by an unmapped number (178), index beyond the arity (164).
Thin: any second visit of a site comes only from an operand written once and used twice (202 runs; 8 stops there). Linked selection of a second visit: 7 runs. No loop is among the 4,956.

## 5. Own programs
SOURCE, `own_compare.py`, output `own_compare.out`. 400 random programs of my own generator and 24 by hand, up to 8 variants each, both observers, a part in both builds: **9,408 comparisons, none different** (1,734 returns, 4,250 cuts, 3,414 stops, 10 reports). They reach 63 of the 66 forms. The other three need rules.
Loops of 32 to 1,024 turns and chains of 62 and 63 calls agree. Chains of 64 and 65 calls differ, as the edition says (E3-g): the compiled program ends with its controlled stack stop. That is no agreement, and the report counts it so.

**Differences found: none.** No smallest case to give.

## 6. Planted faults
SOURCE, `planted.py`, output `planted.out`: edits in a copy of the C text, 300 variants of 0305 and 462 own runs.

| Fault | 0305 sees | Own sees |
|---|---|---|
| none | 0 | 0 |
| price: compare of unequal widths costs 1 more | 12 | 51 |
| record field: a repeated tuple says `interned` false | 20 | 26 |
| stop: a stop after the commit doesn't come | 33 | 76 |
| an undetermined deficit is called short | **0** | 1 |
| of several open analyses only the innermost is cut | **0** | 9 |
| the origin of a bare none always says visit 1 | **0** | 2 |

INFERENCE: since no run of 0305 reaches the last three forms, all 19,004 would stay green under these faults. One bit planted in the evaluator's output made all 790 returning, cut and stopped runs of a 400-document sample differ from the record. The list of forms isn't blind: on the edition's 200 start files it sees rules, failures and reports (`edition_reach.out`).

## 7. For whoever continues (PROPOSED)
- Keep `documents.py` as the missing replay: `python3 -I -B documents.py LOGS OUT.jsonl REF`, then `repeat_300.py`.
- For new programs prefer the forms of section 4 to more numbers of the same family: 424 programs reached more forms than 4,956.

**NOT RUN:** rules in compiled programs; sanitizers (also not the author's 2,000); the author's ten comparison controls, whose last two a safety stop ended (I planted my own faults, as this card asks, and used nothing of that arm); loops of 2,048 and 4,096 turns; the Windows build; the variants of the 205 refused programs.
