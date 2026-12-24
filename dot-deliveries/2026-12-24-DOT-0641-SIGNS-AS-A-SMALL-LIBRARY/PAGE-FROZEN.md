# Negative numbers without a new Loom edition

Use Edition 4 and declare your own choice named signed, with two cases. A signed value is signed.0(n) for nonnegative n or signed.1(n) for strictly positive magnitude n interpreted as negative. Zero is **signed.0(0)**, never signed.1(0). Use fromNat(n) and negative(n) to construct, rather than making a negative zero. All library operations assume the canonical choice and natural payload, not arbitrary input values.

Copy the declarations and definitions of library.json into your own resolved program, merging pool entries without duplicate values, and keep your own unary main. The following is mathematical pseudocode for ordinary E4 definitions, not a new frozen source syntax:

    a = negative(7)
    b = fromNat(3)
    add(a,b) = signed.1(4)
    multiply(a,b) = signed.1(21)
    dividePositive(a,3) = <signed.1(3),2>

Call negate(x), add(x,y), subtract(x,y), multiply(x,y), compare(x,y) (ordinary order case), abs(x) (natural), dividePositive(x,d) (pair of signed quotient and natural remainder). The last requires a positive natural d. Your caller must test d=0; return option.0 or your own error rather than calling it. Negative dividends use Euclidean remainder: -7 = 3*(-3)+2, remainder never negative.

A 2-by-2 determinant of natural entries a,b,c,d is subtract(fromNat(a*d),fromNat(b*c)). The library is only ordinary E4 values and calls. It does not create an integer kind, change tariffs, accept native negative literals, implicitly convert, validate forged inputs, decide future integer rules or prove signed host/compiler semantics. Canonical zero and the signs are conventions of this library.
