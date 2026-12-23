Find the first difference in two edition 3 records.
Use Python 3 with its standard library.
python record-diff.py start.json left.jsonl right.jsonl
Use the same start and observer for both records.
Start is parsed, not evaluated; its SHA-256 names supplied bytes only.
Each record is JSON objects, one per LF-terminated line.
Left/right follow command order; neither is presumed correct.
Byte and line positions count from one across each file.
A step lists kind, event, transition, site, visit, activation.
A path starts at $; quoted names are keys and [0] the first item.
Keys compare in sorted order. Number spelling counts.
Key order or spaces can change bytes before changed values.
Strings are escaped; long displays show a prefix of SHA-256 of the UTF-8 display.
A matching next line suggests omission, repetition or swap.
The hint does not replace a member comparison or prove edit history.
EOF means the file ended, not that a run finished.
Requested, event_debit and deficits report sought, paid and missing amounts.
Pairs give work first and construction second.
Estimates assume that side's recorded inputs; they cannot verify them.
SizePass reports measured construction, not an independent measurement.
Limits: 16 MiB per line/start, depth 400 (decoder may stop earlier).
Pricing skips numbers over 1000 digits; number comparison is lexical.
Open compiler/m2/editions/E3/EDITION.md at the suggested section.
See docs/start/CHECK-A-RECORD.md to reconstruct the run.
Equal bytes alone establish neither completion nor correctness.
