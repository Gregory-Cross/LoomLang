# PARTIAL — paper Lean bitwise and shift packet; compile not run

**Verdict first:** author mathematical model and source-line derivations prepared. All seven sealed inputs match. The uncompiled core Lean draft expresses the intended arithmetic, word and binary-list representations, arbitrary unequal-length AND/OR/XOR, trim/padding and exact capped emission, left/right whole-word and residual shifts, set encoding, and the integer bounds required by the 0248 C helper paper. Eight proposed closed Lean examples have corresponding passing Python computations. **No theorem has been machine-checked in this work; Lean elaboration and independent review remain owed.** No source/runtime installation or compiled correspondence claimed. The missing part is actual proof-kernel acceptance (the card forbids compilation) and any mechanized C semantics or runtime evidence, not concealed by the finite controls.

## Files
- `Bitwise.lean`: core Lean text, namespace Dot0263, explicit definitions, statements and proof attempts; uncompiled.
- `PROOF.md`: human derivation by C source line, including widths, high zeros, whole-word/carry/default-zero handling, finite set bijection and scalar bounds.
- `UNCERTAIN.md`: exact high-risk elaboration steps, alternate elementary reasoning and review obligations. All declarations remain unverified in Lean.
- `controls.py` and `CONTROLS.log`: executed bounded author desk checks, deterministic random seed plus boundary cases; not C or Lean.
- `HANDOFF.md`, `INPUT_BINDINGS.json`, `OUTPUT_BINDINGS.json`, times.

## Source matrix

SOURCE — `compiler/m2/runtime/a1_nat.c` L29–40: ceil-to-word count and guarded allocation for existing Add/Sub helper; L49–53: actual bit helper invokes `a1_bit`; L75–114: padded limb selection, widened arithmetic, canonical trimming for those operations. `compiler/m2/runtime/a1_nat.h` L5–14 lists their declarations. Neither establishes an installed shift/Boolean path.  
SOURCE — `docs/spec/evaluator/SHIFT.md`, "Meaning and construction": mathematical x·2^D, floor(x/2^D), exact widths positive left a+D, zero-left 1, right max(1,a−D). "Phases, under a complete row" distinguishes funded sizing and header bypass from quote and private emission.
SOURCE — `docs/spec/evaluator/BITWISE.md`, "Meaning and construction": infinite zero-extension with digit multiplication, max and parity; exact c and zero width=1; "Phases, under a complete row" keeps a funded scan even when a header gives width.  
SOURCE — `dot-deliveries/2026-12-22-DOT-0248-SHIFTS-AND-BITWISE-IN-C/PROOF.md`: its "Notation and contract", "Source-line proof" establish the intended mathematical premises (not verified implementation) for its `shift_bitwise.c.txt` L16–169. The draft repeats this arithmetic only.  
SOURCE — `dot-deliveries/2026-12-22-DOT-0250-MULTIPLICATION-PROVED-IN-LEAN/HANDOFF.md`: reports a previous **PARTIAL** author paper Lean draft, uncompiled, with the two-level direct-buffer/sliding-window proof split. The unlisted 0250 Lean source was not read. We reproduce the basic B=2^32, recursive value and word-bound definitions as specified for this card; do not claim byte-for-byte reuse or prior proof-kernel authority.

## Answered / remaining

| Requested result | Preparation | Verification standing |
|---|---|---|
| Natural-word radix and individual bit selectors | Recursive `value`, `words` and generic radix expansion, `wordBit` | Mathematical induction in PROOF §1; no Lean compile |
| Unequal-length AND, OR, XOR | Boolean column operation, `wordOp`, `emitBin`, measured width, trimmed and zero-padded selectors | §2; no Lean compile; Python comparisons passed |
| SHL/SHR whole words and residuals | Exact quotient/remainder carry recurrences; positive and zero/overshift width arguments; per-destination correspondence, aligned case | §§3–5; no Lean compile; Python comparisons passed |
| Set membership, intersection, union and difference (XOR symmetric difference control) | Bijection on U_n, bits and finite-set operation column theorems, difference XOR/AND construction | §6; no Lean compile; author and root independent finite checks passed |
| Eight closed examples | Eight `example ... := by decide` texts | All corresponding Python checks passed; Lean examples not evaluated |
| Bounds needed from 0248 paper C | Euclidean prefix guard, positive cap, actual in-range right index under canonical count, residual shift counts, widened arithmetic and exact width | §5; integer theorem attempts + source-line hand reasoning; actual C, allocation and host behavior not run |
| Independent read | Root independently ran finite-set comprehension and sum-of-powers comparison | 21,844 operation checks over 5,461 ordered pairs n=0..6, all passed; supplementary, not formal proof |

## Executed finite evidence (not universal evidence)

`CONTROLS.log` records actual standalone Python model checks (serial shared lock, 1 GiB virtual-memory limit, Python -B): 160 values (16 fixed boundary values and 144 seeded values, duplicates possible), 22 shifts.

| Panel | Passed |
|---|---:|
| C-like shift case-operation comparisons against Python exact integers | 7,040 |
| Independent arithmetic recurrence comparisons, same input panel | 7,040 |
| Ordered pair case-operation AND/OR/XOR comparisons (also exact widths) | 76,800 |
| Padded-word selector checks | 4,164 |
| Finite-set ordered pairs across n=0..6 (four ops plus reconstruction per pair) | 5,461 |
| Host arithmetic size and decode guard checks | 222 |
| Closed examples | 8/8 |

The two shift panels overlap by design, not independent samples. All bitwise width checks use the same pair-operation rows as value comparisons. The huge-amount size cases exercise only mathematical guards/plans: no enormous result construction or unsafe pointer access. Pure-integer reference via Python built-ins and finite-set oracle via actual sets are distinct from word recurrences. These controls do not execute the sealed C, any compiler, Lean or an installed evaluator.

**Eight examples:** [1]<<32 becomes [0,1]; [B−1]<<1 becomes [B−2,1]; [0,1]>>32 becomes [1]; [1]>>33 becomes [0]; [0,1] AND [1] becomes [0]; their OR becomes [1,1]; [B−1] XOR itself becomes [0]; universe n=4, encoding 13 minus encoding 6 becomes 9. Square brackets denote little-endian radix-B limbs. 

## Integration fence

The mathematical proofs compare immutable digit values and exact result sizes, not all reference behaviors. The first outstanding integration premise is the validated metadata, source/operation binding, exact quote/hold and staged storage ownership correspondence from the source rows to the chosen native helper. A canonical C array must be live and accessible, with exact width/count, and its output distinct and fully allocated. Neither a failing host guard nor a narrowed amount is a valid reference allowance outcome. A1's bit access callback highlights a missing actual-read evidence step in the paper helper, not a new code defect established by this work. No price changes, reference trace claims, C/native runs, proof-kernel result, or accepted project change. 
