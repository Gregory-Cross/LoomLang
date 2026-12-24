# 0583 pure mathematics: exact rational transfer and compact dependency

**Kernel PASS.** MathGauss.rational_transfer_core is the exact one-premise bridge demanded by 0580: for arbitrary denominator-cleared rational factorization of a monic integer list f of length≥2, it returns canonical integer factors g,h, both leading one and length≥2, exact equality f=IntList.mulP g h, and 2*(g.length−1)≤f.length−1. No point-evaluation or external polynomial library. The source-level 0580 RationalTransfer is precisely this proposition; the lead's joined theorem invokes it in one line.

Proof: existing exact 0579 gauss converts any arbitrary signed integer common-denominator numerators, with actual positive degrees m,n and positive denominators, to monic integral factors. They may still carry trailing zeros. trim takes exactly degree+1 coefficients; coeff_take_lt and coeff_length_zero show formal equality of all coefficients (including removed zeros), and actual leading one persists at true final position. The degree equality of the convolution proves f.length=m+n+1; implementation mulP length never exceeds a.length+b.length−1, and its leading nonzero coefficient forces its length to be at least m+n+1. These give identical length. Coefficient equality plus length then gives exact list equality, not merely extensional polynomial equality. If m>n swap using formal coefficient commutativity, ensuring selected smaller factor. The exact RationalFactor and IrreducibleQ definitions from 0579 are unchanged, including permission for noncanonical padded numerators and negative leading numerators. No hidden rational monicity assumption.

## Pure-source refactor

736 staged public SHA256s verified before use. From exact bound 0573 IntList.lean extract five byte-identical coefficient arithmetic definitions consP/addP/scaleP/mulP/shiftP into a new Init-only Shelf/Poly/IntOps.lean (21 lines). Old IntList.lean imports it and removes those definitions — same names and namespace, retained implementation unchanged. IntListMath.lean imports IntOps instead of Loom-dependent IntList; obsolete point-evaluation lemmas are removed (only old superseded Audit referenced them; no source proof uses them). Compact actual 60 lines vs full old variant; full temporary extraction retained separately. MathGauss.lean and Shift.lean exactly preserve bound 0579 content bytes, now transitively pure. GaussTransfer.lean new 176 lines, core only. Control file 167 lines. Thus pure math import closure is Init, IntOps, IntListMath, MathGauss, Shift, GaussTransfer, TransferControls, all without Loom evaluator imports even though namespace keeps LoomE3.Poly12 for compatibility. IntList retains model-specific operations and must rebuild; lead handles combined source and check/patch integration.

Fresh pure module compilation from no preexisting project oleans in this author's path succeeded. Then compact coefficient-only IntListMath and dependent Shift/GaussTransfer/TransferControls rebuilt successfully. All final theorem axioms only propext, Classical.choice, Quot.sound, or none; no sorry accepted. Two intermediate failed elaborations kept as logs (temporary sorryAx output not accepted). Core Lean4.34, 4GiB virtual cap, 120s, -j1 -s8192, each invocation shared flock. build.sh exact commands. No Git writes. Fresh pure compilation does not itself claim full combined package build; lead tests combined closure.

## Eight frozen pure definition/transfer controls

TransferControls.lean checks:
1. Replace positive actual degree by stored length: padded constant [1,0] falsely factors X²+2, while correct irreducibility proved.
2. Omit monicity: 2(X+1)^2 is reducible despite lower divisibility and p² constant test.
3. Omit prime premise: (X+2)^2 meets defective modulus4 criterion, yet reducible.
4. Omit p² constant exclusion: (X+3)^2 reducible, with p3 lower divisible.
5. Bigger-first supplied factorization of (X²+1)(X+1): actual Gauss transfer returns smaller factor of exact length2.
6. Padding: same formal coefficients do not imply exact list equality without length/canonical condition.
7. Shift sign: X²+X+1 turns into [3,3,1] under X+1, but wrong inverse shift's linear coefficient isn't divisible by3.
8. Nonunit denominator, signed and padded rational numerator witness remains in actual definition.
These are actual kernel-checked theorem/definition controls, not claims about native source mutations; source faults supplied separately by lead. Final TransferControls.log all pass. 

## Minimal closure recommendations

0580 supplemental Division and IrredList alternate list proofs are not imported by Concrete/Join; omit from the installed proof dependency graph (retain historical evidence in 0580). Keep Algebra/Subtraction, Normalize/Canonical/Concrete, EuclidPrime/SubsetDegrees/PrimeInverse, PureTheorem. The latter is the standalone actual finite-field degree-place theorem; source Join can invoke it rather than re-proving abstract subset lifting. No need to copy old failed logs, old audit module or obsolete Point evaluation proof into installed package; historical evidence remains in bound delivery. The package's new root audit should name actual Gauss, shift, finite-field and final source theorem declarations.
