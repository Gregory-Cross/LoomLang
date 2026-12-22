# Generator audit, separate corrected replay

The first frozen run finished. Reviewing the generated syntax (not its scores) uncovered two setup errors: in family 3 variant 1, y was unused (z appeared twice), and family 1 selected a structural root let under the linked observer. The former duplicates 448 start identities; the latter is not an admitted linked selection. Keep the first script and log unchanged. The comparison is not held-out inference. Fix only those two protocol defects: put y in the uncalled auxiliary for family 3 variant 1 and select the let body (0,1) in family 1. Enforce uniqueness of (offered,top,aux), not the generator key. All other rules, counts, grants and comparison logic unchanged. No result-based tuning. 
Tue Dec 22 12:41:51 UTC 2026
