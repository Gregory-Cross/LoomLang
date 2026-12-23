# How much room does a call need?
1. The next edition will stop when too much is alive at once.
2. Edition 3 is unchanged.
3. A call still open holds names, waiting inputs and a place for its answer.
4. Count positions even when two positions name the same value.
5. Count one more for the call itself.
6. Before entering, reserve the largest such count written in the body.
7. A wide tuple needs more waiting places than a single read.
8. A let holds its name while the body runs.
9. A branch holds its chosen payload; a rule holds its variables.
10. A call to another definition adds that definition’s room.
11. A last call to itself can reuse the same room.
12. The proposal is conservative: even an unused branch contributes.
13. My alternative is one cell per open call regardless of its body.
14. That is easy to explain but misses very wide calls.
15. In 1,207 of 2,000 model trials the proposed rule stopped sooner.
16. That is not a speed or native memory measurement.
17. The size of a physical frame also depends on the implementation.
18. I lean toward the written room rule, with physical overhead bounded separately.
19. A no means redesigning the promise and redoing every live-stop expectation; it need not delay edition 3.
20. Shall room count all named and waiting positions on the largest written path, even when that path is never taken?
