# 09 shortest walk — kernel PASS, R2

**SOURCE:** base `reference/lean/E3-shelf/Shelf/Walk/Encoding.lean` already proves `graphEncoding`: given valid graph/vertices, reachability and no relevant negative closed walk, construct an encoded typed input accepted at some exact price. `GraphMath.lean` proves `potentialsExist` via the shortest lengths of simple representatives; `FiniteSound.lean` proves `shelfShortestRun` for actual `Runs`. `Trichotomy.lean` proves the exclusivity/existence of three differently tagged source-level kinds of positive evidence. The public user page poses a finite-distance question.

**New proof** `Complete09Math674.lean` strengthens the premise and result to the actual question. Let typed graph G have n≥1 vertices and valid numbering, s,t valid; the source predicate `G.all (Edges.Edge.good n) = true` includes canonical signed edge values. Take any integer d for which an s→t walk of cost d exists and every other such walk costs at least d. 

`LoomE3.ShortestExist.trueFinite674` constructs a typed q identical in graph, n, s,t, with q.S, q.T, q.P of length n, at most n−1 q.ids, and some exact price p satisfying:

`Returns ShortestShelf.program q.encode (finiteResult d.toNat (-d).toNat) p`.

This is not an abstract graph algorithm: `ShortestShelf.program` and `Input.encode` are the exact pinned E3 source semantics; `Returns` unfolds to `Behaves` in `reference/lean/E3/LoomE3/Refused.lean`, an actual unmarked `Runs` statement. For all grants k, there is one outcome o, and if p≤k then o returns exactly that canonical pair and its paid trace total is p. The insufficient-grant case has its distinct cut condition in the existing definition. No marked schedule or external admission guarantee is added here.

The proof copies the bound `graphEncoding` construction into `graphEncodingSized674`, adding explicit shape and canonicality conclusions. It derives the no-negative-closed-walk premise by contradiction using `unboundedMath`, since a relevant negative cycle would give a walk below d. It uses the existing actual soundness theorem on the produced return at price p to show equality of the returned signed difference to d, then the canonical pair condition forces both natural components. Therefore there is no mismatch between proving an unspecified finite optimum and proving the claimed numerical result.

**INFERENCE (paper size):** the detailed constructor and digit-length bound are in SURVEY.md. The new kernel theorem proves the array lengths and path-length upper bound, not the digit-width formula. Both 1-based IDs and signed canonical encoding follow from the actual acceptance construction.

**SOURCE (draft only):** the card-listed `cloud-deliveries/2026-12-24-three-for-math/patches/x-allowance-of-09.patch` has a distinct numerical `WalkAllowance.enough` theorem for bounded well-formed certificate inputs. In that draft, if every natural component is ≤M, M≥n, and p0 is the number of named path edges, put B=bits(max(6,m,(p0+3)M)), K=9m+3n+2p0+10. Its stated sufficient pair is (K(25B+18bits(4B+4)+55),K(2B+6)). The staged Lean patch source was inspected and bound, but its entire numerical proof dependency closure was **NOT RUN** here, and no joined numerical theorem is claimed. The actual checked existential exact-price result above is the allowance result of this card.

**Kernel evidence:** final R2, `09-LEAN-R2.log`. Both audited results depend only on propext, Classical.choice, Quot.sound. R1's array-length inference failure is preserved in its log; no result or proof was claimed from it. All source dependencies (except exact byte-matched cached core) compiled fresh, including existing graph trichotomy. No Lean sorry or new axiom in delivered source; no native execution/installation.

**Not asserted:** the public JSON adapter's admission or resource limits, a numerical uniform grant theorem freshly compiled here, all inputs irrespective of their typing, negative/no-path adapter extensions, or independent proof review.
