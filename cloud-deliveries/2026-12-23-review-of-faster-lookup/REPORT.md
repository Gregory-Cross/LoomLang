# Which of the seven results can be relied on?

**No patch of 0378 changes a byte of the evaluator's answers in anything run here, but none can be installed as delivered.** If you want the faster lookup, take two of the five: `0378/TAKE.patch`. No program we have needs it yet. Of the six results on the language, five pass with corrections and one goes back.

| Result | Verdict | Rely on it for | Don't rely on it for | Correction |
|---|---|---|---|---|
| **0378** faster lookup, five patches | **PASS WITH NITS** for answers; not ready to install | The same records, messages and exits | The probe image: the author didn't build it, and ten bound streams change | `0378/TAKE.patch` (sites, then scope) |
| **0373** real multiplication | **PASS WITH NITS** | Same answers and much less work once numbers aren't tiny | "Only a zero factor loses": 1·1024 costs W 106 before, 124 after. A whole checker can lose too | `0373/errata.patch` |
| **0374** a text becomes a program | **RETURN** as a tool | Programs with ordinary names, there and back | Any other name. Smallest: a site named `end` gives a text that its own reader refuses | `0374/notation.patch` |
| **0379** one notation read aloud | **PASS WITH NITS** | COMPACT and NESTED as another way to write a valid program; the price list | Malformed programs (silently mended); any ranking of the forms | `0379/corrections.patch` |
| **0380** taking turns | **PASS WITH NITS** | The theorem below, for a later rule | "Same answers at every store limit": false, as the author says | `0380/corrections.patch` |
| **0382** rules instead of branches | **PASS WITH NITS** | The rewritten programs and their prices | The advice outside his examples | `0382/corrections.patch` |
| **0383** every small program | **PASS WITH NITS** | Prices, visits, balances and stops of one operation on small values | Branches, else, a second field, recursion: never reached | `0383/corrections.patch` |

**Decisions for the owner**
1. Lookup: take sites and scope now, or wait until the pins change anyway? PROPOSED: wait, and take them along with the next change of the evaluator, such as multiplication.
2. Is it acceptable that the probe image doesn't show the reads that build a table?
3. Taking turns: does a store limit count the smaller rooms, or keep the old sum? And does the rule cover every last call, or only calls inside a cycle? PROPOSED: every last call.

**Still open**
- NOT RUN: Windows, OCaml 5.5.2, the source gate, `check_pins.py`. They need the PC.
- The corrections are written by the reviewers. Those that change a program (`TAKE.patch`, `0374/notation.patch`, the notation.py part of 0379, native.py in 0382) need another reader. After any correction the delivery's OUTPUT_BINDINGS.json must be made anew.
- The author's EXPLICIT form in 0379 uses the translator of 0374, so it has the same fault and gets the same repair.

Statements are SOURCE (read or run here on Linux) unless marked. Each result had a reader of its own, with a REVIEW.md in its folder. I did 0378 and question 2 myself, and repeated decisive rows of the others with my own code (`spot/`): the names and the malformed pattern of 0374 and 0379, the 8,192 payments, the depths of 0382, the counts of 0383. For 0373 I ran the reader's comparisons again. For 0380 I read the review and worked the counterexample by hand, no more.

## 1. The faster lookup (0378)
**Can a byte change? I found no way, by reading or by running.** The JSON reader refuses equal names before any table exists; every table keeps the first entry; no table can fail to build, so none can come before another error; names with equal hashes are still compared.

| Compared: exit, records, error output, both observers | Runs of each image | Differ |
|---|---|---|
| All 13 suites | 904 | 0 |
| 5,000 drawn documents, half of the runs refused, 598 planned stops | 10,000 | 0 |
| 243 written corners (equal names and hashes, two faults in both orders, places used twice) | 486 | 0 |

This holds for each patch, for all five together and for `TAKE.patch`.

**Do the comparisons see faults?** Of 18 planted, 12 can show. The corners see all twelve, the drawn documents five (on part of them), **the project's suites two**. Four can't show, because something else already prevents them. Two the OCaml compiler refuses. So the eleven corners named in the review belong into the tests, whatever you decide on the patches.

**The gain**, wall time in ms:

