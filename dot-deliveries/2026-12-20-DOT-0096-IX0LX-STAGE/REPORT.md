# SEALED — portable IX0Lx first-difference witness only

**INFERENCE.** Given successful entry, staging and the specified last-owner release, both observers should first differ at the outer Sub's Stage: record **6**, fragment **5** (zero-based), d0.n0, visit 1. The healthy lookup names zero as formed 1 (hit); the IX0Lx lookup names the same zero as formed 2 (miss). Two exact historical metadata joins agree. Both synthetic positives and all 32 control expectations matched. **NOT RUN:** native emission, historical byte or prefix replay, and the generated release-site proof. The open item is not closed.

## Bound start and independent ownership argument

**SOURCE.** Exact public LoomLang pin 928720a550f0a51cc93b88a417163b16562f5a94. Read the seven files in INPUT_BINDINGS.json; no other starts, recording streams, or frozen receipts. Routing evidence verified and retained privately; not published. Public object bytes matched the requested SHA-256 in the read-only check and in a separate public cloud clone. These are author source and synthetic checks, not an independent installation review.

**SOURCE.** compiler/m2/frozen/A1/addenda/POP2/starts/IX0L.json line 1 is IX0L, batch B13, metered, profile b13-pair, grants W=79 and C=2, selection [d0,n0,1]. Offered h0 admits v0=5, the only catalogue input. d0 has p0; root n0 is Sub(n1,n6), n1 is let(n2,n5), n2 is Sub(n3,n4), and n3, n4, n5 and n6 each read d0.p0. In compiler/m2/machine/call_twins.py:76–78,89–101,116–119, the IX0Lx control requires that start's exact digest, is development-only, and selects A1_PLANT_IX0C and A1_OBSERVE. The allowed source shows the flag choice, not an emitted image.

**SOURCE.** compiler/m2/runtime/a1_runtime.c:25–49,50–82 separates a block holding a natural from the key's copied digits and name. At :317–376 a committed value holder increments the block count; a committed reservation links a key and advances r->formed. At :392–404,418–437,458–481, arithmetic checks operands and resources before computing the floor subtraction and looking up the resulting natural. A hit uses the found name; a miss stages r->formed+1. The same allocation path can give a new block on a hit; name reuse is not physical block reuse. At :111–148 the IX0C branch unlinks the key named formed 1 only when releasing its last block reference (b->refs==1), and does not rewind r->formed. Ordinary release retires the holder and drops the block but does not unlink that key. These are operations on the implementation's representation of the natural carrier; no change of Loom's natural sort, theory or model is inferred.

**INFERENCE.** In the successful structural walk below, p0 remains 5. The let body does not read the inner Sub's result; let returns its body value 5 to the outer Sub. On the expected no-separate-record let path:

| Expected record | Occurrence | Value or ownership consequence |
|---:|---|---|
| 0 | d0.entry | Admit 5 as h0/v0. |
| 1 | d0.n3 | Read p0=5, first inner operand. |
| 2 | d0.n4 | Read p0=5, second inner operand. |
| 3 | d0.n2 | Floor-subtract 5−5=0. The seed has no zero. First Stage misses (formed 1, interned false); on commit, insert the zero key, r->formed=1 and a single zero-value block owner. |
| 4 | d0.n5 | Read p0=5 for the let body, distinct from the temporary zero. On the specified route, the sole zero owner has moved to the let binding before the body read and is released after obtaining the body value, before n6. |
| 5 | d0.n6 | Read p0=5 for the right outer operand. After the last release, the inner zero's block has been freed on both paths. Only the healthy zero key remains. |
| 6 | d0.n0 | Floor-subtract 5−5=0 again. Healthy: key hit, reuse name formed 1. Plant: missing zero key, reserve formed 2 because the counter is still 1. |

**SOURCE.** compiler/m2/a1_compare.py:713–717 expects a separate diagnostic observation with site d0.n5, target forget-first, prefix 5 and outcome 1. That is an expectation, not an observation in this run. **INFERENCE.** If the image did not perform the stated last-owner release before the second lookup (e.g. one extra live zero owner leaves refs=2), the IX0C predicate would not fire there and the expected miss would not follow. The start syntax and helper source do not themselves verify generated O7 moves/cleanup, grants at each native boundary, that every pre-Stage byte agrees, or that a recorder produced any of these rows. The callback's exact route, serialization, and historical suffix are not established here. compiler/m2/OPEN-ITEM.md:159,171 records the missing frozen line and the revised check's standing.

