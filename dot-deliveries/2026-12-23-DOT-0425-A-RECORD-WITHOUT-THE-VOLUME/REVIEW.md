# Independent definition-only reading: RETURN WITH TWO NARROW REPAIRS

SOURCE: read only DEFINITION.md and DEFINITION-FREEZE.sha256. SHA-256 independently matched 6aa6abe5dfd3491080b68109fd67915745c0e0859019261dcc4ebdba45762e64. No trial code, card results, other author outputs, or actual Loom source read. The second freeze row is for FREEZE.md, outside this assignment, and I did not read or verify it. I used independent tiny Python arithmetic/encoding under 1 GiB address-space and 30s cap, exit0. Toy only, not Loom.

## Doubter case 1: a false headline price passes every stated stretch proof

Quote from clause 2: "Publish A,N,L,n, initial/final S,P, exact final public observation, total work/construction, and the leaf list (or a root of the tree below). Commit these before queries".
Quote from clause 1: "The last checkpoint must derive the visible terminal observation."
Clause 3 says to compare every resumed transition record and resulting state, and "Check the endpoint requirements if touched."

INFERENCE: the state/record root commits the run, but the explicit endpoint rule does not compare a published total W/C to a total derived from the admitted initial state and final checkpoint or replay. This is not the already acknowledged limitation about sampling inaccessible prefixes: even replaying ALL stretches does not provide an explicit accept/reject rule for that advertised metadata. Committing the false total before queries prevents changes, but does not make it true.

My toy rule increments x by one for one W, zero C, terminating at x=3. Initial checkpoint x=0,W=10,C=0,done=false. L=2,N=3,n=2, ordinary observation x=3. Every record contains before/after state, index, and (1,0) debit. Strict ASCII canonical JSON, LF on records only; SHA construction exactly clause2. Independent output DOUBT.log:

- A = a69da87db89ba500069926c5f5332d56a274e23e27c82cce29478dba1d886595
- leaf0 (u=0,v=2) = 323441eca93f6eb06cafb97c56e9c45956c9dedea47a926430ee33fb48e9fd42
- leaf1 (u=2,v=3) = 8dd42e5295188435b1a6cec233d1edfc511ecdfc6a92c004371af9f9e9ac00e3
- root = 1f1b380537ef7b64a4cd0be681d4122f5ab7b7872487e7787b3224c663bee518

I queried both stretches and verified each sibling/leaf/root, exact state and prefix. Final state has W=7, observation 3. Honest advertised total [3,0] and dishonest advertised total [8,0] share the same root, step/checkpoint bytes and all leaves. No collision or changed record. The false total is rejected if "check endpoint requirements" implicitly includes price-total replay, but that is not an explicit requirement in this one-page definition.

PROPOSED smallest fix: add to clause 1: "The checkpoint contains the cumulative committed work and construction debits (or uniquely derives them from complete resumable state); the start has the admitted initial cumulative total, each transition updates it according to the reference rule, and the final checkpoint must derive both published totals and the exact terminal observation." Add to clause 3: "On endpoint verification compare the advertised totals and observation to the derivable final values; absence or mismatch fails. A partial replay not reaching the final endpoint does not verify them." Where a root is serving as the commitment identifier rather than a separate immutable header, bind the header in a distinct H('M', A,N,L,n, initial/final S,P, canonical observation, canonical totals, tree root) domain. Binding alone is not validation. Use canonical arbitrary-natural encoding inside observation/totals rather than unnecessarily narrowing natural allowances to uint64.

## Doubter case 2: unequal-length localization has an uncovered boundary case

Quote clause 4: "If N differs first compare committed common-prefix leaves, using equal-length cuts; then compare the first terminal/extra transition."

INFERENCE: need compare the *entire first unmatched stretch* from last equal cut, not only terminal/extra step. Take L=4, target6. Honest x path 0,1,2,3,4,5,6 (N=6); defective x path 0,1,2,3,4,4,4,5,6 (N=8). Both paid 1W/step; first leaf [0,4] exactly same, second spans [4,6] vs [4,8], first differing record at step5 (before honest terminal transition6). Toy digest computation independently confirms common first leaf and different roots. Merely comparing terminal/extra transition at 6/7 would fail to localize earliest erroneous record. This is ambiguous, not a claim the later "Replay that stretch from the shared prior checkpoint" could never be read correctly. Different-length Merkle trees may have different padding depths; equal full-prefix leaves can be compared by authenticated proofs rather than comparing unequal root subtrees directly.

PROPOSED replace sentence: "If N differs, authenticate equal full-cut leaves in order (or aligned common tree subranges), then replay both first unequal or unequal-length stretches starting at the earliest previous authenticated shared checkpoint and prefix. Replay through the shorter terminal, compare every overlapping step including earlier steps in its last partial stretch, then examine any extra transition. If no shared checkpoint can be established, continue backward or report unresolved. Never jump directly to the terminal difference." If an in-stretch terminal status is wrong, continue until its first incorrect transition rather than synthesizing a pseudo-state beyond terminal.

## Secondary clarification and overall judgment

Clause 2 says "Integers used as pieces are unsigned eight-byte big-endian." This bounds N, L, indices and piece lengths to <2^64. Explicitly say such overflows refuse framing rather than modulo-wrap or silently truncate; the same limit must apply to tree padding indices. Endpoints and declared n should be checked against n=max(1,ceil(N/L)), per clause1's empty-run rule. Clause1 agrees resolved programme but A hashes exact start, edition, schedule, observer, L; ensure the full resolved programme and canonical transition/checkpoint schema are contained in exact start/edition binding (or bind their digests explicitly), not only a printed name.

PASS on the core domain-separated fixed-length hash construction and concrete leaf checking as an authenticated consistency scheme, subject to exact canonical schema and reference successor. RETURN for the two explicit verification/localization clauses above. The proof scheme does not claim whole-run correctness from one interior check; that limitation is already clearly stated and I did not treat it as a new fault. I checked a fully honest toy trace with dishonest metadata, not a hash attack. No assertion about actual Loom state serializability or engineering implementation.
