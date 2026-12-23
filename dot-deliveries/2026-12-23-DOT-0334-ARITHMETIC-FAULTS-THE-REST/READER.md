# 0334 independent author-side record-copy reader — PASS (bounded)

**SOURCE / INFERENCE.** Before inspecting selected witness contents, froze
selection by sorted variant ID indices 0,11,…,99 and three own extra
record-copy controls (`reader0334-FREEZE.md`, SHA256
f0eb96a0c69f4f44620bade802899ff9327d854ee8e915bc70f8356fc5da224b).
The selected ten IDs are B01 B12 N01 N12 N23 P10 P21 P32 R09 R20. Used
only the frozen public-input-derived declarations and healthy capture data.
Independently implemented field lookup, predicate/operation check,
replacement derivation and recursive structural difference; did not import
author's mutation/matrix code. Verified each witness's original line
byte-for-byte against the corresponding exact NEW healthy capture and
recorded SHA, reconstructed its synthetic JSON structure independently,
verified its exact supplied synthetic SHA/decoded value, and confirmed
every changed leaf lies inside the one declared field. The before/after
value, exact location, and hashes are in `reader0334.log`.

| ID | Source (ordinary) | Line | Independent difference |
| --- | --- | ---: | --- |
| B01 | funded-local | 1 | balances_before work 10000→1000 |
| B12 | funded-sub | 4 | balances_before construction 1000→9997 |
| N01 | funded-add | 4 | Stage name formed1→formed2 |
| N12 | name-hit-compare | 6 | Stage name v3→formed1, Stage interned=true verified |
| N23 | funded-length | 3 | Stage interned false→true |
| P10 | funded-add | 4 | Quote requested work 46→45 |
| P21 | funded-get | 4 | requested work 3→2 |
| P32 | funded-case | 3 | FullHold pair construction 2→1 |
| R09 | work-cut-case | 3 | recorded stop axis work→construction |
| R20 | ground-missing-required-grant | 1 | reported missing-required-grant→visit-zero |

All ten actual replayed structural witness comparisons PASS.
Three additional separately frozen *offline record-copy* controls use
the healthy funded-add ordinary stream:

- READ1 line 1: reported visit 1→2.
- READ2 line 1: reported event_debit[0] 1→2.
- READ3 line 5: public projection result 24→25.

All three PASS (precisely one logical field changed in each independent
copy; exact before/after SHA recorded). No runtime charge, event, control
flow, guard, admission, ownership, memory, evaluator or compiler state
was altered. Ran the independent Python comparator once under the shared
native flock, 1 GiB virtual address-space cap and 5 s limit; exit 0 with
all 13 comparisons. These are isolated synthetic records, potentially
inconsistent with other unchanged record fields, not coherent alternative
executions. No native mutation coverage, E3-N6 source access, full old
A132 coverage, absolute minimality, external acceptance, or review on
another machine asserted here.

The actual stop-group IDs were not selected by this deterministic sample;
the sampled R09 is a reason/stop-axis case, not a stop-schedule mutation.
This is a separate author-side check of 10/117, not independent replay of
every variant.
