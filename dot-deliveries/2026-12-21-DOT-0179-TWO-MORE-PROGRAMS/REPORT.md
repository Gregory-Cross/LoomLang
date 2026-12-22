# PARTIAL — two paper Loom programs, bounded author evidence

**Delivery status:** PARTIAL at owner direction; the bounded desk checks below are unchanged, and installed/native replay remains unperformed.

**INFERENCE · Verdict.** The spanning-tree program returns **3, 16 and 125** for K3, K4 and K5, **4** on a four-cycle and **0** on a triangle with an isolated vertex. The graph-name program agrees with an independent relabelling oracle on **64/64** labelled four-vertex graphs, giving **11** classes. The four main documents meet their exact paired grants; one-short work or construction stops at the same identified final event for each program. Both value mutants have the wrong answer **at the same debit** as their controls. Maximum modeled open depth is **16** on K5 and **8** on the four-vertex name census. No installed Loom compiler/evaluator run, native frame measurement, acceptance or implementation defect is asserted.

| Program document | Natural return | Paid steps | W | C | Charged formations | Formed misses | Max open frames | Complete candidates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Tree K3](programs/TREE-K3.json) | 3 | 853 | 4,392 | 313 | 162 | 12 | 9 | 3 |
| [Tree K4](programs/TREE-K4.json) | 16 | 9,055 | 46,095 | 3,212 | 1,566 | 66 | 12 | 20 |
| [Name P3](programs/CANON-P3.json) | 11 | 3,109 | 17,435 | 1,163 | 583 | 28 | 7 | 6 |
| [Name P4](programs/CANON-P4.json) | 77 | 22,516 | 130,575 | 8,857 | 4,132 | 124 | 8 | 24 |
| [Tree K5, additional check](controls/TREE-K5.json) | 125 | 135,497 | 687,329 | 46,359 | 22,101 | 506 | 16 | 210 |
| [Tree C4, additional check](controls/TREE-C4.json) | 4 | 2,055 | 10,898 | 773 | 381 | 26 | 10 | 4 |
| [Tree triangle plus isolate, additional check](controls/TREE-TRIANGLE-PLUS-ISOLATE.json) | 0 | 691 | 3,803 | 260 | 137 | 12 | 9 | 1 |

**INFERENCE · Terms.** W and C in this table are both the exact supplied grants and the settled debits; each listed return has (0,0) remaining. A **paid step** is a successful event Commit, not a unit of work. A **charged formation** is a successful Tuple, Case, Compare, Add or Length formation (including interning hits). A **formed miss** is a new entry in the model's shared value index at that Commit, including constructed naturals and comparison cases, not a claim of physical allocation. A read, field selected by Get, or structural case/let does not form a new value. [RESULTS.json](RESULTS.json) retains operation histograms, both debits, exact sample, stop, maximum by definition, activations, tail reuses, and candidate digest.

## Inputs, profile and replay boundary

**SOURCE.** The public inputs were individually acquired at the exact listed commits (not a full clone). All 18 sealed public files were verified by SHA-256 on the owner-side read-only check and again as exact GitHub blob bytes in the cloud. [INPUT_BINDINGS.json](INPUT_BINDINGS.json) lists only public files and their commits. Base: LoomLang d968c41c08ddcfb0baa74b6c0176d9daa8569baa. Prior author packet: 2f231d114453609f0f71c589f43c5268dee2fafa, especially its PROFILE, REPORT, Pack serializer and paper meter.

**SOURCE / PROPOSED.** The profile is the uninstalled paper A3b combination of PROGRAM-INPUT.md:111–123's A3a rows with the structural case selection of :127–133 and ANALYSIS.md:7–27. [PROFILE.md](PROFILE.md) binds its use here. [pack_sites.py](pack_sites.py) is 0176's resolved-site serializer plus one Length syntax clause. [paper_meter.py](paper_meter.py) reuses 0176's author billing, first-stop/trace, validation, value index and tail-frame logic. We added Length to that *meter subset* with LENGTH.md:27–38's header-known tuple invoice and set the new finite caps. The inherited spelling and tree convention remain narrower than the full document grammar (no shared written child sites, no guarded/ruled heads). These fixtures have distinct written sites. We ran adapted author tools in the delivery, not compiler code or native runners. SUB.md was verified as an input but its operation is unused; both programs scan forward.

