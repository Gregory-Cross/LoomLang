# Fractions on top of signed numbers (ordinary Edition4)
A fraction is a tuple ⟨signed numerator, positive natural denominator⟩ in lowest terms. signed.0(n) means +n (including 0); signed.1(n) means −n, n>0. Thus −2/3 is ⟨signed.1(2),3⟩; zero is exactly ⟨signed.0(0),1⟩.
- fromTwo(signed n,signed d) constructs a fraction, moves a minus on d to n, reduces; option.0(⟨⟩) means d=0, option.1(fraction) means success.
- fracAdd, fracSub, fracMul on two canonical fractions return a canonical fraction; fracDiv returns an option, with option.0 for zero divisor.
- fracCmp returns order.0/1/2 for less/equal/greater.
- wholeRest returns ⟨signed floor,fractional rest⟩ with rest in [0,1). For negative fractions use floor, not truncation: −7/3 gives −3 and 2/3. 
- Use library.json definitions and pool, keeping the signed prefix and correct resolved arities. The notation above is explanatory, not a new syntax or primitive. Supplied program JSON examples add a unary entry and take a pair of arguments (wholeRest takes one fraction); see commands.
- Evaluate 1/2+1/3−5/6 by canonical operations; if a division or construction returns option.0, there is no fraction to consume. Work and construction allowances are separate.
**Must not:** pass zero/negative denominators, unreduced fraction tuples, negative zero or raw out-of-contract signs to operations; do not confuse a refusal, budget stop or tool cap with a mathematical result. The exact reference theorem and source measurements are not a native or host-resource guarantee.
