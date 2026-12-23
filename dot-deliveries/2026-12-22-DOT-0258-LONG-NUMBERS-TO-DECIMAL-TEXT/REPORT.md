# 0258 — natural decimal text, nine digits per division

**PARTIAL (complete bounded mathematical candidate; unbound present converter and native qualification remain).** Candidate C text, allocation contract, rigorous whole-number digit bound, line-by-line arithmetic/access proof, exact loop counts, conditional crossover estimate and the requested healthy finite transcription panel are delivered. All **225,615** decimal-output comparisons against Python's own text agreed, covering 118,348,429 inner limb steps. The output bound was exact in 183,928 cases and high by one in 41,687; no other outcome. The exact rational certificate proves this bound independently of sampling for every accepted 64-bit bit-width argument. Neither the C text nor current installed natural converter was run. Point 1's missing body is explicitly treated under the card's allowance for named assumptions on functions of other files; the comparison does not pretend to identify today's actual inner loop.

## 1. What is known from the public sources

SOURCE: Four exact public Git blobs individually acquired at `7bae139e15a710fc57c1136afbb8a795c8b267cc`, read-only Acer1 hashes matched to their cloud copies. All four were independently rehashed in desk.py. Sources and digests in INPUT_BINDINGS.json.

SOURCE (`compiler/m2/runtime/a1_records.c:61–71`, literal excerpts):
```c
static void integer(line *l, size_t n) {
    char text[3 * sizeof n + 1]; size_t i = sizeof text;
    do { text[--i] = (char)('0' + n % 10); n /= 10; } while (n);
    append(l, text + i, sizeof text - i);
}
static void natural(line *l, const m1_nat *n) {
    if (l->failed) return;
    char *s = NULL;
    if (m1_nat_decimal(n, &s) != NAT_OK) { l->failed = true; return; }
    put(l, s); free(s);
}
```
At `a1_records.c:932–936` the reader also calls `m1_nat_decimal(&b->n,&v)`, compares the resulting text with proposed accept/reject strings or prints it, then frees v. Therefore the supplied code gives exactly the one-digit-per-loop routine **for size_t**, and a call and lifetime convention for long naturals. For the size_t routine, let d be the canonical decimal digit count with d(0)=1. The do-loop executes d times (d remainders, d divisions, d character stores), and d characters are appended on a successful path.

SOURCE (`a1_nat.c:29–40`,54–73,75–90,92–115): the arithmetic helpers allocate count=(bits−1)/32+1 uint32_t limbs; addition uses ascending limbs with uint64_t carry shifted right by 32, trimming high zero limbs while retaining one. `a1_nat.h:3` includes `m1_nat.h`, but that file and the definition of `m1_nat_decimal` are not among the permitted four blobs. The declaration/ABI and actual natural conversion algorithm, complexity and performance are **unverified**. The single function treated as a named missing premise is **m1_nat_decimal**: if it uses one repeated divide-by-ten over canonical words per decimal digit, the conditional exact count in §5 applies. Nothing in the input proves this premise. The card explicitly permits named assumptions; no unlisted source was followed and no quote from that unseen body is invented.

## 2. Contract and whole-number estimate

PROPOSED: `decimal9` in `decimal9.c.txt` accepts a canonical little-endian natural of n>=1 initialized uint32_t words, a live immutable input extent, and a separate live writable output slot. Its header convention is inferred from the supplied usage, not from an unlisted declaration. Standard C host widths and representable extent checks are explicit. It writes a newly allocated canonical NUL-terminated decimal string (zero is `0`, no leading zero for positive values), never overwrites input, and frees temporary scratch. On false the output slot remains unchanged. It does not classify host failures as Loom allowance refusals.

Let b be the positive binary width, zero treated as width 1, and d be the exact decimal digit count. For the explicit domain 1<=b<=2^64−1 derive

U = floor(b * 23850053418134191015272426711 / 2^96) + 1,
with d <= U <= d+1.