**SOURCE.** PROGRAM-INPUT.md:113, TUPLE.md:13–21 and LENGTH.md:38–46 separate the exact invoice from sharing. LET.md:3–13 makes forwarding structural. CALL.md:25–33 and PROGRAM-INPUT.md:115 require a distinct preceding supplying Commit per written argument, including distinct visits to the same reference. ANALYSIS.md:11–23 distinguishes a matching arm, same-choice else, and outside-choice bare none. LINKED-EXACT.md:3–8 fixes selected debit versus no selected Commit. Neither the evidence digest nor the debit establishes native private streams or backend behavior.

**BOUND.** The maker supplies well-formed small inputs. The tree carrier is (n,edges), with an ordered tuple of unordered simple edges on vertices 0…n−1, n in {3,4,5}. The name carrier is a symmetric zero-diagonal 0/1 square adjacency tuple for n in {3,4}. The offered data may use pooled tuples. No candidate edge sets, relabelling list, union labels or expected outputs are supplied as literals. The programs form and explore their candidates. Malformed graph validation, signed naturals, separate acceptance review and production execution are **NOT RUN**. Each profile identifier binds a paper model and distinguishes it from an installed binary.

## Spanning-tree program

**INFERENCE · Enumeration.** [build_programs.py](build_programs.py) supplies readable definitions and resolved occurrences. The program obtains the edge count by Length on the input tuple. *choices* scans an increasing index and picks or skips each edge, calling *score* as soon as n−1 are selected. A successful selection spells one set of distinct indices. Any n−1 set reaches its unique terminal choice at its largest index; each other branch stops when the scan hits the edge count. Hence every such set is tested once. The author replay checks the actual candidate inventory.

**INFERENCE · Cycle test.** *accept* traverses a selected set with an immutable history of root links. At any prefix roots denote components of previously accepted edges. An edge with equal roots closes a cycle, so this candidate is rejected. Two distinct roots merge exactly those components by adding one link. A demoted root is never assigned a second link; following the history cannot cycle. Success on n−1 accepted edges yields one component. Rejected candidates contribute 0, accepted candidates 1, and Loom Add sums them. A resource refusal is not a returned zero.

**INFERENCE · Independent answer.** [independent_graphs.py](independent_graphs.py) computes the Laplacian cofactor by a signed permutation expansion, sharing no component-search or subset-construction code with the fixture. For the matrix-tree identity, remove one row of the oriented incidence matrix. Its product with its transpose is the Laplacian minor. Among its square submatrices from n−1 edges, a tree has determinant ±1 by stripping leaves; a cycle or disconnected choice has rank deficiency. Squared minors therefore sum to the tree count. The cofactor and independently checked status of each candidate agree on all five healthy examples. On the cycle, any one of four edges can be dropped; the disconnected example's sole size-three candidate is the triangle.

**INFERENCE · Frame bound.** At most m+1 *choices* frames can be open with m edges: the scan index grows, and both operands of its Add are non-tail. Add one main frame plus at most one each of *score*, *accept*, *rootof* and *lookup*: **m+6**. The last three have bounded direct self-tail loops. A tail call to a different definition does not reuse a frame. This bound is attained at m=3,6,10 in the complete-graph runs.

## Graph canonical-name program

**INFERENCE · Encoding.** For an order of vertices read the row-major upper triangle, appending a digit by doubling the accumulator and adding the bit, starting at 1. Diagonals are fixed zero and lower-triangle entries are repeats of earlier upper entries. Thus the first differing position in the full ordered adjacency stream is the first differing upper entry. The least sentinel-coded value is the least full word. Length distinguishes the supported sizes (8–15 vs 64–127). Do not extend it to the n=0/n=1 collision without an extra dimension label.

**INFERENCE · Exact enumeration and equivalence.** *perm* builds a trail of distinct vertices, tries each unused next vertex, and calls *rowcode* on a full trail. Prepending reverses selection order but preserves the set of all permutations. *rowcode* scans increasing row/column indices and *nth* walks the held trail. Equal names at fixed n give equal matrices under the two minimizing orders, whose composition is an isomorphism. Conversely an isomorphism transports vertex orderings and leaves the set of matrices, and hence its minimum, unchanged.

