# Independent fraction reader (0647)
Read only PAGE.md SHA-256 abafd135346512dcc182198fdd9b79bf57f04e602dbd2935c9c64644ceb14a72 and READER-INPUTS.md SHA-256 07f07d6b5dbd81f4e551474c97bacac6b8b145de7bcd785489a76479bf52cc55. No author implementation, proof, input files, outcomes or evaluator consulted. Original mathematical forecast below is frozen before any comparison.

## Requested arithmetic

Canonical inputs:
- 1/2 = ⟨signed.0(1),2⟩
- 1/3 = ⟨signed.0(1),3⟩
- 5/6 = ⟨signed.0(5),6⟩

First compute fracAdd of the first two fractions, yielding (1×3+1×2)/(2×3)=5/6, already in lowest terms. Its precise canonical value is **⟨signed.0(5),6⟩**. Next fracSub of this result and the third input gives zero: (5×6−5×6)/36=0/36. Reduction must produce **⟨signed.0(0),1⟩**, not 0/36, 0/6, or negative zero. These two operations return fractions directly, not option wrappers.

## Distinct question: quotient of two nonzero canonical fractions

    fracDiv(⟨signed.1(2),3⟩, ⟨signed.0(4),9⟩)

Mathematically (−2/3)/(4/9)=−18/12=−3/2. The divisor is a nonzero fraction, so this is a successful option with numerator sign negative and positive denominator, reduced:
 
    option.1(⟨signed.1(3),2⟩)

A separate domain clarification: dividing by the canonical zero fraction ⟨signed.0(0),1⟩ is mathematically a zero-divisor case for fracDiv and yields its completed option.0(⟨⟩), not a fraction (nor an integer error disguised as zero). The constructor fromTwo accepts signed denominator arguments including negative or zero as described, to move the sign or deliberately return none; the warning against negative/zero denominators concerns already formed fraction tuple inputs to ordinary canonical fraction operations. An allowance refusal or host/tool cap has no completed mathematical result and is never interpreted as option.0.

## Limits of this page

The notation above is explanatory mathematical pseudocode, not proven runnable Loom source. The page is clear about canonical values, operation arity at a high level and option versus direct results; it references actual library/program JSON and commands but does not include the raw resolved merge/arity/binder/pool schema or exact commands here. No numerical work or construction tariff is supplied; no exact grant can be calculated. For in-domain canonical input, sufficient paired allowance and ordinary reference semantics, the page claims the mathematical distinction/convention; I have not inspected the theorem, its hypotheses, or its execution proof. There is no guarantee for unreduced fraction tuples, forged negative-zero, invalid denominators or wrong kinds, nor for interrupted execution, installed/native semantics or physical completion. The encoded forecasts are semantic predictions, not observed output.

Disposition: PASS for understandable arithmetic, canonical representation and option distinction; runnable source, exact price and source theorem verification NOT RUN.
