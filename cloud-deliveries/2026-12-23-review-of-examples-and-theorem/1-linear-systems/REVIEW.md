# REVIEW of result 0317: a checker for certificates of linear systems

Reader 1, Wed Dec 23 07:14:01 UTC 2026. Delivery: dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE. Line numbers are those of the delivered files.

## Verdicts
| Part | Verdict |
|---|---|
| Full checker (PROGRAM-FULL.json) and its proof | **PASS WITH NITS** (one missing sentence in PROOF.md) |
| Scalar checker (PROGRAM-SCALAR.json) and its proof | **PASS** |
| Records and prices of the 30 starts | **PASS**: all 60 raw records reproduced byte for byte |
| FIRST-EXAMPLE.md | **RETURN**: one false claim about the record, the proof is not named, and as a first public page it fails its reader |

**Can we use it?** Yes, the full checker: as a proved checker for "Ax=b has / has no solution over Q", for small integers, for data that the caller has tied to the intended system. Not for large numbers (multiplication is repeated addition), not for solvability over Z or N, and not as a solver.

**First public example?** Not this page. The full checker with a better system can be it. The scalar one should not be: it decides ax=b for a in {0,1}, and everybody sees the answer before the certificate.

## What must be corrected first
**F1. False claim, FIRST-EXAMPLE.md line 103:** "The full record includes the actual input binding".
SOURCE: the record holds the *label* of the input (`"admitted_input":"v0013"`), not its value. The systems 0x=6 and 0x=7, both under the label `rhs`, give byte-identical linked-exact records of 165,800 bytes (record_label.log). So a record alone does not say which system was certified. Replace by:
> The record names the input only by its label in the start document. Two different systems under the same labels can give the same record, byte for byte. So keep the start document together with its record: only the two together say which system was checked.

Put the same sentence beside line 117, where the page speaks of the wrong system.

**F2. The page never says why the answer may be believed.** It doesn't link PROOF.md, and it doesn't say what remains to be trusted. A mathematician asks this first. Insert after line 53:
> Why does the answer mean what it says? A [proof on paper](PROOF.md) shows: if a run of this program returns `solution` or `contradiction`, the certificate in its input satisfies the equations above. The proof has not been checked by a machine. You also rely on the evaluator following Loom's rules, and on the input being your system. You need not rely on whoever found the certificate.

**F3. The first example shows nothing, and the page doesn't say why it matters** (lines 1-12). See the replacement text below.

**F4. The way to run it is too long, and a reader can't try their own system** (lines 120-143). It needs a second page, a third package, a toolchain built from source ("may exceed half an hour") and a "workshop lock" that this page never explains. The command then compares 30 frozen files and accepts no other input. SOURCE: the repository already has a browser playground that needs no installation. Its evaluator `loom.js` runs all 30 starts with the same answers, prices and numbers of paid events (playground.log). Lead with it; text below.

**F5. Small wrong or unclear statements in FIRST-EXAMPLE.md**
| Line | Fault | Proposed text |
|---|---|---|
| 30 | "uses only comparisons, natural reads, calls and structural choices" leaves out one length and three gets, which line 86 prices | "uses only comparison, tuple length and selection, reads, calls and case analysis" |
| 37 | truth.0 is called "false witness". It is also the answer for a=2, for an extra field, a ragged matrix, a negative zero | "not accepted: a wrong certificate or malformed input. Says nothing about the system" |
| 38 | the converse is useful and missing | "not accepted, and something in the input has the wrong form" |
| 39 | a run can also stop for construction | "stop (axis work or construction): the allowance ran out; no conclusion" |
| 33 | "The old checker returned truth.1": no newcomer knows an old checker | delete the sentence |
| 46 | "would imply yb=0. Impossible" reads as broken | "If Ax=b had a solution x, then 0 = (yA)x = y(Ax) = yb, but yb≠0." |
| 118, 125, 126 | compiler, card and "old formed-name spelling" are internal matters | move to REPORT.md |
| 142 | "Digests bind captured environment, not portability" is too cautious: my build has another executable digest and gave the same 60 records | "Your executable may have another digest; the 60 records should still be the same." |

