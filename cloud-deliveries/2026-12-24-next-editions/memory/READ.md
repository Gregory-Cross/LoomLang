# The memory limit, read by somebody who must write the evaluator tomorrow

Subject: `PAGE-MENDED.md` of dot/0633 at `36c44313` ("the draft"). E4 is the page of edition 4 with the eight patches. SOURCE is what a file says or a run printed, INFERENCE is my conclusion, PROPOSED is a text of mine.

**Verdict.** The counting rules can be written down as a program: my 30 answers, two models and the draft agree. The record can't be written yet. One line contradicts E4, five things are missing, and one rule has a consequence that the draft doesn't tell (point 1).

## A. What has to be mended first

| | Finding | Standing | Smallest mend (PROPOSED) |
|---|---|---|---|
| 1 | **A call in last place of another definition keeps its caller.** Program 15 of the shelf (three states that call each other) then has a peak of 780 for 96 digits; if the caller lets go, 19 ([other_rules.txt](other_rules.txt)). Its README says that a compiled program may need no more room for a long word than for a short one. The draft says "ordinary **logical** call" and never shows this price | SOURCE, the numbers from dot's model and a changed copy of it | an owner's choice, put with this case ([owner page](../owner/MEMORY.md), choice 1) |
| 2 | **0 shifted left stands in the wrong row.** A-d puts "every other operation that forms a value" under *sized*: WorkHold, SizePass. E4-b has `shl.zero` under *paired*, and the evaluator writes Quote, PairCheck (document O8, [small.txt](small.txt)) | SOURCE | name the rows by E4's own words: "paired: the rows that E4-b calls paired; sized: those that it calls sized, the far row of `shr` without SizePass". That stays right when integers bring new paired rows |
| 3 | **Two baselines.** The head binds the E4 page of commit `51e52c94`, the last section the eight patches of `last-lines-four`. The two E4 pages differ in three paragraphs, all on refusals, none on a price (I compared them) | SOURCE | one digest: that of the frozen E4 page |
| 4 | **"DECIDED: the edition after the seven operations."** The register says "the edition after edition 3" and leaves open whether that is the one with the seven operations. Edition 4 has answered it by leaving the limit out, but no line of the register says so | SOURCE | a line in DECISIONS, from the owner |
| 5 | **The draft replaces the frame of DESIGN §15.13** (one cell and the *most* that any path can hold, known from the text) by what the caller really keeps at that call. Better, I think: the text-based number charges for branches not taken. But the page should say that it departs, since DESIGN is an authority | SOURCE, the judgment INFERENCE | one sentence, and a change of DESIGN with the edition |

**Missing in the record.** Each would make two honest evaluators write different bytes:
1. Is there a `Release` fragment after a failed LiveCheck of a sized row? E4 writes one after ConstructionCheck. The draft speaks only of `holds_released`. PROPOSED: yes, "LiveCheck, Release".
2. `initial` is "the grant" and a pair in E4's MEMBERS. Is it still [W,C]? PROPOSED: yes; L stands in `grant` and in each LiveCheck.
3. The descriptor: a4-live needs a file and a digest of its own, or a sentence that it takes E4's.
4. The place of the `LiveCheck` fragment among the others when it passes. A-d says "before the full hold"; a table row for the sized and one for the paired form settles it.
5. One example record of a refusal, written out like that of E4-i.

**Form.** The last section ("Proposed clarification") repeats the rules in other words. Fold its one new fact (the example 1, 4, 6, 7) into A-b and drop it. *Place* means an owner in A-b and a number in A-e; the draft sees it and still uses both.

## B. My questions, and where the draft answers

| Question | Answer in the draft |
|---|---|
| Does a jump ask for anything? | no, g = 0, so it has no LiveCheck. S2 |
| Does a call ask, if no rule will fit? | yes, like any other. U1 to U5 |
| Are the arguments of a call in the live size at its check? | their values yes, their places no |
| Does a parameter hidden by a rule still count? | yes, and the rule's variable beside it. R1 |
| What if work, construction and L are all short? | work, then construction, then L; nothing is said of L. O1 to O6. *It is a choice and not in OWNER.md*: for two limits the owner decided that the second shortfall is recorded |
| A stop under the hold: does its request count in `largest_alive`? | yes. S1, S4, S6 |
| A stop after the Commit of a call that no rule fits? | E4: the plan is named, not the failure. S7, checked in the evaluator |
| Is the input counted? | no. `main(x) = x` has 1, however long x is |
| May a compiled program free the caller at a call in last place? | yes, but it must go on counting what it freed. INFERENCE: it then needs a shadow of the freed values with their sharing, so the freedom of E4-c is worth nearly nothing under this limit |

## C. Is it a test set, or fifteen tests?

