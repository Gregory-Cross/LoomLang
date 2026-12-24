# How to read a third proved Loom program (no Lean background needed)

The tiny program checks an answer someone supplied: if they give (6,3), then 3+3=6 and the answer is yes. If they give (6,2), it is no, though 6 is even. It is not a program for finding the answer. It obtains two numbers, doubles the second, compares it with the first, and selects a literal yes/no. The theorem proves it for every pair, not just the examples.

A useful difference from a conventional unit test: it also proves the exact work and construction price for every input pair. Grant one unit too little and no result is promised: the run cuts on the short resource. Even at the full correct price, a named scheduled interruption is not a mathematical yes. A malformed input can return none, which is distinct from no and from a refusal before entry.

Read in this order:
1. THEOREM-WORDS.md, then Shelf/DoubleStatement.lean lines 4–17 for the full program, 42–48 for the price and 52–58 for the main proposition. It uses ordinary unbounded non-negative integers.
2. Shelf/DoubleJSON.lean: the independently translated actual shelf JSON is exactly the program used in the theorem. The equality proof is rfl; no appeal to observed matching output.
3. Shelf/DoubleCompact.lean line 5 and lines 50–52: the main proof builds the result and the five promised parts. The three underlying bridges are in DoubleLemmas at lines 7, 20 and 42.
4. Shelf/DoubleScope.lean: the none case, exact internal admission boundary, existence of a correct witness iff n even, and one-unit-short refusal results.
5. REPORT and mutation logs: five deliberately bad programs give wrong concrete answers, and each breaks the proof. The ordinary native reference was also built and tested.

Trust boundary: Lean checks proofs about the exact E3 mathematical model. To trust an actual shelf invocation one still relies on the correctness of that model's rules, the external JSON/admission reader and compiler/evaluator realizing them, and the host's ability to finish. A finite native run supports the correspondence but is not its universal proof. No physical memory or installed Windows guarantee follows. The mathematical result itself is elementary; the experiment measures how cheaply an existing program can get a complete, priced, reusable proof.
