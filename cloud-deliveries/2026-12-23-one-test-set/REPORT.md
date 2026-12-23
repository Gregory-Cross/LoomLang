# One test set to freeze edition 3 with

**Done.** `set/` can go into the repository as it is: 163 documents, their expected records for both observers under the decided names and under today's, one runner, the sentence list with its tool, and a README. SOURCE (run):
- The reference evaluator passes all 163 with today's names. A trial evaluator with the decided names passes all 163 too.
- Compiled programs agree on 143 and are listed as NOT RUN on 20, under both rules for names. The decided names were tried in a scratch copy of the compiler.
- Of the 757 planted faults, one stays unseen: M093. Two earlier authors already argued that it changes nothing a run writes.
- That covers all your lists: 355 faults of the 132, 185 and 125 of Dot, 30 of the review, and 62 new here.
- Every sentence that the 132 test still has a test. So have the testable sentences that came into the page since then: 337 of its 504 different sentences are tested, and 167 have a reason why no document can test them.

**Still open:**
1. **Owner:** does a formed value also get its own number when it equals a value *of the document*? I took "also when an equal one was formed before" without exception (PROPOSED), as the 132 and the Lean text do. Another answer changes expected records.
2. **Before the freeze:** the evaluator and the compiler still write today's names. The trial edits are in `work/decided-names-*.jsonl`. They are a pattern, not the change itself. In compiled programs the lists of names would still grow although nothing reads them any more, so the real change should take them out.
3. **The page changes once more.** Then `set/sentences.py NEW-PAGE` lists what has no test, and `set/seal.py` seals the set again.
4. **NOT RUN:** the pinned Windows build, the probe image, compiled programs with rules, and the size of compiled stack frames, which this gcc build doesn't measure. Because of the last point a compiler from before "choices with many branches" passes the set when no digest binds it. `compiler/check_pins.py` was started and ended INCOMPLETE on Linux ("unexpected scanner tool entry for gcc.exe").
5. This work has had no independent review.

## 1. The documents

| Source | In the set |
|---|--:|
| the 132 | 128 |
| the same author's further documents (`more/`) | 7 |
| dot 0321, arithmetic in compiled programs | 8 |
| review of faults and bounds, 0304 | 4 |
| dot 0304, faults that our tests miss | 3 |
| dot 0326, E3-N6 | 1 |
| new here | 12 |

I had 1,794 documents on the table, 1,185 of them different. The choice was made among the 662 that stand in the lists, in `more/`, in the edition or are new here. It is an exact minimum (integer program) over measured faults and sentences:
- 157 documents are enough for the faults and sentences alone, with the six named below.
- 163 keep, besides, every document of the 132 that was the only one there to test a sentence. I read your rule that way.
- Six were set by hand: `canonical-is-K0` and `hash-is-H0`, because only the decided rule refuses them; two for the depth of calls; two for faults that only the old names showed (part 4).
- Four of the 132 are out, since others do their work: `a-balance-falls-from-three-digits-to-one`, `names-of-values-in-the-document`, `prices-of-sub`, `there-is-no-call-without-arguments`.
- Of the seven documents that the 0304 review recommends, three are in: J1 (`six-fields-over-analyses-rules-and-compare`), F24 and F28. A smaller one of the same review, F08, stands for J2. The faults of F27, F29 and F30 are noticed by documents of the 132 and of `more/`.
- Four documents of dot 0304 use other labels than K0 and H0. The decided rule refuses them, so I left them out.

## 2. The faults

| List | Faults | Seen by the set |
|---|--:|---|
| tests for the freeze: evaluator 247, compiled 99 | 346 | all |
| the same, mistakes in the decided rule | 9 | all |
| dot 0304 | 185 | all but M093 |
| review 0304 | 30 | all |
| dot 0321, compiled | 125 | all |
| new here, for sentences new to the page | 50 | all |
| new here, written blind (part 5) | 12 | all, after a repair |

