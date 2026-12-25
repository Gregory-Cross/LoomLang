# Blind Q&A source reader — five answers
Read this packet only. Give textual source agreement, quotation accuracy or an open premise; not operational testing or acceptance. No earlier review verdict supplied. Excerpts are from the exact staged files. Missing preimages identified as unavailable, not silently replaced.

## 1. New answer
Report rule-head-arity: which number is expected? The number of parameters. observed is the number of patterns in the head. Where: E3-d refers to byte-cases.json beside E3's page, and Report21 there has one parameter, two patterns, expected:1 and observed:2. So has report-head-arity in the frozen set of edition 4. The sentence itself is missing on the page.

Sources:
- E3-d table: admission | rule-head-arity | rule-head(definition,rule) | expected, observed.
- E3-d: “Count a head arity mismatch once per head independently of faults in all its written patterns.”
- E3-d byte convention: “See BYTE-CASES.md and byte-cases.json.”
- E4 tests KEY entry report-head-arity is B.report.rule-head-arity; SET names single report head arity; expected.tsv records exit, byte count, digest. The E3 byte-case file and expected record payload are not staged.

## 6. New answer
A build lacks a row, and the start wouldn't enter anyway. Does it write the report? No: no line, and an exit other than 0 and 2. Only an error in the document comes first. Open: how to judge a build that writes the right report all the same. E4-g calls such runs incomplete, but speaks of runs without a line. Where: E4-g; E3-a, “entire documents before checking rows”.

Sources:
- E3-a: “Resolve both profiles' entire documents before checking rows.”
- E3-d: “Validate document first, including syntax, references, scope, arity and walk limits. ... Then count all independent grounds.” 
- E4-g: “A build that lacks some of the 42 rows doesn't start a program with an operation that needs one of them. It writes no line, its exit is neither 0 nor 2, and such a run is incomplete.”
- E4-f: “Any difference there or in the bytes compared is a difference in the run. Otherwise the run is incomplete and never a match, even with a whole projection.”

## 10. New answer
Which byte does the refusal of a document above 8,000,000 bytes name? Open. E4-a leaves it to INPUT, whose rule for bytes doesn't mention this limit, and taken by the letter it can give an earlier byte. The message may name none, as the reference does. 8000000 is the first byte too many, counted from zero. Where: E4-a, Text; E4-e.

Sources:
- E4-a: “A document is one JSON object in strict UTF-8, without a byte order mark, of at most 8,000,000 bytes, white space included.”
- E4-a: “For a breach of Text or White space INPUT fixes which byte the message names, as in E3-d.”
- E4-e: “What stands after the colon is its own.”
- E4-a binds INPUT bytes SHA628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3. Staged current file SHA b8729ae80febd51fd5f08f8b3c3d2199414b13e43ba310bc94258d41f4ea3853; no exact historical preimage in stage. The current page has a reader diagnostic rule, not the frozen page. Actual reference behavior unexecuted.

## 11. New answer
Must a message name the byte, or the number of grounds? No verdict depends on it: E4-f asks for a line in the form of E4-e, and “What stands after the colon is its own”. Whether they must stand there all the same is open, since E4-a and E3-d speak of a message that has them. The right ones are fixed there. The reference itself names no byte for a document that is no object. Where: E4-a, the last paragraph; E3-d, “exact-count diagnostic”; E4-e; E4-f.

Sources:
- E4-a last paragraph: “For a breach of Text or White space INPUT fixes which byte the message names ... For the others neither the place nor the words are fixed.”
- E3-d: “Several grounds use the existing exact-count diagnostic with exit 2 and no records.”
- E4-e: “What stands after the colon is its own.”
- E4-f: “A refusal of the document gives exit 2, nothing on standard output and a line on standard error that says so in the form of E4-e.”
- Same missing historical INPUT as Q10; no actual reference run.

## 14. New answer
Where two files differ. The first three are settled by the order in E4-a: the page, then E4's files, then E3's. MEMBERS is a file of E4, and contract is one of E3.
- A tuple or case that is stopped before its quote: contract 92 keeps its reads in a pending list. MEMBERS holds: an event is never in its own lists.
- Exit 2 after some lines: contract 38 “voids the prefix”. E4-f holds: what was written must still be the beginning of the record.
- An analysis in a report: contract 38 says “with definition and site”. MEMBERS holds, and it takes the names of table E3-d: definition and occurrence.
- INPUT gives “only which byte a refusal of a wrong text names” (E4-a). That is too narrow: the lines that E3 and its contract cite for rules count too (E3-a, “counts as its own”). They are the lines of an older version: add 3 to lines 15 to 84, and 53 from line 85 on.
- “A program with one of the seven operations under another profile stays a document error” (E4-a). That is too wide: the older b8-pair has a divmod of its own and keeps it (E4-g).

Sources:
- E4-a: “If two of them differ, this page holds before the others, and E4's files before E3's.” Also “No rule of a4-pair stands in a file that isn't in this table or cited by E3 for a rule of its own.”
- E3 introductory older pages: “A rule that this edition or its contract cites counts as its own.”
- Contract92: “A formation instead retains the completed contribution reads even when no quote follows.”
- E4 MEMBERS pending_arguments: “The event itself is never among them ... The same order and the same rules hold for pending_construction and pending_primitives.”
- Contract38: “Exit 2 voids the prefix.” “For analysis use the resolved program and occurrence locus with definition and site.”
- E4-f: “In every such incomplete run all bytes written on standard output must agree with the beginning of the expected record”.
- E3-d table names definition and occurrence for analysis locus; E4 MEMBERS reports use that table.
- E4-a INPUT table and profile paragraph as quoted; E4-g “The starts and records of all earlier editions stay as they are.”
- Old INPUT exact preimage unavailable as above; present current page describes B8's own divmod but is not the bound older version. No line offset comparison possible using only these two different digests without the older preimage.
