import pathlib,json
D=pathlib.Path(__file__).resolve().parents[1]/'delivery/examples'
pages={
'01-add-and-budget':'''# Addition and its budget
A returned natural is x+2 for a natural input. A stop is no number, not zero.
It does not prove a compiler or the behavior on other shapes.

Read main: local x, literal 2, then add. Entry and the two reads cost
(1,0) each. For x=3 both operands have two bits, and 5 has three.
The add costs (29,3), giving total (32,3).

Try the second file: the same x=3, W=31 instead of 32.
The three earlier charges stand, but work cannot buy the addition.
It stops at (3,0), with no returned sum.

Edit practice data from 3 to 4: the mathematical result would be 6.
Under the exact old grant the wider operand may make it stop;
give more W and C to see the result. Predict before running.
''',
'02-larger-number':'''# Choose the larger
For natural x the answer is max(x,6). It does not sort a list or certify
anything about other value kinds.

The compare yields an order case. Only order.0 (less) chooses the
literal 6; the other branch reads x. The branch selection is not another
paid arithmetic operation. The unchosen body does not run.

Input 2 gives 6; input 9 gives 9. Try changing 2 to 6.
The result remains 6, but an equal-width comparison has a different price.
This is why the actual paid pair matters even when the answer agrees.
''',
'03-recursive-sum':'''# Recursive sum
For natural n this returns 1+2+...+n if it finishes; n=0 gives 0.
It isn't a proof of termination for arbitrary recursive Loom definitions.

main calls sum(n). The zero branch is the base; otherwise the program
forms n−1, calls sum again, obtains that answer and adds n.
The pending additions still have to finish; this is not a tail jump.

For n=3 the returns unwind 0,1,3,6. Entry plus calls and actual reached
events pay separately. Change the 3 to 2: expect 3 if it finishes.
Larger n may exhaust the allowances or host bounds.
''',
'04-tuple-sum':'''# Walk a tuple
A returned natural is the total of the ordered fields, when all fields
are naturals. It does not check that an arbitrary input is a tuple of numbers.

The data array is an admitted tuple, not a constructed result.
walk(t,i) compares i with length(t); at the end returns 0.
Otherwise get selects position i (zero-based), recursively walks i+1,
and adds the two values. Equal values at different positions count twice.

The empty tuple gives 0 and [2,5,2] gives 9. Change the middle 5 to 4:
the intended result is 8 if the grant suffices. Repeated 2s still count.
''',
'05-first-rule':'''# First matching rule
For option.1(v) the answer is v; for any other offered value this exact
program returns 0. It is a rule demonstration, not a validator that every
other input is malformed.

main calls pick. The first rule matches the constructor option.1 and
binds its payload. The second rule matches anything and returns zero.
In the file, case is the declared choice name, number is its alternative,
payload is the nested value. Empty array means the empty tuple.

The first input contains 7; the second is option.0(empty).
Change payload 7 to 8 in a practice copy: the expected result is 8.
Changing the first rule's match would be a different program, not an input edit.
''',
'06-double-witness':'''# Check a double
truth.1(empty) says that the supplied natural pair [n,q] obeys n=2q.
truth.0 rejects that q; it does not prove n is odd. A stop decides neither.
Only the stated two-natural input shape has this interpretation.

Two lets obtain n and q by position. Add q to q, then compare with n.
Only equality returns truth.1. The shelf shows both accepting [6,3]
and rejecting [6,2]. No search for a better q takes place.

Change the first number 6 to 5 in the first input, keeping q=3:
2q=6 is not 5. Expect truth.0, not a positive claim just because 5≤6.
This corrects the misleading weaker-check exercise trap.
''',
'07-total-witness':'''# Check a total
truth.1(empty) confirms the claimed total of the supplied tuple of naturals.
truth.0 rejects the supplied total; a stop has no verdict.
This is checking a certificate, not finding a new formula.

Data has shape [tuple,claimed_total]. The program uses two lets, then
the position-by-position walk of example 04, comparing its result to
the claimed total. Empty suffix contributes zero. Adding the first
field to the exact remainder proves the full sum by induction.

For [[2,5,2],9] it accepts; for [[2,5,2],8] it rejects.
Change the middle field to 4 while retaining claim 9: now the sum is 8.
The checker should reject if it completes, not repair your claim.
''',
'08-prime-proof-tree':'''# Prime proof tree
prime.0(empty) establishes that the named integer n is prime for this
accepted certificate. truth.0 means this witness failed; it does not
establish composite. Nothing here generates a certificate.

This input is a tree: n=7, proposed generator g=3, and complete factorization
7−1=2·3. A row q,k,t supplies the prime q, multiplicity k and a residue
t=g^((n−1)/q) mod n. Each q has its own recursive proof.
The leaf is prime 2. For 7, 3^6≡1, 3^3≡6, 3^2≡2 modulo 7.
The stored t is the exponent (3 and 2), not the resulting residue.
For 3, g=2 and the single q=2 has exponent 1.
Each tested proper factor of n−1 fails to give order 1; hence the order
of g is n−1. All nonzero residues are units, so n is prime.

Input 2 changes the first exponent t from 3 to 2; its witness is invalid.
The accept in input 1 and reject in input 2 are about the exact n and tree.
Try changing n from 7 to 8 without repairing the tree: expect rejection.
The answer does not assert a primality oracle for all inputs.
''',
'09-shortest-walk':'''# Shortest walk
shortest.0(⟨a,b⟩) means the minimum directed walk cost is a−b;
the driver checks that this equals the question's distance.
A rejected witness does not show the claimed shortest distance false.
A stop or a different returned distance does not show the claim.

Vertices and edge IDs here start at 1. Each edge [u,v,w] has signed cost.
S and T mark sets closed forward from s and backwards from t; their
intersection contains every s→t walk. Potentials P on the relevant set
give P[v]−P[u]≤cost(u,v). Sum along a walk to get a lower bound.
The supplied edge path must attain the same difference.

Here only the edge 1→2 has cost 2. P=[0,2], path=[1], so distance is 2.
The false input uses potential [0,3] and claims 3; the inequality fails.
Edit only the question's distance from 2 to 3: the graph and witness
still establish 2. The driver must show UNKNOWN for the changed claim,
not SHOWN from an unrelated good proof. It never finds a path.
''',
'10-pell-least-solution':'''# Least Pell solution
pell.0(empty) proves the stated least positive integral solution x,y
of x²−d y²=1 (nonsquare integer d≥2). A rejection doesn't prove no solution.

The certificate gives a0=floor(sqrt(d)) and a full continued-fraction
period, rows (m,denominator,a) of the complete quotient recurrence.
It checks the period and the first norm-one convergent; odd period uses
the next repetition. This is a least-solution claim, not just substitution.

For d=2 the period has one row [1,1,2]. The first +1 solution is (3,2)
since 9−8=1 and y=1 gives no integer x. (17,12) also solves the equation:
289−288=1. It is not least, hence the second certificate is rejected.
Change x=3 to 4 in a copy, keeping y=2: 16−8≠1, reject if it completes.
''',
'11-planar-triangle':'''# Planar triangle
planar.0(empty) proves the stated undirected graph admits a plane drawing.
A rejected rotation or an allowance stop proves neither nonplanarity nor planarity.

The graph has vertices 0,1,2 and edges [0,1], [1,2], [2,0].
Dart IDs 2e and 2e+1 give the two directions of edge e.
The rotations list their cyclic order at each vertex; darts rows bind
each dart's vertex, local position, face, face position and reversal.
Faces list all closed boundary walks, including the outside face.
The forest records a component root, depth and parent edge per vertex.
The two triangle face walks [0,2,4] and [1,5,3] give V−E+F=3−3+2=2.
Connected components are checked separately, not assumed connected.

Input 2 omits a dart from a face. It must reject; the graph is still planar.
Try changing the first face's last 4 to 5: the two faces repeat a dart
and omit another. No accepted plane certificate should result.
''',
'12-irreducible-polynomial':'''# Polynomial irreducibility
answer.1(empty) or answer.2(empty) proves the supplied monic integer
polynomial is irreducible over the rationals by the stated method.
A rejected certificate need not mean it factors. No factor search here.

Coefficients are in increasing degree order. For [2,0,1], x²+2,
Eisenstein's test at prime 2 and shift 0 succeeds: all but the leading
coefficient are divisible by 2; the constant is not divisible by 4.

The corrected second polynomial is G=1−7x²+3x³+x⁴.
Modulo 2, (x+1)(x³+x+1) has irreducible degrees 1,3.
Modulo 3, (x²+1)² has degrees 2,2. A proper factor of a monic quartic can
be chosen of degree 1 or 2; no such degree is possible in both rows.
The program checks each factor and product, not just their degrees.
This is the genuine two-prime example; the earlier 1+5x²+3x³+x⁴
has a single-prime proof modulo 7, so is not the example claimed here.

Change constant 2 to 4 in the first input: Eisenstein at 2 fails
because 4 divides the constant. The polynomial need not factor.
''',
'13-code-distance':'''# Binary code distance
code.0(empty) proves that the span of the supplied binary generator table
has minimum distance exactly the supplied d. It does not certify dimension.
A rejected witness or stop gives no distance verdict.

G=[[1,1,1]] generates two words, 000 and 111. The minimum weight among
nonzero words is 3; binary linear-code distances are weights of differences.
witness contains generator coefficients [1] and resulting word [1,1,1].
lower is the complete table of all XOR combinations in coefficient order.
The checker compares each, skipping zero for minimum distance, and
also checks that the claimed distance is attained by the witness.
This is the plain exhaustive arm, not the stronger syndrome bound
whose separate proof needs additional conditions.

Input 2 claims d=4 with the same witness; weight 3 contradicts it.
A changed G bit would require updated witness and enumeration. Try
changing the first G bit to 0 while keeping the old certificate: reject.
'''}
for name,body in pages.items():
 d=D/name
 ans=json.loads((d/'answers.json').read_text())
 body+='\nFrozen examples (answer, paid [W,C]):\n'
 for a in ans:
  body+=f"- [{a['input']}]({a['input']}): `{json.dumps(a['ending'],ensure_ascii=False,separators=(',',':'))}`, {a['paid']}.\n"
 body+='\nRun from root: `python -B examples/run.py '+name+' --evaluator /path/to/evaluator`.\nSee [shelf](../README.md) for edited input, image SHA and limits.\n'
 assert len(body.splitlines())<=40,(name,len(body.splitlines()))
 (d/'README.md').write_text(body)
