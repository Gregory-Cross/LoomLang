# 0570 program07 independent statement/AST review

SOURCE frozen STATEMENT.md SHA9159644a8a7f6138869d0fb541127f0e8043b948887b98e9475e1e6b72c0e618 and exact bound examples/07-exact-difference/program.json SHAace28d4c6c9148d6f5ae1d5b65c089f28cfacb8ae2a40f1b142836c7a13eced9. Read only these, no Lean definitions/proofs, author outcomes or tests.

**PASS for the intended program-specific statement's shape and expected end.** No false or vacuous input identified against the stated exact Value semantics. Generic intrinsic-ending theorem needs separate operational proofs; statement alone not kernel evidence.

## Derive from exact AST

main binds a=get(x,0), b=get(x,1) in that order. It then calls minus with the ordered argument vector [compare(a,b),a,b]. The compare's two local reads precede the other two call-argument reads. The paid call happens after all operands obtained. minus has exactly two heads: order.1 with empty payload then arbitrary variables a,b returns literal zero; order.2 with empty payload then arbitrary a,b evaluates sub(a,b). No order.0 head, no fallback. Its ordinary inputs are produced by exact Compare; thus if a,b naturals and a≥b, equal returns actual natural zero or greater subtracts exact nonnegative difference. Otherwise Compare gives order.0 or admitted none, so no head matches, failure identifies callee index1 minus and exact argument vector [q,a,b]. No direct failure at get/compare: these return admitted none for wrong kind according to frozen statement. Empty held set and call-site main.ask belong to failure relation. The AST has no further recursive step, so with finite operands, no schedule and large enough finite allowance it has an intrinsic ending. No ordinary malformed result for these Value inputs under stated total get/compare behavior. Extra tuple slots uninspected.

Hand price structural decomposition: entry1; get initializer1 two operand reads2; initializer2 two operand reads2; compare two local reads2; following two call-argument local reads2; call1 =10 work independent of the three operation invoices. Let/invocation transfer/head selection adds no another fee. Same head costs one literal; greater head costs two variable reads plus sub; no match no tail payment. Therefore stated formula exactly follows event order and paid cost structure.

Using inherited E3 arithmetic rates (hand reasoning, no new source read), [5,3] get3+3, compare 25/2 (widths3,2,p4), greater tail two reads+sub32/2 =>10+6+25+34=75W,4C. [3,5] same compare but no tail =>41W,2C. These match frozen statement. Other controls, conditional on those tariff definitions:

|Value|Expected ending|Paid W,C|
|---|---|---|
|[5,5]|returned natural0|[53,2] (equal widths3, p5, compare36, tail1)|
|[5]|failed minus [none,5,none]|[21,0] (two gets3 each, compare.wrong-kind5, no tail)|
|nat5|failed minus [none,none,none]|[23,0] (two get.wrong-kind5 each, compare wrong3, no tail)|
|[5,3,99]|returned natural2|[75,4], extra 99 ignored|
|empty tuple|failed minus [none,none,none]|[19,0] (two outside gets3 each, compare wrong3, no tail)|
|[case order.2(empty),nat3]|failed minus [none,order.2(empty),3]|[20,0] (get3+3, compare width contributions1+2+1=4)|

Last row separates supplied “order” value from actual q: input field cannot spoof the matched order head because q computed from a,b rather than taken directly from first field. An arbitrary Value that is not a pair cannot cause early malformed solely by wrong kind under this semantic model; raw document admission separately required.

## Allowance and intrinsic endings

Finite uncut execution at some grant is the right abstraction for intrinsic return/failure, not result of a bounded search and not a guarantee every grant succeeds. Program07 total on Value by explicit finite event expansion, not generic Loom termination. Crucial theorem structure:
- Show increasing both allowance axes preserves every uncut prefix/event (same schedule absence), then join two adequate grants by componentwise max and use deterministic execution to establish intrinsic uniqueness.
- To turn returned/failed actual Runs with arbitrary grant/schedule into intrinsic result, prove deleting unused external schedule doesn't change any actual reached events; a real scheduled stop cannot be returned/failed by definition. Need show entry transfer vs function-level starting frame correspondence, with entry debit outside transfer and exact parameter binding. The no-allowance generic abstraction should have distinct malformed/failed tags; none must not be treated as known divergence or one specific fuel cut (classical existence definition vs computable option).
- Price for entire entry path includes one entry event. With no schedule and k covering both components p, every earlier nonnegative debit prefix fits so exact end/paid p. At exact p no allowance remains. If either component insufficient, monotonic event order yields first requested check fails before intrinsic ending, unless a reachable scheduled stop intercepts earlier. Refusal pays no event; failed matcher occurs only after paid call. If scheduled marker after last committed event, may supersede return/failure, so covering alone doesn't guarantee outcome under arbitrary schedule. Statement handles this with separate scheduled interrupted alternative. No actual external resource bound inferred.
- Work-first matters when both axes short. Example [3,5] grant W41,C1 stops at Compare construction (no paid Compare/call failure), not intrinsic failed; grant [40,2] cuts before full p, no actual intrinsic failure, but intrinsic ending remains failed. W0 at entry cut, no input-dependent actual result. Fully covering [41,2] no schedule yields failure with full paid p, not normal return; “successful/failed run” should distinguish completed failure from success of computation.

## Limits

Unfolding equation/statement does not prove generic relation deterministic over host transport/physical storage (excluded) or validate external raw text. Header doesn't show definitions of Program.ending, Behaves, primEvent, getEvent, Runs, price or End; exact function-level malformed behavior, classical computability, constructor identity and kernel proof remain to inspect separately. No proof that every nonterminating program has no ending other than the definition itself. No actual source mutation or evaluator execution, no kernel claim. The fixed AST and expected mathematical values support the target, not a proof artifact.
