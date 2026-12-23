# PARTIAL: seven residual premises (six operational, one field-domain)
1. check_dispatch
2. dispatch_finite
3. finite_masks
4. finite_edges
5. finite_walk
6. fields (HasFields q: every graph edge endpoint has actual S,T,P entries at its indexed position)
7. boundedWalk_sound (remaining operational whole-walk implication)

The old localFiniteEdge premise is now proved for typed field lookups; only HasFields remains in its place. BoundedWalk length wrapper and the mathematical prefix invariant are proved; its operational whole-path implication remains open. No unconditional conclusion for malformed inputs, resource failure, refusal, noPath or negative result tags. The seven premises are exactly stated in JoinR2.lean. All claims conditional on explicit source-level Computes, not native or installed compiler execution.

SOURCE: card 0505 binds source and previous 0496/0500 packets. 197 public staged manifest entries independently rehashed. All E3 Lean sources and seven reused prior source files matched previous checked build byte-for-byte. Used verified compiled dependency cache, recompiled bound Helpers, MaskLocal and JoinR1, and checked new files with Lean 4.34.0 core, on Linux by Dot. No source modifications. No new axioms, sorry or native_decide in the successful final proof artifacts.

## 1. Branch and call
LocalEdge.lean doneLit, doneLet, doneBoth, doneSkip build existential-price Computes for actual literal, let, conjunction guard and short-circuit true guard, respectively. chosenBranchValue: when the actual subject computes Boolean c and continuation d, any return of case false→no/true→body equals c&&d. returnedCallValue: given actual Obtains, lookup matching the called definition and plain body, and body's computation, every returned call value equals that body return. These use 0500 computesValueUnique and pinned rule theorems; they do not invert a return into unconditional existence of subject computation. They are general forward-computation/uniqueness tools for the other obligations, not unrestricted inversion.

## 2. Actual finiteEdge
localFiniteComputes uses the six indexed fields Su,Sv,Tu,Tv,Pu,Pv. Actual let nodes get e.u/e.v, then call forward and backward (0500 proved), then four marks compared to 1 in actual source order, and ineq (0496 proved). Output localBool is forward && backward && (not Su || not Tu || not Sv || not Tv || signed inequality). The last test is exactly v+ + u− + w− ≤ u+ + w+ + v−, over Nat. Proof uses actual sites and definition indices; existential exact price, not named formula. localBool_sound converts true to LocalGood using natural cross-add equivalence. localFiniteEdge_fromFields obtains a per-edge Boolean and price, satisfying the old premise without a whole-loop assumption. This proves local composition for fields present (including nonbit natural mask entries as mark=1 semantics); it does not show finite's earlier guard actually ensures field presence. 0500 finiteLoopYes then entails all same-q edges satisfy these local clauses. Parallel edges are separately checked, not collapsed by endpoints.

## 3. BoundedWalk and prefix
WalkInvariant.lean boundedComputes lifts an actual walkBody computation through boundedWalk when length ≤ n−1; boundedTooLong proves original boundedWalk returns false if too long; boundedReturnedLength uses uniqueness: any triple returned by boundedWalk implies length ≤ n−1. Prefix relation connects each valid one-based ID j (j≥1 and G[j−1] exists), requires edge.u=current, appends actual e, moves to e.v and adds both natural parts. prefixSound proves any such prefix represents an actual directed walk and cost exactly a−b. Both mathematical empty and extension cases are proved; not yet a proof that every actual walkBody return follows Prefix. Wrong-kind data remain separate: 0500 showed representative none returns; no exhaustive guard inversion.
The typed q.ids may contain invalid IDs including zero or values above edge count. The actual walk.s009 vertex guard rejects before subtract/get at s014, important because subtraction is truncated: bypassing this guard allows ID0 to alias edge1. A run below demonstrates the fault.

