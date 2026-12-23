# Review of 0307, names by order as expected records (commit 6a3655e9041cdf5479973cf019b0ad561eae26a2)

**PASS WITH NITS.** All 40 expected records are right, byte for byte, under the literal reading of the decision. Differences found: 0, so none is left unsorted.
The set is too narrow to be the only frozen answers, and one choice needs the owner's word first.

**Usable for:** frozen answers of the changed evaluator (linked-exact), together with the 16 records added here. As they stand they also fit compiled programs.
**Not usable as:** evidence written before or apart from the evaluator. `package.py` and `forward.py` show that the 40 are the present evaluator's own output
with names rewritten. A fault that the evaluator has today in prices, visits or lines would stand in them too.

## Correct first

1. **For the owner: a value formed equal to a value of the document.** The decision speaks of values *formed* before. `RULE.md` (row "Stage, Commit publication"), Lean and I
   give such a value the next number. The pages still give it the document's name (E3-c "any catalogue zero has only ..."; descriptor `names.zero`, A07). Smallest start: N03, `add(2,2)` with 4
   in the pool: `["formed",1]`, not `"c"`. **18 of the 99 formations, in 10 of the 40 starts, hang on it** (N03, N05, N06, N07, N09, N16, N20, ZeroSeed, NoneHit-F, EmptyLen-F), and 3 of my 16
   (`open_choice.out`). PROPOSED: yes, always the next number. The other answer keeps a comparison of contents at each formation.
2. **Spelling.** The 40 keep `["formed",k]` and the profile names `a3a-pair`, `a3b-pair`. If either gets a new spelling, every record with that text changes. No record holds the descriptor's digest.
   PROPOSED: keep both. Then say in E3-c, in the descriptor's `names` and in PROGRAM-INPUT.md that k counts formations, and drop `interned`.
3. **Add what is missing** (below), at least X02 to X06, X09 to X11 and the ordinary observer.
4. When the set is frozen, say beside it that it was derived from the evaluator's records at the base commit 724fd4f.

## The comparison (questions b and c)

`translate` in `Translate.lean` goes from the NEW record to the OLD one, on a cut record (place, price, balance, operand names, key, name, and the names at the end). An old name does not
determine a new one, so it cannot turn present records into new ones. Hence four witnesses, all run here:

| Witness | What it covers | Against the author's 40 |
|---|---|---|
| Present evaluator | the author's `OLD` files, whole | 40 equal |
| Lean 4.33.0, built here from the branch: its new run | names of operands, results, keys and the end | 40 equal |
| Lean's `translate`, extended by me to whole lines (each number replaced by the old name Lean gives it, `interned` put back) | every byte, up to swapping equal values | 40 give the present record, byte for byte |
| Scratch evaluator that never looks a value up (`always_miss.py`) | every byte | **40 equal** |
| Compiled programs with eight edits of the C text to the same end (`compiled_new.py`) | every byte, no rules | **35 equal** (the other 5 have rules) |

| Kind of difference | Count | Smallest start |
|---|---|---|
| author's error | 0 | - |
| translation's error | 0 | - |
| silence of the decision or pages that makes the witnesses differ | 0 | - (N03 for the choice on which they agree, see 1) |
| format only | 0 | - |

INFERENCE: agreement of the evaluator, Lean and the author on point 1 is one shared reading, not proof that the owner meant it. A swap of two equal values in a line between the events (rule selection,
analysis) is seen neither by Lean's cut nor by the way back. There only the scratch evaluator, the compiled programs (analysis only) and my hand predictions speak.

Beyond the 40 (SOURCE, run): the ledger's digests for edition 3: 396 of 396 new records equal the scratch evaluator's, both observers, and 4 diagnostics are the same. So do the 40 starts under `ordinary`. On 3,187 starts from the Lean branch's
generators and my 16, the scratch evaluator, Lean and the way back agree in all 6,349 records.

