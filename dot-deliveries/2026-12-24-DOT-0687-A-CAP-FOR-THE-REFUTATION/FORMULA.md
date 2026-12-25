# A logical allowance for the typed mathematical program 23

**SOURCE.** In the separately named two-certificates draft, the adapter
turns each signed-literal condition into two natural bitmasks, and
each step into the row (positive mask, negative mask, hint indices).
The program input is (m,T), with T the m initial two-field
conditions followed by s step rows. A mathematical refutation can
be wrong: a hint can fail its implication, the offered steps may
not derive the empty condition, or no steps may be offered. The
allowance is independent of the validity of these claims.

**INFERENCE.** Let m be the number of initial conditions, s the number
of steps, h the total number of offered hints (count all of them,
including any unused suffix). Let v be the maximum absolute variable
number in both the initial and step conditions, zero if none. Let
M be the largest offered hint number, zero if none. The file uses
variables numbered from 1 and hint indices numbered from 0. Define
bits(0)=1, bits(n)=1+floor(log2 n) otherwise; compute

    B = max(2, v, bits(max(m+s+1,h+3,M)))
    p = bits(4*B+4)

Then the following componentwise pair is sufficient for ordinary
source evaluation on the adapter's typed mathematical domain.

    W = (m+1)*(38+25B+20p)
        + (h+s+1)*(68+54B+48p)
        + (s+1)*(40+17B+12p)
        + 29+9B+4p

    C = (m+1)*(3B+6)
        + (h+s+1)*(8B+8)
        + (s+1)*(2B+4)
        + B+2

These are logical work/construction, not time or physical storage
and not the minimum grant. The adapted-data equivalent replaces v
by the actual maximum bit width of the natural clause masks. No
file byte count, external solver, or guessed certificate truth is
needed. m,s,h,M,v are directly countable in the mathematical data.

**Derivation.** Definition clauses visits at most m+1 bodies, because
it decreases its natural cursor i from m. Definition steps visits
at most s+1 bodies including a possible final absent row. Its
next body also visits at most s+1. A follows call starts j=2 for
each reached step, increases j only after a single-literal hint,
then stops on a failed check, contradiction, or absence. Across all
steps it visits at most h+s+1 bodies (including one final sentinel
per step/trailing absent row). Main and begin each visit once.
The recursion never depends on the numerical magnitude of a bitmask:
removing a set or adding one bit uses primitive E4 bitwise operations.
All mask values stay B-bit because and/or/xor stay within the
largest operand width and truncated sub never increases width.
j, k, i and their successor/decrement values are B-bit as well.
Tuple lengths are ≤max(m+s,h+2,2), and comparisons include M.
The absent sentinel has h(value)=1. Every get uses a tuple or the
ordinary absent sentinel, so even its ordinary outside row has
cost ≤(B+2,0).

The event order in the table is read,call,get,len,tuple,case,
add,sub,compare,and,or,xor. These are componentwise per-body
maxima from the exact expression graph (branches need not all
be taken at once; arguments are counted in their written order).
Let, case selection and first-match are not additional charged
events; tuple formation is separately charged; ordinary call
is charged at its caller. Top entry adds (1,0).

| Body | read | call | get | len | tuple | case | add | sub | cmp | and | or | xor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clauses |15|1|3|1|0|0|0|1|3|0|1|0|
| follows |32|1|4|0|0|0|1|1|4|3|1|2|
| steps |16|2|3|0|0|0|0|0|0|0|1|0|
| next |5|1|0|0|1|0|1|0|1|0|0|0|
| begin |2|1|0|0|0|0|0|0|0|0|0|0|
| main |10|2|4|1|0|0|0|0|1|0|0|0|

For valid reached operand kinds and the ordinary absent sentinel,
the (W,C) caps from the E4 source prices are
read/call/entry (1,0); get (B+2,0); len (B+1,B);
single-field tuple (B+2,2); add (5B+4p+3,B);
sub (5B+4p+2,B); compare (4B+4p+4,2);
and/or/xor (4B+4p+1,B).
No new case formation is written. The and result reserves min
operand width, or/xor max; both are ≤B. Their bitwise steps
are R+1 and working space 4*bits(2*(a+b+2))≤4p.
For the counter add, both operands and the actual result are B-bit.
For natural comparisons the same-width quote bounds the different
one. A wrong-kind comparison or bitwise event caused by the
ordinary missing final row has at most 2B+1 work and zero
construction, within these caps. The only formed tuple contains
one natural index, so costs at most B+2 work / 2 construction.
The algebraic simplification of each local vector times its
price vector gives the four grouped terms above.

**Scope.** The graph and pricing claims refer to exact typed mathematical
data and the ordinary no-cut run. This is not a claim about arbitrary
unparsed byte streams, non-mathematical raw heap values, malformed
external files, admission, implementation, physical resources, or
security. The proof standing (paper versus actual source kernel)
is in REPORT.md.
