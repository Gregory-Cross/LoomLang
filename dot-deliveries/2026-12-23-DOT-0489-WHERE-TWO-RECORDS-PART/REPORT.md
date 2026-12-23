# PARTIAL — a first-difference diagnostic, with bounded replay

**Verdict (INFERENCE):** 63 freshly reconstructed previously wrong evaluator images gave a first differing record against the fresh reference. 56 right, 7 near, 0 misleading by the frozen counting rule. Ten independent blind judgments identified their governing first-member rules, and ten transport controls passed their predicted categories. This is author evidence, not a general conformance or acceptance result. The formal completeness of the member mapping, complete independent monetary reconstruction, and arbitrary desynchronization recovery remain OPEN / NOT RUN.

## Source bindings and method

SOURCE: The public queue input bindings identify the LoomLang base and the two earlier Dot packets. All 641 expanded public files were checked individually for SHA-256 and size before use. The staged reference set of 18 files matches its source locks. See INPUT_BINDINGS.json and STAGED.json. These were fetched by the coordinating Dot from the public repository at pinned revisions; no owner's PC or extra source files were used. E3-b (price and exact arithmetic), E3-c (resolved evaluation), E3-d (pre-entry), E3-e (transitions), E3-f (comparison), and E3-h (record shape) govern the mapping; MEMBER-AUDIT.json and MEMBERS.tsv hold the page witness checks.

SOURCE: Run on Linux by Dot: OCaml 4.14.1 using the supplied workshop build adapter and its staged sources; baseline executable SHA-256 a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09. No installed or accepted run. Python 3.12.16. For mutation replay the prior bound 0483 program instrumentation, variant catalog and selector code were reconstructed; exact source hash was checked against the bound prior packet. Each compiled image was checked against the prior image hash. No changes to the original evaluator sources. The baseline build used the workshop shared build lock; mutation builds also used that lock. Replay applies a 4 GiB virtual-address-space ceiling to itself and its children; 30-second compilation subprocess timeout and 240-second selection loop cap. The run was serial, not a broad full-suite benchmark. No claim that every individual baseline/transport/audit step carried the same enforced cap.

## Actual results

SOURCE: REPLAY.jsonl contains 63 distinct selector IDs, one detected witness each (ordinary first, linked-exact fallback). 63/63 baseline hashes and exits matched the sealed expected record; 63/63 mutant binary hashes matched the previous exact images. 63 different records, 56 exact targeted-field matches, 7 account/price-family near matches for direct semantic mutations, zero unrelated first-member diagnoses. The frozen rule counts exact targeted member as right and earlier E3-b price/account consequences as near; the results do not show exact causal identification in every case. Variants without a first-difference witness were not counted as successful diagnoses. Full suite replay across every selector and both observers was NOT RUN. Evidence mutations are not all distinct semantic errors.

SOURCE: INDEPENDENT-READER.md is the separate reader's ten first-difference judgments using the start, records, tool and edition page only, blind to the fault catalog. All ten locate a governing first-member rule and support the reference member. This cannot establish later-record equivalence or fault origin. Raw working records are excluded from publication.

SOURCE: The lexical mapping audit covers 162 explicitly extracted E3-h names, all with text witnesses, across 216 mapped names overall. Across 404 sealed record streams and 3,932 LF-delimited rows, 229 distinct keys occurred, all mapped by name or the two dynamic-key contexts (choices and head_coverage). The first version of the audit used splitlines, incorrectly treating an embedded Unicode separator as a record boundary; the final scan uses literal LF. The member map was extended to cover missed observed fields and dynamic map contexts in the audit, not to adjust a replay score. The check is a name inventory over the page and corpus, not a proof that every conditional row, nested path or payload member is exhaustively and uniquely specified. That stronger completeness check is NOT RUN.

SOURCE: TRANSPORT.json records 10/10 predicted classifications: byte equality, terminal-LF loss, middle cut, broken JSON, rearranged keys, inserted space, missing line, duplicate line, altered numeric spelling (parsed type difference), duplicate object key. Alignment only uses a one-row exact byte match at the first divergence; duplicated identical identities, multiple deletions and long resynchronization are not guaranteed. A changed numeric type is flagged as a structured difference, not silently regarded as canonical equality.

## Limits of the diagnostic

INFERENCE: A JSON member path is not a unique semantic rule. The tool points to candidate edition sections; only the page and case premises decide. Its field ordering is UTF-8 key order, not causal event order within a row. The price display uses available quote operand headers or known contributions: arithmetic widths, work sum, predictable construction where available, requested and paid pairs from each record. For add/sub exact result-width construction and other cases without independent operands it does not invent a number. Full reconstruction of every price from the original start and prior events is NOT RUN. The written site lookup can be absent where the start format uses another structure; the emitted occurrence/site identity still appears when present. The program judges nothing. It is a diagnostic aid for two records, not a validator or third evaluator.

PROPOSED: Follow next with a typed path/context inventory extracted directly from the E3-h grammar and an independent operand reconstruction from resolved start and prefix. Keep the present small comparator as the first layer.

## Commands and logs

The replay scripts use one scratch card directory with its verified inputs, the workshop toolchain, and fresh prepared/build/mutbuild/work folders. Run in order:

```sh
python -B q0489/delivery/stage.py q0489
bash q0489/delivery/build.sh q0489
python -B q0489/delivery/replay.py q0489
python -B q0489/delivery/audit.py q0489
python -B q0489/delivery/transport.py q0489
python -B q0489/delivery/record-diff.py START REFERENCE OTHER
```

SOURCE: FREEZE.md predates the comparisons; FREEZE.sha256 records it. REPLAY.jsonl, TRANSPORT.json, MEMBER-AUDIT.json and STAGED.json are output logs; only line/member/category, source/image and record digests, and public rule summaries are retained here.