| | base | sites + scope | all five |
|---|---|---|---|
| 4,000 nested let, document check | 727 | 27 | 26 |
| 4,000 nested let, whole run | 1,520 | 328 | 333 |
| 4,000 definitions, each calls the next, check | 213 | 210 | 44 |
| 4,000 branches, whole run | 202 | 79 | 20 |
| Largest real program (1,397 places), check | 12 | 6 | 6 |
| the same, whole run | 389 | 352 | 365 |
| All 904 suite runs, s | 1.73 | 1.70 | 1.69 |

The author's numbers are right, but they are about programs of thousands of places. In the largest real one the check is 12 of 389 ms; the rest is mostly the record. The 37 ms between the images there are noise.

**Which, in which order**
1. **sites**: most gain, least text.
2. **scope**: without it, nested let stays quadratic.
3. Leave **branches**: useful only from some thousand branches on.
4. Leave **defs**: little gain alone, and it makes a comment in the source false.
5. Leave **distinct**: the probe image would run another search than the regular one.

**Readable?** sites and scope yes, after small repairs that are in `TAKE.patch`. defs and distinct make the evaluator harder to read.

**To install**, on the PC: new pins for the source, the site tables, both images and the diagnostics of ten suites. With `TAKE.patch` nine read places and one guard name leave the probe tables, and in scope the order of some reads changes.

## 2. Together with the faster records
They fit: different files, and both apply together. In 1,664 runs the old and new evaluator agreed, and so did the old and new writer wherever the program compiles. A planted fault on each side was seen.

They speed up different things. The records patch saves 13 to 25 % of a compiled program's time in five families. The lookup patch gives nothing measurable on those same small programs. Neither helps the other. INFERENCE: what costs the evaluator most is writing the record, and neither patch touches that.

## 3. Real multiplication (0373)
- **Savings: true.** Ten comparisons from own documents save 1 to 82 % of the work, with equal answers. Examples: Pell 246,640 to 55,042; the prime 7919 410,843 to 135,786. The author's totals (59.9 % on the library) are right, but a few large calls decide that sum.
- **Losses: described too narrowly.** The old prime product had a shortcut for the factor 1. The matrix checker on identity matrices gets dearer from 5×5 on (144,591 to 144,791).
- **Malformed input: true** at the public entries, in 1,348 aimed pairs and 1,656 random ones. The guards do it. The helpers alone differ, as he says: 0 times a wrong kind was 0 and is now none.
- The new programs need the draft evaluator with multiplication. The base refuses them.
- For five of the six families the old programs aren't in the branch. The reader rebuilt them, and they match the archived prices.

## 4. Calls that take turns (0380)
**False:** "same answers and records at every fixed store limit". With rooms 5, 7 and 5 and limit 12, the draft needs 17 and stops; the proposal needs 7 and returns 2.

**What remains (INFERENCE, from the proof as repaired):** replace any set of last calls that includes the self calls. Up to the first event the draft refuses for store, both runs have the same events, prices, visits and payers, and the proposal never needs more store. If the draft is never refused, both end alike. The room of a chain is at most its largest room; the values it holds have no bound.

**What the author hasn't seen:** a store limit also ended endless runs. f and g that call each other forever stop after 8 events in the draft; the proposal runs until the work is gone.

**Enough for a rule?** Without a store limit, yes: a changed sentence in E3-c and E3-g, since the records compared stay the same (3,000 own programs). With one, it is the core only. Still needed: an adopted account of the store, the decision above, a new profile name, wording for a stop right after Commit, and a checked compiled jump.

## 5. Every small program (0383)
- **Counts are right:** 5, 35, 410 and 5,525 programs, and 81,640 of size 5, from two independent listings.
- **Equal counts hid a difference.** The definition doesn't name one of its forms (the empty tuple as formation or as literal). Two readers got equal numbers and different sets.
- **Missing from the grammar:** tuples of three, other choices, else alone, calls inside expressions, two parameters, self calls, nested heads, other pools and inputs. The review has the full table.
- **What the sentence is worth:** up to size 4 no branch and no else is ever taken; that needs five places. Sixteen faults planted near the edges of the grammar were all missed. They were chosen for that, so this is no rate. Say "no difference in one operation on small values", not "no difference in small programs".

