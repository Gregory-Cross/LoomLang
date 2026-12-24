# Changed lines from 106-line draft to 128-line R2
SOURCE exact bound draft tool/run_sheet.py, final 128 lines. No event semantic checker. Unchanged capture/read offset, signal logic and named file hashing retained.

| Change | Finding | Why |
|---|---|---|
| `pairs` and `parse` helpers; use parse for output lines and sheet | Reader R2 duplicate kind/NaN | Python defaults accept repeated members (last wins) and non-JSON constants. Reject ambiguities before classification. Not a canonical encoder. |
| `need(lines.endswith(b"\n"),...)` before removing LF | F1 | Only a genuine final LF may be removed. |
| Per-public-projection require dict and exactly one result/stop/failure | F2 | Valid end shape, not semantic correctness. Legacy check-reader remains. If a reader follows a projection, that projection must also have an outcome. |
| Pre-entry must be only one report object | Reader R2 report after event; F2 missing report | Reject rather than printing a report after paid prefix or allowing KeyError to escape verdict. |
| Prefix before/after integer type, before equal current, after nondecreasing | Reader R2 decreasing counter | Continuity not event pricing, old missing fields still use default. |
| Replay compares `taken` | F3 | A repeat with equal bytes and different input file offset is not same observable capture. |
| `publish` platform-specific exclusive publication | F4 | Capture before destination creation, parent controlled. POSIX O_DIRECTORY/O_NOFOLLOW handle, exclusive child opens, identity around each publication and final check. Windows temp staging inside controlled parent, no-replace rename. The directory must not be controlled by an attacker; no universal hostile-parent sandbox claim. Existing path never deliberately overwritten. |
| `run` check lexists, ask-first, then publish | F4 | Existing folder rejected before running, actor destination creation while running rejected at publish, no cleanup of unknown folder. Partial failed publication may remain, never reuse. |

All remaining new test code belongs to test modules, not production count. Page names input position not actual consumption; seek-only player still intentionally allowed. Before/after binary fingerprint cannot certify ABA exchange or lying producer; libraries/children outside. These are explicit nonclaims, not code patches. Existing size/time polling may overshoot; real output test below exercises just-over-limit result.
