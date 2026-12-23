# Partial E3 streaming reader
Run: python -B reader.py < record.jsonl
Or pipe the evaluator's record into the reader.
Only Python's standard library is used.
The input is one run, not a collection.
A projection must be the last line.
It stops at the first detected fault.
The summary gives lines and bytes consumed.
The digest is of the consumed prefix only.
A pass is limited to the listed checks.
It is not a proof of program execution.
Run identity is constant across lines.
Each event must fit the debit chain.
Committed counters and latest debit are checked.
Fixed unit-price Quotes are checked.
The analysis identity stack is tracked.
Open analysis at projection is refused.
It does not retain every previous value.
It does not check every semantic price.
It does not reconstruct actual value lifetimes.
It does not certify canonical wire spelling.
Maximum permitted line size is 16 MiB.
Memory cap is 4 GiB address space.
A resource limit is not an evaluator fault.
Work out omitted obligations independently.