## 4. Remaining wrappers
finite_masks and finite_edges need full inversion of finite's successful return and wrong-kind cases. finite_walk needs terminal tuple/target and cross-add extraction. dispatch_finite and check_dispatch unfolded by inspection only, not kernel proof. All five open, with exact premises retained. Previous Edges.lean handles edge shape for typed edges. No new claims for arbitrary values.

## 5. Join and reader
JoinR2.lean kernel checks conditional_sound_r2, applying conditional_sound_r1 with localFiniteEdge_fromFields. Given six operational premises, HasFields, and actual checkBody computes shortest.0(a,b), the indexed q.path is a valid walk in exactly q.edges, cost a−b, and every other finite directed walk from s to t in q.edges costs at least that. It does not identify any native program result. Field lookup uses exact index e.u−1 and e.v−1 in the same q.S/T/P; HasFields itself is not a 1≤vertex condition, but the mathematical result quantifies over the exact graph and actual walk, and no invented edge is permitted. The missing check/return link must establish source's one-based well-formed endpoint range and field lookup, not assume that zero equals one in the graph.

Independent statement-only reader (root) found no counterexample given actual same-graph indexed walk, S(s), T(t), forward and backward closure and every relevant edge inequality: every competitor lies inside S∩T and inequalities telescope. Flagged endpoint identities/range, exact arrays, empty walk cost zero and separate parallel-edge coverage as required. These are made explicit above. Reader did not check proof internals and did not assert malformed-input soundness.

## 6. Source plants and controls
Run on Linux by Dot, pinned Lean step/runFor, bound 40,000 transitions, W=C=1,000,000, all 9 completed. WalkPlants.lean is actual source translation with four single site changes:
- boundedWalk.s004 literal true: n2, zero loop at s before edge s→t cost2, IDs [2,1], length 2>1. Original option.none, mutant shortest.0(2,0) 5074/297. Falsifies boundedReturnedLength if transplanted to mutant, and exact branch premise.
- walk.s009 literal true: n2, sole edge s→t cost2, ID [0]. Original option.none, mutant shortest.0(2,0) 3615/218. Falsifies the source-to-Prefix invariant's ID validity premise; mathematical prefixSound itself remains true.
- finiteEdge.s009 literal true bypasses forward helper call: n3 direct cost2, corridor costs0+1, S excludes middle. Original truth.0, mutant shortest.0(2,0) 5450/338. Falsifies localFiniteComputes/localGood for the mutated body; demonstrates actual returned-call premise no longer describes changed site.
- finiteEdge.s020 literal true bypasses relevance and inequality: two parallel edges weights 2,1, claim2. Original truth.0, mutant shortest.0(2,0) 3942/243. Falsifies local composition for mutant; no source proof can reuse that exact branch body.
Generic theorem mutations cannot invalidate the logic when hypotheses still hold. These executable plants change the specific caller or branch assumptions, or invalidate actual-program theorem instances, rather than claim a logical theorem false. Individual weakening of every new proof condition NOT RUN; no exhaustive mutation coverage claimed.

## 7. Three cases in the mathematical statement
Two edges s→t weights 1 and 2: if claimed 2 with P(t)−P(s)=2, local inequality on cheaper actual edge requires 2≤1, impossible; choosing cheaper edge and gap1 works. A self-loop of negative weight in S∩T would require 0≤negative, impossible. A zero loop satisfies inequality; the length cap may refuse a valid but unnecessarily long optimal witness. When s=t, empty walk is legitimate and has signed cost zero, hence P(t)−P(s)=0. Other walks have weight≥0 if relevant-edge inequalities hold, including repeats. Actual original run n2, s=t, zero loop, empty IDs returned shortest.0(0,0) paid 3282/199. This is not a completeness theorem.

Reproduction: COMMANDS.md. Shared serialized heavy lock, 8 GiB address-space, 120s per process; no cap hit on final proof/control runs. Failed intermediate elaborations corrected; successful final logs separately identified. No native execution or installed acceptance.