## Coverage (question d)

SOURCE (`more.out`, `compare40.out`, `open_choice.out`): of the 40, 21 change a name, 12 only lose `interned`, 7 do not change at all. Covered well: equal sums, zeros, empties, none, orders and lengths formed twice; a dead value formed
again (N02); equal values through let, call, get and a loop; compare on two names of one value (N13) and on one (Repeat-F, a literal).

| Missing in the 40 | Why it matters | Added here (linked-exact whole, ordinary by digest) |
|---|---|---|
| A stop between two equal values. N27 to N29 have no equal pair | hold or refusal must not use up a number | X02 before-quote, X03 hold, X04 commit, X05 refused for work, X06 refused for construction |
| Rules with a changed name. MixB, N23 only lose `interned` | `ready_arguments`, `accesses`, `substitution`, `rejected` never change a name in the 40 | X09 (two rejected heads, then a binding of the second of two equals), X11 (unreached) |
| Failure with two equal arguments. N24 has one, Fail none | `argument_references`, `failure_argument` accesses | X10 |
| Equal to the input | the choice in 1 | X08 |
| Two bindings used in the other order; an analysis binding the second of two equals | first-equal and last-equal shortcuts give other bytes | X07, X13 |
| Outside subject that is the second equal; a formed empty tuple in a childless head; all constants in one record | constants by name | X14, X15, X16 |
| One run value compared with itself, then with its equal | a shortcut by name would show | X12 |
| Ordinary observer: none of the 40 | half of each purchase | all 16, and the ledger's digests |
| Compiled programs | no record in the delivery says so | 35 + 12 starts, 188 runs in both builds, all equal |

Records: `EXTRA-STARTS.jsonl`, `EXTRA-EXPECTED-LINKED.jsonl`, `EXTRA-INDEX.json` (offset, length, digest). For each I wrote the names by hand in `extra.py` before the run; all 16 came out so, and Lean agrees with all 16.

## ready-visit (question e)

It repairs an older desk model, which numbered a visit when a site is entered. The pages number it when the event is ready. It holds: the 8 stored outputs equal the present evaluator's, `f.t` has visit 1 in
activation 3 and visit 2 in activation 2, and the 8 `.expected` files equal the scratch evaluator's. No name changes in them, only `interned` goes. So it does **not** belong to the naming result. Keep its four documents
as visit controls. The author's patched model was read, not run.

## Ready to freeze? (question f)

Yes for the bytes, once point 1 is answered as read and the 16 are added. If the answer is the other one, exactly the 10 + 3 starts named must be made anew.

## Evidence and planted faults

- `compare40`: one `interned` kept 27 of 27 found, one name of an equal value 25 of 25, a name in an analysis or a binding 3 of 3, final LF missing 40 of 40.
- `lean_and_bytes`: a wrong slot name found always. A name in a structural line moved by 100: found but for 4 records of DC and DC-ordinary (257 formations), where the value 100 further on is equal. That shows the blind spot named above. The
  present evaluator in place of the scratch one: all 32 records differ.
- `extra`: the present evaluator fails at X01. `compiled_new`: with the lookup of tuples and cases left in, 32 runs differ. As they are, the compiled programs equal the present evaluator in 188 of 188 runs.
- `EXPECTED.md` was written before any of the author's rules, scripts or records were opened. Its predictions held.

## Open, NOT RUN

- The ledger's figures for the 1,327 older starts (1,215 of 0281, 100 of 0282, 12 of 0294): their documents are not in the export. The author's scripts were read, not run.
- Compiled programs with rules; storage and delivery faults; whether the evaluator may forget dead values (its table is still filled in my build).
- The scratch build and the C edits are test tools, not a proposed change.

Lessons: a way back from new to old names cannot see two equal values swapped; make the forward record by a second route.
New ideas: PROPOSED, let the evaluator's changed build and the C edits here serve as the first check of the real change.
