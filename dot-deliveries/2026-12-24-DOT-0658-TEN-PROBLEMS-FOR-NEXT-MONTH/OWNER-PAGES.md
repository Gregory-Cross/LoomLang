# Owner page 1 of 2 · Five first experiments

I would start with exact certificates for known results rather than build another solver. Choose experiments in which you can see what the answer proves, the actual proof evidence is short, and Loom's own accounting is useful. All are proposals, not newly discovered mathematics. Scores I/C/L/E are subjective 1–3 for mathematical interest / value of rechecking / current-language feasibility / actual source evidence availability (not claim that existing checkers are weaker). All exact theorem claims need a checked source-to-model proof.

| Order | Candidate (score) | What I'd do and could say if successful | What I couldn't say |
|---:|---|---|---|
| 1 | 01 SOS (3/3/3/3) | Recheck a published exact rational SOS decomposition by multiplying and adding polynomial coefficients; start on two linear squares. “This supplied identity certifies nonnegativity, within an exact, accounted check.” | All nonnegative polynomials are SOS, or an improved solver/proof of a new result. Existing methods already verify exact identities. |
| 2 | 02 matching (3/3/3/2) | Matching and vertex cover of equal size on a bipartite graph; record verifies each edge/cover and equality. “Maximum matching for this graph, from two witnesses.” | General matching optimizer, or completeness on nonbipartite inputs. |
| 3 | 03 rational LP (3/3/2/2) | Obtain one exact primal/dual pair from a reproducible published problem, validate feasibility and value. “These two rational witnesses certify this optimum.” | Stronger than QSopt_ex, a general LP solver, or correct if input encoding or inequality direction is not checked. |
| 4 | 05 convex hull (2/3/3/2) | Recheck exact rational barycentric weights for an integer polytope point; start triangle. “Point is in this convex hull with these weights.” | Completeness of all hull membership or a geometric volume claim. |
| 5 | 09 CRT (2/2/3/3) | Sage tutorial's x=11 (residues 2 mod3,1 mod5); verify and range-check; scale to a list of small coprime moduli. “The supplied representative is the unique one in the stated interval.” | Cryptographic application, arbitrary-modulus theorem without coprimality proof, or speed superiority. |

# Owner page 2 of 2 · Next five, and when to stop

| Order | Candidate (score) | What I'd do and could say if successful | What I couldn't say |
|---:|---|---|---|
| 6 | 08 exact rank (3/3/2/2) | Factorization A=UV plus invertible minor. “Rank equals r over this declared field.” | Fast discovery of rank certificate/general matrix problem. |
| 7 | 06 group isomorphism (3/2/3/2) | Verify supplied bijection between two GAP-derived tables. “These groups are isomorphic by this map.” | Nonisomorphism from missing witness or completeness of group libraries. |
| 8 | 10 Hadamard (3/2/3/2) | Start order16, verify exact signed row inner products. “This matrix obeys Hadamard equations.” | Nonexistence at other orders, inequivalence, or novelty. |
| 9 | 04 strongly regular graph (3/3/2/2) | Test adjacency-square certificate on one known graph. “These precise parameters are verified for this graph.” | Classification or existence at parameters not tested. Budget is large; reduce size first. |
| 10 | 07 code dual (3/3/2/2) | Verify binary generator/parity row orthogonality and separately rank certificates if claiming exact dual. “The stated row spaces are orthogonal; exact dual only with rank and dimensions.” | Minimum distance or new code discovery. |

First three pilot choices (SOS, convex hull, CRT) are small deliberately so we can isolate source/price reasoning before moving to deeper certificates. No need to reinvent a known algorithm. The valuable distinction is independently reproducible *checking* against a declared mathematical representation, and the exact logical price of that check.

A 200MB record planning proxy is about 80k ordinary line equivalents; the full 25-vertex matrix multiplication, 128-length code matrix, associativity checks, 42-vertex Ramsey enumeration, large prime proof tree, weight table and triangulation targets should be cut down first. Compiler-hour suggests record writing dominates wall time, but no-record is only a historical trial which omits step evidence: do not use it for a claim requiring independently auditable events. The exact work and construction price is independent of elapsed seconds. Prefer small formal joins and ordinary recorded rechecks before any larger benchmark.