**INFERENCE · Independent answer.** The independent code builds the components of the finite labelled graph space under adjacent transpositions rather than generating the fixture's permutation tree. Adjacent transpositions generate every ordering, so each component is an entire isomorphism class. For n=4, all 64 program returns match the least independently written edge word of the appropriate component. Each 24-permutation census run visits each of its permutations once, and all **1,536** candidate codes agree with directly relabelled edge words. The n=4 component sizes sum to 64:

| Name | 64 | 65 | 67 | 71 | 75 | 76 | 77 | 79 | 94 | 95 | 127 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Labelled graphs | 1 | 6 | 12 | 4 | 4 | 3 | 12 | 12 | 3 | 6 | 1 |

**INFERENCE.** [INDEPENDENT.json](INDEPENDENT.json) gives masks, edge lists, component inventory, meter totals and candidate digests. Census starts use the fixed calibration ceiling rather than calibrated per-example grants. All 64 returned in 22,516 paid steps each (1,441,024 total), W=8,356,800 and C=566,848 aggregate, with depth 8 in every run. Only the individually delivered positive documents use their exact grants.

**INFERENCE · Frame bound.** From main, at most n+1 *perm* frames remain open: each non-tail descend adds one choice and advances the trail. Sibling continuation is a direct tail self-call. At most one *rowcode* and one *nth* frame sit above that stack; *used* stays below the same bound. Hence **n+4** open frames, attained at n=3 and n=4 in the model. This is not a claim that a future lowering has the same native frame layout.

## Allowance cuts and wrong variants

**INFERENCE.** Each program finishes with a separate paid Add of the computed natural and zero as the exact sample. It is an intentional measuring witness. The outer site is main.s0000 visit 1. Its affordable quote for K4's answer 16 is (44,5); for P4's answer 77 it is (52,7), using ADD.md:5–11. In each cut the earlier prefix, including the final zero read, is unchanged. On W refusal the sizing pass cannot obtain result digits; the construction demand stays header-only even though an outside reader knows the result.

| Changed start | Prefix paid steps | Prefix paid (W,C) | Before final event | Primary stop | Construction evidence |
|---|---:|---:|---:|---|---|
| [K4 W−1](controls/TREE-K4-SHORT-W.json) | 9,054 | (46,051,3,207) | (43,5) | W deficit 1 | Image {0,1}; sizing unreached |
| [K4 C−1](controls/TREE-K4-SHORT-C.json) | 9,054 | (46,051,3,207) | (44,4) | C deficit 1 | Exact demand 5; release (44,0) |
| [K4 both −1](controls/TREE-K4-SHORT-WC.json) | 9,054 | (46,051,3,207) | (43,4) | W deficit 1 | Image {1,2}; sizing unreached |
| [P4 W−1](controls/CANON-P4-SHORT-W.json) | 22,515 | (130,523,8,850) | (51,7) | W deficit 1 | Image {0,1}; sizing unreached |
| [P4 C−1](controls/CANON-P4-SHORT-C.json) | 22,515 | (130,523,8,850) | (52,6) | C deficit 1 | Exact demand 7; release (52,0) |
| [P4 both −1](controls/CANON-P4-SHORT-WC.json) | 22,515 | (130,523,8,850) | (51,6) | W deficit 1 | Image {1,2}; sizing unreached |

**SOURCE / INFERENCE.** In these controls the root does not Commit; the linked sample is debit (0,0) with the final pair shown in the table. Prefix debt is not attributed to the refusing event. Ordinary sees the stop axis instead of the natural. The sizing and release follow ADD.md:13–22; the selected sample follows LINKED-EXACT.md:3–8.

**INFERENCE · Wrong variants.**
- [Accept a cycle](controls/TREE-WRONG-ACCEPT-CYCLE.json): only the equal-root return changes from 0 to 1. The triangle with an isolated vertex is a least-size simple-graph witness: the candidate uses n−1 edges and the shortest cycle has three. Wrong returns 1 instead of 0 in the same 691 paid steps and (3,803,260).
- [Choose the maximum](controls/CANON-WRONG-MAX.json): one change chooses the greater rather than the lesser order in the best-so-far test. On P4 the correct 1|001101=77 becomes 1|110010=114, both at 22,516 steps and (130,575,8,857). Counting classes would not reject this: the maximum is also isomorphism-invariant. Check the specified least name. A smaller prediction within scope is one edge on three vertices: min 1|001=9 versus max 1|100=12. This smaller pair was not run as a mutant.

## Smallest local frictions in this packet

