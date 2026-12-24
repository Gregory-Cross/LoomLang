# Actual panel — final evidence ledger

Frozen starts: 2108 Attempted pairs: 1097 Unlaunched: 1011
Each attempted pair receives the same start bytes. Full canonical stdout hashes and lengths compared, exit checked. Unlaunched != failed. Incomplete != certificate rejection.

| Group | Planned | Attempted | full byte match | completed byte diff | incomplete | Reference expected | Model expected |
|---|---:|---:|---:|---:|---:|---:|---:|
| prime | 303 | 169 | 169 | 0 | 0 | 169 | 169 |
| composite | 1695 | 818 | 818 | 0 | 0 | 818 | 818 |
| carmichael | 7 | 7 | 7 | 0 | 0 | 7 | 7 |
| wrong | 60 | 60 | 60 | 0 | 0 | 60 | 60 |
| edge | 9 | 9 | 9 | 0 | 0 | 9 | 9 |
| large | 4 | 4 | 4 | 0 | 0 | 4 | 4 |
| mutant | 15 | 15 | 15 | 0 | 0 | 15 | 15 |
| mutant-control | 15 | 15 | 15 | 0 | 0 | 15 | 15 |

Reference statuses: {'prime': 189, 'not-shown': 908}
Second evaluator statuses: {'prime': 189, 'not-shown': 908}
False positive on intended healthy (unmutated) not-shown input: 0 reference; 0 second evaluator.
Price extraction mismatches on full-stream matching cases: []
Actual detected mutation+healthy-control pairs (matching full streams on both, different positive vs negative result): 15 of 15.
Actual full debit and division component (conditional recurrence check): 1097 of 1097 matched; differences []
Actual complete healthy-prime division component vs prediction: 173 of 173 matched. 
Bytes hashed on actual reference: 10248463884
Bytes hashed on second evaluator: 10248463884

The price component table by width for all positive certificates is conditional mathematical prediction; ACTUAL-PRICE.tsv contains successful unmutated native samples only. MODEL-COVERAGE.tsv is supplemental unfuelled AST simulation, not evaluator evidence.
