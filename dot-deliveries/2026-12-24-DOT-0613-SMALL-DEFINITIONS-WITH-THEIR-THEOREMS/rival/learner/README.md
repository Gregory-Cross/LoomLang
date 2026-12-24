# Independent page-only learner exercise

Read the frozen E4 PAGE.md after freezing the independent E3 rival. I selected a new caller which computes `mask(n) * bit(mask(n),i)` without evaluating this in the host. The caller is a binary tuple input `[n,i]`, calling the imported mask definition, branching on option, then calling bit on the mask payload and index, then branching again and calling mul. Each outside or option.0 branch returns admitted none and does not call remaining helpers. No E4 drawer definition inspected for designing this caller; imported with the commands printed on PAGE.md:

```
python -B drawer.py ../e3-reader/learner/base.json mask ../e3-reader/learner/with-mask.json
python -B drawer.py ../e3-reader/learner/with-mask.json bit ../e3-reader/learner/with-bit.json
python -B drawer.py ../e3-reader/learner/with-bit.json mul ../e3-reader/learner/with-all.json
```

Printed names were `mask`, `bit`, `mul`. `base.json` has a single independent caller d; the importer kept its entry unchanged. The original start `(3,2)` predicts `option.1(7)`, because `mask(3)=7`, its bit 2 is one, and product is seven. Three additional predictions test a zero result and both operand kind refusals. `MEASUREMENTS.json` records the native runs from the supplied common transport, not an independent E4 evaluator or proof. `run_learner.py` reproduces them using the supplied runner.

A small usability nit: the page explained importing, offered a working example, and gave result conventions; it did not provide a copyable case-analysis caller fragment for extracting `option.1` payload. I could author this because I had already read E3's user-facing syntax. A novice with no prior page might need one small caller example or a direct link. This does not affect the independent supplied-page experiment's correctness.
