# Predictions frozen before running the checker

UTC recorded by `date -u +%Y-%m-%dT%H:%M:%SZ`: 2026-12-21T21:09:45Z

**INFERENCE.** The two fixtures and their selected entries are assumed checked. Each entry, read and unary call has the provisional invoice (A=0, R=0, T=0, W=1, total=1); a Return is not reached. Input is the already prepared natural 7 throughout. Counts below are predictions, not runs.

- Source order assigns `f=0` and, in the two-definition file, `g=1`. Root call offsets are 9 and 23; read offsets are 11 and 25. The entrance location has an absent path and offset; body root is `[]`, not absent.
- For budget `b=0`, predict Entry at the selected index, absent path/offset, zero successful calls. For `b>0`, let `q,r=divmod(b-1,2)`. Predict `q` successful calls and current definition 0 for the self loop or `entry_index XOR (q mod 2)` in the mutual loop. If `r=0`, fail at Variable, path `[0]`; if `r=1`, fail at Call, path `[]`. All balances: used `b`, remaining 0, failed debit 0.
- All 195 rows should match. Predict 6,435 payment attempts, at most 65 in one run, 6,240 successful payment attempts and 2,976 completed calls in the aggregate. First failures: 3 Entry, 96 Variable, 96 Call. No expected cap or missing selection.

Earliest difference per start, numbers are budgets; `none` predicts no difference for 0–64. Let `d` be the selected definition, `v(d)` its variable offset, `c(d)` its call offset.

| One change at a time | Self / f | Mutual / f | Mutual / g | Predicted first change |
|---|---:|---:|---:|---|
| After each paid call, charge Entry before the body | 3 | 3 | 3 | Next Variable becomes Entry, same target definition but path/offset absent |
| Attribute the call to the target definition before paying, retaining the caller's path/offset | none | 2 | 2 | Unpaid Call changes definition from `d` to `1-d`, keeping `[] @ c(d)` |
| Skip the invoice when the same written read is reached again; still deliver its current bound argument | 3 | 5 | 5 | Unpaid Variable becomes Call at the same definition, changing `[0] @ v(d)` to `[] @ c(d)` |
| Skip the payment of a call whose target is its caller; still enter the body | 2 | none | none | Unpaid Call at `[] @ 9` becomes Variable at `[0] @ 11` in definition 0 |
