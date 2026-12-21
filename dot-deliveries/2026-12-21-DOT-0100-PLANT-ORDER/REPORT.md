# SEALED: ordered-recorder selection, portable author evidence

**INFERENCE.** At the pinned LoomLang commit, all 66 row transpositions preserve digest lookup and permitted-pair membership but fail the proposed positional pin model. All 108 frozen model fixtures match their predictions. The model and the separate text cross-check bind the same 12 starts and 17 selections. This is not a verdict on any private checker, generated image, or installed recorder.

## Sources and scope

- **SOURCE:** [a1_recording.py:5–24](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/m2/development/a1_recording.py#L5-L24) declares 12 ordered digest rows. The initial gate refuses unless the mode is development and the plant is a member of the tuple for that digest. Unknown digests default to the empty tuple. Lines 25–96 go beyond this gate: the recorder also copies units, checks anchors and checks source hashes. None of those operations were used as a proxy for this test.
- **SOURCE:** [test_a1_recording.py:16–30, 108–119](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/m2/development/test_a1_recording.py#L16-L30) gives the `CASES` roster. Lines 108–119 iterate the declared paths and plants through one development-mode loop. The selection-refusal cases at lines 135–146 are separate. We read the source as data, not as executed evidence.
- **SOURCE:** [OPEN-ITEM.md:161](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/m2/OPEN-ITEM.md#L161) records that the check compares table rows by position and credits PINREV with the row-exchange finding. The item calls for a comment. We did not read or reconstruct PINREV's implementation or decide the open item.
- **SOURCE:** `INPUT_BINDINGS.json` fixes the public commit and all 15 named blobs. The cloud checker rehashed the raw bytes, independently of comments, aliases, path order, or JSON re-encoding. `PLANT-ORDER.json` includes the one-based literal ordinal, exact path, SHA-256, line, tuple, and pair-by-pair `CASES` membership. Only these files were considered. Accessed 2026-12-21 UTC.

## Population and the separating case

**SOURCE + INFERENCE.** The start digest join is bijective. The literal has 12 distinct keys and 17 distinct permissible pairs: AG01 has six entries (null, A13, IN1, A14, GROW_PROJECTION_1 and GROW_PAID_1), CB1 has CB3, G05 has TP2, and the other nine starts have just null. The `CASES` tuple matches the complete permitted tuple for each of its ten named rows; all 15 of those pairs are present. The two uncovered selections within that loop are **LET3/null and LET4/null**. No claim about tests outside this roster follows.

**INFERENCE.** Swap just LET3 and LET4, the first two literal rows. Their digests differ and both values are the singleton `(None,)`. On each digest the resulting lookup returns exactly the old tuple, and the allowed pairs in every mode are unchanged. At the first ordered position the digest is now LET4's, not LET3's, so the positional model distinguishes the tables. No distinct row swap exists with fewer than two rows. More generally a transposition of two complete rows preserves the function from each digest to its exact tuple, while with distinct keys the first affected ordinal cannot agree. This accounts for all 66 distinct swaps, including swaps involving AG01.

**PROPOSED.** Bind each ordered pair `(digest, exact plant tuple)` to its one-based position. Validate lowercase digest syntax, supported plant kinds, and unique keys and tuple members before any dictionary conversion. Bind each digest to the raw SHA-256 of the explicitly listed start bytes. Require the exact population, then compare positions and each complete tuple in sequence. The ordered reference comes from the sealed source, not from `CASES`. When a separate request names an expected start path, compare its raw digest with the offered digest. That request binding is not a new check attributed to the public recorder gate.

**PROPOSED comment (text only):**

```python
# Preserve these rows in order: the pin check compares them by position.
# instrument() uses digest lookup and plant membership, not row order.
```

## Portable replay

**INFERENCE.** Predictions and all fixture expectations were written before replay. The checker passed every fixture within the 120-fixture bound:

| Fixture group | Actual allowed/refused or comparison result |
|---|---|
| 17 development requests | 17 allowed by the model of the selection gate |
| Same 17 in production mode | 17 refused |
| 66 distinct complete-row transpositions | 66 preserve exact keyed tuples, 66 preserve allowed-pair sets, 66 refuse at a changed row position |
| Eight supplemental controls | Eight matched the expected separation or refusal |

**INFERENCE.** First deciding relation per supplemental control:

| Control | Actual result |
|---|---|
| Repeated literal key | `DUPLICATE_KEY`, before dictionary construction |
| One new, syntactically valid stale digest | `START_POPULATION`; lookup and membership also differ |
| AG01 loses null | `PLANT_TUPLE`; lookup and membership also differ |
| AG01 duplicates a member | `DUPLICATE_PLANT`, before dictionary construction |
| AG01 reverses its tuple | `PLANT_TUPLE`; member set unchanged, exact keyed tuple changed |
| LET4/null offered where LET3 is named | Gate allows, but `SELECTED_START_BINDING` refuses; same tuple is not same start |
| Boolean in the plant tuple | `PLANT_KIND` |
| G08/CB3 crossed pair | Gate refuses |

**INFERENCE.** `CHECK-RESULTS.json` records every fixture ID and actual outcome. `RUN.log` records the clock, versions, invocation, input/fixture/checker hashes and exit status. A separate, narrow literal-text and raw-byte parse corroborated the 12 rows, exact values and path bindings, and ten `CASES` rows, without calling the AST checker. Both checks are author evidence from the Dot, not independent team review.

**NOT RUN.** No private pin checker or source outside the listed blobs; no repository tests, repository imports, recorder generation, native build or launch, probe run, compiler behaviour claim, installation, counterparty acceptance or open-item closure. No cap reached.
