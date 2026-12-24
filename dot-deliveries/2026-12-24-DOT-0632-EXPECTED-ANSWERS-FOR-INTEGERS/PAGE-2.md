# Candidate integer edition, page 2 of 2: price and edge (R0)

PROPOSED. A price is (W,C) for one primitive with obtained operands; previous entry/literal/local/call costs are excluded. Arithmetic on Nat stays E4. Here the provisional work covers a conservative reference schedule, not a measured runtime or a claimed optimum. Each pair below commits atomically if funded. Widths are magnitude widths: a=bits(|x|), b=bits(|y|) (b=0 for unary), m=max(a,b), p=bits(4(a+b+2)). For correct-kind rows, set W=a+b+R+T+G; R is reserved result cells, T scratch, G scheduled work. C counts new logical cells exactly, including 1 sign cell per formed Int and 3 for a new two-slot tuple. Arithmetic C is NOT R. The row's header/signed metadata and quotes are only allowed bounded arithmetic; no free scan of digits.

| row | R | T | G | C |
|---|---:|---:|---:|---:|
| iadd/isub | m+2 | 8p | 4(m+1)+2 | bits(|result|)+1 |
| imul | a+b+1 | a+b+8p | ab+2(a+b)+2 | bits(|result|)+1 |
| icmp, signs different or widths different | 2 | 4p | 1 | 2 |
| icmp, same sign and width | 2 | 4p | 2m+1 | 2 |
| idiv, y nonzero | a+b+5 | R+2(b+1)+8p | 4a(b+1)+6(a+b+1) | bits(|q|)+bits(r)+5 |
| idiv, y zero, A | 0 | 0 | 1 | 0 |
| idiv, y zero, B | 3 | 0 | 1 | 3 |
| iand/ior/ixor | m+2 | 3(m+1)+8p | 8(m+1)+4 | bits(|result|)+1 |
| ishl, x=0 | 2 | 4p | 1 | 2 |
| ishl, x!=0 | a+2^b | 4 bits(4(R+2)) | b+R+1 | a+y+1 |
| ishr | a+1 | a+4p | 4a+2b+2 | bits(|result|)+1 |
| ineg, int | a+1 | 4p | a+1 | a+1 |
| nat, x>=0 | a | 4p | a | a |
| nat, x<0 | 0 | 0 | 2 | 0 |

For icmp, zero's sign is nonnegative. A wrong kind tuple contributes its arity in these proposed new rows, including zero for T(); retaining the old E3 one-per-tuple contribution is an alternative (case 116 separates them). For nat(N(x)) or int(I(x)), or any other wrong kind, W=1+sum h(operands), C=0, result none. h(N(x))=bits(x), h(I(x))=bits(|x|)+1, h(tuple)=arity, h(case)=1. A negative Nat token, I(-0), leading zeros, unknown operation or wrong arity is pre-entry refusal (no quote). Operand failure goes outward unchanged before the event; resource stop is not none.

**Funding.** Assume sufficient pair unless a grant is given; a grant is the pair at this operation itself. idiv by zero, wrong kind, nat of negative, icmp, ineg, int, nat(nonnegative) and ishl zero have C available from validated metadata for the check. Nonzero ishl is a sized row: the exact shift amount must be read only after WorkHold. For all other arithmetic/bitwise and ishr, C is exact only after a paid work hold and size pass. On any insufficient W commit neither axis; if C is already known show max(C-availableC,0), otherwise show interval from construction bounds 2..R (idiv nonzero 7..R), mapping endpoints by max(c-availableC,0); true C shown in answer sheet is counterfactual, not yet known to the run. For sized rows, with affordable W but insufficient C, do the size pass, release the hold, and debit neither. If both short work is primary. With sufficient pair construct then commit; report remaining pair if one was supplied. Cases ask for mathematical result (also when hypothetical), required full pair, actual disposition and deficit evidence. A malformed token has no answer and no quote, not an answer named pre-entry. A work-only row with no construction demand uses WorkCheck. A paired row with positive known C uses PairCheck. At a work refusal on a sized row, retain the conservative interval plus the symbolic expression for exact C less its available balance, clamped at zero; the case tables spell only the numerical interval. Before WorkHold, do not claim any exact digit-dependent width.

**Schedules.** For add/sub compare magnitudes as needed then make signed sum or magnitude difference; count/emit using at most m+1 output digits and normalize. For mul schoolbook column products, retain digits, then emit. idiv use magnitude long division with B=b+1 buffer, one dividend bit per round; shift/compare/conditional subtract in <=4B per round, then correct negative dividend remainder/quotient and emit. Bitwise convert operands to finite signed digits, combine, decode sign/magnitude and emit. For shr inspect amount against a before any shift; if y>=a then return 0 for nonnegative, -1 for negative, otherwise shift magnitude and round negative downward if discarded bits nonzero. For shl x!=0 never form 2^b blindly on a small grant; certified symbolic excess suffices. Digit ranges in signed rows need a future reviewed record grammar; a sign read is not a magnitude digit. Alternative cheaper sign-aware prices, shared representation with zero conversion, or direct signed division require distinct descriptor evidence; no numeric row here is adopted.