**Fifteen tests, and nearer to twelve.** SOURCE ([plant.txt](plant.txt), [admit150.txt](admit150.txt)):
- The size 1 to 10 hardly ever decides anything. In 13 of the 15 families all ten sizes notice exactly the same planted changes; the two others split into odd and even (F15) and into n = 1, n = 2 and the rest (F13).
- 150 documents give 12 different patterns. Four of them, f13-03, f05-01, f07-01 and f15-02, notice whatever the 150 notice.
- The programs use reads, literals, tuples, cases, lets, branches, calls and `add`. No other operation occurs: none of the seven of edition 4, no `compare`, `sub`, `length` or `get`. No recursion waits for its result.
- All 150 are proper starts: under edition 4 the reference evaluator takes each and ends and charges as the model says. (New here; the delivery hadn't run one.)
- The hand answers are fifteen formulas in n. "150 of 150 agree" is fifteen agreements, and the blind reader's "40 of 40" four.
- Family 6 is called *unused binder*, but it doesn't notice when an unused name lets go: nothing is asked for after it.

Keep all 150, since they cost nothing. Count them as fifteen.

## D. Thirty more

[docs30.py](docs30.py) writes them, [docs30.json](docs30.json) has them with their answers. The answers were typed and pushed (commit `bc93a5c`) before any run. I had read the draft and its model, so I'm no blind reader. Then ([run30.txt](run30.txt)): **30 of 30** agree with both models at the peak, one below and one above, and wherever L doesn't stop the run also with the reference evaluator in ending and price.

| | Kind | What is new |
|---|---|---|
| R1–R8 | recursion that isn't in last place | one wait, two calls in one tuple, a sum, two definitions in turn, a call inside an argument of a jump, an unread name that waits, a call as the subject |
| U1–U5 | a call that no rule fits | at once, with something waiting, after two jumps, one call deep, one value as two arguments |
| S1–S7 | a planned stop | under the hold of a call, a jump, a product; after the Commit; before the price; deep in a recursion |
| O1–O9 | which limit is named | several short at once, at a tuple, the entry, a call, a product, 0 shifted left, and a shift whose price is never written down |
| D1 | three values made at once | two die, one stays |

## E. Planted changes

Each is a change of the text of `alive.py` in [plant.py](plant.py). The unchanged model passes all 180.

| Planted | of the 150 | of my 30 |
|---|---|---|
| what dies is still counted at the next event | **0** | 1: R4 |
| a called frame isn't counted | 40: F10–F13 | 17 |
| a shared value counts twice | 29: F04, F09, F13 | R4 U3 U5 D1 |
| an unread name lets go at once | 39: F08, F10, F11, F13 | 9 |
| a name keeps its value to the end of the call, not of its scope | 10: F07 | **0** |
| the peak itself is refused | 150 | 23 |
| a jump opens a frame | 10: F13 | R6 U3 S2 |
| the new limit is named first | **0** | O1 O2 O4 O5 O6 O8 |
| a check before a planned stop isn't in the maximum | 5: F15, even | S1 S4 |
| a rule's variable isn't counted | **0** | 9 |
| a call that no rule fits asks nothing | **0** | U1 U2 U4 U5 S7 |
| a division makes one value | **0** | D1 |

- You asked for "an unused name keeps its value". That **is** the draft's rule, so I planted its opposite, and a name that lives beyond its scope.
- So the 150 notice 7 of the 12, the 30 notice 11, both together all 12. `late` hangs on one document, and *scope* on one family.
- Five more, marked * in plant.txt: a last call lets the caller go (only R5), equal values count once, the input counts, a tuple's fields go before its check, and what dies is counted until the next *check* (8 of F13, and R4).

## F. Does a visitor understand the number?

Yes, if we show the parts; no, if we show only the sum. SOURCE [shelf.txt](shelf.txt), by the model. No evaluator has printed such a number.

**Program 04, [2, 5, 2], needs 24.** *At its fullest moment the run had walked to the end and added nothing yet. Five calls were open: the start and four steps. That is 5. Four of them were waiting, and each held on to what it still knew by name: the start its list, the three steps the list, their place in it and the number they had taken out. That is 1 + 3·3 = 10. The run had made four numbers, the places 1, 2, 3 and the length 3, which have 1 + 2 + 2 + 2 = 7 binary digits. And it was asking for 2 more, for the answer of a comparison. 5 + 10 + 7 + 2 = 24.*

**Program 03, n = 3, needs 18.** *Five open calls, 5; seven names held by the four that wait; the numbers 2, 1, 0 with 4 digits; 2 for the comparison.*

**Program 15, 1 0 1, needs 20, and with 96 digits 780.** *Four open calls, 4; nine names; three numbers with 5 digits; 2.* The visitor's next question is why a machine that only remembers a remainder needs more for a longer word. The honest answer is "because of our rule": each state waits for the next one, though it has nothing left to do. I couldn't defend that before a visitor.

Three more things that visitors will ask:
- *"Why is it so much, if my numbers are small?"* In programs 08 to 11 and 13 most of the number is names of waiting calls: 102 is the share of calls and names in the 113 of program 08, the values are 9.
- *"Is that bytes?"* No, and the input doesn't count at all. That belongs in the first sentence, not in A-f5.
- *"Can I make it smaller?"* Yes: add on the way in and not on the way back.

PROPOSED: a tool prints the peak as a line of four parts (open calls, names kept, digits and fields made, asked for) with the place in the program. The record needs one more split for it: `calls` now mixes open calls and names.
