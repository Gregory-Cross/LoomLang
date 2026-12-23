# Independent page reader — ten fault hypotheses

**Input:** only E3/EDITION.md. No separate corpus, implementation, author fault list, descriptor JSON, or test documents were consulted. The page names examples and files; those references are not evidence that a particular frozen witness exists or was executed. All detection predictions below are conditional on the indicated distinguishing witness being present and compared at the indicated boundary.

**Notation:** starts are compact program trees, not complete document bytes. Use an admitted unary entry d(p), input p=1 where not specified, rooted and uniquely labelled constants, known priced observer selection with positive visit, no interruption unless indicated, a3b-pair when needed and sufficient grants except explicit limits. Each written occurrence is separate unless described as repeated slots of the same primitive child, permitted by E3-a. Generated JSON must satisfy E3-a. Totals include the entry and explicit reads. No unsupported detail from a referenced page is presumed.

## R01 — Charge a case by payload width instead of one

**Wrong rule:** set h(case(v))=bits(v) for a natural payload rather than one; leave every other rule unchanged.

**SOURCE:** E3-b defines h as "natural width or one on every tuple and every case." The wrong-kind Add row uses h(x)+h(y)+1.

**Separating start:** add(local p, literal 0), where p is rooted option.1(4), with grant W=5,C=0. Entry and the two reads pay 3, leaving 2. Correct request is (3,0), so this particular grant refuses at WorkCheck with deficit (1,0). A cleaner funded discriminator W=6,C=0 returns admitted none: entry, two reads, add row (3,0), cumulative (6,0). Under the wrong rule the case contributes three, quote becomes (5,0), and W=6 refuses. An ordinary projection detects return versus work cut; high-budget witness still detects wrong private quote and linked sample if selected. **Predicted detection conditional** on a case payload wider than one reaching an h-sensitive outer row.

## R02 — Deduplicate equal primitive-child positions

**Wrong rule:** for a primitive argument list with the same child ID twice, evaluate that child once and reuse its first origin in both positions.

**SOURCE:** E3-a: "the two positions of one prim argument list may name the same child"; evaluate each reached position separately; E3-b arguments.order.

**Separating start:** add(x,x), x=literal 1, with same written child ID and grant (27,2). Entry (1,0), read x visit 1 and visit 2 each (1,0), add a=b=1,m=1,p=4 price (24,2) => return fresh 2, total (27,2). Wrong deduplication saves one work unit and removes visit 2; final value remains 2. Exact selected x visit 2 should report its (1,0) debit and remaining (24,2); wrong version has no such Commit. Detect through event sequence, cumulative payment or selected sample, not ordinary funded result.

## R03 — Eager precomputation of construction size on natural work refusal

**Wrong rule:** inspect digits and compute exact natural-result width before WorkCheck even when work is unaffordable.

**SOURCE:** E3-b "If W<w retain w−W without digit access"; E3-e gives width/deficit only for singleton possibilities.

**Separating start:** add(literal 1,literal 1), grant (26,0). Prefix (3,0); W=23, needed 24, C=0. Width set S={1,2}, D={1,2}, minimum 1, short; exact_width and exact_deficit null, requested [24,null], deficits [1,null]. No SizePass or digit reads. Even though actual 2 has width 2, that is not evidence allowed on this path. Wrong rule gives concrete width/deficit or premature access. Ordinary stop axis can agree, so compare private width evidence and reads. Conditional on work-refused ambiguous-width natural arithmetic.

## R04 — Omit construction affordability when work fails first

**Wrong rule:** emulate the older E2 PairCheck by leaving out construction_affordable if work_affordable=false.

**SOURCE:** E3-e explicitly says include construction_affordable even when work fails; E3-b known pair preserves both positive deficits.

**Separating start:** empty tuple(), grant (1,0). Entry paid; tuple request (1,1); no hold, PairCheck with both booleans false, deficits [1,1], axis work; cumulative pair (1,0). Wrong rule omits construction_affordable even if its terminal cut is correct. Exact private-record comparison detects the missing member, ordinary projection does not. Conditional on work-short known-pair witness.

## R05 — Reuse a pooled equal result instead of assigning fresh formation identity

**Wrong rule:** if a formation's result equals a rooted catalogue value, return the catalogue reference instead of assigning the next formed number.

**SOURCE:** E3-c "It makes one value and takes the next number ... whatever the contents are"; no line has interned (E3-e).

**Separating start:** sub(local p,literal 1), p=1; include rooted catalogue zero under builtin_pool if accepted as a catalogue label by the document. To avoid depending on builtin_pool label conventions, alternatively obtain a pooled zero by letting z=literal 0 before the subtraction body. The latter has entry, z read, p read, right literal = four work, then subtraction price (23,1): total (27,1), result 0. Its formation is ["formed",1], not canonical zero even if equal pooled zero is alive or dead. Detect on the Stage/Commit reference or projection access, not the numerical answer. Conditional on an equality-to-pool formation witness; rooted catalogue zero identity itself belongs to E3-c.

