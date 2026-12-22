# Frozen domain, source representation, and statements (before the checks)

**SOURCE** — Exact pinned files and paths in INPUT_BINDINGS.json; each of 12 blob hashes rechecked. All line references use these files, at commit 1ed640407fbb42eec97961bb06c82008104670e8. Abbreviations: N = compiler/m2/runtime/a1_nat.c; H = compiler/m2/runtime/a1_nat.h; R = compiler/m2/runtime/a1_runtime.c; O = compiler/m2/runtime/a1_order.h; P = compiler/m2/runtime/a1_records.c; S = reference/ocaml/PROGRAM-INPUT.md. Other named pages live under docs/spec/evaluator/. No source outside the 12 bound inputs is read. Includes and referenced paths not in the input set are opaque. Normal unplanted branches only.

**SOURCE** — S:95–97, 114–126, 170, 182, 195–197 define the logical natural domain, low-bit-first binary document string, one digit for zero, positive high digit at widths greater than one, natural-domain sum, floor subtraction, comparison, and the separation of logical construction and reference names. ADD.md:3–11, SUB.md:9–39, COMPARE.md:7–23 give paired tariff/measurement rules with trial standing. RESULT.md:3–15 separates the result check from the run. STORE-IDENTITY.md:11–18, 32–36 distinguishes identity from display names and mere digests. Here the runtime numeral lookup is numeric content equality in a separate key chain (R:151–164), not a hash-based general proof.

**SOURCE** — N:29–40 reserves a count of 32-bit words; N:49–52 reads bit i in word floor(i/32), position i mod 32; N:75–114 fills low words first using 64-bit carry/borrow temporaries and trims top zero words at the end. N:42–47 compares count first, then words high to low. Thus the card's suggested 64-bit *digits* are not the runtime's stored limbs. The included source states the target has 8-byte size_t (R:11). N:1/H:3 reference an unbound header containing the m1_nat definition; we infer the normal representation from its actual use, not from an unseen declaration/allocator proof.

**INFERENCE / premises of the healthy logical model.** B=2^32. A canonical committed natural has count L>=1, L words d_i in [0,B-1], a positive most significant word unless L=1, and value V=sum_i d_i B^i. Zero is (0). The logical bit width is beta(V)=max(1,bit_length(V)), which is not word count. The reserve has enough initially zero words for the measured result but is not yet a published canonical natural. Distinct destination backing and immutable operand word lists are premises; operands may denote the same content. No inference about arbitrary pointer states, allocator behavior, malformed inputs, physical lifetimes, or compiled equivalence. All tested naturals have ordinary valid canonical encodings with at most 40 actual words except an extra result limb as needed. No native or repository code executes.

## Function statements frozen

Each statement is conditional on the ordinary valid representation, correct input widths, normal branch, separately allocated result backing and resource-success when a result is asserted. “Out” below is the function's local result, not a proof of event publication or result-sort admission.

| Function, source lines | Inputs/premises | Normal result; effects and other returns |
|---|---|---|
| a1_price N:7–28 | add/sub flag, positive exact a,b, writable quote; representable checked envelope | writes quote (a,b,m,p,R,T,w,lo,hi,interval); true; false when width/envelope invalid, no successful quote |
| a1_space N:29–33 | positive bits, writable count | count=ceil(bits/32), returns capacity check; zero width false |
| a1_reserve N:34–41 | private empty m1_nat, validated target width, allocation available | obtains zeroed extent and sets count, returns true; pre-existing storage, failed extent check, allocation refusal return false |
| nat_compare N:42–48 | two canonical initialized naturals | -1,0,+1 by natural ordering, read only |
| bit N:49–53 | initialized natural with validated width, i within meaningful bits, pos and context for trace | returns indicated 0 or 1; calls a1_bit on the real read; no local failure value |
| scan N:54–68 | operands, matching a,b,m in quote; bit premises | exact beta(x+y) or beta(max(x-y,0)); reads ordered present bits, logical zero padding not an extra read; no local failure value |
| nat_size_add/sub N:69–74 | scan premises | forward scan result |
| limb N:75–77 | initialized canonical word list; nonnegative word index | given limb or 0 beyond count; read only |
| nat_add N:78–91 | reserve z with adequate capacity, canonical x,y, disjoint z | fills z with sum; trims high zeros; true if capacity adequate and no carry left; explicit extent check and final carry test are other returns, no unsupported-state behavior claimed |
| nat_sub_floor N:92–115 | reserve z with adequate zeroed extent, canonical x,y, disjoint z | returns canonical zero if x<=y; otherwise fills difference; trims high zeros; extent/borrow checks govern success; other returns do not assert a canonical result |
| order_quote O:39–45 | positive exact widths and checked envelope; writable quote | R=3,T=4p,w=a+b+3+4p+(1 if a!=b else 1+2m); true, otherwise false |
| order_digit O:47–52 | obtained natural at position 1 or 2, valid bit index | value and ordered a1_bit read |
| compare O:57–93 | healthy ordered known naturals, corresponding width and admitted none carrying empty tuple, usual funded context | width-only or high-first equal-width evidence; order.0/.1/.2, staged result case; allocation/record/resource/affordability branches have their own standing; no full runtime proof |
| integer P:61–65 | one ordinary nonnegative size_t value | append decimal digits by repeated modulo/divide, no separator; append may fail |
| natural P:66–71 | initialized natural with successful external formatting | append decimal string from m1_nat_decimal and free temporary, sets failure on converter refusal |
| arith R:936–1047 | healthy already-obtained naturals, exact width and adequate funds, record and storage success | quote, work check, read-only exact measure, construction check, fresh backing, fill and lookup; resource failures/refusals remain separate and commit is out of this logical result proof |

## Frozen empirical panel

**PROPOSED** — Implement the above *healthy mathematical operations* in Python, with exact int arithmetic used as a separate oracle; explicitly reduce modeled words to 32 bits, bound carry/borrow, model size scan and high-first comparison. This is a mathematical desk transcription, not executable C, native compiler, or an attempt to reproduce any unsafe state. Test numeric value, canonical result list, exact width, both compare forms, read order, and header-domain membership; record exact decimal/binary mathematical renderings independently of external formatter code. Test addition and subtraction and compare invoice calculations against independently written formulas and check safe size bounds. Include:
- finite cross-product of all canonical 1–3-word lists using 0, 1, 2^31, 2^32−2, 2^32−1;
- a second cross-product of positive canonical lists of 1–3 **test generation blocks** with the card's 0, 1, 2^63, 2^64−2, 2^64−1; expand each numerical block into canonical 32-bit words before arithmetic. Never present 64-bit digit values directly as C limbs;
- 12,000 fixed-seed pairs from 1–40 actual words, alternating independent lengths, equal lengths, and equal operand controls; include zero deliberately;
- small exhaustive [0,31] ordered integer pairs as cheap logical control (counts separate);
- ten benign contrast checks for ordinary semantic observations, not C fault injection.

Freeze seed 23620261222; every pair checked even when the panels overlap, report panel totals rather than claiming unique data. Include no malformed data, storage overlap, capacity-limit probing, or unsafe fault triggers. Record the actual number and digest of results, max widths, carry and borrow intermediate bounds, and ordered stop/read facts from the model. Distinguish proven arithmetic equalities from tested finite calculations and all missing physical guarantees. This does not test m1_nat_parse, m1_nat_width, m1_nat_copy, m1_nat_decimal or m1_nat_clear implementations, which are outside the bound inputs. Do not invent their behavior, buffer lengths or errors.