**F6. PROOF.md line 12, "Unknown choice, wrong kind or a failed guard cannot reach a positive conclusion":** true, but the reason is missing, and it carries the whole case of malformed input. Add:
> Reason: a primitive, length or get on a value of the wrong kind (get also out of range) returns option.0, and a case analysis without an else of a value of another choice returns option.0 (E3-b, E3-c). So a wrong kind never yields truth.1, and both conclusion literals lie behind truth.1 arms only.

## Proposed replacement for FIRST-EXAMPLE.md, lines 1-39
> # Believing "no solution" without redoing the search
>
> Do these equations have a solution in rational numbers?
>
> x + 2y + 3z = 1,  4x + 5y + 6z = 1,  7x + 8y + 9z = 2
>
> Somebody says no. You could eliminate variables yourself. But they can also hand you three numbers: (1, -2, 1). Multiply the equations by them and add. The left side becomes 0x + 0y + 0z, the right side 1 - 2 + 2 = 1. So a solution would give 0 = 1, and there is none.
>
> Those three numbers are a *certificate*. Finding it may be hard work and may be done by a program that you don't trust. Checking it is a few multiplications. For a rational system there is always a certificate: either a solution, or multipliers like these. Never both.
>
> This page shows a small program in Loom, an unfinished research language, that does the checking. It gets the system and the certificate and answers `contradiction`, `solution`, or that it doesn't accept. It never searches. You could check this example by hand; the point is that the same program checks any system of this form, and that each step it takes is recorded and priced.
>
> | Input | Answer | Meaning |
> |---|---|---|
> | the system above, multipliers (1,-2,1) | contradiction | no rational solution |
> | the same, multipliers (1,-2,2) | not accepted | this certificate is wrong. The system still has no solution |
> | right-hand sides 1, 1, 1, multipliers (1,-2,1) | not accepted | the sum is now 0 = 0, which proves nothing |
> | right-hand sides 1, 1, 1, x=(-1,1,0) | solution | the system has a solution |
> | x+y=1, x-2y=0, numerators (2,1), denominator 3 | solution | x=2/3, y=1/3 |

SOURCE: all five were run on the reference evaluator and in loom.js (proposed.log). Prices (work, construction, paid events): 6682, 455, 1366; 3406, 227, 726; 6675, 454, 1366; 5856, 406, 1242; 3256, 222, 731. The start documents are in starts-proposed/.

Proposed start of "Run it yourself":
> Open `playground/index.html` from a download of this repository in a browser. Nothing is installed. Under "Start document" choose "Open a file" and take `no-solution.json`. Step through the run, or go to the end. To check your own system, write its document with `make-start.py`. The playground is a second evaluator for learning; the reference evaluator decides, and only it writes the full record. Here is how to build that one: ...

`make-start.py` doesn't exist yet: it must take A, b and a certificate and write the start document, as `encode` in my realrun.py does. Editing the document by hand is no substitute: each value stands once in `pool` under a label, and the program's own constants share those entries, so changing "one" there also changes the program.

The scalar program may stay as an appendix: "the shortest record, 50 paid events, to read line by line".

## Evidence
**A. Proof.** I proved the four statements from the graph before I opened PROOF.md (EXPECTED.md). The two proofs agree.
- *Solution:* the literal is reached only if m, n are naturals, A has m rows of n signed values, b has m, d>0, z has n, and each row satisfies A_i z = d b_i. So z/d solves the system.
- *Contradiction:* the same form, y has m signed values, yA=0, yb≠0. So there is no solution over Q, nor over any field containing Q.
- *Not accepted:* the input is malformed or this certificate is invalid. Nothing about solvability.
- *Stop:* nothing about system or certificate.
- *Converse:* each well-formed input with a valid certificate is accepted if the allowance suffices, and each system has one kind of certificate.
- m=0: every d>0 with n signed values is accepted, a contradiction never. n=0: solution iff b=0, else a y exists. Unreduced fractions (d=2, z=2) are accepted, rightly. Negative zero is refused everywhere. A defect in the last row or entry only is refused, and before the certificate is read.
- Three guards are redundant: natok(m), natok(n) in the full program (`check.s026`, `check.s030`), natok(b) in the scalar one (`check.s027`). Later equality tests against a natural force the same. Harmless, no fault.

