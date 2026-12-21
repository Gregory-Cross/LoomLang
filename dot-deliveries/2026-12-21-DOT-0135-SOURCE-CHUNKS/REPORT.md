# DOT-0135 · Bounded source acquisition

**Verdict: PASS for the synthetic checks at `928720a550f0a51cc93b88a417163b16562f5a94` only.** All 49 comparisons matched every recorded field and all 90,186 request/response pairs. Each of the four separating mutations was detected. There were no prefix identities or capped cases; the largest comparison made 8,194 read attempts against the 8,200 cap. No Loom process, reader, operating-system fault injection, or independent review ran.

## What the source commits to

| Standing | Boundary and source | Consequence |
| --- | --- | --- |
| SOURCE | `compiler/DRIVER.md:13,17–21,25,31–35`; `compiler/src/run_record.ml:34–36,41–57,113–121`; `compiler/src/driver.ml:26–47,116–121,149–151` | A fresh context is at phase `invocation` with source count sentinel `-1`, digest `None`, no entry attempt and no meter. Both limits initially use the reader default (documented as 1048576); a canonical supplied zero is an override, not absence. Accepted argv reaches `read` with a decimal source limit. Public encoding maps a negative count and absent digest to null; a real zero count is the JSON string `"0"`. The tests start after valid argv, with a host-representable source limit supplied. |
| SOURCE | `compiler/src/driver.ml:51–74,76–83,110–114`; `compiler/src/reader.mli:32–42` | Open one binary stream. Once opened, guard a single close attempt. Allocate a read chunk of 8192 and pass `min(8192,L)` as the buffer initializer's capacity argument. For retained size `s`, the request is `min(8192,L-s+1)`; a zero response certifies EOF, a positive response larger than `L-s` rejects the entire response, and any other positive response is appended. An open/read `Sys_error` becomes `Source_io` with `operation`/`system_error`. A limit stop has decimal `limit` and `observed_at_least = L+1`. `reader.mli` declares `error_code` but does not give its spellings; the comparisons record fault families and relevant facts, not guessed code strings. |
| SOURCE | `compiler/src/driver.ml:57,64–66,116–128,149–154`; `compiler/src/reader.mli:44–55`; `compiler/src/run_record.ml:113–114` | True EOF publishes the complete count **before** `Buffer.contents`. The close attempt is ordered before return to `invoke`; then `invoke` attempts SHA-256 and publishes it only on success. `Source.read_bytes` receives the same immutable bytes with the effective ceiling. A tool fault while producing the digest retains the complete count, but no digest and no reader handoff. This describes context state and the resulting fields if report encoding succeeds, not guaranteed report delivery. |

**INFERENCE.** Equality with the limit isn't an EOF certificate. The smallest two starts are `L=0,N=0` and `L=0,N=1`: both ask for one byte, receiving `0` and `1`, respectively. Only the former has present `source_bytes: "0"` and the complete empty-input SHA-256. The latter records limit `"0"`, observed-at-least `"1"`, and null complete-source fields. A positive short read isn't EOF either: at `L=1,N=1` the first `2→1` is followed by `1→0`. A check that compared only the eventual byte count could miss the omitted probe in this last case.

**INFERENCE.** Consumed and retained can differ even before accounting for the rejected byte. At `L=1,N=2` the unlimited schedule consumes two, retains zero and identifies byte index 1 (value 66) as the first disallowed byte. The one-byte schedule consumes the same two but retains one. At `L=8191,N=8192`, the unlimited schedule consumes the entire 8192-byte response without appending any of it. At `L=8192,N=8192`, the unlimited trace is `8192→8192, 1→0`; the one-byte trace has 8193 attempts, ending `1→0`. A limit stop reports a lower bound, not the file length, even if the synthetic input happens to end on that byte.

## Experiment and results

**PROPOSED check; executed as author evidence.** `FIXTURES.json` specifies 45 ordinary streams (`5 × 3 × 3`), including separate below/equal labels for `L=0,N=0`, and four abstract failures. Byte `i` is `65 + i mod 23`. The stream returns the minimum of the positive request, bytes left and the selected cap. Unlimited, one and cyclic `3,8191,2` are the only schedules. Faulting read attempts have no returned byte count; the zero response occurs only at EOF. There is no path or file associated with any synthetic stream.

`predict.py` derived the forecast before `check_streams.py` was present. Set `H = min(N,L+1)`. Before a terminal edge, taking the minimum of the request, remaining input and schedule cap is equivalent to clipping that read's uncropped capacity to `H` minus the bytes already delivered. The cumulative uncropped capacity after `k` such reads is `8192k`, `k`, or `8196⌊k/3⌋ + P[k mod 3]`, with `P=(0,3,8194)` for the cycle. For read index `i`, the projected consumed count before a non-faulting read is `min(H, capacity(i-1))`. Let `k` be the smallest index covering `H` (zero if `H=0`). If `N≤L` a true-EOF probe follows `k` positive responses; if `N>L` response `k` is rejected and the retained size is the capacity just before it. The forecast takes bytes directly from the original input. The checked model instead moves a cursor, fills a chunk, appends bytes only on the admitted branch and records publication and cleanup edges. It does not import the predictor. The checker compared every request, response count or failed response, ordered event list, and exact captured byte range, not just final counts or digests.

Each schedule cell below is **attempts / last request / last response / retained**. Consumed, retained and attempt counts in this table are model observations, not public report fields. In each `handoff` row true EOF publishes `N` as a decimal string, publishes SHA-256 of exactly the original `N` bytes, and offers those bytes at ceiling `L`. In each `limit` row there is no EOF, no identity, no reader offer, and the limit facts are `L` and `L+1`. All 45 rows attempt close once. Exact byte contents and both sides of the comparisons are in `STREAMS.json` via its lossless ASCII byte pool. The full predicted call sequences, compared pair by pair, are in `PREDICTIONS.json`.

