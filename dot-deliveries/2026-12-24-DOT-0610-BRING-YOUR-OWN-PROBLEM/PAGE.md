# Check a solution of your own
Keep these files together. Use the E4 Linux reference evaluator from the exact public base plus the last-lines-four series; this does not install it. Example: create graph.txt with "p bipartite 2 2 2" then "e 1 1" and "e 2 2" on separate lines. Write cert.json as {"mates":[1,2],"left":[1,2],"right":[]}; all places in human files are ONE-based, mate 0 means none. Then:
```sh
python -B convert.py matching graph.txt cert.json start.json
python -B wayback.py matching start.json graph.txt cert.json
python -B run.py start.json /path/to/evaluator /path/to/shared.lock
```
Wayback must say MATCH (both original problem and certificate, canonicalised). The actual checker returns 1 for maximum matching certified, 0 rejects this certificate only. Change mates to [1,1] for a wrong mathematical solution. Use flow for DIMACS p max/n/a, cert {"flows":[...],"cut":[one-based places],"value":5}, one flow per arc in written order. For a dense binary matching matrix, use "p binary l r" then l rows of r zero-or-one entries; same matching certificate. Use sorting for "p comparators n m" and "c i j" lines, cert {}: sorting.0 is yes, sorting.1(j) counterexample, truth.0 invalid. Plain integer only; no decimal rounding. Cap/refusal/stop gives no mathematical answer. Allowance and physical limits differ; see POLICY.md. No finder is called.