**INFERENCE.** These are small isolating clauses, not native performance measurements. Each comparison changes a local form or route. All nine micro documents are in [controls](controls/). Totals are paid events / (W,C).

| Issue and smallest concrete control in the packet | Measured effect | Disposition |
|---|---|---|
| **One wrapper and a slot read.** Direct x=2 versus get(tuple(x),0) both return 2. | Direct 2 / (2,0); wrapping 5 / (10,2). Added Tuple (4,2), Literal (1,0), Get (3,0). | **Workaround.** The listed forms have no direct immutable field update/destructuring; use cons trails and explicit reads. TUPLE.md:9–21; GET.md:15,29–48. Main K4 and P4 use 768 and 1,540 Gets, not claimed all reducible. No new form proposed. |
| **An arity read is not a constant.** Literal 2 versus Length on the offered (0,1). | Literal 2 / (2,0); Length 3 / (5,2), with (3,2) at Length. Main K4 and P4 each pay one (4,3) Length. | **Existing form, previous meter missing it.** PROGRAM-INPUT.md:115,123 and LENGTH.md:27–38 fix the tuple row. An ordinary-case operand's rule must instead bind the chosen descriptor: compare the earlier refusal at LENGTH.md:7,56 with CASE.md:79–85. Neither program needs that edge. |
| **Two positions mean two obtains.** first(x) versus first(x,x) at arities 1/2, both returning 2. | One 4 / (4,0); two 5 / (5,0). Call price stays (1,0); the extra local has its own supplying Commit. K4 binds 2,433 argument witnesses; P4, 6,638. | **Rule, not missing form.** Use a separate written read in each position; sharing a preceding event would change the premise. CALL.md:17,27–33; PROGRAM-INPUT.md:115. This is not native storage pricing. |
| **A3a lacks a case-of row, even for a known branch.** add(1,0) versus add(case_of(compare(1,1), equal⇒1, else⇒0),0). | Direct 4 / (27,1); branch 7 / (53,3). Two operand reads and Compare (24,2) are the added events. Selection itself is unpriced. | **Descriptor extension, not new syntax.** PROGRAM-INPUT.md:117–121 denies installed A3a admission; :127–133 and ANALYSIS.md:7–27 specify the structural trial imported for paper A3b. The A3a outcome is a source prediction, not tested. Main K4 and P4 pay 881 and 2,565 Compares. |
| **Else does not catch an outside-choice subject.** Form other.0(0) and analyze under right with else 7; an option analysis checks for bare none. | Returns 1 at 6 / (31,3), with two structural selections. The else literal is not reached. There is no such path in either graph loop. | **Rule sharp edge.** ANALYSIS.md:11–20 distinguishes this from an uncovered same-choice tag. Before using the bare result as an ordinary-call argument, obtain a paid witness: PROGRAM-INPUT.md:115 and CASE.md:90 do not give bare none a Commit. |

**PROPOSED.** Keep the two fixtures and their small selectors as conditional A3b regression material. Before claiming compiled agreement, bind the installed descriptor and rerun the four examples and both same-debit mutants with value and selected first-stop assertions. Do not commission a new loop, tuple-update or boolean form on these measurements: existing forms suffice on both programs.

## Reproduction and limits

**SOURCE / INFERENCE.** Commands from the delivery folder:

    ulimit -v 1048576
    python -B --version
    python -B independent_graphs.py
    python -B run_card.py
    python -B run_card.py --check-existing

**BOUND.** The first run writes 24 documents and two evidence files. The check-existing command verifies all 26 files byte for byte without rewriting. Bounds: 64 open frames, 500,000 node reaches/start, 50,000 content entries in the paper meter, 4,096 written sites, 1 MiB read cap per document, calibration ceiling 12,000,000 on each allowance, at most 64 separate census starts and 24 permutations per n4 start. Largest actual run has 156,783 reaches (K5); maximum open frames 16. Zero runs are CAPPED. Native resource effects, private runner byte agreement and installed A3b are **NOT RUN**.

**INFERENCE.** [RUN_LOG.txt](RUN_LOG.txt) and [REPLAY_LOG.txt](REPLAY_LOG.txt) record the serial commands, clock, interpreter and memory ceiling. The independent author cross-check (separate replay from the root's team) agreed on all 24 delivered starts and the 64-name census. Separate project review, installation, main and owner decisions are outside this packet.
