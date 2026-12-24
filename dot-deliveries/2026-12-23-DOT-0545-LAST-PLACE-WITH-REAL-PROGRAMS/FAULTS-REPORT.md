# Ten prior helper faults in generated native Linux programs
SOURCE actual: original 0542 `helper-faults.py` M list read via bound OUTPUT manifest member, same exact textual changes inside emitted runtime function bodies, one mutant at a time. The unmutated compiler and runtime source were available after exact contextual patch scope. For each `pass-on`, `entry-in-it`, `widens`, `wide` from patched `a1_hand.json` compile a production native ELF and a development native ELF, run both observers against exact reference. For five initially surviving mutants, run additional production kept starts `by-rules`, `waits`, `bare-none`, `at-the-limit`, `hundred` both observers. All healthy starts agreed (8+8+10=26 controls). Reference and native exit/stream digest lengths bound in FAULTS.jsonl, FAULTS-DEVELOPMENT.jsonl, FAULTS-MORE.jsonl. No PE/pinned compiler/native *gate* kept harness, source fault twins/negative plans beyond these direct native controls NOT RUN.

| Prior fault | Production & development: 4 starts ×2 observers each | Extra production | Detection by observed kept start |
|---|---|---|---|
| carry-omit-final | 8/8 DIFFERENT in each | not needed | all four |
| carry-nonempty-spare | 8/8 equal in each | 10/10 equal | none observed |
| carry-reverse | 4/8 DIFFERENT in each | not needed | entry-in-it, pass-on |
| hand-write-first | 8/8 DIFFERENT in each | not needed | all four |
| hand-holder-first | 8/8 equal in each | 10/10 equal | none observed |
| hand-no-clear | 8/8 equal in each | 10/10 equal | none observed |
| hand-no-assigned-check | 8/8 equal in each | 10/10 equal | none observed |
| receive-wrong-payer | 8/8 equal in each | 2/10 DIFFERENT | by-rules, both observers |
| receive-wrong-origin | 6/8 DIFFERENT in each | not needed | pass-on, wide, widens |
| receive-wrong-activation | 8/8 DIFFERENT in each | not needed | all four |

Six of ten actual mutated helper programs distinguish some tested kept start; four survive **this finite healthy-start native panel**, not proof that full kept tests miss them or that mutations preserve invariants. The 0542 isolated synthetic harness detected all ten, so source ownership invariants are stricter than observed answer equivalence. Some could be observationally dead under healthy conditions: stale spare array alias never read; incorrect temporary holder overwritten by receiver before read; stale callee local cells dead on return; assigned-check matters only if earlier code supplies invalid premise. `receive-wrong-payer` affects rule match records (runtime a1_rules.h uses payer), captured by extra `by-rules`; no conclusion about its untested other paths. This distinction is why mutation killing rates alone don't justify weakening a source proof. Total production+development offers 88+88 plus extra60=236 (includes healthy controls). 210 altered offers. No timeout or build failure in these panels. All output transcripts retained only as statuses/digests/lengths, not raw private records.
