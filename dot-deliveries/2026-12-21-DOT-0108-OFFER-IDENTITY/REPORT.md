# PASS · 0108 offer identity, bounded author desk evidence

**25/25 cases matched:** 15 prepare-only accepts, 10 expected first-guard refusals. All 14 predicted byte/metadata comparisons matched, and all four comparator-lane substitutions were rejected in their own lane. This is a check of a hand-derived byte oracle against an author-written model of the named source slice. The Loom emitter and compiler were not imported, run or changed. No downstream equivalence, execution, installation, acceptance, or open-item closure follows.

## Premise and source

**SOURCE** — Public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`. The six allowed raw blobs match `INPUT_BINDINGS.json`. The raw E1 descriptor's SHA-256, `checks.json` line 1 (`descriptor_sha256`), and the E1-c text pin (`EDITION.md` line 36) all agree:

```text
5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b
```

The digest is for the descriptor bytes including their final LF, not for the K0/H0 placeholders. This was checked before the byte derivation (`logs/02-edition.log`) and again from the separate public clone (`logs/05-public-recheck.log`).

**SOURCE** — `compiler/m2/machine/a1_emit.py:59–77` gives the digest, encoder, duplicate hook, decoder and edition check. Lines 80–90 give the guards and construct the subject. Lines 91–97 build and encode the offer and return metadata. Only this range was read as compiler source; no imports or references were followed. Pinned `compiler/m2/frozen/A1/batch-A/starts/AG01.json:1` supplies the entire baseline, copied unchanged to `fixtures/base.json`. `compiler/m2/editions/E1/EDITION.md:34–42` is a proposed edition/replay contract; in particular, its additional image/receipt/replay checks are not exercised by this transform. `compiler/m2/OPEN-ITEM.md:14–16,38–42` describes A-1a's historical PARTIAL status and counts AG01 among its K1 recordings; those recordings were not read and do not confer execution credit here.

## Derivation for both program observers

**INFERENCE** — Decode the exact incoming UTF-8 with a duplicate check on every object's member pairs, including nested objects. The subject is the value removed from the **root** `program` field. Recursively emit object keys in Unicode scalar order, leave each array in its written order, compact the JSON to comma and colon delimiters without spaces, emit literal non-ASCII characters where JSON allows, and use UTF-8 without BOM and exactly one final LF. This gives the same subject for both observers:

```json
{"definitions":{"d0":{"parameters":["p0"],"root":"n0","sites":{"n0":["prim","add",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]}}},"entry":"d0"}
```

Apply that same encoding to the remaining root members with `declarations={}`, `format="M2-offer-1"`, the chosen `observer`, and `subject="<lowercase subject digest>"`. Only root `program` was removed: `context.program="FZ-AG01"`, the descriptor placeholders, profile, grant, reading, selection and fixture key all survive. The literal ordinary and linked-exact tapes are [offer-base.json](expected/offer-base.json) and [offer-linked.json](expected/offer-linked.json). They differ only in the observer **value**, so the identical input and subject do not imply an identical offer. All returned tape digests include the final LF.

| Byte operand | Bytes | SHA-256 |
|---|---:|---|
| Raw AG01 (both observers) | 688 | `8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393` |
| Canonical subject (both) | 157 | `cbb42a45e4378a25a20802c5ff3b2d0b32ce4c1255a3faa0551de1499eedaaa1` |
| Ordinary offer | 642 | `98e8c6158fde54135535bb6224283a3349bc1f755f758f8fd27b9a1df959aa55` |
| Linked-exact offer | 646 | `b733febff20ad0cfc66012b32433c63c04e056f27721dae628b735840a59d3f9` |

Returned metadata holds seven fields: the three digests `source`, `subject`, `offer`; the requested `observer`; the verified edition `descriptor`; `profile` (here `a1-add-pair`); and textual `key`. The offer's textual fixture key is `B13/AG01@<E1 descriptor digest>`; the returned metadata key is that text followed by `/metered`. If `fixture_key` is absent, metadata starts from `B13/AG01`; if `reading` is absent there is no suffix. A key is neither a raw-source digest nor a substitute for a subject or offer comparison.

## Paired results

**INFERENCE, checked** — In each of the next three columns, “changed” means both the exact byte sequence and its observed digest changed; “same” means both stayed equal. The last column is metadata other than those three digests. In all rows `descriptor` and `profile` stayed equal. BINDINGS contains the exact field values and files.

| Pair, all accepted by prepare only | Raw | Subject | Offer | Other metadata changed |
|---|---|---|---|---|
| base → whitespace, including extra final input LF | changed | same | same | none |
| base → top-order, swap root `admissions` and `batch` member positions | changed | same | same | none |
| base → nested-order, reverse pool member positions | changed | same | same | none |
| base → empty-list, make `declarations=[]` | changed | same | same | none |
| base → linked, change only observer argument | same | same | changed | observer |
| base → swap, `["n1","n2"]` becomes `["n2","n1"]` | changed | changed | changed | none |
| base → grant, `W=32` becomes `W=31` | changed | same | changed | none |
| base → reading-value, `metered` becomes `dot-0108-check-only` | changed | same | changed | key |
| base → reading-absent, drop the reading member | changed | same | changed | key |
| base → unicode-literal, add `synthetic_metadata` | changed | same | changed | none |
| unicode-literal → unicode-escaped, same `café` (literal versus `caf\u00e9`) | changed | same | same | none |
| base → mixed-good, same raw and observer, `mixed=true` | same | same | same | none |
| base → wrong-key-unchecked, append `!` to fixture key, `mixed=false` | changed | same | changed | key |
| base → key-absent, drop fixture key, `mixed=false` | changed | same | changed | key |

The Unicode inputs differ only in the representation of U+00E9: literal UTF-8 `c3 a9` vs. the six ASCII bytes `5c 75 30 30 65 39`. The canonical offers contain `c3 a9`; the test metadata string is a synthetic root payload copied to the offer, not an extra field in the returned metadata. The operand swap separates written program identity from a mathematical result: over naturals both sums are 5, but the written operand order changes both returned byte sequences while the textual key stays fixed. No arithmetic execution or trace equality was checked.

## First guard, not downstream admission

**SOURCE** — The reached order is frame length → UTF-8/JSON and per-object duplicate check → distinct pool values → observer → no reserved root member → subject encoding → edition pin → metered mixed key (when selected) → empty declarations → offer encoding and cap → metadata return. The original frame and offer caps are 8,000,000 bytes; the package uses a much smaller ceiling. Explicit root reservations apply even when a supplied value looks right.

| Synthetic case | Exact distinguishing input | First guard (a1_emit.py) |
|---|---|---|
| wrong-key-checked | Append `!` to AG01 fixture key; ordinary, `mixed=true` | 89, `mixed key` |
| reserved-format | Root `format="M2-offer-1"` | 84, `reserved` |
| reserved-subject | Root `subject` with 64 lowercase hexadecimal digits | 84, `reserved` |
| reserved-observer | Root `observer="ordinary"` (ordinary also requested) | 84, `reserved` |
| nested-duplicate | Second raw `"v1":3` inside the same pool object | 67, `duplicate key` |
| equal-pool | Distinct pool keys both hold 2 | 82, `two pool references hold one natural` |
| bad-observer | Unchanged AG01, observer argument `trial-exact` | 83, `observer` |
| nonempty-declarations | `{"d":"not-empty"}`; valid key, `mixed=true` | 90, `declarations` |
| mixed-and-declarations | Combine the wrong key and nonempty declaration edits, `mixed=true` | 89, `mixed key` |
| named-mixed | Synthetic `start="MIX3"` with old AG01 key, `mixed=false` | 89, `mixed key` |

**INFERENCE** — The smallest active-key separator here is the same wrong-key raw start and ordinary observer with only the out-of-band `mixed` flag toggled. With `false` the non-special AG01 name does not select the guard, so the same offer can carry that wrong text; with `true` it returns nothing because line 89 applies to this eligible profile. More precisely, the conditional is `(mixed OR start ∈ {MIX3, MIX4, MR-example}) AND profile ∈ {b13-pair, a1-add-pair}`. The synthetic named row shows the automatic-name alternative; it is not the pinned mixed example. The matching key returns identically with either flag on AG01. The two isolated mixed=true faults and the simultaneous row show that adding nonempty declarations does not move the first guard from 89 to 90. For lines 89 and 90 a subject can have been constructed internally, but no subject, offer or metadata is returned by a refusal.

The duplicate plant's second `v1` has identical contents. A dictionary conversion that discards object-member multiplicity would produce the baseline mapping; the actual oracle control keeps the raw duplicate and checks it before collapsing anything into that mapping. The two accepted declaration spellings address this one boundary only. The synthetic reading and payload illustrate that this transform is not a downstream parser or eligibility proof for a Loom sort, theory, model, or carrier.

## Evidence and limits

**SOURCE (author evidence)** — [Prediction seal](logs/03-predictions.log) precedes the [serial model run](logs/04-check.log) and records the same hashes for the predictions and manifest. A separate author-team derivation from raw AG01 agreed on all four baseline lengths and digests shown above. No outside independent reviewer ran this packet. The checker pairs literal byte tapes fixed without executing an implementation against a separate structural encoder/guard model. It checks the bound raw bytes, returned subject bytes, returned offer bytes, and full metadata separately. Four comparator-only plants replace those lanes one at a time and each triggers its own detector. The model does not stand in for an actual returned emitter or compiler capture.

The run reached no cap. Python 3.12.16, Git 2.56.1 and a 1 GiB address-space ceiling were recorded. Actual maxima were 765 raw, 157 subject, and 671 offer bytes. See [commands](COMMANDS.md) for the fixed file, case and process bounds.

**NOT RUN** — Actual emitter/reader/replay, reference and compiled execution, the 8,000,000-byte cap boundaries, malformed-input classes other than the selected guards, other profile populations, the actual mixed captures, eligibility of synthetic offers, installation and external independent review. No existing fixture or compiler file was changed.

**PROPOSED** — When applying E1's receipt proposal, check the exact-source, subject and offer bindings separately rather than using the fixture key as a proxy. The formatting pair separates source from both outputs, the operand swap separates subject from textual key, and the observer switch separates subject from offer. This is a proposed evidence practice, not a source change or an owner decision.