## Historical binding and field-by-field specification

**SOURCE.** In compiler/m2/frozen/A1/addenda/POP2/FIRST-DIFFERENCE-R1.json, format FD-1-R1, select on (control IX0Lx, variant IX0Lx/IX0L, observer), not on list offset. Exactly one row per observer, and no other IX0Lx row. Below are the source's table indices (56/57 differ from event index 6) and the two separate source-reported preceding-record digests. They were transcribed via the exact join in WITNESS.json, **not recomputed from historical records**. The first_detector_phase string is “second Sub d0.n0 Stage / formed 2 miss instead of formed 1 hit”.

| Observer | Table index | Historical first-six-record SHA-256 |
|---|---:|---|
| ordinary | 56 | 98a5ce32da65a2d953386a94f929a19d9eb9cc901f0d7dfa0b6319b033a7a0d6 |
| linked-exact | 57 | eeff6801c50c27824c018b8b380c04ec60f6c6f9eb4e2029c35fcdc309563aff |

**INFERENCE.** The hand-derived name change, keyed by the runtime argument above, agrees with both DERIVED rows on site d0.n0, visit integer 1, record 6, fragment 5 and field reference. The minimal Stage projections below are canonical JSON; each is a fragment projection, not a line of stdout. The field named by the table is the reference; interned changes too. With sorted keys, interned can differ earlier than reference in bytes.

Healthy:
~~~json
{"interned":true,"phase":"Stage","reference":["formed",1]}
~~~

Planted:
~~~json
{"interned":false,"phase":"Stage","reference":["formed",2]}
~~~

| Layer/field | Authority and bound | What is unknown here |
|---|---|---|
| Preceding records 0–5 | **SOURCE:** a1_compare.py:93–98 requires exact equality to the bound healthy prefix and its row digest. | All historical prefix bytes, lengths of the individual records and contents. A digest cannot reconstruct them. |
| Target framing, site, visit | **SOURCE:** :102–104 requires the target line, exact canonical observed bytes, d0.n0 and an integer 1, not Boolean true. a1_emit.py:59–72 supplies the encoding only (UTF-8, sorted keys, no spaces outside strings, exact LF, no nonfinite numbers in encoding, duplicate-key refusal in decoding). | Exact historical target bytes. The observer binding is per row, not a shared digest. |
| Earlier envelope | **SOURCE:** a1_compare.py:109–112 checks both value and presence versus the bound healthy event for activation, balances_before, batch, committed_prefix_before, definition, event, initial, kind, observer, occurrence, pending_arguments, pending_primitives, reading, request_prefix, source, start, start_context, trail_prefix. | Their exact historical values, absent keys and actual encodings. The start implies B13/IX0L/metered context, not a recovered envelope. |
| Prior fragments 0–4 | **SOURCE:** :113–114,643–657 check the canonical earlier fragments against the healthy row. | Their exact keys, bytes, and contents. |
| Fragment 5 | **SOURCE:** :643–657 binds healthy phase/reference/interned; :115–136 compares the full predicted fragment, changing only reference and interned in a copy of the healthy fragment. **INFERENCE:** the arithmetic value remains 0. | Additional Stage keys, spelling or encoding of the natural fields if present, and every other exact byte of the historical fragment; obtain them from the bound healthy frame at later authorized review. |
| Later fragments and records | **SOURCE:** the first-difference predicate ends after the whole expected Stage. :722–724 separately requires final LF and equal LF counts, not exact byte count or suffix bytes. The full comparer additionally checks diagnostics/exit/last commit (:712–721), transport and live fields (:729–739), and cleanup (:743–749). | No historical suffix, last commit, exit, diagnostics, equality proof or full-comparer verdict was established by this witness. |

**INFERENCE.** Only the listed envelope and earlier fragments are protected by the local comparison. Replacing more than the two Stage keys, even keeping its name and hit/miss correct, fails full-Stage comparison. Changing same-size later bytes with a correct Stage is not certified by local first difference or the equal-record-count framing. Additional production checks have other scope; this is not a claim that a modified real capture would pass the entire comparer.

## Standalone checks and executed results

**SOURCE (author run).** check_ix0lx.py verified the seven cloned blob digests, extracted the input syntax, derived the two key outcomes without consulting the table, constructed both synthetic byte pairs and ran the fixed matrix, and checked the historical table joins afterward. WITNESS.json contains both canonical pairs, independently hashed synthetic prefixes, first differing raw byte offsets, prediction versus result for every case and the separately labelled historical metadata. Prefix and Stage coordinates are checked from whole synthetic byte capture pairs; no stored table digest is used to validate them. The prefix and suffix markers are expressly not Loom stdout. No compiler module was imported and no run that produced historical evidence was replayed.

