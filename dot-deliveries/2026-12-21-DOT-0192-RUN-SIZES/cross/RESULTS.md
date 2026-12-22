# Independent replay results

**INFERENCE · Confirmed paper-model scope only.** See METHOD.md for the independent evaluator, historical private serialization and liveness policies. No installed E3 output, wall limit, or machine allocation was verified.

| Offer | Paid | W / C | Old private rows | Old private bytes | Longest old row (position) | SHA-256 of old private rows |
|---|---:|---:|---:|---:|---:|---|
| H4 | 2,365 | 6,430 / 743 | 3,128 | 636,685 | 279 (2,299, call) | `25faeb84f38afd1649eb79f9174db5b83e125a335e20c3f7e66c530986fdedb9` |
| H4-W | 2,364 | 6,429 / 743 | 3,128 | 636,688 | 279 (2,299, call) | `6bced1f571b1f127895f6bf6fc976d925debdf2a00600ca1580c74ae78e27444` |
| H4-C | 2,355 | 6,416 / 741 | 3,115 | 634,113 | 279 (2,299, call) | `74c4a2bc6f062f8a10881a1f0a16caaa705f39b14292b993ec04e17daac20e87` |
| H6 | 36,192 | 74,186 / 8,688 | 47,417 | 10,041,600 | 294 (22,118, call) | `69a44996624f2f43f6a11084ae28a6435e842ebd0a8bc47223e36f2efd3500eb` |
| H6-W | 36,191 | 74,185 / 8,688 | 47,417 | 10,041,598 | 294 (22,118, call) | `235f3b8311cc3611a2227042e547b6ccd2f26168bd07cb51313a2dd815f8120a` |
| H6-C | 36,182 | 74,172 / 8,686 | 47,404 | 10,038,978 | 294 (22,118, call) | `3112cc889679b6f10d3683cac12300a769f8288146fc451f25f4e156f920f198` |
| H8 | 1,384,669 | 2,522,590 / 370,420 | 1,858,633 | 390,140,345 | 309 (649,481, call) | `257020525644cbbb65653f613edce6d036ddc4aa840e03302c9f7e054b6b8cd4` |
| H8-W | 1,384,668 | 2,522,589 / 370,420 | 1,858,633 | 390,140,337 | 309 (649,481, call) | `77e274808bfb8b1aa066740c33a5c7b8a9628b594a17ba5b4af1d7ab3c0dd59a` |
| H8-C | 1,384,659 | 2,522,576 / 370,418 | 1,858,620 | 390,137,722 | 309 (649,481, call) | `d2366521c41440f00bcf3fd5ba6773d2dbdcd12aea7979f6777bdd46ff3bbde8` |

**INFERENCE · Formation/storage counts.** Numbers of distinct formation results are independent of transient reuse, and include the existing empty tuple if a committed formation selects it. Catalogue none adds one distinct case to the no-free inventory even if no committed formation selects it.

| Offer | Different tuple / case formation results | Hit in durable index tuple / case | No-free unique compounds incl. seeds | Last-touch / scoped live peak compounds | Largest one-value holder count | Maximum tuple arity |
|---|---:|---:|---:|---:|---:|---:|
| H4 | 64 / 56 | 52 / 160 | 121 | 48 / 54 | 28 | 8 |
| H6 | 694 / 617 | 837 / 1,505 | 1,312 | 485 / 552 | 111 | 8 |
| H8 | 35,368 / 34,693 | 37,145 / 42,274 | 70,062 | 19,701 / 24,157 | 6,242 | 8 |

**INFERENCE · Branch-tail frame check.** Shadow maxima include non-tail nested calls beneath accumulated tail ancestors. They are compared to separate direct open-frame controls on H4/H6, and H8's direct let-only model stops at 1,024 rather than returning.

| Offer | Ordinary branch-aware depth | Let-only depth without stop | No direct self-call reuses depth without stop |
|---|---:|---:|---:|
| H4 | 5 | 17 | 17 |
| H6 | 5 | 194 | 194 |
| H8 | 55 | 10,376 | 10,376 |

The per-offer JSON files give deciles, by-kind byte counts, the exact last model row on each observer and all one-axis refusal facts. The compact array stream in the other files is a separate, not interchangeable byte convention.
