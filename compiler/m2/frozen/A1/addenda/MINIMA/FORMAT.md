# A1 cumulative minima · schema 1 · R1 · PROPOSED

A stream is a finite sequence of complete LF-terminated JSON records. A binding names bytes by repository-relative path, byte length and SHA-256. Verify each table against its reviewed pin and each binding against the exact bytes before use.

## Lookup

Open `batch-A.json`, `batch-B.json`, `batch-C.json`, `AW02c.json`, `TP1.json` or `WP1.json`. Verify `source` against the installed CONTROLS.json. Within `rows` require a unique (variant, observer, build_mode) and confirm its zero-based `source_index`. Batch A’s absent mode is null. Preserve slashes inside variants. Resolve `stream` from the repository root. Identical streams can have different obligations.

Each minima row has a required JSON boolean `planted` for the control’s mutant or plant identity, independent of whether its plant fires. A `matched` row supplies `triples[0..records]` in [pool_acquired, owners_acquired, blocks_allocated] order. This status denotes a checked floor sequence. Only unplanted rows require final equality with the installed endpoint at freeze time. Reject invalid bindings, missing or duplicate keys, an invalid flag, a bad array length or a noninteger or out-of-range index.

## Applying erratum 18.2

Let k count consecutive complete byte-equal records from the start of this row’s frozen stream and the capture. No partial tail, extra stop line or later output extends k. Use the admitted pool floor at k = 0. Never derive k from child counters.

First check the expected ending against the capture, including exit, diagnostic, comparison class and, when planted, the expected first detector and phase. Then compute cleanup once. Its condition 8 always requires the floor F = `triples[k]`. Only if the expected ending holds, also require E = the installed control’s `account.minima`. The required triple is then **componentwise max(F,E)**. Otherwise it is F alone, even for a planted row. Keep the other cleanup and row checks. No endpoint is stored here.

## Special entries

- `tool-refusal` has empty stdout and no runtime account. `no-launch` has no stream. Both retain identity flags and neither has runtime minima.
- `predicates.json` binds PREDICATES.json. Each planted `healthy-alias` uses the indicated batch-C `base_source_index` for its healthy comparison and account.
- `DC6xp.json` binds the capacity rule. Add T to the key. Each planted `prefix-only` view denotes batch-C `rows[base_source_index].triples[0..records]` inclusive. Verify `stream_prefix` over those records. `derived_last` is diagnostic. No separate installed minimum exists for these views. No capacity is selected.
- `TP1-plan.json` retains R0’s binding layout. The plant flag lives in `TP1.json`. Before launch require TP1’s `expected` and same-observer AG01 `healthy`. Check the healthy row index and variant, three-record prefix and fourth-record length and digest including LF. An absent or invalid expectation refuses the plan with no child and cleanup UNCHECKED (17.2).
