# Standalone join-only independent review (0501)

Only JOIN.md was read for this round, SHA-256 `c5b2dda4542a02138a13476842e397b44cdc2903a38e9c240ceb2ece7dcfef0f`. No implementation, Lean source, proof bodies, or results were consulted.

**PASS with a minor clarification** of the standalone conditional statement. The previously identified missing output-binding premise is now explicit.

For d=2, a0=1, mode=0, the one-row period (M,Z,A)=(1,1,2) meets all checks: 1≤1, Z,A>0, M+m=1=az, d=1+1, and 2≤2<3. Applying the prior coefficient 1 to the initialized convergent pairs gives (p,q)=(1,1) at the sole row. Since L=1 is odd, the explicit pair equality requires x=2p²+1=3 and y=2pq=2. The alternative positive-norm pair (17,12) therefore fails *both* coordinate checks; the previous counterexample to a hypothetical unbound pair does not meet the new statement's hypotheses.

Other discriminators:

- Wrong mode 1 or 2: violates entry mode=0, and the residual semantic assumption guarantees modes 1 and 2 cannot produce the restricted raw pell.0(empty) return. Other natural modes similarly fail mode=0.
- Empty rows: violates L>0.
- Two repeated d=2 rows: although both satisfy the local period equations, first row Z=1 violates non-final Z>1.
- d=3,a0=1, prematurely stopping after (1,2,1): violates exact final tuple (1,1,2).
- d=3,a0=1, skipping the actual first row and supplying (1,1,2): violates d=M²+zZ, since 3≠1+1.
- A negative row field is outside the natural field domain, a zero Z or A violates positivity, and square d violates the strict floor bound.

The conclusion of x,y positive and coordinatewise least is conditional on the prior cited 0495 minimality and exact semantic assumptions. The paper gives no arbitrary allowance, truncated execution or negative-mode conclusion. Its premises are explicitly about faithful tests, arithmetic and operand/graph selection, rather than proof that executable semantics establish these premises.

Minor clarification: explicitly write the convergent update formulas and the parity-toggle initial value 0 if the intended bridge uses an actual odd-bit state. Current sentence “toggle odd from 0 to 1 or vice versa” does not itself specify the initial bit; pair checks stated directly by L parity make the standalone mathematical proposition unambiguous. The actual graph-to-statement correspondence must still establish that its branch bit starts at zero and is toggled once per each validated row. This is an interface clarification, not a new mathematical counterexample.
