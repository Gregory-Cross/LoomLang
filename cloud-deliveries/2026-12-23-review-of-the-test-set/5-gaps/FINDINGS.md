# Part 5: gaps of the set

**Four of the six named gaps are real (a, b, c, d), one is half real (e), one is closed (f).** Seven documents close everything found: one start of 0333, six new ones. They stand in `new-documents/`, reasons and faults in `proposed.jsonl`.
SOURCE (run): 138 planted faults, 114 in the evaluator and 24 in the compiled runtime. The set misses 46 (32 and 14). With the seven documents every one is seen, by the set's own runner.

## The named gaps

| | Would a document fail? | Evidence (faults in `results.jsonl`) | Closed by |
|---|---|---|---|
| a | **No, for a value formed in the run.** The set repeats only values of the document (`get-inside-and-outside`, `prices-of-length`). | Unseen: Ea1, Ca2 (retained once), Ea2 (second read takes no owner), Ca5 (projection leaves out the repeated access). Seen: Ca1, Ca3, Ca4, Ca6, Ea3, Ea4 | `one-formed-value-twice-in-a-tuple-a-case-and-a-call` |
| b | **No in compiled programs.** Evaluator: only a tuple, only by `names-of-formed-values-in-analysis-and-rules`, which compiled programs can't run. | Unseen: Cb3 and its three kinds (no owner where the subject was the only one), Eb1-natural, Eb1-case | `branch-variables-outlive-their-subjects` |
| c | **No.** | Unseen: Ec1, Cc2, each also for natural, case and tuple. Cc1 is seen because a value of the document loses an owner too | `a-tuple-dies-with-the-get-or-length-that-takes-it` |
| d | **Only get inside** (`a3a-runs-its-twelve-forms`). | Unseen: length (Ed1, Cd1, Cd4), get outside (Ed3, Cd3, Cd5). Seen: Ed2, Cd2, Cd6, Cd7 | the same document |
| e | **At the third position yes, at the fourth no.** One document alone does it, `six-fields-over-analyses-rules-and-compare`; its head fails there at depth 0. | Seen: R07, R10, R15, R33, R35. Unseen: R08, R11 (fourth position), R17, R22, R29 (third variable), R40, S06, S07, S08 (at depth) | `four-heads-fail-and-a-self-call-starts-at-the-first-again` |
| f | **Yes**, for the restart and for a new rejected list: `names-of-formed-values-in-analysis-and-rules` and `selected-site-name-in-two-definitions`. | Seen: R52 to R57. Unseen: R58 (starts at the last rule but one), since no self call there has three rules | the same document |

## Rules

98 faults of rule selection, frozen before they were run (`faults-frozen.txt`). The first 89 were written before any run. The nine of `faults-rules-2.jsonl` were added after the first result, for things the list had forgotten, and frozen before their own run.
- The set sees 76, the 145 starts see 69.
- All 145 have the labels K0 and H0, so none had to be changed.
- Seven faults are seen by a start and not by the set: R08, R11, R17, R22, R29, R40, S03.
- **The smallest subset of the 145 has three starts** (all smaller choices tried; 88 choices of three do it), for example R01-C, R08-N, R11-N.
- 15 rule faults are seen by neither: R48, R51, R58, R68, R73, R78, R80 to R83, R86, S06, S07, S08, S10.

PROPOSED: **add only R01-C of the 145**, bytes unchanged, as `a-ruled-call-stopped-after-its-commit-writes-no-rule-line`. The set stops a ruled call before its quote and at its hold, never after its Commit. R08-N and R11-N aren't needed beside `four-heads-fail-...`, which sees their six faults and 13 more. Without that document, add these two.

Two small documents close what is left: `a-failure-after-two-rejected-heads-names-three-arguments` (R73) and `report-a-head-that-is-too-short` (R86).

## The records of the seven

SOURCE: `desk.py` holds the values I worked out from the page (E3-b, E3-c, E3-d, E3-e) and compares; 27 checks, 0 differ. Not blind: I had seen parts of the records before.
- Checked: the order of all events and the balance after each; formed names; result or failure and its accesses by argument; debit and rest of the sample; for the rules activations, ordinals, rejected list, positions, depths, reasons, bindings and substitutions with their payments, `bound_at_prefix` and `argument_origin`; the whole report; the stop's terminal.
- NOT checked by hand: every other byte, among them the accesses of the pattern heads, whose names the page leaves to REF, and pending frames. For the four that compiled programs can run (the three on owners and the report) the compiled program gives the same bytes as the evaluator.
- `expected-new.jsonl` has the rows for `expected.jsonl`. `trial_set.py` made a sealed trial set of 170 documents: evaluator decided and today 0 failed; compiled 147 ran, 0 failed, 23 not run. `compiled.json` needs three more names under `not_run`: the four heads, the failure, R01-C.

## When compiled programs can do rules (INFERENCE)

1. The names in `compiled.json` must go out, or the run fails; the runner says so itself.
2. `four-heads-...` then also tests the owners: variables of a rejected head must leave none, two variables with one value need two, and the jump moves variables whose parameters go. The live record shows it. The faults of e, f and the owners must be planted again in the compiled side; today's evidence is the evaluator's.
3. One more document will be needed: a self call from a rule's body that goes on for more than 64 calls. The set has this only for a plain definition (`a-self-call-as-the-result-until-the-work-ends`).

## Beside this

The tree `C-decided` as given has no `compiler/m2/editions`; the runner then fails 134 documents with FileNotFoundError. With that folder copied from the repository it runs as described (143 ran, 0 failed). `plant.py` does the copy.

## NOT RUN

Compiled faults in rules; the pinned Windows build; faults under today's names; stops and refusals inside the new documents; `sentences.jsonl` wasn't extended.
R83 was planted only for neighbouring variables; I changed the four-heads document once so that it sees it.

## To repeat (SCRATCH holds the common folders, W is an empty folder)

    python3 -B plant.py SCRATCH faults-rules.jsonl W          also for the other two lists
    python3 -B meet.py SET faults-rules.jsonl W out.jsonl     the set's runner against each fault
    python3 -I starts0333.py DELIVERY W/d0333                 then meet_starts.py W/d0333 LIST W out.jsonl
    python3 -B make_documents.py FOLDER; python3 -B trial_set.py SET DECIDED TODAY new-documents TRIAL; python3 -B desk.py DECIDED
