# What I expected before opening the result (0334)

Written before reading the author's report, documents or answers.

1. A useful result about "wrong outputs" shows that a *wrong evaluator* is noticed: change the evaluator's
   program so that it answers wrongly, run it on the test documents, and see that at least one answer differs
   from the frozen one. That measures the documents: a fault escapes when no document reaches it.
2. A changed copy of a finished record is different. The comparison of whole bytes notices every changed byte,
   whatever the documents are. "All N changed copies noticed" therefore has one bit of information: the
   comparing program really compares (it is not switched off, does not cut the text short, does not skip a file).
   One changed copy, or one for each way the comparer reads its input, gives that bit.
3. A changed copy can never show: that any evaluator could make that mistake; that the documents would reach
   such a mistake; that the unchanged record is right; that two faults are different; that a set of documents is
   sufficient or smallest.
4. A changed copy can show something when the judge is *not* a byte comparison: a checker that recomputes
   (prices, sums, names) from the record alone. Then "refused, with this reason" is information for each rule.
5. New start documents are worth keeping when they reach a case that no present document reaches, and when a
   planted fault in an evaluator is caught by them only.
6. Under the decided names, anything resting on `interned` or on two formed values sharing one name goes.

## Hand results for eight of the forty documents, written before any run

(The author's list of seven hand results was seen first; these eight are other documents.)
Notation: request, deficits, paid sum, number of paid events, final balance; each pair is work, construction.

| Document | Hand result |
|---|---|
| work-cut-compare | compare 19 with 19, both 5 bits: p=bits(24)=5, W=10+3+20+1+10=44. Request 44,2; short 44,0; paid 3,0 in 3; balance 0,1000 |
| work-cut-get | index 1 inside 3 fields: 2+1=3. Request 3,0; short 3,0; paid 3,0 in 3; balance 0,1000 |
| work-cut-tuple | s=5+3, j=2: request 11,3; short 11,0; paid 3,0 in 3; balance 0,1000 |
| work-cut-call | request 1,0; short 1,0; paid 2,0 in 2; balance 0,1000 |
| construction-cut-sub | 19-5=14: W=5+3+5+20+12=45, C=4. Request 45,4; short 0,4; paid 3,0 in 3; balance 9997,0 |
| construction-cut-tuple | request 11,3; short 0,3; paid 3,0 in 3; balance 9997,0 |
| construction-cut-length | 4 fields: request 4,3; short 0,3; paid 2,0 in 2; balance 9998,0 |
| name-hit-tuple | paid 15,3 in 5; balance 9985,997; result ⟨19,5⟩; name v4 before, formed 1 under the decided names |
