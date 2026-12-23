# PARTIAL — actual finite-edge loop joined; seven hypotheses remain
SOURCE: card 0500 binds the E3 source and card 0496 packet. 181 staged public manifest hashes independently checked. Source files of E3 and the three reused 0496 Lean files are byte-identical to the previous local checked build. Reused its compiled Lean dependencies, compiled the bound Join again and added only new source. Run on Linux by Dot, Lean 4.34.0 core, no Linux source edits, no native run. No extra axioms or sorry in successful proof artifacts.

**New verified results.** Actual edgesFinite loop computes conjunction of individual finiteEdge Booleans for the same q, including price and first bad case, conditional on the local finiteEdge return computation. The three old global edgesFinite obligations reduce to a single local computation-and-soundness obligation. Also proved actual forward/backward computations for natural mask entries at both indexed positions, eq returns none on wrong-kind compare result, and generic outside-choice guard cannot compute yes. The join remains conditional: no proof of all malformed inputs, actual finiteEdge body, boundedWalk, full check and finite wrappers, or nonfinite result tags.

## Order of obligations (SOURCE/INFERENCE)
1. edgesFinite_forward/backward/ineq: one Loop induction over exact graph list, then local finiteEdge return theorem; **global loop discharged conditional on local computation**.
2. boundedWalk_sound: walk tail-call invariant with vertex, edge IDs and two sums; boundedWalk wrapper checks length. Must show bad ID/adjacency or malformed entry cannot lead to accepted triple. OPEN.
3. dispatch_finite: unfold selector-0 dispatch into finite; actual return inversion OPEN.
4. check_dispatch: unfold check's guards, use Edges.edgesValid and wrong-kind controls; actual implication OPEN.
5. finite_masks and finite_edges: unfold finite's ordered guard branches; wrong-kind guard needs exact semantics, not simply Boolean false. OPEN.
6. finite_walk: finite's endpoint and cross-add checks and boundedWalk return; OPEN.
No claims that numerical prices of open helpers were proved.

## New proofs (Lean kernel)
FiniteLoop.lean:
- loopEnv and localEnv refer to q.G at zero-based cursor j, the same masks and potential tuple, no reordering, no deduplication. check_computesF directly obtains q.G[j] by actual get then calls index 10 finiteEdge.
- turn_computesF uses pinned passes_caseOf twice and passes_call to advance i by 1 after local true. last_computesF returns false at first local false or true at end; its final answer is q.G.all good. finiteLoopComputes uses pinned Loop.loop and upTo to sum exact prices of successful turns and last turn.
- computesValueUnique uses two Computes hypotheses at common allowance p+q and empty continuation, Ends and ends_iff to force identical returned values. finiteLoopYes uses this, so actual edgesFinite yes entails q.G.all good=true and hence good e=true for each e∈q.G.
- MaskLocal.lean: forward_computes, backward_computes derive markedForward(x,y)=(! (x==1)) || (y==1), with hget at exact u−1,v−1; backward passes swapped endpoint order. Exact debit witness exists but not separately named. eq_wrong_returns_none uses primEvent wrong-kind result, then actual caseOf outside return. outside_guard_never_yes uses Computes uniqueness: if analyse selects ret none, truth.1 cannot be computed. These are lemmas, not full proof of arbitrary malformed input.
- JoinR1.lean: conditional_sound_r1 invokes original conditional_sound, supplies the three whole-loop obligations via finiteLoopYes and localFiniteEdge. Same graph q.edges is the map of q.G, with signed weight a−b. List.mem_map transfers each edge's local clauses; parallel edges retain weights independently. No unproved theorem is declared as axiom.

Remaining named hypotheses: check_dispatch, dispatch_finite, finite_masks, finite_edges, finite_walk, localFiniteEdge, boundedWalk_sound. Each exact statement in JoinR1.lean. The single localFiniteEdge obligation requires existence of a Boolean and price computation on every q.G edge and true implies LocalGood: closure and potential inequality. It includes the unproved local finiteEdge composition; forward/backward sublemmas do not alone settle it. Hence reduction from nine to seven named premises is progress in proof decomposition, not an unconditional seven-function proof.

Independent reader examined the final statement alone and flagged that aggregate yes must entail *each* finiteEdge true; otherwise a cheaper parallel edge could be ignored, with no contradiction in the paraphrase. This is an actual necessary link, not a counterexample to source. The exact Lean proof now points to finiteLoopYes, uses q.G.all good, and transfers via same-q List.mem_map. Thus the flagged loophole is excluded under localFiniteEdge assumption. Reader report included verbatim.

## Wrong-form and planted controls
SOURCE: pinned Run.analyse returns ret none on a mismatched choice or noncase subject; Price.primEvent on wrong-kind compare returns none. None is not truth.0 and neither is shortest.0.
Run on Linux by Dot: actual runFor with max 40,000 transitions and grant 1,000,000 each axis. Nine new concrete cases finished: canonical baseline shortest.0(2,0) paid3678/222; short mask truth.0; mask containing none option.none; natural instead of signed potential option.none; invalid path ID none option.none; ID zero option.none; non-tuple input option.none; empty tuple truth.0; empty path with distinct endpoints truth.0. No incorrect acceptance in these eight probes. Does not prove arbitrary malformed input cannot yield shortest.0; general per-guard and return-inversion gap remains.

Replayed all 10 input/control runs of bound0496 Plants.lean using same Lean semantics. Three actual source-site mutations each accept false:
- finiteEdge.s056→true accepts expensive parallel edge; violates localFiniteEdge's inequality.
- forward.s000→true accepts despite a cheaper hidden corridor; violates forward_computes and localFiniteEdge closure.
- finite.s125→true accepts empty walk at wrong target; violates finite_walk endpoint premise.
They falsify required return obligations, not the conditional mathematical theorem. Kernel source mutations of the new local proofs NOT RUN; they are actual executable counterexamples to the corresponding obligations.
19 concrete runs all completed, none hit limit. No structural or native proof of all malformed inputs. No changes to existing source files.