| L | Position | N | Consumed | Endpoint | Unlimited | One byte | Cycle 3,8191,2 |
| ---: | --- | ---: | ---: | --- | --- | --- | --- |
| 0 | below | 0 | 0 | handoff | 1/1/0/0 | 1/1/0/0 | 1/1/0/0 |
| 0 | equal | 0 | 0 | handoff | 1/1/0/0 | 1/1/0/0 | 1/1/0/0 |
| 0 | above | 1 | 1 | limit | 1/1/1/0 | 1/1/1/0 | 1/1/1/0 |
| 1 | below | 0 | 0 | handoff | 1/2/0/0 | 1/2/0/0 | 1/2/0/0 |
| 1 | equal | 1 | 1 | handoff | 2/1/0/1 | 2/1/0/1 | 2/1/0/1 |
| 1 | above | 2 | 2 | limit | 1/2/2/0 | 2/1/1/1 | 1/2/2/0 |
| 8191 | below | 8190 | 8190 | handoff | 2/2/0/8190 | 8191/2/0/8190 | 3/2/0/8190 |
| 8191 | equal | 8191 | 8191 | handoff | 2/1/0/8191 | 8192/1/0/8191 | 3/1/0/8191 |
| 8191 | above | 8192 | 8192 | limit | 1/8192/8192/0 | 8192/1/1/8191 | 2/8189/8189/3 |
| 8192 | below | 8191 | 8191 | handoff | 2/2/0/8191 | 8192/2/0/8191 | 3/2/0/8191 |
| 8192 | equal | 8192 | 8192 | handoff | 2/1/0/8192 | 8193/1/0/8192 | 3/1/0/8192 |
| 8192 | above | 8193 | 8193 | limit | 2/1/1/8192 | 8193/1/1/8192 | 2/8190/8190/3 |
| 8193 | below | 8192 | 8192 | handoff | 2/2/0/8192 | 8193/2/0/8192 | 3/2/0/8192 |
| 8193 | equal | 8193 | 8193 | handoff | 3/1/0/8193 | 8194/1/0/8193 | 3/1/0/8193 |
| 8193 | above | 8194 | 8194 | limit | 2/2/2/8192 | 8194/1/1/8193 | 2/8191/8191/3 |

The following four rows are **simulations, not injections**. All have `L=N=8192`, one-byte responses and no reader offer. An error is not a zero response. Successful report delivery is not modelled. Synthetic error strings are placeholders, not host diagnostics.

| Abstract failure | Attempts | Last request / response | Consumed / retained | EOF? | Close attempts | `source_bytes` / `source_sha256` | Fault family |
| --- | ---: | --- | --- | --- | ---: | --- | --- |
| Open | 0 | absent / absent | 0 / 0 | no | 0 | null / null | `Source_io` open |
| Second read | 2 | 8192 / error | 1 / 1 | no | 1 | null / null | `Source_io` read |
| EOF probe | 8193 | 1 / error | 8192 / 8192 | no | 1 | null / null | `Source_io` read |
| Digest | 8193 | 1 / 0 | 8192 / 8192 | yes | 1 | `"8192"` / null | `Internal_error` at `read` for the chosen generic simulated exception |

The ordered boundary distinguishes the last two rows: once the final positive response has filled the buffer, a failed probe still leaves the source count unset. A successful probe publishes the count, snapshots the buffer, attempts close, then attempts the digest. The generic digest fault affects only the digest and handoff. The source separately maps `Out_of_memory` or `Stack_overflow` to their own families at the current phase; neither was simulated. There were 30 complete byte handoffs, 15 limit stops, 31 true EOF observations, 31 digest attempts (30 successful), 31 present counts (nine present zero), 30 present digests and 48 close attempts in the 49 comparisons.

| Synthetic mutation | Witness | What separated it |
| --- | --- | --- |
| Treat positive short response as EOF | `L00001-equal-one` | The correct second call is `1→0`; the mutated acquisition omits it. Only the correct path observes EOF. |
| Reject at equality | `L00000-equal-unlimited` | Correct empty input requests one byte and gets EOF; rejecting before the probe loses present `"0"`. |
| Don't probe for excess | `L00000-above-unlimited` | Correct acquisition requests one byte and sees value 65, first disallowed. Omitting the probe misses this witness. |
| Publish length only after hashing | `L08192-fail-digest` | Identical read trace and same digest fault; correct count is `"8192"`, mutant count is null. |

The first and third mutations stop at their hypothetical wrong EOF decision, before any digest invocation. No mutation computes a prefix digest. `--verify` reran the 49 simulations and four mutation checks serially and compared the regenerated evidence byte for byte. The arithmetic and byte-stream models are two author-side checks; they are not two independent reviewers or independent observations of Loom.

## Standing and next check

**NOT RUN.** Native driver and reader execution (including grammar, resolution and evaluation), real host or device errors, report writes/encoding recovery, close errors, allocation/string-size ceilings, argv-error/default/clamping cases, and an independent review. No selected cyclic row gets to a second cycle or takes a positive third response. No conclusions about other source lengths, stream schedules, or programs are licensed by this finite census. SHA-256 was used only for complete-input identity (and file bindings), not to assess any cryptographic property.

**PROPOSED.** Preserve the `L=0,N=0` / `L=0,N=1` pair and the EOF-probe/digest-failure pair as separate boundary regressions. In the development text, optionally clarify that the rejected batch is not appended even when it contains some otherwise permitted bytes. That would make the diagnostic contract easier to review without changing the report schema, retained-byte semantics, or reader handoff. No repository source, existing fixture or owner decision was changed by this delivery.
