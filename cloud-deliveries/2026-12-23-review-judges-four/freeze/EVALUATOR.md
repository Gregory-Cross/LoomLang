# Frozen before the patches were opened: what the evaluator must do

SOURCE: `EDITION.md` of edition 4 after all patches (with `shl.zero`, without `L`), read alone. Nothing here is taken from a patch of the evaluator or of a judge. `myprice.py` beside this says the same as code, and was written from the page at the same time.

a, b: widths of left x and right y, bits(0)=1. m = max(a,b). w = a+b+R+T+γ; wrong kind: w = h(x)+h(y)+1, c = 0, h = 1 for a tuple or case.

| Row | When | R | T | γ | c | First check | Reads digits only after |
|---|---|---|---|---|---|---|---|
| mul.natural | two numbers | a+b | R+8p, p=bits(2(a+b+2)) | ab+2R | bits(xy) | work, then c | WorkHold |
| divmod.zero | y = 0, computed zero too | 3 | 0 | 1 | 3 | pair | never |
| divmod.short | y>0, a<b | a+4 | 8p | R | a+4 | pair | FullHold |
| divmod.funded | y>0, a>=b | a+4 | (b+1)+K+8p, K=max(1,a-b+1) | b+1+K(b+2)+b+R | 3+bits q+bits r | work, then c | WorkHold |
| shl.zero | x = 0, whatever y and W | 1 | 4·bits(6)=12 | 1 | 1 | pair | never |
| shl.natural | x > 0 | a+2^b-1 | 4·bits(2(R+2)) | b+R | a+y | certificate, work, then c | WorkHold |
| shr.natural near | b <= bits(a) | max(1,a-l) | 4·bits(2(a+2)) | b+R | max(1,a-y) | work, then c | WorkHold |
| shr.natural far | b > bits(a) | 1 | 4·bits(2(a+2)) | 1 | 1 | work, then c, no size pass | never |
| and.natural | two numbers | min(a,b) | 4·bits(2(a+b+2)) | R+1 | bits of result | work, then c | WorkHold |
| or, xor.natural | two numbers | m | 4·bits(2(a+b+2)) | R+1 | bits of result | work, then c | WorkHold |
| seven wrong kinds | a tuple or case, zero divisor or zero left operand included | 0 | 0 | 1 | 0 | work only | never |

(l = 2^(b-1), or 0 at b = 1.) The gamma of divmod.funded in the page is B + K(B+1) + b + R with B = b+1.

**Order.** left operand, right operand (the same site twice: two visits, paid twice), "before-quote" stop, Quote from headers alone (for shl also W), certificate if x > 0 and b >= bits(W)+2 (neither 2^b nor w is formed), work before construction, the schedule's "hold", work on digits, Commit, the schedule's "commit". Both short: refused for work. A refused or stopped event pays nothing; numbers of formations aren't taken.

**What must be paid before it is done.** Any digit read and any big number formed: after the WorkHold of w <= W. Hence a shl whose amount has b >= bits(W)+2 must never build 2^b; an amount below that has 2^b <= 8W at most. The far shift must not turn y into a machine number unless its width was tested. A division by zero and shl.zero read no digit.

**Line of a refusal for work of a sized row:** `requested` = [w, the one S or null], `deficits` = [w-W, the one D or null]. S for divmod.funded: a+4..a+4 if b=1, else max(5,a-b+4)..a+4. (The page itself says: 7 at a=3, b=2 can't occur and stays in the interval.) Certified: [null,null] and [null,d], ends of S and D as `{minus,plus,power}`, and an end of D is the plain 0 when 2^power+plus <= minus+C.

**Names.** divmod.short/funded: quotient n+1, remainder n+2, tuple n+3, one Commit. divmod.zero: one tuple, slot 1 the standing zero, slot 2 the name of x. The others one number, also shl.zero. A wrong kind gives the admitted none as a paid value.

**Stop:** exit 0 for every run with a projection. Document error: exit 2, nothing on stdout, a message that says refusal. A limit of the evaluator: exit neither 0 nor 2, no line that can't be made; a length limit comes after refusals and after stops before the quote and at hold, before a stop at commit.

**Older editions:** nothing changes for a3a-pair, a3b-pair; one of the seven under another profile is a document error.
