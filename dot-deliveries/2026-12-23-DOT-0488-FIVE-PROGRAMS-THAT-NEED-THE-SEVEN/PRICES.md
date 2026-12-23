# Actual paid-row attribution (Linux, ordinary; linked-exact same charges)

| Program | Case | W | C | divmod W (%) | mul W (%) | call W (%) | tuple W (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| crt | large | 204608 | 305 | 201376 (98.42%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| crt | small | 684 | 42 | 258 (37.72%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| crt | wrong | 645 | 40 | 258 (40.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| four | large | 119272 | 1653 | 0 (0.00%) | 111352 (93.36%) | 0 (0.00%) | 0 (0.00%) |
| four | small | 660 | 45 | 0 (0.00%) | 236 (35.76%) | 0 (0.00%) | 0 (0.00%) |
| four | wrong | 655 | 47 | 0 (0.00%) | 236 (36.03%) | 0 (0.00%) | 0 (0.00%) |
| gcd | large | 73261 | 996 | 64808 (88.46%) | 3928 (5.36%) | 0 (0.00%) | 0 (0.00%) |
| gcd | small | 1243 | 76 | 304 (24.46%) | 324 (26.07%) | 0 (0.00%) | 0 (0.00%) |
| gcd | wrong | 1243 | 76 | 304 (24.46%) | 324 (26.07%) | 0 (0.00%) | 0 (0.00%) |
| partition | large | 9588 | 828 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| partition | small | 634 | 44 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| partition | wrong | 421 | 29 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| pell | large | 86170 | 5432 | 5910 (6.86%) | 60076 (69.72%) | 22 (0.03%) | 0 (0.00%) |
| pell | small | 1687 | 99 | 144 (8.54%) | 628 (37.23%) | 2 (0.12%) | 0 (0.00%) |
| pell | wrong | 1710 | 99 | 144 (8.42%) | 628 (36.73%) | 2 (0.12%) | 0 (0.00%) |

Explicit tuple events are zero; tuple formation inside divmod is included in that row, not double-counted. Calls include only call charges, not argument reads. ACTUAL.jsonl gives per-row and per-site W/C/count, stream SHA and terminal.