## R06 — Use callee's final producer instead of caller-site call Commit

**Wrong rule:** the returned value of a call carries its callee body's last paid event as source, not the written caller-site Commit.

**SOURCE:** E3-c "A nested call supplies its caller-site Commit ... No initializer or callee-body payment substitutes."

**Separating start:** d(p)=tuple(call f(local p)); f(q)=local q. Grant (7,2). Entry (#1), argument local (#2), call (#3), f local (#4), unary tuple (#5), with h(1)=1, tuple price (3,2), total (7,2). Public result ⟨1⟩. Correct tuple operand source is d's call Commit #3, activation 1, not f local #4 activation 2. The wrong version can pay and return identically. Detect by exact private tuple completed operand source or pending evidence, not ordinary result. Conditional on a returned call used as an operand.

## R07 — Restart site visits per activation

**Wrong rule:** reset a site's visit counter to one whenever its definition gets a fresh activation.

**SOURCE:** opening E3 paragraph defines a visit as counting reaches "across the run."

**Separating start:** d(p)=tuple(call f(local p), call f(local p)); f(q)=local q, sufficient grant (12,3). Entry #1; local #2, call #3, f local #4; local #5, call #6, f local #7; tuple price (5,3) at #8. Totals (12,3). f local visits 1 then 2, activation 2 then 3, respectively, and both return value 1. Linked-exact select f's local visit 2: debit (1,0), available (5,3). Fault reports no selected Commit and final availability (0,0), or incorrect visit. Conditional on repeated definition activations and same reached site. Private event identity also detects.

## R08 — Send an analysis to else for a subject of another kind

**Wrong rule:** choose else whenever no mapped alternative matches, without checking that subject is of the analysis's choice.

**SOURCE:** E3-c "An unmapped ordinal of that choice runs else ... Any other subject yields structural none and skips else."

**Separating start:** case_of(local p,option,[],literal 1), p=1, grant (2,0), profile a3b-pair. Entry and subject read paid (2,0) total; natural subject is outside choice; correct analysis-select Q-CaseNone, returned admitted option.0(⟨⟩), else not reached. Fault enters else; its literal would hit work cut. With extra work the fault returns 1 instead of none. Detect in ordinary result or stop and analysis-select line. Conditional on outside-choice subject with an else. This analysis is root, not barred by B14's primitive-operand screen.

## R09 — Pick the first partial rule match rather than first complete head

**Wrong rule:** commit to the head when its first parameter pattern matches, ignoring later parameter disagreement.

**SOURCE:** E3-c "Try ordered complete heads ... parameters from one ... install only the first complete match."

**Separating start:** d(p)=call f(local p,literal 1); f(q,r) rules [var x, con option.1(var y)] -> literal 0; [var u,var v] -> local v. p=1, grant (5,0). Entry #1, reads #2/#3, call #4, select second head, read v #5; return 1. First head tentatively binds x, then fails at parameter_position 2, payload_depth 0, reason non-case; discard x. Rule 1 substitution binds u,v; body reads v. Wrong rule chooses first body and returns 0. Detect in public result, selected rule, rejected tentative bindings and accesses. Conditional on a later parameter mismatch with alternative successful head.

## R10 — Roll back a paid Commit when a schedule stops immediately after it

**Wrong rule:** interpret after-commit interruption as an aborted transaction, removing the committed debit/publication and sample.

**SOURCE:** E3-e "Preserve the publication, debit and sample with no outstanding hold." E3-c a stop after Commit leaves the formation number.

**Separating start:** empty tuple(), grant (2,1), interruption selection d's tuple visit 1 after "commit" with supported cause string, linked-exact on same event. Entry #1 (1,0), tuple #2 (1,1) publishes ["formed",1]; cumulative (2,1), stop cause supplied, no projection accesses; selected_debit [1,1], available [0,0], terminal.commit and terminal.stop siblings, outstanding_at_stop zero. Wrong rule rolls back to prefix (1,0), gives zero selected debit and available (1,1), or omits publication. Ordinary stop cause alone can agree. Detection requires exact linked sample or private paid record. Conditional on an after-commit scheduled witness.

## Limits

These are proposed isolated transition/record rule faults, not claims about real evaluator defects or completeness. Page-only predictions above establish semantic discrimination for the stated abstract starts, not byte-exact whole documents or actual replay. Corpus presence, reachability with each supplied grant, harness comparison scope and mutation outcomes must be established independently. No actual tests were run for this reader.
