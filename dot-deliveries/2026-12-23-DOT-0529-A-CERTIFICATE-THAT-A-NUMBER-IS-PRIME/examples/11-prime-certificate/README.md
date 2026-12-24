# A certificate that a number is prime (E4 draft)

For n=7, the proof gives g=3 and the complete factors 2 and 3 of 6. The pooled proof list includes 2 (base), then 3 (g=2, factor 2), then 7 (g=3, factors 2 and 3). Each factor row points to an earlier proved node by index and gives its multiplicity. See ../../FORMAT.md for the exact tuple form. Loom checks modular powers by square-and-multiply, and division with remainder checks the complete factorization. It doesn't trust Python to establish primality.

Input 1 requests 7 with a valid certificate. Input 2 requests 9 with the very same certificate for 7. Expected returns: `prime.0(⟨⟩)` and `not-shown.0(⟨⟩)`, respectively. Not-shown is evidence about the supplied certificate, never compositeness. Refusal, malformed document or incomplete execution are separate from both returns.

Use the E4 draft patched reference evaluator (the existing base examples/run.py binds E3 and has no adapter for this new certificate). This folder is self-contained as an example adapter; no changes to the existing shelf dispatcher are claimed.

```sh
python -B start-from-input.py input-1.json > start.json
KEY=$(python -c 'import json; print("prime0529/"+json.load(open("start.json"))["start"])')
"$EVALUATOR" "$KEY" ordinary program-stdin "$(wc -c < start.json)" < start.json
```

Use an adequately funded run. Read COMPLETE projection only after exit 0, and preserve record/price limitations. The producer is not the checker: `python -B produce.py 17` prints a proposed certificate input for 17. It can fail to factor or find the generator (large numbers in particular).

The result tags are deliberately distinct, and the actual Loom resolved program is `program.json`. Rebuild it from `make_program.py`; `panel.py` generates the frozen panel rows and 15 source mutations, rather than silently substituting Python arithmetic for Loom.

| Input | Returned | Paid work | Paid construction |
|---|---|---:|---:|
| input-1.json | prime.0(⟨⟩) | 6345 | 408 |
| input-2.json | not-shown.0(⟨⟩) | 153 | 12 |

Run on Linux by Dot, using source-matched E4 patched reference; both full record streams also matched the bound 0521 second evaluator byte-for-byte. The first case's division share was 1616 work and 104 construction. These prices are for these exact starts, not width-only tariffs.
