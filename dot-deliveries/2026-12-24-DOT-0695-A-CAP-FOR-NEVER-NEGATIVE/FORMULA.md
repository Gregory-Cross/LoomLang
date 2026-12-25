# Ordinary typed sum-of-squares grant (draft program 24 / planned 25)

**SOURCE.** The exact two-certificates graph evaluates a polynomial at
integer powers of two. It checks equality of signed sums and a size
condition; a negative weight gives 2 and a mistaken identity gives 0.
This is an allowance formula for the mathematical adapter's typed
input, regardless of whether the identity is true. It is not an
allowance for arbitrary raw values or external file parsing.

**INFERENCE.** Read the polynomial P and the list of k weighted
polynomials Q_i from the mathematical file. Let m be the total number
of terms in P and all Q_i, V the sum of all exponent-list lengths,
and N the maximum exponent-list length (0 if there are no terms).
Let A=sum of absolute coefficients of P, G_i=sum of absolute
coefficients of Q_i, and w_i the absolute weight of square i.
All these are natural whole numbers. Define
    S = A + sum_i w_i G_i^2
    K = max(1,S,A, max_i G_i^2, max_i w_i)
(empty maxima zero). S is the adapter's coefficient-size sum; K also
covers the intermediate square calculation even when its weight is zero.

The adapter derives
    h = 1 + max(0, ceil(max_exp(P)/2), max_i max_exp(Q_i))
    t = 2h−1
    sigma = bit_length(S)    (here bit_length(0)=0, as in Python)
so h>=1, t>=1, each P digit is <t and each Q digit <h<=t.
For E4 price widths use bits(0)=1, bits(x)=1+floor(log2 x) for x>0.
Write
    I = t^N−1
    E = sigma*I
    b0 = bits(max(4,2h,sigma,I,E,m,k,N,V,K))
    B = b0+2E
    p = bits(4B+4)
    d = bits(E)
    U = 2^d−1
    SH = 3b0+2d+2U+4*bits(2*(b0+U+2))

All quantities are counts/whole-number arithmetic from the offered
mathematical data. The polynomial-in-width formula (which is not
a polynomial-in-file-length running-time claim) is:

    F0 = B²+29B+24p+31
    F1 = B²+53B+36p+74+2SH
    F2 = 7B²+127B+96p+99
    F3 = 30B+16p+71

    W = (V+m)*F0 + (m+k+1)*F1 + (k+1)*F2 + F3
    C = (V+m)*(3B+4) + (m+k+1)*(10B+8)
        + (k+1)*(16B+6) + 5B+4

Not a minimal price, elapsed time, physical memory guarantee or
bound on external parsing.

**Derivation of widths.** Horner's place loop consumes the exponent
digits from the last toward the first. With valid digits below t, each
prefix of r digits is at most t^r−1, including the t=1 and empty
cases; even the multiply before adding a digit is within that final
bound. Every shift amount sigma*place(e) is ≤E. Adapter-generated
h and sigma are used even for a false equality or negative weight.
An individual polynomial with coefficient absolute sum G has
nonnegative accumulators A',B' with A'+B'≤G*2^E. Its square's
unweighted intermediate products (including 2A'B', A'^2+B'^2)
are ≤G²*2^(2E). Multiplying by a nonnegative weight and accumulating
any prefix of the square list, including P's initial sum, is at
most S*2^(2E). The unweighted temporary bound K covers a zero weight,
whose polynomial may still have been evaluated. Coefficient-only
sums are also bounded by K. Hence every intermediate natural
arithmetic value has bit width at most b0+2E=B; all exponent
counters, tuple lengths, literals, h+h and shift index values
fit b0. This argument never assumes that the claimed identity
is true; a negative weight stops before its products.

**Source body counts.** In calling order, place loops once per
exponent and a base call per term, so ≤V+m. Poly loops once per
term plus one base for P and each square, so ≤m+k+1.
Squares loops once per square plus one base (≤k+1); main once.
Early termination can only reduce visits. The componentwise
maxima of reached charged sites in one body, computed from the exact
graph (branches are alternatives, arguments in source order):

| Body | read | call | get | len | tuple | case | add | sub | cmp | mul | shl | shr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| place |15|1|1|0|0|0|1|1|2|1|0|0|
| poly |34|2|5|2|1|0|4|1|2|1|2|0|
| squares |50|2|8|2|0|0|5|1|3|7|0|1|
| main |34|2|9|3|0|0|1|1|2|0|0|0|

E4 quote caps (work,construction) for these ordinary typed reached
events are read/call/entry (1,0), get (B+2,0), length (B+1,B),
three-field tuple (3B+4,4), add (5B+4p+3,B),
sub (5B+4p+2,B), compare (4B+4p+4,2),
mul (B²+10B+8p,B), shl (SH,B), shr (5B+4p,B).
Case selection and let movement are structural; no case is formed
by this source. The typed shift x·2^y uses coefficient width ≤b0,
amount y≤E (width ≤d), and the E4 reserve is a+mostOf(b)≤b0+U,
not merely the actual result width; the formula counts that
reserve and the step schedule. Zero shift operand row costs b+15
work/1 construction, also bounded. For right shift the near row
has R≤B, and both near/far rows satisfy (5B+4p,B). Multiply
construction uses actual output width ≤B, not the full reserved
2B. Dot products of the four body vectors with these price caps,
plus one entry (1,0), simplify to F0..F3 and the construction sum.

**Scope.** Source proof standing is in REPORT.md. The adapter-to-width
reasoning is a whole-number paper argument on mathematical data;
arbitrary raw value shape, untrusted external bytes, file parser
safety, physical costs, and interrupted runs are outside this claim.
