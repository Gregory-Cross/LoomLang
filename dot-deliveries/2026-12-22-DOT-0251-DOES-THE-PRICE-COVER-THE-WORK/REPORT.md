# Card 0251 — does the price cover the work?

**STOPPED — a source-closure premise for the requested exact C work and memory theorem is absent from the sealed input set.** No partial row table, completed theorem, installed-work claim, or replacement price is delivered. The deterministic stop follows the card's instruction to stop rather than deliver the remainder when any point cannot be answered in full.

## The first blocking premise

**SOURCE.** All 21 named public input blobs were acquired individually at public LoomLang commit `7bae139e15a710fc57c1136afbb8a795c8b267cc` and independently rehashed in the cloud; all 21 matched the sealed digests. No imports were followed, no repository code was executed, and no additional source was opened.

**SOURCE.** `compiler/m2/editions/E3/EDITION.md:19–47` provides the numerical work and construction prices for the edition's stated rows. In particular, lines 23 and 44 price natural Add and Sub by widths and reservations. The named `compiler/m2/runtime/a1_nat.c:7–27,42–47,49–73,78–114` provides the quote, comparison, bit-size scan and word emission kernels. These bodies are available to count.

**SOURCE.** The successful natural arithmetic path does not end with those kernels. In `compiler/m2/runtime/a1_runtime.c:1242–1250`, it allocates the result, reserves the digits, performs the arithmetic fill, and then calls `m1_nat_width(&b->n,&b->width)` before content lookup. This width call is on the normal successful path, not merely on a fault or diagnostic path. On a new name, lines 1257–1265 call `make_key`; lines 155–164 show that this function calls `m1_nat_copy`, and that cleanup calls `m1_nat_clear`. Length follows the same key path at lines 1359–1370. The normal allocation, retention and release paths also invoke `live_allocated`, `live_acquire`, `live_release` and `live_freed` (lines 82–95, 1075, 1101, 811). The static source scan of the 21 allowed files finds calls but no definitions for these functions. See the source-only audit log.

**INFERENCE.** Even a healthy Add with one-bit natural operands is enough to require the missing width-check implementation. The edition determines the requested price and the mathematical width of the result; neither fixes the number of host reads, writes or loop iterations used to obtain that width. For an ordinary nonzero natural represented by words, a mathematical width function may inspect only a canonical highest word, or visit each stored word and obtain the same result. This is a distinction between possible implementations of the same function, not a claim that either implementation is actually installed. The sealed callers and tariff do not identify the implementation. The card asks for exact source-counted work formulas and proved **largest** quotients, not an arbitrary cost assigned to an opaque call. Counting each opaque call as one operation would silently change the quantity whose relation to the allowance is to be proved.

## Other mandatory evidence boundaries

**SOURCE.** `a1.h:3–4` includes the opaque labels `live.h` and `a1_nat.h`, neither in the card's input list. `a1.h:32–48,83–85` places `m1_nat` directly in both a value block and a durable key. `a1_runtime.c:82–87,155–164` uses `sizeof(block)` and `sizeof(key)` and a separate digit-copy operation. The `sizeof(size_t)==8` assertion at runtime line 11 does not define the missing natural declaration or the physical allocation model.

**INFERENCE.** The bytes-alive theorem cannot be closed from logical construction prices and an incomplete representation declaration. It needs either the missing declarations and allocation/lifetime facts or a separately stipulated abstract memory measure that explicitly excludes the unaccounted physical sizes. It cannot be asserted as an exact physical-bytes theorem.

**SOURCE.** The projection/record natural formatting calls `m1_nat_decimal` at `a1_records.c:66–71`; `append` at lines 15–37 grows and copies the buffer. Putting output bytes in a separate column does not license attributing zero work or zero temporary storage to these routines. The actual bytes produced and their formatting costs are separate quantities.

**SOURCE.** `machine/calls.py:7–14` imports `DEPTH`, `E3_PROFILES`, `SELECTOR` and other symbols from the opaque module label `a1_emit`; it also imports the opaque labels `a2_export`, `a2_subject` and `choices`. Lines 739–748 and 765–796 explicitly depend on `DEPTH` for sizing the ticket/position/frame chains. Lines 1323–1343 depend on profile/selector and start-processing imports. The named printer text can be read, but cannot establish the complete generated runtime image and its installed constants without those bindings.

**INFERENCE.** Conditional source-level cost analysis of the visible kernels is possible, but the source closure needed for the requested exact normal-path machine-count theorem is not present. This is an input insufficiency, not a claim of an implementation error or an unbounded actual run.

## Exactly what remains undone

- Point 1: the count convention is stated by the card, but no complete accounting of normal runtime operations and separate output bytes is established.
- Points 2 and 3: a complete per-form formula table and the proved maximal work/price quotients do not follow from unresolved normal-path calls.
- Point 4: the complete cost inventory for lookup, return, site comparison, image checking and copying cannot be established from a partial source closure.
- Point 5: the total-run theorem cannot be inferred from an incomplete row table and no exact maximum over its assumptions.
- Point 6: no physical-memory theorem is established.
- Point 7: no complete exception/repair list is proposed as though the missing cases had been counted.

**PROPOSED.** For a replacement card, bind the declarations behind the named `a1_nat.h` and `live.h` includes and the actual definition sources of the named natural/lifetime functions above; bind the generated-image constants/flags and any emitter sources on which the agreed accounting depends. Specify whether library allocation, copying, comparison, conversion and formatting calls count by their implementation or by separately stated abstract cost contracts, and specify the target data-layout and accounting assumptions for physical bytes. A narrower alternative is to explicitly ask only for counts in the visible arithmetic kernels, with all helper cost functions left symbolic. The latter would not be the originally commissioned machine theorem.

This status is author evidence only. No build, install, acceptance, reviewer decision, native test, scale experiment, or closure of any claim was performed.
