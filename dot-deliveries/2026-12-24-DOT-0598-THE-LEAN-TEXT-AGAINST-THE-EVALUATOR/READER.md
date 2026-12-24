# 0598 independent price-definition paper review

Read exact staged E4 `Price.lean` SHA256 1e93649894bca38811ac79aaf866232e2c83d33096295ed5d95f45c22c3b3a0f, E4 EDITION SHA256 a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d, borrowed E3 Price SHA256 9164176bb2a1a652e9a1a8e917823f768918bcb950d87f09075f783e1296b21a. No runner, implementation comparison, evaluator/kernel run or author outcomes. **PASS numerical row/price/value definitions at paper level; explicitly not wire/projection or physical accounting proof.**

Borrowed `Quote.known` sets lo=hi=cons, `pw a b=bits(2(a+b+2))`, `wrongQuote row x y=known row (x.h+y.h+1) 0`. `primEvent` matches both `.nat` before special zero classifications, otherwise wrong-kind exact row and `.none`. Thus no wrong kind zero shortcut. Cases and tuples h=1 per page; independent Value.h binding from core assumed as named rule, not reread. All work natural arithmetic. `Row.ifRefused` preserves row except get special inside/outside; new division classification by y=0 as numeric zero equivalent to validated width+zero mark, not identity. `divmodOf` Lean /0=0,%0=x as documented corresponding to page ⟨0,x⟩. `divmodQuote` y>0 a<b short exact a+4, else funded even x<y if same widths. Funded K=a−b+1 positive by branch, equals page max1; B=b+1,T=B+K+8p,γ=B+K(B+1)+b+R. cons=3+bits(q)+bits(r), lo/hi same S endpoints with b1 singleton. `shlQuote` x=0 special known price b+15,C1 always; positive row R=a+2^b−1, p=bits(2(R+2)), T4p,γ=b+R,cons=a+y, lo=a+least (0 if b1), hi=R. `xorQuote` R=max widths, exact bits xor, p borrowed, gamma R+1; different widths lo=hi=max, same widths lo1 hi=max1(a−1). All align.

Hand controls (operation only, no operand read costs; lo/hi numeric envelope not record S encoding):

|operation / operands|row|result|W,C|lo,hi|
|---|---|---|---:|---:|
|divmod 0,0|zero|⟨0,0⟩|6,3|3,3|
|divmod 13,0|zero|⟨0,13⟩|9,3|3,3|
|divmod 0,2|short|⟨0,0⟩|45,5|5,5|
|divmod 1,2|short|⟨0,1⟩|45,5|5,5|
|divmod 3,4|short|⟨0,3⟩|49,6|6,6|
|divmod 0,1|funded|⟨0,0⟩|53,5|5,5|
|divmod 7,1|funded|⟨7,0⟩|67,7|7,7|
|divmod 5,6|funded|⟨0,5⟩|77,7|5,7|
|divmod 4,3|funded|⟨1,1⟩|69,5|5,7|
|divmod 7,3|funded|⟨2,1⟩|69,6|5,7|
|divmod 13,3|funded|⟨4,1⟩|85,7|6,8|
|divmod emptyTuple,0|wrong-kind|none|3,0|0,0|
|divmod 7,case|wrong-kind|none|5,0|0,0|
|shl 0,2^64|zero|0|80,1|1,1|
|shl 1,0|natural|1|23,1|1,2|
|shl 1,1|natural|2|23,2|1,2|
|shl 1,4|natural|16|43,5|5,8|
|shl 1,9|natural|512|65,10|9,16|
|shl 0,emptyTuple|wrong-kind|none|3,0|0,0|
|shl case,7|wrong-kind|none|5,0|0,0|
|xor 0,0|natural|0|21,1|1,1|
|xor 1,1|natural|0|21,1|1,1|
|xor 2,3|natural|1|25,1|1,1|
|xor 4,7|natural|3|33,2|1,2|
|xor 7,1|natural|6|27,3|3,3|
|xor emptyTuple,7|wrong-kind|none|5,0|0,0|
|xor case,case|wrong-kind|none|3,0|0,0|

Key arithmetic checks: a3,b2 div R7,B3,K2,p4,T37,γ20 =>69; actual c 5 or6; page explicitly conservative interval5..7 with 7 unattainable and Lean endpoints match. x5/y6 has same width a=b3 (not short) R7,B4,K1,p5,T45,γ19=>77; q0 r5 C7. x13/y3 R8,B3,K3,p5,T46,γ25=>85, c7. x0/y1 funded width1 both, R5,B2,K1,p4,T35,γ11=>53. Zero row only tuple construction3, whereas positive division3+two number widths incl both zero widths1. Numerical Value tuple same for zero/positive special cases may differ in logical formation names, outside Price. For shl x0 amount width65, W=65+15=80 independent actual shift amount; for x1/y4 b3 W43, c5 and R8, at remaining W1 certificate condition b>=bits(W)+2 holds so wire quote numeric W omitted, work refusal still exactly due w>W. At W2 no certificate, numeric price known and still refusal. For x1/y9 remaining W3, b4 certificate; symbolic wire S endpoints9..16, D depend C. Lean price computes all natural prices mathematically, regardless grant, without claiming physical evaluation or bit inspection order; doc explicitly discloses certified short-form difference. `xor(4,4)` same widths as 4,7, C1 vs2, same work33; `xor(7,1)` differing width retains high bit. Wrong kinds no formation charge and no digit schedule.

Bounded scope: `Quote` stores actual `cons` and envelope lo/hi; this abstraction does NOT alone preserve S set vs interval wire kind, nullable/symbolic deficits/requested, exact digit ranges/pass phases, formation identity, hold ordering, physical width/host cap or certified-stop serialization. Numeric semantics can show actual price greater than W, but cannot claim actual build materializes 2^b or w for certified shift. Page zero divisor standing-zero/original name vs positive freshly formed quotient/remainder/tuple is not expressed in extensional `Value` alone. The proof's abstract execution may always compute paid price, page incomplete host behavior deliberately omitted. No discrepancy found in these numerical formulas; no actual pair comparison or proof audit run.
