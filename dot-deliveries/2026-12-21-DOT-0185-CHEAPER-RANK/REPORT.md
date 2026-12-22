# Card 0185 · Smaller checked Loom paper fixtures

**SEALED · Paper author evidence.** Keep the exact 0178 H4 and H6
programs. Use the nonsparse symmetric k=2 H8 in `preferred/`.
It returns 8 in 55 modeled open frames, saves **31.8% work and
34.0% records** against the 0178 clock arm, and fits in **15,498 bytes**
minified against the approximate 16,300-byte threshold. Both H8
alternatives were checked on all 11,025 labeled compatibility entries.
The unchanged H4/H6 are still 20,505/20,507 bytes after whitespace
minification. Nothing here was installed or run natively.

## What to open

| Start | Readable | Whitespace-only minified |
|---|---|---|
| H4, unchanged | [programs/H4.json](programs/H4.json) | [compact/H4.json](compact/H4.json) |
| H6, unchanged | [programs/H6.json](programs/H6.json) | [compact/H6.json](compact/H6.json) |
| H8, recommended | [preferred/H8.json](preferred/H8.json) | [preferred/H8.min.json](preferred/H8.min.json) |
| H8, lower construction alternative | [programs/H8.json](programs/H8.json) | [compact/H8.json](compact/H8.json) |

[MEASUREMENTS.md](MEASUREMENTS.md) gives exact debits, records, sizes and
first-stop sites for the full panel. [METHOD.md](METHOD.md) gives the
hand arguments, tariff and evidence limits.

## The grouping results

**SOURCE.** The comparison is the clock arm at LoomLang commit
`d1988b927ddc3df83162f4247eb0c2347f87bcfe`, under
`dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE/` (below, **0178**).
The reference was a *paper* A3b interpretation of
`reference/ocaml/PROGRAM-INPUT.md`, E3, and the named evaluator pages.
`0178/PANEL.json` gives the original clock values; the supplementary
direct group evidence is in `0178/RANK-ALTERNATIVES.json` and
`0178/cross/QA-0178.md`. The exact original `PROFILE.md` is retained.

**INFERENCE · Measured, not extrapolated.** The fresh group sweep covers
fold and k=1, 2, 4, 8, 16, 32 at each t=4, 6, 8. Every returned arm
matches the entire historical labeled table at its width. H8's
k=4/k=8 work figures reproduce the review's 2,743,780/2,720,152.
The k=16 and k=32 arms reduce charged work further (2,708,291 and
2,702,411) at the same C=315,525, by building larger written
groups. That is not an automatic choice once source size and
open frames are constraints.

**INFERENCE · Frame ceiling.** For the full dense group the proven
bound for these three completed fixtures is
`max(5, 3 + floor((m-1)/k))`, where m is the number of pairings.
The full last group makes one nil-base call; a partial last group
does not. All completed grouped arms hit the bound. H8 k=1 stops
at 64 frames with no rank; 107 is the uncapped arithmetic bound, not
an observed uncapped execution. With a deliberate let-only tail
interpretation, untouched H4 needs 17 frames and H6 needs 194
when allowed 256; under 64, H6 stops after 28,532 paid events.
The actual five-frame small controls and 55-frame H8 depend on
propagating tail position through the selected branch as well as
the let body. These are modeled frames, not physical stack usage.

## Which change to keep

**INFERENCE.** The largest original H8 phase was rank: 1,423,193
of 2,161,985 paid events and (2,455,317, 423,564) of the
(3,697,635, 500,145) overall W/C. Skipping an unused accumulator
in the grouped rank removes some paid work. The stronger sparse
representation treats an exhausted suffix as zero in its same
coordinates, not shifted, and skips a nil row without skipping
the rest of the elimination. Those are two distinct rank
comparisons. The separate symmetry change replaces two clock walks
per unordered entry with one and reconstructs both entries and both
ordered axes. It pays for a transient prefix, so some C rises.
The diagonal is explicitly still present and zero.

**PROPOSED · Default.** The nonsparse symmetric k=2 form makes the
smaller claim; it needs no sparse-row invariant. As an author desk
run it consumes W=2,522,590, C=370,420 and 1,858,633 records. It
uses less modeled W and is simpler to audit than the lower-C
alternative. Prefer the latter only where C is the tighter
constraint. There it saves 42,846 C at the cost of 24,394 W, 220,131
records and a larger written input. Neither shape wins every metric.
The k=8 alternative comparisons are not transport-qualified exact
documents. Do not stop merely because the running rank equals an
expected answer.