Each was planted at commit e28a039 and met by the real runner, not only by a comparison of digests (`work/results/`). Two compiled faults (A31, S31) don't compile with this gcc as they were written; I left out a condition that is never true.

## 3. The expected records

- They come from today's evaluator and were translated. The translation equals the trial evaluator byte for byte on all 163. 34 documents have other records under the decided names.
- 41 were worked out by hand from the page and frozen by digest before the comparison: 0 differ. They hold every document that isn't from the 132, and each kind of ending: return, failure, both cuts, all three stops, report, several grounds, document error, analysis as operand. I did 26, two subagents did 15, among them the long ones, all without the evaluator. For the new documents a small desk model of the page had also given the result before.
- For each refusal the words are stored as well. A refusal for the wrong reason would pass otherwise.

## 4. The runner

`cases.py` plays 49 cases, among them all you named: an empty set, a missing or extra file, a shortened list, a program that prints nothing, a wrong refusal, an old program under a new name, two sides that fail alike. All end as they must. PASS (exit 0) needs all documents, both observers, the counts of endings and a bound program. Something not run gives exit 3 and the words NOT A PASS.

An old evaluator (commit 86824fc) fails 134 documents, and is refused at once when the digest is given.

What compiled programs can't do yet, from `set/compiled.json`: 19 documents have rules; one, `calls-that-wait-for-each-other-until-the-work-ends`, needs more than the 64 calls that a compiled program can keep waiting. Up to that place its record is compared and agrees. A self call as the result goes on past 64, as the page demands.

INFERENCE: `the-context-names-a-build` is refused by the compiled side only by accident, with a Python KeyError. The refusal is right, but the reader should say it itself.

## 5. My own faults

**Evaluator, twelve.** A subagent wrote them from the page and the sources and never saw a document. The set was sealed and pushed first (commit c7e5982). It noticed ten. The two it missed got a document each: a repeated branch number that counts towards coverage, and `argument_origin` lost inside a pattern. No list had a document for either.

**Runner and expected records, sixteen:** nine in the runner, seven in the stored answers, each sealed again as if it were right. The first try noticed fifteen. `cases.py` had no case in which only one observer is wrong, so a runner that judged only the ordinary one passed. Two cases more, and all sixteen are noticed (`work/results/own-runner-and-record-faults.txt`).

**The old names hid two gaps.** I planted 508 evaluator faults a second time, under the decided names. Eight that show today didn't show there. Two were real gaps, now closed by two documents. The other six have no effect once equal values no longer share a name (E263, E264, F19, F21, M087) or never had one (M093). Two faults (E087, E262) couldn't be planted there, because they change the same lines as the rule. Compiled faults under the decided names: NOT RUN.

## 6. The sentences

`set/sentences.jsonl` binds each sentence by its section and its words; lines, order and link targets don't count. `sentences.py PAGE` was tried on the page of 724fd4f, on a page with one new and two changed sentences and everything moved down, and with a document taken away. Each time it named exactly what had changed or lost its test. For 8 sentences no fault could be planted; there a document was written for the sentence, and it is marked `written`.

One bound had no test because it takes a document of 2.4 MB: 100,000 labels below the reserved roots. `work/big_bound.py` asked both sides once: 100,000 run, 100,001 are refused.

## Files

`set/` is the delivery. `work/` holds what made it: all faults (`faults.jsonl`), `plant.py`, `new_documents.py`, `make_set.py`, `names.py` (the translation), `own_faults.py`, the desk work (`hand/`) and the results.
To build the evaluator: `sh work/build_evaluator.sh REPOSITORY NEW_FOLDER` (OCaml 4.14 on Linux).

Lessons: run an unchanged copy beside the planted ones; mine showed that a missing file made every compiled fault look noticed.
New ideas: (PROPOSED) plant every fault again after a change of the rules, not only of the code, since the old names had hidden two gaps; one denser document could replace the eight on wide numbers; let the pinned build check a definition with many branches, which no Linux build can judge.
