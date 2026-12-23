# Expected answers, written before opening PROOFS.md, scripts, ledgers and logs

Clock: 2026-12-23T07:03:27Z. Read so far: the two REPORT.md files, FOR-THE-REVIEWER.md, file lists. Not read: PROOFS.md, HAND-PRICE-REVIEW.md, ledgers, author scripts, the edition's price tables.

## What I expect
1. The library functions return the right mathematical values. Risk: the convention at a zero divisor (divmod gives (0,n) or refuses) and signs in "signed Euclidean" division.
2. The six hand prices agree with the ledger. Risk: the price of mul with a zero factor, of divmod with a short dividend, and what counts as an event.
3. The build from the patches runs, and the selected runs match in result, W, C, event count and raw stdout hash. My compiler and links differ from the author's; the stdout must not depend on them.
4. mul(0,2): the text is the judge. I expect that the corrected text says min(operand width, result width), so 0..0, and that e4.mjs was written from the earlier text or misses the correction. The names: I expect a known omission of the patch, named by its own author.
5. Risky words: "all 2000 main library panel values are now native matches", "extended by induction", "All sampled positive multiplication ... had new W lower from width1", "refuting", "every". 33+11+5 rows did not produce a result: the total sum 1790+765=2555 and 2555+49=2604 must hold.
6. "Integer" cohort 600, "Fraction" 520 etc. must equal the ledgers' counts per kind.
7. GCD proof: expected true for Euclid (gcd(a,b)=gcd(b,a mod b)) and for Stein, if zero cases and a strictly falling measure are stated. A likely gap: gcd(0,0), and the fuel/termination measure.

## Checks and pass criteria
A. Six prices by hand (W, C, events) from the edition's text. Chosen kinds: mul with nonzero factors of different width; divmod with dividend longer than divisor; divmod by zero; divmod with dividend shorter; and plus shl or shr; one whole small library call that uses a new operation. Pass: all three numbers equal the actual run of the patched evaluator and the ledger, where the ledger has the case.
B. Replay. Selection rule, fixed now: a row of PATCHED-RUNS-*.jsonl is selected if the first byte of SHA-256 of its stable key (the row's key string as UTF-8, without line end) is congruent to 3 mod 10. All selected rows are run, also those the author did not launch or that were capped; those are reported apart. Start documents: built by my own script; the SHA-256 of the bytes must equal the ledger's input hash before a run. Pass per row: result, W, C, count of events, SHA-256 of raw stdout, all equal. Limits: 4 GB address space, 60 s per child, stdout 128 MiB (as the author) for capped rows.
   Oracle for 0316 rows: Python integers and Fraction, linear system and polynomial checked by exact arithmetic written by me from the meaning of the entry, not from the author's expected value.
   Plants: (i) change one expected W by 1; (ii) change one start operand; (iii) drop one stdout byte; (iv) change the oracle (floor to truncating division). Each must be seen to fail.
C. Digit range: quote the sentence of the table, the corrections T10 and T11, compare dates of commits. Reproduce mul(0,2) with both programs. Pass: one reading of the text is forced by its words.
D. Recount of every table in both reports from the ledgers. Old and new library: same answers on all common rows, recounted from the ledgers; old library starts run on the evaluator for a small sample. Proof read line by line, and gcd tested by my own small enumeration of both recursions.
