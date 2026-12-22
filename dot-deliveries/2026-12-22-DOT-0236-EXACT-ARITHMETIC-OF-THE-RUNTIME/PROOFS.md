# Conditional proofs for healthy canonical naturals

**INFERENCE — standing.** These are proofs of the mathematical operations on the frozen representation and of local arithmetic bounds under their named premises. They are not proofs of the installed binary, arbitrary memory states, toolchain semantics, every failure path, all private records, or transport.

## 1. Representation, byte patterns, and uniqueness

Let B=2^32 and d=(d_0,...,d_{L-1}) satisfy FREEZE §domain. V(d)=sum d_i B^i. If L>1, B^(L−1)≤V(d)<B^L. For L=1, 0≤V(d)<B. Repeated Euclidean division by B recovers d_0 and the quotient's digits. By induction there is exactly one canonical list for every natural. In particular equality of canonical lists is equality of natural values; it is not equality of physical addresses. Zero needs one logical digit and one stored word, not zero words.

N:49–52 uses integer word shifts and a one-bit mask, so the ith mathematical bit is the bit at i mod 32 of word floor(i/32) whenever the validated width makes that index available. The document's low-first string (S:116,170) is not the host's byte layout. The byte endianness and actual typedef are not proved from these bound files; do not infer a serial wire representation from word order. Every normal 32-bit unsigned word denotes an integer from 0 to B−1. Canonical list constraints are mathematical constraints across words; not every capacity buffer is a canonical committed list.

Trimming top zero words preserves V exactly, and distinguishes the zero result from an empty buffer. A successful published result whose mathematical width is w therefore needs L=ceil(w/32) canonical words. This is distinct from the temporary reserved count.

## 2. Comparison: two algorithms, one relation

**SOURCE** N:42–48 (word comparison); O:76–84 (order case digit comparison); COMPARE.md:7–23, S:126 (digit reads and tariff).

Take two canonical lists. If L_x>L_y, then V(x)≥B^(L_x−1)≥B^L_y>V(y), including the L_y=1 zero case. Reverse for shorter. With equal lengths let j be the largest index of difference; the absolute contribution of lower words to V(x)−V(y) is ≤(B−1)sum_{i<j} B^i=B^j−1. The leading difference is a nonzero integral multiple of B^j, so lower words cannot change its sign. If all words are equal the values agree. This proves N's count and high-word comparison.

Similarly beta(x)>beta(y) forces strict numeric order (width-one includes 0 and 1). Equal widths allow high-to-low comparison; the highest differing bit dominates all lower positions since sum_{i<j}2^i=2^j−1. O's initial width dispatch and digit order therefore select exactly ordinals 0,1,2 for less/equal/greater. When widths differ no digit is needed; with equal width m and first difference at j, exactly 2(m−j) ordered real bit reads establish the witness; equal naturals require 2m reads in this routine. The quote does not depend on j. This separate comparison concerns the mathematical order and read facts, not a proof of the complete record's JSON bytes, case identity, or physical acquisition of the empty payload.

## 3. Read-only measurement (bit carries, bit borrows)

**SOURCE** N:54–74 performs a low-first scan through m=max(a,b) positions, present left before present right. Missing positions have value zero mathematically. ADD.md:7–11, SUB.md:11–26 mandate the size before construction and no scan on a work refusal.

For addition use x_i,y_i in {0,1} after conceptual padding. Write c_i∈{0,1} for carry into position i, c_0=0. Put t=x_i+y_i+c_i≤3, digit d_i=t mod 2 (the parity xor in N), c_{i+1}=floor(t/2). Invariant after i positions:

    sum_{j<i}(x_j+y_j)2^j = sum_{j<i}d_j2^j + c_i2^i.

