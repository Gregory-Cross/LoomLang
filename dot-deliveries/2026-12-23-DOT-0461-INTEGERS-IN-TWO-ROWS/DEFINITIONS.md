# Integer library (PROPOSED)
Two constructors of a resolved choice Integer carry number payloads: P(n), N(n). Source: card step 1; peer PAGE.patch says the one natural quotient/remainder operation and nonnegative integer remainder, not an implemented signed edition. Human-readable definitions follow; "match" is resolved ordered heads, not a new primitive. +, truncated difference `dotminus`, cmp, mul, divmod denote the exact natural rows; all other operations ordinary calls. Tuples use existing formation. The natural bitwise rows are available but unnecessary except xor of signs in the executable proxy. No signed primitive is assumed.

    abs(P(a)) = a
    abs(N(a)) = a+1
    K(0) = P(0)
    K(m) when m>0 = N(m dotminus 1)
    neg(P(a)) = K(a)
    neg(N(a)) = P(a+1)
    frompair(a,b) = if a>=b then P(a dotminus b)
                    else N((b dotminus a) dotminus 1)
    compare(P(a), P(b)) = cmp(a,b)
    compare(N(a), N(b)) = cmp(b,a)
    compare(N(a), P(b)) = less
    compare(P(a), N(b)) = greater
    add(P(a), P(b)) = P(a+b)
    add(P(a), N(b)) = frompair(a,b+1)
    add(N(a), P(b)) = frompair(b,a+1)
    add(N(a), N(b)) = N(a+b+1)
    sub(x,y) = add(x,neg(y))
    mul(x,y) = let m=mulNat(abs(x),abs(y))
               in if rows differ then K(m) else P(m)
    qr(n,P(0)) = (P(0),n)
    qr(n,d) otherwise =
      let (u,v)=divmod(abs(n),abs(d))
      let B=abs(d)
      let (m,r)=if n is N and v!=0 then (u+1,B dotminus v) else (u,v)
      in (if rows differ then K(m) else P(m), P(r))
    gcdNat(a,0)=a
    gcdNat(a,b) otherwise=gcdNat(b,remainder(divmod(a,b)))
    gcdFactors(x,y)=let g=gcdNat(abs(x),abs(y))
       in if g=0 then (P(0),P(0),P(0))
       else (P(g),signOf(x,quotient(divmod(abs(x),g))),
                  signOf(y,quotient(divmod(abs(y),g))))
    signOf(P(a),m)=P(m)
    signOf(N(a),m)=K(m)

Resolved programs in starts/ are executable 0435-model candidates using (tag,payload) tuple encodings, not choice admission. Actual `case` and `case_of` serialized syntax is in PROGRAM-INPUT.md, but choice payload-head binding and admission are not implemented in the bound 0435 model. Consequently these definitions are the choice-level library; starts use an explicitly distinct tuple proxy. No claim the latter's prices are the exact prices of choice programs. No native claim.
