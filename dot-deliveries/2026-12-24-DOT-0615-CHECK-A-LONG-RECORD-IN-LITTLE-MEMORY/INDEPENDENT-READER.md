# Bounded independent accounting-reader exercise

**PASS within the stated accounting-only scope.** I read only PAGE.md and check_accounting.py from the delivery, including the full checker before execution. I constructed new, tiny benign synthetic records independently and invoked only that checker on them under a 256 MiB virtual-memory limit and a 10-second CPU limit. No evaluator records or other delivery files were read or run.

I used the arithmetic illustration (2+3)*2=10 and assigned illustrative accounting pairs (4,3) and (5,4). My hand-calculated total is (9,7); a grant of (20,12) therefore leaves (11,5). These are invented charges for synthetic schema exercise, not a claim about actual Loom tariffs.

| Case | Independent expectation | Actual |
|---|---|---|
| healthy | 2 paid events, total (9,7), remainder (11,5), result 10 | ACCOUNTING CONSISTENT ONLY; all asserted totals match |
| duplicate event line | reject accidental duplicate | INCOMPLETE: line 2 inconsistent paid event |
| truncated ending | reject incomplete stream | INCOMPLETE: line cap or incomplete line |
| cumulative total off by one | reject inconsistency | INCOMPLETE: line 2 inconsistent balances |

The healthy file contains three lines, 613 bytes, largest line 268 bytes. The exact original synthetic files, generating script and output are adjacent to this report.

The exercise establishes these particular small arithmetic-accounting checks, and the stated result comparison on this matching example, not semantic correctness, admission, provenance, identity, authorization, structural correctness, exact tariff validation, authentication or general integrity. The digest identifies consumed bytes; it is not independent attribution of execution. A genuine program's successful exit remains a separate premise. A repeated event of this specific form was rejected; this is not a general test of record uniqueness. No actual reference replay, long-stream memory measurement, broad format coverage or security testing was attempted.