The candidate multiplies two 32-bit words of b by three 32-bit words of the constant, accumulating in uint64_t, and takes the high two words; no float or scalar beyond 64 bits. The exact integer/Fraction certificate for the constant uses a 200-term logarithm series plus a rigorous rational tail bound. The proof of the gap (<1 between U's expression and the minimum-width logarithm) appears in PROOF.md §2. The fixed rational is not claimed to give this accuracy for arbitrarily large b beyond the stated domain. The proof covers full 64-bit widths without allocating any large objects; actual allocation also imposes SIZE_MAX/PTRDIFF_MAX limits and caller validity.

Exact requested dynamic memory: scratch 4n bytes, output U+1 bytes, total 4n+U+1 while both are live, excluding existing input and host bookkeeping. The size helper's fixed arrays have 40 bytes of array payload, released before allocation. Scalar locals and allocator/call overhead are constant host implementation details not measured. The logical string occupies d+1 bytes including NUL; at most one unused allocated byte remains after overlap-safe memmove. Returned allocation belongs to caller. If actual host allocation/extent fails, the candidate returns false, not a semantic price result.

## 3. C text, line proof and what it establishes

`decimal9.c.txt` is the complete standalone candidate (84 physical lines). The independent proof beside the text is `PROOF.md`. It covers all lines, with a mathematical division identity and quotient/remainder bound, all array access spans, size arithmetic, nine-character inner groups (including all-zero groups), final partial group (including zero), NUL and overlap-safe move, and source immutability. It also lists the paper compiler reading and assumptions.

INFERENCE: with B=2^32, R=10^9 and remainder r<R, the next combined v=rB+word has v<RB<2^62, so a single uint64_t holds it and quotient <B. Each division pass preserves A=R A'+r, and repeated passes prove the decomposition into base-R groups. All non-final remainders contribute nine digits regardless of leading zero digits within a group; final remainder contributes its canonical length. For example 10^9+1 is composed from highest group 1 and low group 000000001, not 11. Output d is consequently the canonical decimal count; since every digit write precedes h<d<=U, decrementing the backwards position cannot underflow. Full proof, not just output agreement, is the basis of the candidate.

No repository source edit, native compiler, postimage, installation or runtime qualification. Unbound physical source extent and m1_nat declaration remain named integration premises; the standard library and C compiler have not been exercised by this task.

## 4. Executed finite panel

SOURCE/INFERENCE: `desk.py` is a width-faithful, separate, standard-library Python transcription. It verifies all four bound inputs; reconstructs and independently checks the 96-bit fixed product against Python whole-number multiplication; uses explicit masks and range assertions on each widened product and each division intermediate; checks every output against `str(X)`, bit width against bit_length, size gap 0/1, groups against ceil(d/9), and source word value against the original. It compares healthy successful-allocation arithmetic only, not C memory or allocation.

| Frozen panel | Cases executed | Inner limb steps | Groups | Character-digit steps | U=d | U=d+1 |
|---|---:|---:|---:|---:|---:|---:|
| Integers 0 through 199999 | 200,000 | 200,000 | 200,000 | 1,088,890 | 163,202 | 36,798 |
| Powers of two (k=0..3999), both neighbours | 12,000 | 34,216,901 | 808,560 | 7,228,917 | 9,592 | 2,408 |
| Powers of ten (k=0..1204), both neighbours | 3,615 | 10,313,798 | 243,680 | 2,178,641 | 2,411 | 1,204 |
| Deterministic random canonical 1..200 words | 10,000 | 73,617,730 | 1,087,547 | 9,747,308 | 8,723 | 1,277 |
| **Total** | **225,615** | **118,348,429** | **2,339,787** | **20,243,756** | **183,928** | **41,687** |

Rows are attempts, including duplicates across powers/neighbours/groups; no misleading claim of distinct inputs. All completed with zero disagreements. Maximum input width 6400 bits, maximum output 1927 digits, maximum one-input limb steps 21,614. Total trim decrements 2,195,399, same as total initial word counts. Total modeled scratch copy bytes 8,781,596 and moved text bytes 20,469,371 (including each NUL). There are ten extra symbolic width-only controls including UINT64_MAX; no large-memory allocation was tested. Root independently checked the bound constant numerically at decimal precision 100 and 1008 symbolic 64-bit widths; all had slack 0 or 1 relative to the minimum digit bound. The exact certificate is stronger.

Execution: Python 3.12.16, under serial flock and 1 GiB virtual-memory ceiling, return code 0. See FREEZE.md, PRE-RUN.sha256, LOG.txt, DESK.json, COMMANDS.md. No performance stress, fault induction, native or installed source execution.

## 5. Exact count formulas and conditional comparison

Define L(Y)=max(1, ceil(bit_length(Y)/32)), with zero length treated as one word for the initial pass. Let G=ceil(d/9) and A_j=floor(X/10^(9j)). The exact inner limb count on a successful healthy candidate path is

S9(X)=sum_{j=0}^{G−1} L(A_j).

There are G outer passes, each limb pass with one widened concatenation, one quotient and one remainder (whether a compiler fuses the quotient/remainder is NOT RUN), and one word store. Exactly n trim decrements across all passes because k falls from n to 0; at most n+G final-condition evaluations of the trim while loop (short-circuit determines whether a word read occurs). Exactly d decimal-digit writes, remainders and divisions by ten. The width loop runs h=bit_length(highword)<=32 times (0 for input zero, then top set to one), size helper six multiply-add steps and two final carry stores, copy n words, move d+1 bytes including NUL. No exact cost for library calls or allocator is asserted. This is a count of source-defined inner operations, not physical timings.

Under the named hypothesis that m1_nat_decimal repeatedly divides by ten scanning current canonical input words, the corresponding count is

S1(X)=sum_{j=0}^{d−1} L(floor(X/10^j)).

S9 is a subsum of S1 at indices 0,9,18,... . Since L is nonincreasing within the nine-index blocks, S9<=S1<=9 S9. For positive X, every complete block preceding the last group has nine terms each at least the word count in the following group, so S1>=9(S9−L(X)). As the digit length grows, counts from bit lengths give S1=(log2(10)/64)d^2+O(d), S9=(log2(10)/576)d^2+O(d); their ratio tends to nine. To see the leading term, X lies between 10^(d−1) and 10^d; log2 floor(X/10^j) differs from (d−j)log2(10) by a bounded additive term for j<d. Rounding to words adds another bounded discrepancy per summand, and summing the arithmetic progression gives the leading coefficients. This is still quadratic, not a proof of a ninefold runtime gain. These equations concern the named hypothesis, not actual today's unavailable converter.

The following are pure quotient-count examples, also recorded by desk.py (conditional method, not observed source performance):

| Ordinary X | Decimal digits | S1 | S9 |
|---|---:|---:|---:|
| 0 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 |
| 2^32−1 | 10 | 10 | 2 |
| 2^64−1 | 20 | 30 | 5 |
| 10^100−1 | 100 | 575 | 68 |
| 10^300−1 | 300 | 4838 | 552 |

### Conditional split-in-halves estimate (no candidate text)

If an independent fast balanced division by decimal powers were available, a split at each half could have a cost model T(n)=2T(n/2)+a n^rho in comparable abstract units, rho=log2(3) as one illustrative subquadratic exponent and a as an unknown cost multiplier (must include powers/divisor setup, concatenation etc. if charged). Ordinary schoolbook split would have rho=2 and no automatic asymptotic gain. None of these functions is implemented or measured here.

For planning only, grouped cost G(n)≈16/(9 log2 10) n^2≈0.535 n^2 for n full-size binary words. Set G(n)=107n^2/200 as an illustrative exact rational surrogate, base case n0=32, and compare the recurrence at powers-of-two sizes above n0. For n=2^k, n^rho=3^k; all arithmetic in the table is exact rational. First modeled win:

| a | n words | Approximate decimal digits (9.63 per word) |
|---:|---:|---:|
| 1 | 64 | 620 |
| 2 | 256 | 2,460 |
| 4 | 2,048 | 19,700 |
| 8 | 16,384 | 158,000 |

Thus if the split's cost were within twice a comparable single-word operation coefficient, a few hundred to a few thousand decimal digits is a plausible region to evaluate; if expensive constants prevail, crossover may be much later. This is deliberately an assumption-sensitive estimate, not a proposed implementation or a demonstrated optimum threshold. The named current converter's cost model is missing, as are actual timings and fast-division costs. No outside literature or implementation was used.

## 6. Independent review boundary

All source-bound points except the explicitly named absent body addressed with their scope stated; compiler-style paper reading in PROOF.md. Reviewer should bind m1_nat's actual declaration and m1_nat_decimal body before comparing against current code, compile the isolated candidate with the real headers, compare healthy canonical inputs byte for byte, and review the proof's stated extent/alias contract against its caller. Compiler errors, actual host work or leaked/retained physical memory, allocator failures and installed E3 evidence all remain unestablished. No source edits or owner decisions.