Initially both sides zero. The bit equality t=d_i+2c_{i+1} gives the successor invariant. At m, x+y is exactly the low result plus the outgoing carry. If m>1, at least one operand has width m and hence ≥2^(m−1), so x+y≥2^(m−1). If m=1, even a zero sum has width one by convention. Thus beta(x+y)=m+c_m, as N:67 states. Max intermediate t=3 fits unsigned. All positions remain within the validated operands; no reading of padding is mathematically owed.

For subtraction with low-first borrow c_i∈{0,1}, define t=x_i−y_i−c_i, d_i=t mod 2, c_{i+1}=1 iff t<0. Equivalently d_i=(x_i xor y_i xor c_i) & 1 and t=d_i−2c_{i+1}. Invariant:

    sum_{j<i}(x_j−y_j)2^j = sum_{j<i}d_j2^j − c_i2^i.

Same induction. c_m=1 exactly when x<y: the low result lies in [0,2^m−1]. If it is 1, floor subtraction returns mathematical zero, width one. Otherwise the running width initialized to 1 and updated at each one-bit is exactly beta(x−y). The comparison x_i<y_i+c_i uses a right side at most 2; the parity expression is nonnegative and bounded. This proves the size result, including x=y and x<y. It does not claim that any interrupted or refused real read event completed.

## 4. Value fill (32-bit limbs, 64-bit intermediates)

**SOURCE** N:75–115, R:997–1023. Let X_i,Y_i be sums of first i padded words and Z_i the corresponding low result. For addition, c_0=0 and v=x_i+y_i+c_i, so 0≤v≤2B−1=2^33−1<2^64. Conversion to uint32_t is remainder mod B; right shift 32 is quotient by B. The same carry invariant with B in place of 2 follows by induction:

    X_i + Y_i = Z_i + c_i B^i.

By §3 measured w=beta(x+y), hence the result fits count=ceil(w/32) words and this count is at least both operand counts (sum≥each). After count iterations both operands have been consumed; the final carry is zero because sum<B^count. Trimming yields a canonical list of the exact sum. The loop proof assumes an adequate, separate initialized destination; source checks on count are not a complete proof of arbitrary backing.

For floor subtraction, N:94–100 first uses the proved comparator; if x≤y, it writes canonical zero. Otherwise x>y. Write b=y_i+c_i, with 0≤b≤B and 0≤x_i<B. The unbounded difference is in [−B,B−1]. The mathematical output digit is (x_i−b) mod B. Unsigned 64-bit subtraction followed by conversion to uint32_t has this same remainder, since 2^64 is divisible by B. This reasoning states the normal defined unsigned operation, not a signed overflow or memory test. The next borrow is c_{i+1}=1 iff x_i<b. Then

    X_i − Y_i = Z_i − c_i B^i,

as follows from the digit identity x_i−b=d_i−Bc_{i+1}. Since x>y, x has at least y's word count. After x's count the final borrow is zero and the result is x−y. Measured w may give fewer result words than x. Every digit beyond that extent in the mathematical result is zero because x−y<B^ceil(w/32), so N:109–110's retention of only in-range digits loses nothing on the normal path. Trimming again gives the canonical list. No error-path/partial-write guarantee is inferred from this conditional invariant.

## 5. Header-only quote and extent calculations

**SOURCE** ADD.md:7–11; SUB.md:13–39; COMPARE.md:13–23; N:7–41; O:37–45; R:11,954–970,980–1001.

For widths a,b>0, let m=max(a,b), p=beta(2(a+b+2)). Shift-counting a positive integer to zero yields its bit length. With S the maximum 64-bit size_t value and m≤floor((S−256−8)/6) as in the checked envelope, 2(a+b+2)≤4m+4≤S and p≤64. Let r be m+1 for addition or a for subtraction. Work w=a+b+r+2(m+1)+4p≤5m+3+256≤S, including the nonnegative partial sums. Comparison has work a+b+3+4p+gamma, gamma=1 or 1+2m, and thus ≤4m+4+256≤S. These algebraic inequalities are conditional on the source width premise and the stated target, not tested maximal allocations.

