# Independent record-only hand drawing (02-new-tuple-case)

Read only the real JSONL, no drawing code or candidate picture. Five paid events followed by ordinary public projection. Per-event request/debit equals subtraction of remaining balance; committed_pair is cumulative, not per-event debit.

```
Initial grant (W,C) = (30,20)        Roots seven=7, five=5

1  main.entry        (1,0)  left (29,20)  activation 1, main.p -> seven
        |
2  main.x local      (1,0)  left (28,20)  reference seven
        |
3  main.c literal    (1,0)  left (27,20)  reference five
        |
4  main.t tuple      (9,3)  left (18,17)  formed #1: [seven, five]
        |                                  ^         ^
        |                                input     literal
        v
5  main.r case       (3,2)  left (15,15)  formed #2: option.1 -> #1
        |
        v
Ordinary return option.1(⟨7,5⟩)
Total committed (15,5); two formed objects; no cut, no unpaid event.
```

SOURCE: private-event requested, balances_before, settled; Commit publications show actual references and slots. Both new publications are interned:false in the actual record. Reader must not draw seven and five as new allocations; aliases from earlier reads are not formations. At 4, cumulative paid(12,3), at 5 cumulative(15,5). Expected picture must retain order (root inputs → tuple → case) and distinguish positive logical construction costs versus reference reuse, not imply memory live size. Future format NOT RUN; above only current record.