**B. Search for a wrong acceptance.** loomlite.py is my evaluator of the graph; oracle.py judges from the mathematics only.
| Search | Cases | Solution / contradiction / not accepted | Differences |
|---|---:|---|---:|
| all small systems of 10 shapes (m,n), negative zeros included | 75,140 | 937 / 14,462 / 59,741 | 0 |
| all 2x2 with entries -1,0,1, d in {1,2} | 19,683 | 818 / 432 / 18,433 | 0 |
| random up to 3x3, 0 to 3 mutations | 60,000 | 12,147 / 5,021 / 42,832 | 0 |
| scalar, all pairs of junk values and random large ones | 151,718 | 5,185 / 1,240 / 145,293 | 0 |

These are bounded searches; the general statement rests on the proof.

*Real reference evaluator* (18 staged regular sources equal the repository's lock; OCaml 4.14.1 with a few missing list functions added, build_linux.py):
- the author's 30 starts, both observers: 60 of 60 agree with loomlite on answer, work, construction and events, and 60 of 60 raw records have the SHA-256 in EXPECTED.json;
- 1,118 purchases of my own starts, also with work or construction one short: 0 disagreements with the oracle and loomlite. Counts by answer in realrun.log.

*Planted faults* (faults.log):
- full program, each of the 18 truth guards removed: 16 give a wrong acceptance that the search found; the other 2 are the redundant ones above;
- scalar program: 9 of 10, the tenth is redundant;
- swapped arms, changed literals, add for sub: each variant without a difference changes only an arm that can't be reached (x<0, index beyond the bound), makes no difference to the answer (which factor of a product counts), or concerns a redundant guard;
- on the real evaluator, with positive(0) made true, 23 of 84 purchases accept a zero denominator, and the check reports all 23.

**C. The page, as a newcomer.** Places where I stopped, besides F1-F5:
- 3: "certificate" is used before it is explained. 9: why certify 1x=1?
- 31: "fixture", "RHS", `certificate.0(1)`: the notation choice.number(payload) is never introduced.
- 75: "logical work" and "construction cells" are said not to be seconds or memory, but not what they are for. One sentence is missing: the price depends only on the program and its input, so everybody gets the same number.
- 86, 90, 93-103: "grant", "observer", "visit", "Quote", "FullHold", "Stage", "pooled", "paid prefix", "access evidence". 15 lines on the payment of one literal; the mathematics is over by line 71.
- 108: "MATCH" is explained only on line 141.
- 124: the link goes to a commit of a third branch. I read the page there; its build section leads to a fourth.
- Honest: yes, on novelty, on refusal, on the substituted system and on what was not run. Its limits are stated. F1 is the only false claim that matters.
- Would I read on? Not after line 12. The part that would keep me, "a contradiction can be certified", comes at line 46.

**Price of large numbers** (price.log, my evaluator): one equation vx=v² with x=v costs 361, 460, 1,450 and 11,350 paid events for v = 1, 10, 100, 1000. Line 70 says this correctly in words; I would print these four numbers.

## NOT RUN
- The author's scripts, replay.py included: the brief forbids it. hash.py makes the same comparison on the same starts. So the page's literal command is read, not executed.
- The toolchain installation of the linked pages. I used the system's OCaml.
- The playground in a browser: only its evaluator loom.js, under Node.
- The literature in SOURCES.md: the three addresses I tried are blocked here (403). The alternative itself needs no source; the citation of Mulders and Storjohann should be checked by somebody.
- "17 of 18 definitions unchanged" and the old prices: the old program isn't in this export. Windows, compiled runs.

Lessons: a record that names its input by a label does not identify the input; test a claim "the record shows X" by changing X and comparing the bytes.
New ideas: (1) PROPOSED: let each public example open in the playground, and add a check that its starts agree there. (2) PROPOSED: a record could carry a digest of its start document, so that record and system can't be separated; it applies to every certificate checker, also 0319. (3) PROPOSED: for a checker, publish one start per kind of refusal in which the claim is true but the certificate wrong: it teaches at once what a refusal means.
