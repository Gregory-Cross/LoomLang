# Independent page-only reader — card 0625

**Verdict: PASS WITH NITS (mathematical exposition and claim boundaries).**
I read only the supplied PAGE.md as mathematical content. I did not read the diary, program, proof, run records or external material, and did not execute a checker. This is an independent assessment of what the page communicates, not verification of the claims that Loom or Lean ran.

## My understanding as a mathematician new to Loom

The question is whether a nonnegative integer (n) can be expressed as (a^2-b^2) for integers (a,b). It suffices to consider nonnegative witnesses, since replacing integers by their absolute values preserves their squares. For (n=45), (7^2=45+2^2=49). The residue obstruction is clear: squares modulo 4 have residues 0 and 1, whose possible differences are 0, 1, 3 but not 2. The page's explicit witnesses cover odd numbers, positive multiples of four, and zero, hence give the converse. This is a complete elementary argument without appealing to Loom.

The checker is a decision procedure *on a proposed witness*, not a witness search, nor a decision procedure on (n) supplied without a witness. The input is the ordered triple ([n,a,b]). It compares (a^2) with (n+b^2), using addition so that it does not depend on the behaviour of subtraction on natural numbers. In the worked example the equality is (49=49).

- **Yes** (order.1): the supplied triple consists of naturals satisfying the equality. It establishes existence of a witness to the mathematical question for that (n).
- **No** (order.0 or order.2): the exact supplied natural triple does not satisfy the equality. For ([45,6,2]), the comparison is (36<49). This refuses that witness, not the number 45. To establish nonexistence for a number such as 6 I need the residue theorem, which rules out *all* witnesses.
- **Malformed/none**: a distinct case, not a mathematical no. An incorrect length or non-natural field is not a counterexample to the theorem.
- **Cut** for insufficient allowance: no answer about the equality or nonexistence is obtained. Even a correct witness can encounter a cut.

I understand actual_yes to quantify over the possible schedule, grant and completed logical run: existence of an adequately allowed yes run is equivalent to a well-formed triple satisfying the equation. The residue theorem then characterises existence of some yes-bearing triple; it is not asserting that every execution finishes, or that the checker constructs a witness.

## Where I need a new explanation

The page succeeds as a mathematical introduction to the checker. I would need a new explanation at the transition from the mathematical shorthand to the *actual E4 program and reference execution*. I don't know what E4 names, what ordinary versus linked-exact buys, what a schedule is allowed to vary, or how to interpret the two components of a paired grant. The page says to supply starts/yes.json to the exact reference evaluator but gives no example command or way for a reader new to Loom to obtain or identify that edition. I could not independently reproduce the experiment from the page alone. For a standalone executable tutorial, a single explicit command and a decoded output example would remedy the first problem. For a conceptual page, a short glossary instead would be enough.

The mathematical shorthand omits the natural-kind check and the actual branch/wrong-kind encoding. This is expressly qualified, so not a proof error. Nonetheless the word "none" in the prose is less precise than the explanation of option.0(empty). I could not tell whether all malformed input kinds use exactly that variant, whether "none" there names the same thing, or whether there are other kinds of malformed return. The prose reports a general answer_run theorem, which is more informative but not stated formally here. I would ask for one malformed example and its exact output.

## Process and trust boundary

The page includes two useful proof false starts: the length premise must be converted into a list shape, and the square identity must connect the terms that the automated linear reasoner treats separately. These make the process intelligible; they explain what changed rather than simply claiming success. The first failed build and the separate, not-yet-proved idempotent certificate make the work look exploratory rather than retrospective. The page *reports* a real timestamped diary; I cannot conclude that the actual diary is intelligible, timestamped, complete, or accurately represented because I did not inspect it.

I can check the number-theoretic argument directly. I cannot check the claimed Lean theorem on the actual graph from the page alone; that depends on the model, encoding of the graph, exact statement, kernel check and its assumptions. The stated graph-vs-shorthand distinction is particularly important. Further, mathematical validity does not determine price. The exact price (294,21) is meaningful on the named reference contract; it is not an intrinsic mathematical complexity, host runtime or physical memory expenditure. The page reports a separate proof of price and adequate-grant completion, and separately reports 20 observed offers on Linux. Those are different forms of evidence. The price explanation lists the charged operations but not their individual tariffs, so as a page-only reader I cannot recompute 294 and 21. A one-line definition of the axes and one illustrative invoice would improve understanding; a price-derivation table would make the numerical claim reproducible.

Overall I would finish the mathematical explanation, but pause at execution and exact metering pending those small definitions or concrete instructions. I would not expand the claim to compiler correctness, a discovery of new mathematics, or a runtime/resource guarantee. The page itself correctly disclaims all three.
