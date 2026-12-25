# The finite obstruction to Gale's comparison

**INFERENCE — independent mathematical reduction.** Let beta>0 be
the proposed squared ball ratio, e.g. beta=(3+√3)/6 in
dimension 3, and k=n+1. For a finite set of integer points
x_i in Z^n, write z_ij=∑_r (x_ir−x_jr)^2. These are nonnegative
integers. Supply an integer D>0 with z_ij≤D for every pair.
D may be the exact squared diameter (take the maximum), but
an upper bound suffices for this direction.

Put an undirected edge ij exactly when z_ij>beta·D. Here beta
is the squared ratio, not the ratio itself. A partition into k
pieces of diameter at most sqrt(beta)·diam(X) necessarily places
the endpoints of each edge in distinct pieces: same-piece pairs
would have z_ij≤beta·diam(X)^2≤beta D. Thus a proof that the
strict-distance graph has no proper k-colouring is a finite
obstruction. Even a cover by k small pieces, possibly overlapping,
would be impossible: select one containing piece for each point,
giving a definite colour and producing the same contradiction.
Conversely a proper colouring gives k fibres; every same-colour
pair is a nonedge and has z_ij≤beta D. Empty fibres are allowed.
When D is the actual squared diameter, this equivalence is exact
for the finite set. If D is only an upper bound, the obstruction
direction remains sound; the converse then promises cap sqrt(beta D)
rather than the possibly smaller actual-relative cap.

For n=3 the comparison is exact whole-number arithmetic. Because
D>0 and sqrt(3)>0, the strict inequality
6z>(3+sqrt(3))D is equivalent to

    6z > 3D    AND    (6z−3D)^2 > 3D^2.

The sign guard is indispensable to square without accepting the
negative branch. Therefore same-colour allowable squared distance
is exactly the complementary nonstrict test:
 
    6z ≤ 3D    OR     (6z−3D)^2 ≤ 3D^2.

With truncated natural subtraction this is precisely equivalent to

    2z ≤ D     OR     3(2z−D)^2 ≤ D^2.

For the radius-one ball D=4, this reduces to
z≤2 or [z≥2 and 3(z−2)^2≤4]. For any squared radius R2,
D=4R2 gives z≤2R2 or [z≥2R2 and 3(z−2R2)^2≤4R2²].
An equality is allowed within a part; edges must use strict >.
The whole-number test is homogeneous under common positive scaling
of D and z, so use a common positive denominator to reduce rational
coordinates to integer coordinates and scale squared quantities
by its square. In the more general rational squared-ratio case
a/b with b>0, the edge is simply aD<bz.

**What the witness must contain.** Coordinates (and dimension),
a checked diameter bound D, a graph whose required edges each
satisfy the strict arithmetic test, and a checkable mathematical
proof that this graph cannot be k-coloured. The graph may omit
some actual strict-distance edges: noncolourability of a
verified subgraph is already sufficient. Exact equality edges
must not be included. No particular coordinate list, colouring
proof or published construction is investigated here.

**Join to the ball theorem.** If the ball can be cut into k
parts of diameter ratio at most sqrt(beta), such a finite
obstruction refutes the proposed comparison. We do not need
a lower bound on the optimal ball ratio. Even if the ball can
be cut into smaller parts, the obstruction still contradicts
Gale's comparison. The finite implication and comparison
arithmetic are kernel-checked below. An actual "Gale is false"
claim needs the independent geometric ball upper bound and
the actual finite point set/noncolourability premise. This
component proves neither premise and does not search for
a configuration. In particular a theorem only about integer
or rational points of a ball is not automatically a real
ball upper bound; density/closure or a separately proved real
partition is still owed by that premise.
