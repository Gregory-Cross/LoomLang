# 0153 · Local value headers

**PASS, bounded author evidence.** Two Python models agreed on all **113,427 labelled frames**, including exact refusal class, ordered returned content and local bytes, and the modeled construction and inventory trace. All 34 successes decoded again without inventory growth. Ten synthetic changes were detected. The pinned OCaml implementation and its fixture runner were **NOT RUN**.

Public LoomLang pin: `928720a550f0a51cc93b88a417163b16562f5a94`. The seven public input digests matched; see `PUBLIC-INPUTS.log` and `INPUT_BINDINGS.json`.

## What the pinned source says

**SOURCE.** `compiler/VALUES.md:55–73` describes a private development encoding: one local ASCII header including LF, and already obtained children in order. It is not B's source grammar or an adopted wire format. `compiler/VALUES.md:11–15` distinguishes mathematical zero, the empty tuple, and the builtin none case. `compiler/src/value.mli:22–24,29–40` separates the header API, tuple snapshot, frame decoder and host-only inventory.

| Boundary | Exact source and consequence |
|---|---|
| Encode one value | `compiler/src/value.ml:23–30`: `local_header` dispatches through `header`; N uses `Natural.to_decimal`; T uses `tuple_header` on the array width; O emits exactly `O\n`. No child bytes are appended by this call. |
| Choose a decoding branch | `value.ml:116–133`: get byte length and supplied width; empty gives `Malformed_frame`; otherwise dispatch on the first byte. S returns `Reserved_sequence` before validating a suffix or calling a value constructor. A non-N/T/O/S first byte gives `Unknown_kind`, without a shape or child-count check. |
| T and O | `value.ml:122–125`: O needs exactly `O\n` and zero supplied children, then returns the existing none. T compares with `tuple_header width`, so it does not parse an incoming width into a machine integer; it forms a tuple only on exact byte equality. `value.ml:113–114` copies the supplied fields in order before interning. |
| N | `value.ml:126–132`: require zero children, at least three bytes, final LF and no multi-digit leading zero. Then extract the interior bytes. `compiler/src/natural.ml:65–80` validates all bytes as ASCII digits before the decimal fold; errors map to `Malformed_frame`. The mathematical recurrence is `x ← 10x + digit`; output is zero as one digit, otherwise an unpadded leading group and nine digits for each following group (`natural.ml:168–195`; interface at `natural.mli:8–13`). |
| Inventory | `value.ml:94–114` adds builtin none on store creation; `intern` forms a candidate and calls `find_opt` even on a reuse hit. Only a miss adds a node. O never calls `intern`. The table uses content equality (`value.ml:58–92`); tuple comparison preserves order, not just width. The supplied seven is already present at the start of each synthetic row. |

**INFERENCE.** With `k` already obtained children from the same store, let `D = 0 | [1–9][0–9]*` over ASCII bytes, and let `dec(k)` be the member of D denoting k. LF means the single byte `0a`. The complete decision, assuming the host can carry out the operation, is:

| Complete header or prefix | Child premise | Answer |
|---|---|---|
| Empty, no tag | Any k | `Malformed_frame` |
| First byte S, any suffix (including empty) | Any k | `Reserved_sequence` |
| Other first byte outside N/T/O/S | Any k | `Unknown_kind` |
| N · D · LF, no other bytes | k = 0 | Mathematical natural named by D |
| T · dec(k) · LF, no other bytes | Supplied k | Tuple with those exact ordered fields |
| O · LF, no other bytes | k = 0 | Existing builtin none; its payload is implicit |
| All remaining N/T/O cases | Any k | `Malformed_frame` |

This follows by the branch split: T's equality gives both width and spelling; N's guard excludes extra leading zeroes, and the complete inner ASCII scan excludes embedded LF, CR and NUL even if the final byte was LF. The separate Natural operation deliberately admits those extra **leading zeroes** (not the non-digit bytes): payload `3030` denotes zero and emits `30`; frame `4e30300a` is refused before decimal parsing. That is a boundary distinction, not an inconsistency. A one-byte S versus a one-byte N shows why “reject all short headers as malformed” is not equivalent.

**INFERENCE on operations.** Refusal changes neither membership nor count and reaches no value constructor, index lookup or insertion. This follows from each branch, not from constant count. On a malformed N the decimal validator can run without its fold (for example, `4e000a` with no children). Temporary string formatting/extraction is not a logical value construction. On successful N/T decodes, the node constructor and lookup still run on a repeat; the same content is already in the model carrier. Returning O is not a lookup. Neither inventory nor these checks establishes physical identity.

## What the existing public TSVs cover

**SOURCE, inert comparison.** Both `compiler/fixtures/values/cases.tsv` and `expected.tsv` have 112 matching row labels. Only lines 92–110 are labelled `frame`; no row, postfix term, or referenced fixture was executed.

| Lines in both TSVs | Printed expectations and relevance |
|---|---|
| 92–95 | Natural, empty tuple, ordered tuple and builtin none: four `ok`. |
| 96–98 | S with LF, S with fields and a bare S: three `reserved-sequence`, covering independence from suffix and child availability. |
| 99–100 | Unknown tag and empty header are distinct: `unknown-kind` versus `malformed`. |
| 101–108 | Padded/signed/non-digit N, child on N, wrong width and padded T, missing LF and extra LF: all `malformed`. |
| 109–110 | Wrong child count and suffix for O: both `malformed`. |
| 21, 33, 36, 44, 83, 86 | Adjacent evidence: padded natural equality/canonical zero, tuple order and none position matter, repeated padded/unpadded natural retains count, and distinct orders can increase count. These are not frame tests or emitted lookup traces. |

