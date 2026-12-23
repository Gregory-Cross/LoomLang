# 0356, 0357 and 0358

My expectations were written before I opened them: [EXPECTED.md](EXPECTED.md). I ran none of their scripts. Their start documents were run as data on my two evaluators (`checks/outside.py`, `results/outside.txt`). Statements are INFERENCE unless marked.

| | Verdict | In one sentence |
|---|---|---|
| 0356, how long a name keeps its value | **PASS WITH NITS** | The rule is right and is the rule of my variant; all 28 rows reproduce |
| 0357, two definitions that take turns | **PASS WITH NITS** | All 20 runs reproduce, and the modelled amounts are now confirmed by an evaluator |
| 0358, second reader for three patches | **PASS WITH NITS** | Its RETURN of the proofs is justified, but three gaps escaped it, and the quadratic time is mostly edition 3's own |

## 0356
- **Reproduced:** N under both rules, W and C for all 28 programs, each also run at N and refused at N − 1. No row differs.
- **The rule** agrees with mine at every place I looked for a trap: matching, unread payloads, outside subject, a child in both positions (its "remaining ordered child subtrees" are positions, so the first run keeps outside names).
- **Nit, rule text:** RULE.md is a single paragraph, and its shared child case is only implied. A reader who marks each site once gets it wrong. My text says it in a sentence of its own, and a planted fault covers it.
- **Nit, proof:** the invariant "every future possible read has its R holder" is what makes the rule work. It is argued in passing, not shown for each form. PROOFS.md 6 has it as a lemma.
- **Nit, owner's page:** it leans to last read without saying that only the choice of scope can be taken back. That is the best argument on the other side.
- The family with unbounded ratio is right: N is k³ + k + 3 against 2k² + k + 3.

## 0357
- **Reproduced:** result, W, C, number of events and peak of all 20 starts. The peaks came from a model for scope; the evaluator gives the same.
- **New:** under last read the pairs of definitions need 32 to 129 instead of 38 to 268, and the translated ones 22 to 46 instead of 22 to 59. The gap between the two ways shrinks, but it stays, since it is mostly rooms.
- **Nit:** the headline "result and price matched" can be read as if both forms cost the same. They matched a prediction. The translation costs 31 to 62 % more work.
- **Where I differ:** it leans to groups that the program declares. I would wait and later free all such calls, since that breaks no program and needs no new form in the language. The proof about frames is the same either way.

## 0358
- **The room repair:** confirmed. It is right and removes the exponential time.
- **Quadratic time:** confirmed, and I found where it comes from. Edition 3 without the limit grows the same way, since it finds each site by walking a list, also before the run. The room added a second such pass: 4,000 lets in a row take 4.4 s in edition 3, 8.6 s with the reviewed patch, 5.6 and 4.9 s with my two (single timings, some noise). My patch looks sites up by name, so what the limit adds is no longer quadratic. Edition 3's own part before the run, and its records, are untouched. See `results/times.txt`.
- **The jump and a stop at "commit":** right, taken into the text.

## Who is right about the proofs?

**0358 is right to return them; the review is right about the substance.** No claim of the repaired proofs is false in a run that returns.
1. "The largest of all its LiveChecks" has no meaning if there is none, as with W = 0. **0358 is right.** Taking 0 as the largest of nothing repairs it, and no other line depends on it.
2. "For a run that finished" was too vague, and false if a stop counts as finishing. **0358 is right.** Its repair, "returns normally", is narrower than needed: a run in which no rule matches can be included.
3. The sharper bound for even W is 0358's own and is right. I proved it again and reached it in every tried case for ρ ≥ 4.

What neither saw:
- **The bound is reached for ρ = 3 under scope only.** Under last read the parameters of the witness end, since nothing reads them. For ρ ≥ 4 a witness that reads them later works for both.
- **Claim 6 assumed what it had to show.** That the two rules have the same run needs that a read never finds an ended name. The review and 0358 pass over it (0358 says "requires a safe policy").
- **"No factor bounds the difference, and nothing can be lost"** needs both directions. They are now 6 and 7.

The complete proofs are in [text/PROOFS.md](text/PROOFS.md).

## The author's draft and the review
The three repairs are taken over, with these changes: the lookup in the evaluator, the sentences in `text/EDITION.md` that two fresh readers could read in two ways (see `second/*/NOTES.md`), and the proofs above.
