# Review of dot/0432, one loop for a value and a row

**Verdict: PASS WITH NITS.** The definition holds up, and nothing in it is about to be built. The owner's page is replaced by [OWNER.md](OWNER.md): it asked three things that are settled or technical and left out the three that come first.

## The six questions

| Question of 0432 | The owner's? | Already settled? | Lean | Cost stated on the page? |
|---|---|---|---|---|
| 1 one price rule (pay as you go) | yes | open. SOURCE DECISIONS.md R-15 asks for a grammar and a charge of such a row, with "n + 1 once" as candidate | good. INFERENCE: header and appends cost exactly what `tuple.form` costs for the same fields, s+j+1 and j+1. The page doesn't say this, its best argument | half: only the empty row, not that paying first always costs bits(n)+1 more work |
| 2 name of an unfinished row | yes, it touches the decided "k-th formed value is value k" | not for a value formed in several payments | acceptable, with a cost that nobody named, see case B | no |
| 3 three checkpoints | no, technical | mostly. SOURCE LOOP.md L01 and TURN.md, trial standing: a turn has its own site `dK.nZ.turn` and run-wide visits. A name has no dot (PROGRAM-INPUT.md), so `.turn`, `.header`, `.append` can't clash | good, but use the existing `.turn` | yes, in terms of the inside |
| 4 which payment stands behind the answer | no, technical | by E3's rule for a bare none: the payment of the outside subject. The count is that subject. That the result is none: SOURCE DESIGN §16.6 `[decided]` | good; one gap, case D | yes |
| 5 last value without a start value | no | SOURCE DESIGN §15.4 `[decided]`: the form is `for x < e1 from y = e2 do e3`, always with a seed | good. Costs one unit for a writer who doesn't need it, case C | half |
| 6 scopes | no, technical | SOURCE §15.4: x and y are bound in the body only. The rest is E3-a's scope rule | good | no |

**Missing on the page (PROPOSED as questions 1, 2 and 5 of the new one).**
- Whether the loop comes now or later. The owner has fixed the content of the next edition.
- Whether a row is wanted at all. The design decided the loop with one value; the row is new (R-15 is still a question).
- The price of a round. SOURCE DESIGN, open questions: "What should both builds charge for a loop turn". DEFINITION.md takes (1+bits(i), bits(i)) from the trial page TURN.md without saying so on the owner's page.

Missing in the definition: what an unfinished row counts for under the coming limit on what is alive. SOURCE DESIGN §15.13: "A block is what one formation makes". A row is one block made in n+1 payments, so that sentence must be widened first. Also the unpaid comparison of index and bound: LOOP.md bounds it, DEFINITION.md only says "bounded".

## Can it wait? Yes (INFERENCE)

1. A last-value loop can be written in E3 (a3b-pair) as a self tail call, which adds no depth. The price is the difference: for numbers of width 1 a round costs 54 work and 3 construction (two reads 2, Compare 24, a read and a literal 2, Add 24, the read of the bound 1, the call 1) against 2 and 1. By hand from table E3-b, the body left out on both sides; NOT RUN.
2. A row of unknown length can't be written in E3: a tuple has the arity that is written. Pairs in pairs work, but reading place i costs i steps. So the row is the only new power, and it is the part whose rules are open.
3. The limit on what is alive is decided for the edition after E3, and its rule for a loop is `[open]` in DESIGN §15.13. Fixing the row before it means fixing it twice.

## The places that its reader named as unclear

| Place | Cured in the final page? |
|---|---|
| is "number 1" global or an example | yes, "if no earlier formation used a number in this run" |
| checkpoint before or after charging; visits at a refusal | yes, "visit 1 even if it cannot pay" |
| meaning of "non-number", order of seed and rejection | yes, but in a sentence that is hard to read |
| seed and carry in row mode; a seed without carry; may names shadow | mostly. "A seed makes a carry in either mode." Shadowing only through "despite any repeated display name" |
| fees of a round and of a filled row | no. The page gives only the empty row; REPORT.md says this is on purpose. An owner asked for "one price rule" must see the price |
| six choices, no evidence | yes, last line |

SOURCE: 0432 says that nobody read the final page anew. The new page hasn't been read by a second reader either: NOT RUN.

## Smallest cases, run on the delivered model

- **A, price.** Row of n sevens against the tuple written by hand, n = 0..3: equal after taking off the count's read and the rounds. n = 2: 17/5 against 12/3; the difference is 1/0 for the count and 4/2 for two rounds.
- **B, names.** Row [0+1]: header 1, index 2, sum 3, so value 1 holds value 3. Tuple ⟨0+1⟩: sum 1, tuple 2. INFERENCE: in E3 a formed slot always has a smaller number than its holder, so numbers alone show that no value contains itself. With the lean that is lost for rows. Neither page nor QUESTIONS.md says it.
- **C, no start value.** One round without a seed is a document error. With a seed 0 that nobody reads it returns 0 and pays 6/1.
- **D, a none as entry.** A row whose one entry is an inner loop with a wrong count: the append records payment 5 for the entry and no origin. E3-h gives a field that is a bare none its origin and no payment. DEFINITION.md must say `origin` there. A nit, since it calls its trace normalized.
- **E, pay as you go.** Two rounds at grant 8/4: paid 8/3, then stopped for work, no row.

## What I ran

| Check | Result |
|---|---|
| [replay.py](checks/replay.py): delivered model on the delivered 2,909 documents against the delivered second answers | 2,909 equal, 16,288 events, the six kinds of ending as reported ([replay.txt](checks/replay.txt)) |
| [check.py](checks/check.py): a model of my own on 3,000 other random loops, nested up to three deep, with stops | 0 different, 24,446 events, endings 1,968 return, 379 host stop, 454 construction, 199 work |
| the same with a planted fault (append without the width of the entry) | 996 different, so the check can fail ([results.txt](checks/results.txt)) |

My model was written after reading DEFINITION.md and model.py, so it is independent code but not a blind reading. It compares site, visit, request, phase, name, reference, balance and result; not the structural lines, samples, malformed documents or failed calls.

NOT RUN: the evaluator with a loop, record bytes, memory, the alternatives of QUESTIONS.md (their numbers are checked by hand where used).

## If it goes on

Keep DEFINITION.md as the draft. Change three things: sites `.turn`, `.header`, `.append`; the origin of a none entry; one sentence on the numbers of a row and its parts.