## 6. Rules (0382)
Five programs with overlapping rules, predicted from the page before running, agree with the evaluator in every compared field.

The advice is right for his examples and too coarse outside them:

| Case | Work, branches against rules | Better |
|---|---|---|
| Computed value tested 1 deep | 5 : 6 | branches |
| Computed value tested 3 deep | 7 : 6 | **rules, against the advice** |
| The whole value is used again and rebuilt | 12 : 15 | branches; missing |
| The first of 8 fields decides | 7 : 53 | branches; missing |
| An argument is dear and not needed | 3 : 49 | branches; missing |

The simple rule behind it: heads are free. Rules save every read of a tested value, but they cost the call and fetch all arguments first.

## 7. The two notations (0374, 0379)
| | Is there and back the identity? |
|---|---|
| 0374 | On 1,200 drawn programs with ordinary names, yes. Refused: names `end`, `rule`, or with U+0085, U+2028, U+2029. With the patch: 4 × 1,200, none refused, none changed |
| 0379 COMPACT, NESTED | On 1,600 programs, also with strange names and nested rules, yes. Not kept: the order of places in a definition. Refused: 1,100 nested let |
| Text to program to text | No, and it can't be: comments and short forms aren't in a program |
| Malformed programs | All of them change some silently, for example a pattern with two parts loses one. The evaluator refuses the original and accepts the mended one |

**Costs a text hides:** the values. The same 0374 text costs W 31 or 848, by whether its pool holds 1 or 2^200. And sharing: twelve nested additions that use one place twice show 13 marks and make 8,192 payments. A comment in 0374 can also hide program lines behind an invisible line break.

The readers of 0379 (seven runs of one kind of model, nearly all answers right) rank nothing: the tasks were too easy, and nobody saw rules or sharing.

**For the designers.** Treat the program as the thing and every text as a view of it; these two show that quite different texts can carry the same program, so the surface can be chosen for its readers. Keep from 0374 one name for each place that pays, since the same name then stands in the record, and its refusal to guess an ambiguous name. Keep from 0379 the mark for "this pays", but don't let it look like a price. A text that is to show costs must carry the pool or print the values, and must say at a shared place that everything below is paid again. Say in the language itself which characters end a line, refuse invisible ones, and quote keywords used as names. Require of every printer that it reads its own text back and refuses when the program differs: that one duty would have caught nearly every silent change found here. Before choosing a surface, test rules and sharing with readers, on tasks that some of them fail. (PROPOSED)

## 8. Inputs for the tests
| From | Inputs |
|---|---|
| 0378 | The eleven corners in section 9 of its review; first `hash-unknown-definition`, `one-spelling-two-binders`, `repeated-parameters-pqp` |
| 0373 | Identity 5×5 and zero 4×4; `mul(1,1024)`; library `mul(0, zrow.0(⟨⟩))`; 0·2^20 at grant (39,2); 13·9 at (118,7) |
| 0374, 0379 | Places named `end` and `rule`; a name with U+2028; a pattern with two parts; equal programs with pools 1 and 2^200; 1,100 nested let; twelve nested shared additions |
| 0380 | The cases numbered in its review, with its three stops between two turns |
| 0382 | Programs P2, P4, P5; head `a.0` on `a.0(5)`; heads 28 and 29 deep |
| 0383 | The 16 witnesses in `beyond.py`, before the author's hundred; a definition that returns a bare none |

## 9. To repeat
Each review ends with its commands. The evaluator: `sh shared/build_reference.sh REPO FOLDER`. For 0378: `stage.py`, then `suites.py`, `compare.py`, `corners.py`, `probe_lines.py`, `timing.py`, `real.py`, `together/both.py`. My expectations, written before the author's arguments, are in each `EXPECTED.md`; for 0373 its reader had already read three of the author's pages by mistake.

Lessons: plant the faults before trusting the zeros; here the project's own 904 runs saw two of twelve faults in names and scopes, and equal counts in 0383 hid unequal sets.
New ideas: PROPOSED (1) every printer of programs reads its text back and refuses on a difference (exporters, playground); (2) list small programs by what they must reach, a branch, an else, a second call, and take the smallest of each (0383's successor); (3) report with every speed-up the largest real program beside the made-up ones (card template).
