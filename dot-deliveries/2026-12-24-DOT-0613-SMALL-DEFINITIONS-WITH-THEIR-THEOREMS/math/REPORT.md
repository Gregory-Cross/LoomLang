# Bit and mask exact math/operational price support — KERNEL PASS

SOURCE: exact frozen 0613 drawer.py SHA4a1912e13cdad290a271fcd2db6c1e4e182976d76432536841c0dfb9d50b5977 and generated Drawer.lean SHA feb21715bdf745a2ac04f3727616327e6a9f8c2273c64612fed97310ed3e7d88. Both from lead in same card. 976 explicit public staged input hashes all matched. Imported Drawer from source-matched closure as recorded by lead's 13-line CACHE-MATCH.tsv; no fresh dependency build claimed. Lean4.34.0 core only, no new axiom, sorry, or native_decide. The actual 95-line source is BitMask.lean.

The following pure meanings are checked by the kernel for all natural arguments:
- bit_width_meaning (x i:Nat): (x>>>i)&&&1 = if x.testBit i then 1 else 0.
- mask_bits_meaning (i j:Nat): (2^i−1).testBit j = decide (j<i).

The actual exact emitted bodies have four paid contextual theorems, arbitrary Program P and arbitrary copied definition name. These are stronger than just equations about a host calculation: Computes checks a reachable return with exact price for any continuation, balance suffix and trace prefix, with no interruption. None requires another definition in P. Natural results are option.1(nat result); wrong kinds retain Value.none. Theorems:
- bitComputes P name x i: Computes P [.nat x,.nat i] (body_bit name) (yes ((x>>>i)&&&1)) (bitPrice x i).
- maskComputes P name i: Computes P [.nat i] (body_mask name) (yes (2^i−1)) (maskPrice i).
- bitWrongComputes P name a b (¬∃ x i:Nat, a=.nat x ∧ b=.nat i): Computes P [a,b] (body_bit name) Value.none (invalidPrice a b).
- maskWrongComputes P name a (¬∃ i:Nat,a=.nat i): Computes P [a] (body_mask name) Value.none (invalidPrice a a).

Using coordinatewise addition of Pair, natural bit price = (5,0) + compareQuote x i + shrQuote x i + andQuote (x>>>i) 1 + caseQuote(nat((x>>>i)&&&1)), all quote prices. Natural mask = (5,0) + compareQuote i i + shlQuote 1 i + subQuote (2^i) 1 + caseQuote(nat(2^i−1)). This includes the shift reservation computed by tariff, not just result width. Wrong kinds = (2,0) + actual `(primEvent .compare a b).1.price` where mask compares a to itself. No extra literal fee: a differently declared case triggers the outside branch of analyse, returns none without evaluating the else expression. Wrong-kind tariff includes actual value headers. Top entry and caller-side argument/ordinary call fees excluded; they belong to the caller.

R0 hypothesized +3 fixed reads for wrong kind; bound analyse and lead's separate measured controls corrected this to +2. R0 had proof type inference errors; no successful R0 compilation. R1 fixed explicit operands and wrong-case constructor, and pure/natural computations checked, but stale literalFee unfold left wrong-kind proofs failing. R2 removed that stale unfold, all six theorem audits warning-free: only propext/Quot.sound, and additionally Classical.choice for mask_bits_meaning. R2 time1.784s; shared flock wait180s maximum, virtual 8GiB, 120s Lean timeout. Command `LEAN_PATH=<source-matched cache> lean -j1 -s65536 -o <cache>/BitMask.olean BitMask.lean`. Earlier failed sources and logs kept. These are author proofs for exact frozen definitions, not independent installation acceptance, compiler/run on PC or marked schedules. No native measurements performed by this helper.