The possible result widths from headers alone:
- For addition with equal widths k≥2, sum lies in [2^k,2^(k+1)−2], giving only k+1. Otherwise both m and m+1 occur: for one-bit operands use 0+0 and 1+1; for unequal widths one can choose the lowest consistent values for a sum below 2^m and the largest values for a sum at least 2^m.
- For subtraction with a<b, the result is 0. With a=b≥2 it ranges from 0 to 2^(a−1)−1; at a=b=1 it ranges only over values of width one. Adjacent widths admit all positive differences from 1 to a maximum with width a (the two value intervals have consecutive endpoints around the shared power of two). At a≥b+2 the minimum difference is at least 2^(a−2)+1 and the maximum is at most 2^a−1; both widths a−1 and a occur by selecting the smallest and biggest left values and consistent right values. Ordered differences of two integer intervals fill their interval, so no intermediate width is lost.
- These are exact **sets** of possibilities, not guessed payloads. A singleton encoded as an interval describes the same set; this proof does not equate raw report representations of those sets.

For positive bit width w, q=floor((w−1)/32)+1 satisfies (q−1)32 < w≤32q; hence q=ceil(w/32). Using w−1 before division avoids needing the potentially larger expression w+31. N:32 checks q≤PTRDIFF_MAX/sizeof(uint32_t), so the mathematical byte count q*sizeof(uint32_t) is bounded by PTRDIFF_MAX (assuming the target unsigned word size and valid object-size type conventions). R:997–998 also checks a stated combined block/key reservation ceiling before fill. These are explicit source guards, not a determination of actual allocator capacity. N:34–41 returns false on unavailable extent or allocation and otherwise calloc supplies a zeroed private buffer by its C contract, assumed here.

Conditional relation to prices: with admitted operands, exact width measurement and sufficient paired grant, the logical construction quote is w_result, not 32q and not q. Known content still pays full price (S:97,116). Work insufficiency cuts before the size scan (R:958–970); sufficient work reaches the scan and sets construction to its exact width before the exact construction check (R:980–995). Record-storage failures remain distinct, and we did not run a host cut or prove system-wide debit publication.

## 6. Rendering natural numbers and what is not available

**SOURCE** P:61–70, 374–382, 817–826. S:116 gives the low-first input binary string; R:235–252, 323–325 and 420–421 use m1_nat_parse. P:374 emits a binary string from the highest meaningful bit down; unlike the input string it is high-first. There are exactly beta(n) emitted digit characters, including one '0' for zero. Decode the high-first bits by repeated multiply by 2 and add; the bit decomposition above shows this reconstructs n exactly. This is a mathematical proof of the normal digit string, not a canonical JSON/wire proof.

P:61–65's separate integer formatter writes remainders of division by 10 in reverse order in a local array, using a do-while for zero. On 64-bit size_t, 3*sizeof(size_t)+1=25 bytes; every size_t number has at most 20 decimal digits because 2^64<10^20. Thus this local arithmetic digit buffer suffices if the target assertion holds; it appends the precise used length, not a terminating NUL. For each division the remainder lies in [0,9], and inversely reconstructing the decimal digits yields the original integer by repeated Euclidean division. The append operation retains its own storage/record caps and may fail (P:15–37).

The arbitrary natural decimal formatter is a different function: P:69 and 817 call m1_nat_decimal, and R:235,323,420 call m1_nat_parse. Their definitions and reserve-before-format algorithms are not included in the sealed inputs. Their exact decimal capacity, canonical parse/print proof, allocation and reverse roundtrip remain unestablished. No hex-natural path was identified in the bound files: the hex table in P:40–56 concerns escaping other text, not proofs of natural-number hex conversion. The Python desk check's independent decimal and binary mathematical roundtrips do not replace these missing implementations. Likewise m1_nat_width/copy/clear internals remain unproved. RESULT.md:3–15's independent result checking is a separate obligation, not established by printing an accurate number.