**INFERENCE · Rejected draft.** The first sparse draft forwarded
an untagged left branch payload when the right tail ended. Rank
and pre-rank table comparisons alone missed that; the specific
unequal-tail probe exposes it. The code now retains the entire tagged
left sequence, and the evidence tests both orders of unequal and
omitted tails as well as the old failure. The initial runs are
preserved as rejected `trim`/`trim-sym` rows in `ALTERNATIVES.json`.
The corrected measurements are in `TRIM-REPLAY.json`; the same
draft file's nonsparse `skinny` and `sym` rows are unaffected.

## What agreed, and what is still out of scope

**INFERENCE.** The exact documents leave zero W/C. For each supplied
width there is a standalone W−1 and C−1 start; the first refusal is
on the tightened axis, with a deficit of one. The second H8 has
its own two controls, not reused from the first. Independent value
enumeration checks 9, 225 and 11,025 entries at t=4, 6 and 8,
including labeled row order and matching inventory. The XOR spans
have 4, 16 and 256 members, which certifies GF(2) ranks 2, 4 and 8 for
these tables. The [separate desk check](cross/INDEPENDENT-AUDIT.md)
replays the resolved documents without using the generator or author
meter. It is not commissioned independent acceptance or installation.

**INFERENCE.** The healthy k=2 local output encodes to 11; dropping
or repeating the final group gives 5 or 23, and changing the
`1 XOR 1` truth cell gives 15. The full returned row, including its
length and leading zeros, is observed in this probe. The results do
not depend on a wrong intermediate group necessarily altering a later
rank. Both H8 shapes use the same nine bound catalogue naturals 0
through 8 as the unchanged starts; no sufficiency beyond t=8
was established.

**INFERENCE · Transport.** All exact small readable bytes equal the
original, and their author-model exact stream digests and linked-exact
samples agree with the archived author model. On each shape its
minified copy is precisely the readable JSON with whitespace removed
outside strings, preserving written order. H8's capture-free
shortening of scoped names happens *before* making either copy; the
new subject is not a bytewise replay of old H8. The byte threshold
is about the UTF-8 input document, not the materialized record
stream or a tested installed command. Logical record stream lengths
are counted/hashed rather than written out, and they are not
measurements of a native emitter. The recommended exact H8 encoding
counts 390,140,345 logical record bytes, compared with 635,131,652 at
the original exact grant (`0178/cross/QA-0178.md`, lines 65–75).
At exact grants the printed balance sizes can shrink even when the
logical record counts do not.

**SOURCE · Historical holes (not repaired retroactively).**
`0178/RUN_LOG.txt` lines 37 and 39 show `python -B -` without the
two stdin bodies. `0178/cross/QA-0178.md` line 58 references
`REPLAY-0178-LOG.txt` and `REPLAY-0178.jsonl`, neither delivered.
`AUDIT-0178-FAULTS.txt`, `AUDIT-0178-PANELS.txt` and
`AUDIT-0178-RANK-REPLAY.txt` reference the three respectively
undelivered scripts `audit_h_faults.py`, `audit_h_panels.py` and
`audit_h_rank_variants.py`. QA-0178 lines 86–96 explicitly
disavow a historical independent serialized match for the
fresh-site comparison. The newly delivered scripts do not
purport to be those historical bytes or missing commands.

## Replay

**INFERENCE.** Stage the named public 0178 inputs under the relative
paths in the scripts. All of the new author work uses the recorded
1 GiB virtual-memory ceiling and serial Python `-B`. The commands
and outputs are in `PANEL-LOG.txt`, `COMPACT-LOG.txt`,
`SELECTED-LOG.txt`, `TRIM-REPLAY-LOG.txt`, `PREFERRED-EMIT-LOG.txt`,
`PREFERRED-LOG.txt` and `SUMMARY-LOG.txt`.

```bash
bash run_panel.sh
bash run_compact.sh
bash run_selected.sh compact-trim 2 COMPACT-PANEL.json
bash run_fixed_trim.sh
bash run_preferred.sh --author-cuts
(ulimit -v 1048576; python -B summarize.py)
```

`run_panel.sh` now generates the fixed trim shapes; the
preserved original draft panel is reproducible by appending
`--reproduce-rejected-trim` to its `panel.py alternatives` command.
Elapsed times and peak host process readings are not equality
invariants. No modeled logical record totals, no successfully
parsed JSON, and no extrapolation of the frame bound establishes
an installed runner, later width, or physical-storage claim.
