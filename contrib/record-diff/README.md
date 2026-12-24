# record-diff: where two records of edition 3 part

Finds the first difference in two edition 3 records. Needs Python 3 with its standard library. Made with AI help, checked by a second reader.

~~~
python record-diff.py start.json left.jsonl right.jsonl
~~~

What to give it:

- Use the same start and observer for both records.
- Start is parsed, not evaluated; its SHA-256 names supplied bytes only.
- A record is a sequence of JSON objects, each on one line that ends with a line feed (LF).
- Left/right follow command order; neither is presumed correct.

How to read what it prints:

- Byte and line positions count from one across each file.
- A step lists kind, event, transition, site, visit, activation.
- A path starts at $; quoted names are keys and [0] the first item.
- Keys compare in sorted order. Number spelling counts.
- Key order or spaces can change bytes before changed values.
- Strings are escaped; long displays show a prefix of SHA-256 of the UTF-8 display.
- A matching next line suggests omission, repetition or swap. The hint does not replace a member comparison or prove edit history.
- EOF means the file ended, not that a run finished.
- Requested, event_debit and deficits report sought, paid and missing amounts. Pairs give work first and construction second.
- Estimates assume that side's recorded inputs; they cannot verify them.
- SizePass reports measured construction, not an independent measurement.
- Equal bytes alone establish neither completion nor correctness.

Limits: 16 MiB per line/start, depth 400 (decoder may stop earlier). Pricing skips numbers over 1000 digits; number comparison is lexical.

Open [the page of edition 3](../../compiler/m2/editions/E3/EDITION.md) at the suggested section; [TABLE.md](TABLE.md) says how sections are suggested. See [the guide to checking a record](../../docs/start/CHECK-A-RECORD.md) to reconstruct the run.

`python -B test_diff.py` runs the tests, about a minute. They set a limit of memory where the system can do it, and say so where it can't, as on Windows.
