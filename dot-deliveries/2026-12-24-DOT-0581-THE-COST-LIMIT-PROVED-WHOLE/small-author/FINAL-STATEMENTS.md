# Checked small E4 theorem declarations

All values are arbitrary LoomE4.Value. The exact 06 graph is from bound prime-proof/package/02-double.patch (six exact constructor/constant definitions, unchanged apart from E4 namespace); the 07 graph is generated from exact bound 0577 measurement/P07-reconstructed.json, independent JSON AST serializer and Lean dump agree on 564 bytes. No claim of repeated historical raw JSON reconstruction for these graphs.

SmallPrice.field x i = (getEvent x (.nat i)).2; gcost x i = its quote price. pcost op a b = (primEvent op a b).1.price, pvalue the second component. All pair operations componentwise.

Double581:
    theorem whole (x : Value) : Returns program x (answer x) (cost x)
    theorem naturalWhole (n q : Nat) (more : List Value) :
      Returns program (.tuple (.nat n::.nat q::more)) (if n=q+q then yes else no)
        ⟨15+(addQuote q q).work+(compareQuote (q+q) n).work,bits (q+q)+2⟩
Here let a=field x 0, b=field x 1, y=pvalue .add b b.  answer = truth.1(empty) if a,b natural and a=2b, truth.0(empty) if they are natural and unequal, otherwise structural Value.none. cost=(8,0)+gcost x 0+gcost x 1+pcost .add b b+pcost .compare y a+tail, where tail=(1,0) exactly if both a,b natural; otherwise zero.

Seven581:
    theorem whole (x : Value) : Behaves program none x (ending x) (cost x)
    theorem naturalWhole (m n : Nat) (more : List Value) :
      Behaves program none (.tuple (.nat m::.nat n::more))
        (if n≤m then .returned (.nat (m-n)) else .failed 1 [orderOf m n,.nat m,.nat n])
        (⟨16+(compareQuote m n).work,2⟩+tail (.nat m) (.nat n))
Here a=field x 0, b=field x 1, z=pvalue .compare a b. ending is returned nat(m−n) when a=nat m,b=nat n,m≥n; otherwise .failed 1 [z,a,b]. Failure definition index1 is exact minus. cost=(10,0)+gcost x 0+gcost x 1+pcost .compare a b+tail, tail=(1,0) at natural equality, (2,0)+pcost .sub a b at both natural m>n, otherwise zero. Call paid even when unmatched.

Returns is bound Behaves P none x (.returned v) p. Behaves means every grant k admits a unique logical Runs outcome under the specified schedule, if k covers p coordinatewise then outcome's result equals specified end, total trace exactly p, and k=p+balance; otherwise actual cut with an axis deficient relative to p. Whole theorems cover malformed content values, extra tuple fields ignored, and no-interruption schedule; no admission, physical resource, byte-record, or all-schedule completion claim.

The exact arithmetic tariffs are kernel-checked in SmallPrice: with a=bits m,b=bits n,p=pw a b=bits(2(a+b+2)), M=max a b, add W=a+b+3(M+1)+4p/C=bits(m+n); sub W=a+b+a+2(M+1)+4p/C=bits(m−n); compare W=a+b+4+4p+(if a=b then 2M else0)/C=2. Wrong-kind costs on arbitrary values for these three are W=h(x)+h(y)+1/C=0; get inside tuple index i: W=2+bits i; outside/wrong-kind W=h(x)+bits i+1; C=0. Both program whole theorems use exact quote pair, not an upper bound. No hidden named assumptions.
