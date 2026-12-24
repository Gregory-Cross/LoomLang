# Faults in compiled programs: what edition 4's set sees

SOURCE unless marked. Measured on Linux with [tools/bank_c.py](../tools/bank_c.py), in the way of `a4_set.py`: exit, bytes, words on standard error, live account closed. Without a fault all 552 documents end as `a4_set.json` says, in both modes. Each row: [compiled.tsv](compiled.tsv) (the drawn ones, also those passed over, with the reason) and [facts-on-e4.tsv](facts-on-e4.tsv). Counts are of production; an unseen fault was asked in development too. A count "at least" was broken off after four runs without an end.

## The 60 drawn faults

| | Taken | Seen | Equivalent | Limit or storage | Gap |
|---|---|---|---|---|---|
| Runtime | 42 | 35 | 6 | 1 | 0 |
| Emitter | 18 | 12 | 2 | 1 | 3 |
| Together | 60 | 47 | 8 | 2 | 3 |

| Unseen | Why |
|---|---|
| c-order-14, c-order-19, emitter-order-17 | equivalent: `strcmp` with its arguments exchanged and asked for 0 alone; the order of a set's names. Certain |
| emitter-price-37 | equivalent: a note of the build, which neither the offer nor the image has. Certain, by reading |
| c-order-0 | equivalent: a character below U+0020, which both readers refuse. Certain, by reading |
| c-name-6, c-case-11 | equivalent: a second test of what the emitter prints; a guard on a handle's number from the launcher. Certain for documents: only a wrong image or launcher shows them |
| c-field-7 | equivalent: a loop over blocks that a broken-off release left. INFERENCE: only a fault of the runtime leaves any. No run of the set comes there |
| c-price-8 | limit: a line above 4,000,000 bytes is written, not refused. Seen with a label of 1,500,000 letters (tried apart). Such a run is incomplete without the fault, so a set can't ask for it. PROPOSED: a start for `a4_ends.py`, whose two `record bytes` starts can't show it, since they stop earlier, at `a4_printable` |
| emitter-bound-70 | storage: a document of just 8,000,000 bytes is refused. Seen with such a one (tried apart), but it would add 8 MB to `starts.jsonl` |
| emitter-name-6 | **gap**: declarations written as an object are refused. Shown by `reads-declarations-as-object` and `report-place-as-written` |
| emitter-case-19, emitter-case-38 | **gap in the words alone**: the emitter lets a wrong schedule or two offered handles pass, and the image refuses them with exit 2 and other words. Shown by `refuses-more-in-schedule`, `refuses-no-cause`, `refuses-two-offered`, `refuses-none-offered`. `run.py` can't see it, since both refusals are matches |

The documents of these three gaps stand in `s_sentences.py`, so `c_compiled.py` doesn't repeat them.

## The facts of RUNTIME.md

113 faults: the 106 of the text checker's `facts.py` (two with moved text), and seven more (`MORE` in the script), six of them for the depth and for causes in a guard's words. The set sees 75. One has no place in an image of a4-pair and is there again in edition 4's text. 28 are gaps, all closed by `c_compiled.py`; 9 no document can show.

