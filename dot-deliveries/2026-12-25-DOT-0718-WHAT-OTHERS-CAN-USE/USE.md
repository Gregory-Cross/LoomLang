# Five small mathematical tools for Lean core
Use Lean 4.34.0. Each file is self-contained; no Mathlib, Loom or other local imports.
In a fresh directory run lean -o File.olean File.lean for each copy; LEAN_PATH=. lean Caller.lean.
See Caller.lean.txt (rename to Caller.lean) and REUSE-ADDENDUM.md for exact theorem applications.
These are representation-specific mathematical lemmas, not claimed new mathematics.
## DivisionWidths.lean
bits(0)=1. For operand widths a≥b≥2, div_exact characterizes exactly the possible
combined quotient/remainder width plus 3: from max(5,a−b+4) through a+4, except (3,2,7).
Example: at widths 3 and 2 the sum of quotient and remainder widths cannot be 4.
Use the file's final example (proof of absent value) or apply DivisionWidths.div_exact.
## BinaryRows.lean
Encode a binary equation as natural r: low n bits are coefficients, bit n is its RHS.
A selector y uses one bit per row. XOR selected rows using RowsMath.combine.
contradiction_sound: if the combined row is 2^n then no n-bit solution exists.
inconsistent_iff_selector gives the converse for rows below 2^(n+1).
Example n=1, rows [1,3] mean x=0 and x=1; selector 3 combines to 2, so inconsistent.
## BitClique.lean
Adjacency rows are natural bitmasks; mode 0 selects cliques, mode 1 independent sets.
search rs n k 0 (2^n−1) 0 mode returns 0 iff no size-k choice, otherwise mask+1.
For ordinary undirected graphs ensure length n, symmetric rows, zero diagonal, width≤n.
Example path 0–1–2 has [2,5,2]; no triangle: search [2,5,2] 3 3 0 7 0 0 = 0.
A two-vertex clique {0,1} yields 4 (=3+1). no_spoiler/found_spoiler prove these meanings.
## PackedSort.lean
Compare-exchange puts minimum at i and maximum at j; for rearrangement require i<j<n.
Columns hold one bit per binary input, so makeColumn n i initializes wire i.
Prove initial and bounded for supplied columns; badAll_zero_iff_sorts proves all natural inputs ordered, not permutation.
Example 2 wires, columns [10,12]: badAll 4 (runPacked [(0,1)] [10,12]) = 0.
With no comparator the mask is 2, identifying input j=1 ([1,0]) as an unsorted output.
badAll_setbit_witness turns any marked input into a theorem; each column has up to 2^n bits, so total packed data is exponential.
## PopCount.lean
PackedCount.fold z 1 n adds adjacent fields at doubling widths.
fold_correct says it equals bitCount n z for any z<2^n.
Example z=37=100101₂, n=6: fold 37 1 6 = 3 (final example).
repeated_bits proves the periodic block mask helper; no machine-word overflow model.
All these tools are exact natural/list mathematics. No measured speed, parser or runtime safety claim.