**INFERENCE.** The frame rows' expected classes match the corresponding source branches. They do not enumerate all first bytes, show CRLF or embedded NUL, or demonstrate absence of lookup with an unchanged count. A printed expectation is not an execution receipt.

## Executed finite comparison

**INFERENCE from synthetic runs.** `check_headers.py` contrasts whole-string regular languages plus numeric width against an ordered byte dispatcher plus a two-pass decimal model and explicitly instrumented content-keyed store. Both consume the same small synthetic fixture roster; the recognizer does not call the dispatcher or its decimal fold. The Python validator can stop at the first non-digit, whereas the OCaml source scans the whole payload before deciding; the model exposes entry and outcome, not byte-by-byte work. Appendix artifacts distinguish counters and streamed ordered SHA-256 digests from content equality. Each success compares the exact mathematical content and ordered children, checks re-encoding with the local API model, and repeats the decode in the same store. Each refusal compares exact class, complete before/after membership, and operation calls. Alphabet enumeration uses the given lexicographic product in fixture order, not sorting by byte; smallest witnesses are separately ranked by length, child count, raw byte order and then child roster order.

| Family | Labels | OK | Malformed | Reserved | Unknown |
|---|---:|---:|---:|---:|---:|
| Alphabet lengths 0–4 × five ordered child lists | 113,105 | 22 | 28,258 | 9,425 | 75,400 |
| Every first byte followed by LF, no children | 256 | 1 | 2 | 1 | 252 |
| Six natural and five tuple originals × six variants | 66 | 11 | 55 | 0 | 0 |
| **Total** | **113,427** | **34** | **28,315** | **9,426** | **75,652** |

All duplicate labels contributed: 44 reuse an earlier byte/child pair. The 34 successful labels are 22 naturals, 10 tuples and 2 none. First pass: 32 constructors, 32 candidates, 32 lookups and 32 insertions for N/T combined; repeats: 32 constructors, 32 candidates, 32 lookups and **zero** insertions. The decimal model was called on 138 malformed headers but never folded or interned a result for them. Every reserved row had an empty measured trace. Maxima reached were 22 bytes and ten supplied children. The ceiling was 114,000 labels, 64 bytes, ten children and 1 GiB address space, with a 120-second wall deadline. **CAPPED: no.** The same pre-written counts are in `PREDICTIONS.md`. `audit_readout.py` additionally verified the length/tag counts against the closed form and extracted the TSV labels without importing the dispatcher.

| Synthetic change detected | Smallest witnessing header hex | Children | First separating effect |
|---|---|---|---|
| Permit N padding | `4e30300a` | [] | Malformed becomes natural zero; bytes would re-encode shorter. |
| Permit T padding | `5430300a` | [] | Malformed becomes empty tuple; bytes would re-encode shorter. |
| Permit trailing bytes after O LF | `4f0a00` | [] | Malformed becomes none. |
| Drop a NUL inside the N payload | `4e00300a` | [] | Malformed becomes zero. |
| Normalize CRLF | `4f0d0a` | [] | Malformed becomes none. |
| Ignore T width mismatch | `54310a` | [] | Malformed becomes an empty tuple with different bytes. |
| Reverse tuple fields | `54320a` | [none, 7] | Order flips while the local header stays identical. |
| Validate final LF before reserving S | `53` | [] | Reserved becomes malformed. |
| Call N constructor before a short-header refusal | `4e` | [] | Refusal and inventory stay unchanged; constructor, candidate and lookup appear. |
| Add a lookup before reserving S | `53` | [] | Refusal and inventory stay unchanged; lookup appears. |

The sizing and lexicographic choices separate effects without relying on longer examples: O gives the shortest well-formed base for trailing bytes and CRLF; an inserted NUL and one real digit require a four-byte frame; a reversible order needs two distinct fields. T0 with zero children is valid, so T1 with zero children is the first mismatch at the smallest child count. Bare N/S are sufficient for premature construction/lookup or shifted precedence. The ten injected variations each reused an existing label rather than growing the census. The pack retains full observations for the witnesses and per-family ordered digests in `HEADERS.json`; the combined ordered result digest is `a7911f234df670cd7a5f31f3fd86eb79a5d04cb7c30c9275dbaff51ac845e7c3`.

## Limits and next review

**PROPOSED.** Keep separate controls for ordered content (same `T2\n` with reversed children), exact bytes (O plus a trailing byte; CRLF; NUL inside N), and refusal operations (bare S and a preseeded reuse hit). A result/count-only check misses the last two injected effects. A separate reviewer can count by length and tag, classify exact byte patterns without these scripts, and check the child order, repeat behavior and reserved prefix traces against source.

**NOT RUN.** No native compile, compiler import, existing fixture execution, whole-suite run, other scope or host resource failure, physical identity, artifact integration or independent review was run. This is a logical source derivation and bounded synthetic comparison; table implementation, fingerprint paths, host costs and Loom metering were not tested or changed. Codex G is only a proposed independent seat; availability/independence have not been confirmed, no task was created and nobody was contacted. No decision to adopt a format, change source, install anything, accept a release, or close an item follows.