| Document (4 matches each without a fault) | Seen to fail with |
|---|---|
| `64-open-and-a-call-in-last-place` | a call in last place tested for its depth (K6); the origin becomes the jump's (K15); the limit at 63 (K5); the visit inside kept (K14); entry with level 2 (K2); two more |
| `64-open-and-no-work-for-one-more` | the guard goes before a cut for work (K5) |
| `64-open-and-a-hold-at-one-more` | the guard goes before a hold stop of the schedule (K5) |
| `64-open-and-a-stop-before-one-more` | the guard goes before a stop before the quote (K5); a stop ordered with the cause `stack guard` taken for the program's own (K20) |
| `many-turns-in-one-activation` | `level` grows at a jump; the set of arguments stays (K15) |
| `rules-that-call-themselves-in-last-place` | the payer is the new activation (K15) |
| `length-short-of-both`, `comparison-short-of-both` | construction checked before work (K4) |
| `tuple-short-at-its-hold` | the hold stop before the checks (K4) |
| `read-stopped-at-its-hold` | the hold stop of a read not seen (K3) |
| `no-work-but-a-stop-before` | the check of work before the stop before the quote (K3) |
| `sum-held-for-the-memory-guard` | a stop ordered with the cause `memory guard` taken for the program's own (K20); the route told by the cause's text (K19) |
| `argument-through-a-let-and-an-analysis` | a payment doesn't pass a let; nor an analysis (K3); another payment stands for a bare none (K12) |
| `bare-none-bound-by-a-let` | its origin is lost at the let (K10) |
| `two-calls-that-give-a-bare-none` | the origin kept at a return; the visit inside kept (K14) |
| `call-inside-a-second-argument` | every set has its places at the front (K7) |
| `analysis-inside-a-shared-operand` | the copies count apart (K11) |

The two that count down to the 64th activation have records of 1.4 and 1.2 MB, since every line has the start's context.

## What no document closes

| Gap | Why, and what shows it |
|---|---|
| the test of the depth itself (K5) | A call that isn't in last place at level 64 gives the program's own `stack guard` stop. `run.py` says incomplete, `a4_set.py` says DIFFERENT (tried with a 65th activation that returns, and with a stop ordered at that call's commit). With the test left out both become matches. So the set can hold: 64 open activations that pass, a jump there, and the three stops that win over the guard. The guard itself needs a judgement that expects it: `development/a1_deep.py` has one, for a3b-pair (I read its head; NOT RUN) |
| a value left in its cell after a stop (K18, two faults) | The end of the run gives it back, so the blocks are right. The live record's `held_before_close` isn't 0, for 259 and 21 documents of the set, and is 0 for all without a fault (production, observer `ordinary`). PROPOSED: `a4_set.py` asks for it in `closed`; no new document is needed |
| places not emptied (K7), the ticket's generation (K13), sets open after a stop (K18), the source of the last move (K16) | equivalent in a sound run, INFERENCE from the source as in RUNTIME.md: nothing reads them. Only a second fault or a twin that breaks a cell shows them (`development/a1_release.py`, as `facts.py` lists it; NOT RUN) |
| the strings of the text (K21, two faults) | read only in a fault. The checker of the text refuses them (SOURCE: RUNTIME.md; not run again) |

## Found besides

Five documents of `s_sentences.py` make the emitter end with a `KeyError`, not a refusal: `refuses-no-build`, `refuses-no-entry`, `refuses-no-parameters`, `refuses-no-root-no-rules`, `refuses-no-patterns`. `a4_set.py` catches `ValueError` alone, so it would break off at the first of them. The emitter must be changed before they enter the set, or they need a place of their own.

NOT RUN: the pinned compiler, Windows, `a4_set.py` itself.

## To run it again

`LOOM_TREE`, `LOOM_EV`, `LOOM_WORK` as for `lab.py`; `LOOM_FACTS` = the path of `cloud-deliveries/2026-12-23-text-checker/tools/facts.py`. From `tools/`:

```sh
python3 bank_c.py base
python3 bank_c.py drawn c order 0 28 0 1 > drawn.jsonl     # then bound 0 14, field 0 8, name 0 18, price 0 14, case 0 14, and for `emitter` the taken ones of compiled.tsv
python3 bank_c.py facts 0 2 > facts0.jsonl                 # and 1 2: about 25 minutes both, on a busy machine
grep '"seen": 0' facts?.jsonl -h > unseen.jsonl
python3 bank_c.py docs unseen.jsonl 0 1 > docs.jsonl       # with `all` behind it: the documents of every file of ../docs
python3 bank_c.py table drawn.jsonl facts?.jsonl docs.jsonl
```