| Check | First applicable synthetic layer | Ordinary | Linked-exact |
|---|---|---|---|
| Correct predicate/witness | First Stage and framing | Accept | Accept |
| Changed earlier record bytes | Prefix equality | Refuse | Refuse |
| Swap observer's plan | Binding, even before examining bytes | Refuse | Refuse |
| Wrong site | Target identity | Refuse | Refuse |
| Boolean true for visit 1 | Strict integer visit | Refuse | Refuse |
| Changed earlier fragment | Earlier fragments | Refuse | Refuse |
| Old formed ordinal with miss flag | Exact Stage | Refuse | Refuse |
| Wrong interned flag with new ordinal | Exact Stage | Refuse | Refuse |
| Stage unchanged | Exact Stage | Refuse | Refuse |
| Missing final LF after event | Framing only | Stage accepts; refuse | Stage accepts; refuse |
| Only a post-Stage fragment changes | Exact Stage still absent | Refuse | Refuse |
| Additional later-only, same-length change after correct Stage | Outside first difference and framing | Accept both; synthetic drift | Accept both; synthetic drift |
| Extra complete record | Framing only | Stage accepts; refuse | Stage accepts; refuse |
| Noncanonical target bytes | Canonical target | Refuse | Refuse |
| Present-null earlier field in place of absent | Earlier envelope presence | Refuse | Refuse |
| Altered prefix digest alone | Prefix digest, with prefix bytes unchanged | Refuse | Refuse |
| Extra Stage key | Full Stage, not just two changed fields | Refuse | Refuse |

**SOURCE (author run).** 2 positives and 32 mutations: 26 first-layer refusals, 4 framing-only refusals and 2 deliberately out-of-scope drifts. The positive's first differing synthetic record is 6 for both observers (zero-based raw byte 653 ordinary, 677 linked-exact). The correct-Stage late drift first differs from the intended synthetic plant at record 7 and leaves the byte count unchanged (939 / 971 bytes including the final LF). Nothing is inferred about historical byte offsets. Synthetic first-six-line SHA-256 values, never used as historical values:

- ordinary: ae2b598ce3d2228dbf576dcfc98ce44a0362f18f181f5eb96deb3a9b5bd5a8a0
- linked-exact: da726717961c1fc41968e732afa44397cfb748cc82cc02b73467c9add6cc9b0e

**SOURCE (limits).** RUN.log gives the one bounded source and synthetic execution. 10-second wall-time cap, 65,536 bytes per source/stream, 16 records and 12 fragments per tested record bound, no more than 16 mutations plus one positive per observer. None of the configured caps aborted the run. To replay the synthetic tests without any repository access, from this folder:

~~~sh
python3 -B check_ix0lx.py --replay WITNESS.json
~~~

To rejoin the selected source metadata, pass a flat directory containing only the seven named public files from the exact commit, with their basenames. The runner verifies their exact bytes. Save any regenerated witness to reviewer scratch:

~~~sh
python3 -B check_ix0lx.py --sources PATH_TO_SEVEN_FILES --write REVIEWER_SCRATCH/WITNESS.json
~~~

**SOURCE (internal cross-check; author evidence only).** A separate Dot reader selected both rows at the exact pin and checked their observer/prefix, index, site, visit and Stage reference bindings. The reader checked a1_compare.py:93–137,643–657,724 independently: the final gate is LF count and ending, not a byte-length or suffix-equality check. This is not the installation team's independent review.

## Minimal later manifest review

**PROPOSED.** Keep statuses separate: derived expectation, independently reviewed manifest, measured/supplied exact stdout. At the next approved frozen-row or manifest change, first bind the start bytes, control/variant/observer, runtime/base and generated image, and verify O7 actually retires the sole zero owner before d0.n6. Then name both observers' exact healthy prefix bytes, canonical target line and fragment, with the exact expected changed fields and preservation scope. Independently test the witness using the two subtractions, raw target/prefix comparison and the scope controls above, without using this author's script as oracle. If later equivalence is wanted, bind later fragments/records separately; do not infer them from a checked first difference or LF count. No new recorder rule, frozen row update, owner decision, public equivalence claim, or installation.
