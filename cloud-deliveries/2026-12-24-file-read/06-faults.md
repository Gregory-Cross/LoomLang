# 6. Six planted faults of mine

SOURCE: [checks/six.py](checks/six.py), [results/six.txt](results/six.txt). On copies of the tree with all four patches. The control, a copy with nothing changed, passes every check.

| | Fault | `lake build` | Statements (7) | Fingerprints (3) | Test set (9) |
|---|---|---|---|---|---|
| 1 | rules: W is construction, C is work | **noticed** | – | – | – |
| 2 | rules: the width of a number is free again, proofs mended | passes | passes | **noticed** | passes |
| 3 | reader: two labels may hold one content | **noticed** | – | – | – |
| 4 | reader: what follows the document is passed over | **noticed** | – | – | – |
| 5 | rules, reader and the kernel's rules at once: operands exchanged, proofs mended | passes | passes | **noticed** | **noticed**, 555 of 895 differ |
| 6 | join: a run of a file is one without its planned interruption | **noticed** | – | – | – |

**What this teaches**

- **5 is the fault to fear.** With the same mistake in rules and reader every proof stands, and the text of every statement is as before. Only two things see it: a fingerprint, if somebody reads what moved, and the comparison with the evaluator's frozen records. That comparison is what ties all these theorems to the page. A mistake that rules, reader *and* evaluator share would be seen by nobody but a reader of the page; that is why the rules had to be read against rules written before.
- **2** is what the delivered text had. It took reading to find it.
- **3** is noticed only because the proof walks through the reader line by line. No *theorem* forbids it: a proof mended for it would pass (INFERENCE), and then the test set would have to see it, which has two such documents.

**A guard that had gone idle.** Fitted to the whole list, patch 34 makes `check.py --faults` of `E4-shelf` worthless: the copies for the faults hold no `examples/run.py`, which the new step on `starts/` calls. So every copy fails, whatever fault it has, and each counts as noticed. Seen by making such a copy without a fault: `run.py` isn't there, exit 2. Patch 35 copies `examples/` whole and puts that step behind the audit, so that the older checks speak first. Two older faults had gone idle for another reason, a new proof that rests on the theorem they weaken ([05](05-build.md)); the whole list's report met the same twice.
