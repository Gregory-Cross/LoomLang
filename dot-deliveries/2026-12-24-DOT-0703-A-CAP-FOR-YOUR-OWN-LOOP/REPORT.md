# 0703 — PARTIAL: four reusable loop proof lemmas, checked on E3

The E3 kit and both actual resolved program proofs passed Lean 4.34.0 with only permitted axioms. No native evaluator or compiler run was performed. The earlier program chosen for reproof is the repository's exact tuple-sum program, not one of the eight previously authored large caps; replacing an earlier large-cap proof by this kit remains NOT RUN. It would be misleading to say the kit automatically shortens such proofs.

## Source and method
SOURCE: the accepted public card staged 881 individual file rows, including expanded named output manifests. I independently checked all 881 SHA-256 hashes. INPUT_BINDINGS and shards retain exact public paths, commits, hashes and sizes. Fresh E3 dependencies came from named base files in reference/lean/E3. No patches applied and no other substantive input used. E4 is frozen at this base; this particular kit was built against E3, not assumed to apply to E4 without a separate check.

SOURCE: closest existing abstractions are LoomE3.Rules.Computes, Obtains, computes_call, computes_caseOf, program_returns_whole; these are already actual logical transition theorems. Programs/Lemmas.lean provides sumFrom1_le. E3 and E4 prices are not interchangeable just because operation names match.

SOURCE: the bound earlier caps show repeated local proof obligations:
- 0687 FollowsBudget23.follows_budget: induction on remaining n, generalizing j,p,q, prove missing/end or valid/late step, recur and add cap; valid_cap and scale_succ are local accounting.
- 0687 Steps23.steps_budget_join: countdown over remaining rows, calls within processing each row, additive scaling of inner work.
- 0699 TightPlace.place_actual_budget: countdown over digits, coordinatewise add/scale on recursive result.
- 0699 TightPoly.poly_budget_tight and TightSquare.squares_budget_tight: state includes accumulators; per-item width/room invariants and nested calls; weighted varying recurrence.

PROPOSED and CHECKED: LoopKit703 packages the existential actual Computes with price at most cap, and Args for ordered actual Obtains; call_bound adds exactly source argument price, call fee and actual plain body. case_bound adds actual subject and selected arm with actual analyse equality. countdown and list_loop abstract common induction with state invariant, decreasing index or remaining list and variable cap; their generic proof is axiom-free. Uniform703 specializes those to an actual bounded computation with z+n*s cap (both coordinates). whole connects actual bounded body to Returns at a price no larger than entry+cap. It preserves actual semantics instead of asserting an independent cost model.

Local source cases, argument reads, primitive quotes, width preservation and selection of actual branch are still user's responsibilities. The toolkit isn't automatic fuel inference; reducing theorem length depends on what has already been factored out.

## Reproof, measured lines
SOURCE: exact base reference/lean/E3/LoomE3/Programs/TupleSum.lean, original go_computes. TupleAgain703.go_cap uses original graph and recurrence but not original go_computes or any_tuple theorem. Actual cap for every tuple even when fields not all natural. Result is original foldl plus value. whole_tuple adds entry and actual call; Returns means exactly one result for each unmarked grant, returns at or above actual price and cut below actual price. The cap may be greater than actual price; our statement is only a bound, not an assertion that fullPrice is minimal.

Counting theorem header+body until next declaration or doc comment, original 28 physical lines (27 nonblank), new 34 (33 nonblank), +6 lines; each count includes one trailing blank. Original gives exact price, new gives cap. Kit centralizes recurrence and actual call/case accounting, but immediate example longer because invariant and goal must be named, and local binding/field proof still there. Shared kit 109 physical lines including comments and audits (73+36). No proof compression claim. Both rely on existing exact primitive rules.

## New example
Countdown703 is new resolved one-function graph (34 physical lines including import, namespace, program, price recurrence, commented proof, axiom audit). Natural input n; returns zero; each positive step calls n-1 exactly once. Terminal, step and entry theorem use new kit. Checks703 additionally proves admission and concrete mathematical cases 0 and 3, and tuple (2,3) -> 5. These are kernel checks of logical semantics, not external evaluator executions. Whole proof source fits 40 lines. Cap uses exact local quote recurrence, not host time or memory promise.

## What it doesn't reach
A binary recursive mathematical tree-size function, with leaf returning 1 and internal node returning 1+size(left)+size(right), is a simple case not handled directly by single-successor loop schemes. Two smaller induction hypotheses required; no single remaining list element or unchanged countdown state with one recursive body per step unless representation changed to traversal worklist. Add tree induction or general well-founded recursion lemma and sum both child costs. Missing proof combinator, not claim of impossible bound; no source execution attempted. Also no theorem for arbitrary recursion without termination/size invariant, unmatched rule calls or interruptions, host performance, or E4 parity of new toolkit.

## Independent page-only reader
PASS (parent, acting only as reader of frozen PAGE.md SHA b0332c68338fc775763772101a581d085dbc354cbac6d7aeba042092aea2b3bc): a list of pairs uses list_loop with pair element type and accumulator such as t=sum processed a+b; invariant, tuple reads, both additions and next step cap must separately be shown. List induction packages repeated steps. Add entry once, compare cap per coordinate, not exact paid price. No implementation or proof reviewed. PAGE unchanged since freeze.

## Verdict and limits
All new checked modules passed at R0; no failed builds or cap reached. Fresh 12 E3 source modules and 5 new modules, lean -j1 with VAS 8 GiB and wall cap 150 s each, one shared blocking lock per module. Exact reproduction commands below. No installed run, adoption, native C build/run, or performance experiment. Kit is checked E3 mathematical proposal; re-use for prior large E4 caps and end-to-end independent build remain NOT RUN.
