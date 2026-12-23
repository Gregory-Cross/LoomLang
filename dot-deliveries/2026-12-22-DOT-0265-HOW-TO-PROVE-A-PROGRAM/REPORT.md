# 0265 · A small proof calculus for E3 programs

**VERDICT: SEALED — conditional paper rules for E3, with three worked total-correctness theorems.** All 13 requested expression/definition forms have a rule (including wrong-kind, outside-choice and unmatched branches), explicit paired-price accounting, a source quotation and a soundness argument. The recursion and tail-call rules follow by well-founded induction. The three theorems below prove a mathematical value and a sufficient allowance for every input in their domains, subject to the named premises A1–A6. This is **PROPOSED** author-level mathematical evidence at pin `7bae139e15a710fc57c1136afbb8a795c8b267cc`; no rule here certifies the installed evaluator, emits a native witness, qualifies physical stops, or replaces the independent review. The E3 page itself is a draft.

## 1. Scope and the two kinds of theorem

**SOURCE.** E3/EDITION.md (abbreviated E3) §E3-a lines 3,9,11,15 names the proposed edition, two profiles, positive-arity first-order calls and the resolved forms. “Both names cover entry, literal, local, let, call, tuple, case, add, sub, compare, length and get.” The `a3b-pair` name adds analysis and rule-selection. The calculus uses **a3b-pair** throughout (restrict it to the common forms for a3a-pair). DESIGN.md §15.3 lines 1871–1881 gives the underlying value, variable, call and let rules: “Each written occurrence runs once when reached, left to right, including repeated arguments.” The source files are named in INPUT_BINDINGS.json. Unless explicitly identified as a broader principle, all source references below mean these pinned files only; linked documents were not followed.

**Named assumptions, not inferred from a successful run:**

- A1 · Admitted input/program. Start is the positive-arity, resolved E3 fragment, plain unary top entry, unique declarations, well-formed occurrence tree (only the stated repeated primitive position exception), full required grants and applicable descriptor/rows. Input and constants are validated rooted immutable naturals, tuples and cases. All pre-entry E3-d checks succeed, including B14's live-site operand screen (line 112: peel let bodies, not calls; no direct analysis as a live operand of the listed primitives). Every desired example is expressed as resolved sites; a paper surface notation is not an installed parser input. The exact reader, offer bytes, catalogue identity, and imported checks are premises, not proved by the 17 pages.
- A2 · The E3 meaning, logical state and exact row table apply as written. Bind the E3 descriptor and profile independently before use. E3 supersedes the older descriptor-specific prices and missing-case-contribution grounds in the imported pages; no extrapolation to earlier captures. This includes the E3 chosen outside-choice rule and the E3 structural matcher.
- A3 · Logical evaluator refinement. The actual reference steps realize the specified value/selection, exact reference arguments and successful Commit rules, with permitted holds, ordering, allocation/identity and state discipline; no hidden state changes alter subsequent value or price. Each priced event gets its own resolved site/visit/activation as specified. This is a premise for attributing the mathematical judgment to that reference; proof of an implementation or wire/trace refinement is separate. Infinite logical runs need not have a finite derivation.
- A4 · Origin check. At each reached ready call quote, the positions have distinct valid prior paid producers, not previously assigned in the run, with actual returned cells/tickets as required by E3-c and CALL.md. A structural let forwards its body's producer; the nested call uses its caller-site Commit; a chosen analysis uses the chosen body's producer. Outside-choice structural none retains its supplying payment; a structural step never manufactures a Commit. Bare structural none can occur as an argument under E3; the retained origin still needs to pass the E3 check. If a supplying paid event or valid assignment cannot be shown, the proof stops short of totality for that program. Do not assign the initializer or callee-body payment instead. The worked examples explicitly meet this check.
- A5 · Total-return theorem is conditional on the schedule “no-external-interruption” (or a proved-unreached scheduled hook), adequate independently qualified physical and administrative capacity, valid mandatory record production/storage/transmission and cleanup, no host/transport failures. Neither a larger W nor C establishes these premises. All proofs are at logical reference level. A logical proof can still be used conditionally for a returning run with a different schedule: its selected earlier sample or prefix is not covered by that proof.
- A6 · Mathematical logic. We use ordinary classical predicates on finite values, natural arithmetic, well-founded induction and finite sums of pairs. These proofs are human-readable; no checked assertion language, proof kernel or complete solver is supplied. Functions called in a proof use already proved contracts or decreasing measures; no circular assumed totality. Zero has one digit.

**PROPOSED · Scope of outcomes.** The source distinguishes these things, not merely success/failure. DESIGN §1.23 (line 194): “A run stops without returning in three ways: a failure nothing answers, a stop for a resource, running out of fuel.” E3-d lines 75–112: document/configuration/admission/profile rejection is **pre-entry**, not a run with result and not a budget stop; several grounds give diagnostic exit 2 with no records; one gives a pre-entry report; only zero grounds proceeds to the final B14 screen. E3-e lines 116–128: a normal returned content has `result`; a budget cut has `stop` with primary work/construction axis; a controlled scheduled interruption has `stop` with cause (not invented allowance deficit); committed unmatched failure has `failure` with failing definition, complete ordered arguments, held empty. A returned built-in none is ordinary content, not a failure, refusal or cut. An interrupted run after a Commit keeps the paid prefix even if the result was not forwarded. A partial or missing channel line, fatal runner error, storage/send failure or unqualified host end is incomplete evidence, never an ordinary return (E3 B08; OUTCOME.md O3/O4). A finite prefix is not a returned value. An ideal endless computation is not a return; with finite W recursive E3 calls eventually meet a cut if they keep reaching positively priced events. Waiting/asked, evaluated-symbol result rejection/result-check own allowance and deferred build failures are distinct broader classes in OUTCOME.md O1–O5 and RESULT.md RC0. E3 excludes guards/result_maps/requests and adapters (E3-a); do not price those classes here. OBSERVATION.md V3 says unchecked correspondence fields remain unchecked; ordinary content equality does not validate origin, use or cleanup.

**PROPOSED · Mathematical judgment.** Let ℕ include 0. Values v are natural n, ordered finite tuple ⟨v_0,…,v_{j-1}⟩ (empty ε), or resolved case A.j(v); N = option.0(ε). Environments η bind resolved identities to live references whose contents are these values. Use `η ⊢ e ⇓ v;q` to say the abstract fully funded expression evaluation has a finite *normal-return* derivation, returning content v and an exact logical pair q=(w,c). More precisely each rule orders the child event sequences, retains actual supplying references/paid producers and appends every successful event in order; q is the sum of its event pairs, not a cache of content. Let ⟨η,e⟩ ⇓ failed(f,vec v,[]) ; q be a finite unmatched terminal derivation, distinct from normal return. The top entry adds (1,0). Write s≤t for componentwise comparison; ⊕ is componentwise sum. All finite normal and failure derivations must satisfy A1–A4, not simply compute an extensional function. Use paid-operation judgment “append row r” for the single corresponding successful event (with its exact row price); structural transitions append no priced event. The “fully funded” phrase means a finite abstract derivation whose required sum can subsequently be funded, not an actually infinite grant.

For program F, property P on admitted inputs, predicate Q(i,v), and bound B:ℕ-valued-pair function on inputs:

* **Partial correctness PC(P,F,Q):** for all admitted i satisfying P and all allowed finite supplied pairs K, if the execution has a normal returned value v, then Q(i,v). No conclusion about a failing/stopped/endless execution; “finishes” here means specifically returns normally. The proposition may hold vacuously if no return ever occurs.
* **Total correctness TC(P,F,Q,B):** PC plus for each admitted i in P there is a finite normal derivation returning v with Q(i,v) and total pair q ≤ B(i); hence **every** grant K ≥ B(i), under A1–A6, yields a normal logical return with Q(i,v), and spends exactly q, leaving K−q. No failure, budget stop or infinite evaluation on those starts. One grant not covering B might still suffice; when q is exact, K≥q suffices and K not ≥q cannot fund that return. This is an absolute allowance guarantee, not a host-time guarantee. When there is a scheduled or physical stop, preserve paid prefix; do not convert this into a falsification of the conditional totality theorem.

**Proof of funding lemma (INFERENCE).** Order a finite derivation's successful events E1…EL, prices q1…qL, all nonnegative on both axes. Let S_i=∑_{j≤i}q_j, S_0=0. With K≥S_L, induction from the admitted start gives K−S_{i-1}≥q_i, so work fits, any required size pass determines exact c, construction fits, and the joint Commit supplies the next state and debit. Structural transitions preserve balance. By A3/A5 the continuation is reached. The resulting ordinary value and K−S_L satisfy the intended statement. For a smaller pair, at the first reached unpaid event, retain its original cut, already committed prefix, and zero debit from that attempted event; child's cut/failure suppresses later children and parent quote. For known price retain both positive deficits and work primary; on Add/Sub work refusal the source retains only width-derived construction-deficit set/status/expression, not a measured result. E3-b lines 51–53: “Failure pays nothing.” and “If W<w retain w−W without digit access.” This proof does **not** compute a refused natural result at quote; q denotes the result of the fully funded successful derivation. See below for the failure rule, which has no result to prove.

## 2. The rules with exact tariffs and source soundness

**PROPOSED · Notation common to all rules.** Prove each ordered child premise in the same activation (except called bodies) and thread its actual prefix, context, balances and origin. Write S for sum of child pairs. For compound rule with a price r, append one justified Commit and conclude with q=S+r (unless an explicit body follows, then add its pair); if a child is cut/fails, the compound expression propagates that terminal outcome and no further event. The proof premise must establish the actual obtained values or sufficiently strong predicates to infer their branch and bound their prices. Reads charge even if the same content/reference was read before. No equal-content assumption eliminates a written event.

Define β(n)=bit length, β(0)=1, h(n)=β(n), h(tuple)=h(case)=1. For two naturals use a=β(x), b=β(y), m=max(a,b), p=β(2(a+b+2)). Call exact natural event pairs A(x,y), D(x,y), H(x,y) for add, sub, compare. For convenience let Z(x,y)=(h(x)+h(y)+1,0), used when required by a wrong-kind row. The price rules below derive from E3-b lines 19–47. Every row is a reference tariff, not an estimate of machine work.

### R1. Number (or admitted literal)

Premise: literal label resolves to admitted constant v, natural n for the requested number form, and its rooted value is valid. Append literal.read at this site; conclude η ⊢ literal(v) ⇓ v;(1,0). General literal selects pooled case/tuple also. The construction creating that starting constant is not a runtime event.

SOURCE E3-b l39: “Each reached written literal selects its pooled reference.” DESIGN §15.11: “A variable, admitted literal, returned reference, memo hit, selected tuple field or already admitted constant such as the bare wrong-kind answer selects a value at $c=0$.” INFERENCE soundness: selecting an admitted immutable reference preserves content and the one unit read row is exact.

### R2. Reading a name

Premise: resolved binder x in scope with live reference value η(x); append local.read. Conclude η ⊢ x ⇓ η(x);(1,0).

SOURCE E3-b l40: “Each reached written local selects its resolved binding, including repeated reads.” LET.md l3 says “P-Let evaluates the initializer, binds its value, and evaluates the body from the remaining balance.” INFERENCE: the binder's already obtained content is fixed, not re-evaluation; each reach costs one even if equal names denote equal content.

### R3. Let

Premises η⊢ e1⇓v;q1, η[x:=v]⊢e2⇓r;q2; x is the resolved lexical binder. Conclude η⊢ let x=e1; e2 ⇓ r;q1+q2, forwarding e2's actual origin. No initializer skipping; no new activation/paid event on binding.

SOURCE LET.md l3 quoted in R2 and l9: “A written local in the body selects the already-bound reference by its resolved binder.” E3-b l38: “Evaluate initializer once, extend the same activation, evaluate the body, discharge and forward.” INFERENCE: scope extension and sequential premise composition are the structural let transition; body result and its cost are forced, original terminal failure/cut propagates.

### R4. Call of plain definition

Premises: resolved f(x1,…,xk)=body, k≥1; sequential ordered argument derivations e_i⇓v_i;q_i; each position satisfies A4; after single call Commit derive body in fresh parameter environment [x_i:=v_i] (or justified whole-result self replacement, R15). If body⇓r;q_b conclude f(e1,…,ek)⇓r;∑q_i+(1,0)+q_b. The return origin to an enclosing argument is this caller-site call Commit, not a body payment. Aliased contents don't collapse positions.

SOURCE E3-b l26: “One committed written call after obtaining all k arguments, k ≥ 1. Includes callee entry.” CALL.md l27: “The assignment on the pairs (i,j) is injective across the entire run, including distinct visits, activations and nested calls.” INFERENCE: evaluate children once, check origins, pay exactly one transfer and substitute content through its resolved formal references. No second entry or receipt fee. Fresh activation/valid replacement ensures lexical correctness, even on self call; previous event sequence remains intact.

### R5. Tuple

Premises ordered children e_i⇓v_i;q_i, j≥0, s=∑h(v_i) with occurrences counted individually (even equal references). Conclude tuple(e_0,…,e_{j-1})⇓⟨v_i⟩;∑q_i+(s+j+1,j+1). Empty tuple has (1,1), distinct from selecting admitted empty tuple literal at (1,0).

SOURCE TUPLE.md l9: “Evaluate the written fields in order, in the current activation, repetitions included.” CASE.md l83 extends h to ordinary cases: “For j fields with sum s the quote remains (s+j+1, j+1).” INFERENCE: ordered slots give exactly the intended tuple; header and all positions are charged, including repeated positions and construction hits.

### R6. Tagged value

Premise valid resolved A and ordinal j in its count, payload e⇓v;q. Conclude A.j(e)⇓A.j(v);q+(h(v)+2,2). No separate charge for payload traversal; payload itself already paid. Subject, declared choice and count matter (not mere printed tag).

SOURCE CASE.md l3: “Its written form is `name.j(e)` (D1834).” E3-b l27: “Stage resolved tag and one slot even on a hit.” CASE.md l83: “When case formation is enabled its quote remains (a(payload)+2, 2).” INFERENCE: validated tag plus the actual returned payload reference fixes this value; the event constructs exactly one header and slot in logical accounting.

### R7. Add

Premises children obtain x,y in written order (S). If both natural append add.natural, result x+y, A=(a+b+3(m+1)+4p,β(x+y)). Otherwise append add.wrong-kind, result N, Z(x,y). Conclude with S+A or S+Z respectively.

SOURCE ADD.md l7: “The construction invoice is c=bits(x+y).” ADD.md l11: “Otherwise atomically commit the natural x+y, its exact paired debit and record.” E3-b l24: “At least one non-natural. Retain admitted none. Every case contributes one.” INFERENCE: the funded natural row constructs the exact sum; wrong-kind selects already admitted N for zero construction and h-pair work. Funding order from E3-b l53 handles natural width; do not stage a result before Commit.

### R8. Subtract

Premises children obtain x,y in written order (S). Natural branch append sub.natural, result max(x−y,0), D=(a+b+a+4p+2(m+1),β(max(x−y,0))). If y>x the result is **natural zero**, not N or failure; equality gives zero also, and zero costs one construction cell. Otherwise wrong kind returns N with Z. Conclude S+D or S+Z.

SOURCE SUB.md l3: “A funded return constructs one natural, including when its value is zero.” E3-b l44: “Two obtained naturals in order.” The row explicitly prices bits(max(x−y,0)). INFERENCE: this is truncated subtraction on ordered naturals, never negative; selected wrong kind follows E3-b l45. Measurements/cut semantics same funding lemma, using subtraction's width sets (not addition's).

### R9. Compare

Premises x,y obtained in order (S); if natural, j=0 for x<y,1 for equality,2 for x>y; append compare.same-width or compare.different-width with H=(a+b+3+4p+1+2m·[a=b],2). Return order.j(ε). If either nonnatural, N with Z. Final pair S+H or S+Z.

SOURCE COMPARE.md l7: “Use ordinals 0, 1 and 2 for x<y, x=y and x>y, respectively.” E3-b l49: “Equal widths scan from m−1 down through the first difference or bit zero. Unequal widths read no digits.” INFERENCE: for unequal canonical widths larger width implies larger natural, for equal widths first differing high digit fixes order; identical digits give equality. The single paid order formation has c=2 even on content hit; wrong-kind row is separate and cannot be interpreted as an order.

### R10. Choice by tag (case analysis, a3b-pair)

Premise subject obtains w;q_s; use the resolved branch map for A, admitted coverage. If w=A.j(v), and j occurs at branch written position i with binder x_i, derive arm under η[x_i:=v], with r;q_b; conclude r;q_s+q_b. If same choice and no j arm, derive else under the original η with result r;q_b and conclude same total. If different choice or non-case, conclude N;q_s, **no else**. A zero-count declaration cannot have an admitted subject of that choice. Subject/else cannot refer to the arm binder; on failure/cut choose nothing further. The selected body, not the subject payment, is the chosen branch's origin; outside result has structural origin with subject's supplying payment, still A4. Analysis adds no event/debit.

SOURCE ANALYSIS.md l15: “If w is not a case of a, the result is the bare none, the admitted constant, with balances K₁ and state unchanged.” E3-c l67: “An unmapped ordinal of that choice runs else without reading the slot.” INFERENCE: distinction between unmatched ordinal and wrong choice is necessary; case descent preserves the actual payload and lexical binding; all other bodies remain unreached. This settles the E3 trial, not the broader owner question about outside-choice else.

### R11. Definition by rules (a3b-pair)

Premises: f has ordered heads h0,…,h_{m-1} defined on k>0 positions, resolved unique variables per head; obtain and validate args as R4. Commit (1,0) before selecting. Pattern judgment:
* var(x) succeeds with {x↦v};
* con(A,j,[]) succeeds with empty substitution iff value is A.j(ε);
* con(A,j,[p]) succeeds iff value is A.j(v) and p matches v; recurse with subpattern substitution;
* all other shape/choice/ordinal/payload failures mismatch.
Whole head matches iff each ordered position succeeds; merge disjoint resolved variable maps. Prove h_i succeeds, and for every earlier h_r show at least one mismatching position or constructor descent. Then evaluate body i with just its pattern binding environment (ordinary parameter names hidden) deriving r;q_b. Conclude r;S+(1,0)+q_b. If every head fails, conclude failed(f,[v_1,…,v_k],[]);S+(1,0), no body, not normal return. A refused ready call remains budget stop before matching, a failed child prevents matching entirely.

SOURCE MATCH.md l3: “It selects the least written rule index whose whole head matches.” MATCH.md l11: “A head with no subpattern in that constructor requires the empty tuple as its payload.” UNMATCHED.md l5: “Under U2, an affordable ready unmatched call pays its one ordinary work unit before rules are tried.” INFERENCE: structural pattern recursion over finite pattern size determines exact match/substitution; inspection of earliest matching head alone is justified by all earlier mismatches. Full failure preserves paid nearest caller and full ordered argument vector. Selection and failure add zero further cost, as E3-c l69 and E3-b lines 41–42 specify. All-variable head is sufficient for coverage, not required logically; disjoint constructor patterns can also be complete on a specified restricted domain.

### R12. Length

Premise operand obtains t;q. If t=⟨v_0,…,v_{j-1}⟩ then result natural j, append length.tuple cost (1+β(j),β(j)); else return N, append length.wrong-kind at (h(t)+1,0). Conclude q+row. Count positions even if aliases; no recursive size or field read.

SOURCE LENGTH.md l3: “Tuple length is its arity j, the number of top-level positions (L02, L24, L35).” E3-b l36: “Count j positions, including aliases.” INFERENCE: arity header supplies j exactly, result construction includes zero's digit; for wrong kind choose N, including a case with tuple payload (it is still a case).

### R13. Get

Premises t and i obtained in order (S). If t is tuple with j positions and i natural < j, return its existing v_i; append get.inside (2+β(i),0). If tuple and natural i≥j, N, append get.outside Z(t,i); if wrong kind, N, append get.wrong-kind Z(t,i). Conclude S+row. Same price on all valid tuple/natural routes; no field read outside. The range test is after funding; mathematical branch is not a prior digit access permission.

SOURCE GET.md l21: “If t is a tuple of arity j, i is a natural and i < j, get gives the field at position i: the reference in t's field slot at i.” GET.md l25: “The owner chose zero as the position origin.” E3-b l51: “Only an inside hit reads a slot.” INFERENCE: the returned reference selects by ordered index only; failure to satisfy range or kind gives admitted N, not a failure. Stored N at valid position and outside N have same content but different origins; the proof is about content and paired cost, not a witness of which origin occurred.

### Common top and terminal rules

**PROPOSED R0 (entry).** Given admitted plain unary entry f(x), input v, a derivation of f's body under [x:=v] costs q; prepend paid top.entry (1,0), giving q+(1,0). SOURCE E3-b l46: “First event of the admitted unary entry. Bind the input once at Commit.” No price for rereading the already admitted input during admission; a later local read still pays separately.

**PROPOSED Terminal propagation.** Execute children in order until first nonreturn; preserve its original terminal data and prefix and skip all later children and enclosing quote. If body fails, previously committed call stays; if a natural row lacks W or C, retain zero attempted debit and prior prefix (with required reservation release if held). If scheduled after Commit, keep that Commit and inhibit continuation. SOURCE E3-b l25: “A child stop suppresses later arguments and the enclosing quote.” UNMATCHED.md l11: “Propagate the failure without changing the failing definition, payload or held values.” E3-e l122: “Interrupt before normal drops or transfer.” This is sound by decomposition of the same event prefix, not proof that particular physical cleanup succeeded.

**Soundness theorem (conditional; INFERENCE).** Under A1–A6, take a finite derivation tree of R0–R13 and terminal rules. Induct on its height. Children produce actual corresponding content, ordered supplying events, and the stated logical debit by the induction hypothesis; a priced parent's source row applies because its premise decides the exact kind/range/ordered values, and its successful Commit produces the claimed value with its pair. Structural parent uses exactly the selected branch/environment/forward transition, adding no debit. A call body has a strictly smaller derivation tree, even if named by the same definition; the argument/call/body order and producer requirement survive. A failed child is handled by terminal propagation; unmatched is uniquely determined by finite head tests. Thus all finite successful derivations calculate the source-level result and exact pair, with the funding lemma ensuring it occurs under sufficient budgets. Conversely, decompose any finite normally returning admitted E3 logical execution into its first constructor and ordered immediate subexecutions (for a paid call followed by body include the actual head/argument checks). With A3, induction on reached transitions gives a corresponding finite derivation. That gives **relative operational coverage of the finite normal-return fragment**, not proof calculus completeness for arbitrary universally quantified mathematical contracts. It says nothing about matching byte encodings, whether an implementation respects paid-origin checks, whether the actual grant/storage supports a derivation, or whether the supplied document is admissible.

## 3. Recursion and loops written as tail calls

**PROPOSED R14 · Well-founded recursive contract.** For each function f in a mutually recursive component choose domain D_f(v), desired result R_f(v,r), bound B_f(v)∈ℕ² and measure μ(f,v) in one well-founded ordered set. For every input satisfying D_f, use R0–R13 to establish:
1. The next nonrecursive computations and all required matches/branches are defined and correct under their predicates.
2. Every reached call to that component has argument vector u satisfying D_g(u) and μ(g,u)<μ(f,v); use the induction hypothesis only there. Calls to previously proved functions use their contracts.
3. Each branch either returns a result satisfying R_f, or obtains one satisfying the invoked contract(s) and proves R_f from it. It has no unmatched failure or unverified origin. Sum all child/ordinary-call/event pairs and recalled callee bounds; show total ≤B_f(v), taking max of branches if needed.
Then all such starts have finite normal derivations and the asserted paired bound. A proof can instead establish just PC via induction on the finite normal derivation (no measure needed), with recursive specifications used only for completed smaller subderivations, never granting termination.

SOURCE E3-c l69: “Try ordered complete heads from zero each activation, parameters from one, depth from zero.” CALL.md l13: “Equal argument values or repeated target definitions supply no permission to skip a pending call.” DESIGN §15.10: walking via smaller naturals is a **general open** design question there, not an adopted universal termination checker. INFERENCE: induction on the measure gives each recursively invoked callee finite derivation after the proved ordered children, constructing a finite derivation for f itself; use exact charge concatenation (no free body return, free *call*, or event reuse). This is a mathematical induction rule on the source's admitted recursive calls, not a new evaluator admission rule.

**PROPOSED R15 · Tail loop invariant.** For self call in whole-result position, choose invariant I(initial, state) and variant M(state)∈ℕ. Prove entry establishes I, each continuing branch computes the full next argument vector before replacement, preserves I and strictly reduces M, terminal branch establishes Q. Its step pair T(state) includes all tests, reads, argument formation and the one paid recursive call; the finishing pair F(state) includes tests and returned value evaluation. If M(initial)≤L and componentwise T≤Tmax,F≤Fmax on reachable states, a bound is L·Tmax+Fmax (plus wrapper/entry separately). More precise potential: choose vector B(state) with B(state)≥T(state)+B(next) on continue, B(state)≥F(state) on finish; apply R14 with M. Proof by induction on M; semantics identical to a call because only the frame replacement is optimized, not the paid logical event. A non-tail call needs the full post-return suffix and cannot use this loop-frame claim.

SOURCE E3-c l71: “Jump only to self in whole-result position through roots, let bodies and selected continuations with no residual action.” INFERENCE: stage all arguments before replacement, keep lexical identities, paid prefix and entry creator; no proof by overwriting one argument before the next is computed. In a real implementation this clause also requires bounds on visits/frame/ticket identities, not covered by mathematical accounting. No general counted loop is admitted by E3; no mutual-tail jump is asserted.

## 4. Shared elementary price fact

For B≥1 bounding both operand widths, put U(B)=5B+4β(4B+4)+4. Then A,D,H work ≤U(B): 2B+3(B+1)+4p≤U; 2B+B+2(B+1)+4p≤U; 2B+4+2B+4p≤U, respectively. Add/Sub construction ≤B+1 and compare exactly 2. For any reached natural index with width ≤B, get work ≤2+B and construction 0. Length when arity has width ≤B costs at most (1+B,B); case formation on a natural payload costs ≤(B+2,2). The bit-length inequalities follow from natural width bounds and monotonicity. All subsequent arithmetic in bounds is mathematical arithmetic, not execution of an extra Loom operation. Use “β(0)=1” also for empty tuples' arity.

## 5. Three step-by-step paper programs

These are **PROPOSED** readable notations for resolved E3 site trees. Each occurrence is separate; give fresh site IDs during any actual translation, with no sharing unless E3 specifically allows it. Function headers identify formal parameters; branch binders `z` are unused, and choices compare-produced order or built-in option. The only constants are admitted naturals, tags use resolved built-in counts. Plain unary wrappers below make entry legal; every call has k>=1. We supply actual type/kind/measure predicates and coverage, not an assertion of compiled correctness. Every primitive sees a local, literal, get, length or arithmetic expression, no direct analysis or let-body peeling to analysis, so no B14 suspect live operand in these sketches. Admission A1 remains to be discharged for actual encoded documents.

### 5.1 Sum of the first n naturals

```
sum_entry(n) = sum(n, 0)
sum(k, a) =
  case compare(k, 0) of order
    .1(z) => a
    else  => sum(sub(k, 1), add(a, k))
```

P(n): n natural. Q(n,r): r is natural and r=n(n+1)/2. Let S(k)=k(k+1)/2, an integer, S(0)=0, S(k)=k+S(k−1) when k>0 (multiply out, or induct). Use R15 on `sum` with I(k,a): k,a naturals, 0≤k≤n and a+S(k)=S(n). Initially k=n,a=0. Entry and wrapper cost (4,0): entry 1, read n 1, literal 0 1, initial call 1. The call producers are distinct local/literal payments; recursive calls each use two fresh paid primitive commits. No branch binders are read, none is passed. A4 holds the whole run by distinct written position visits, not by distinct mathematical values.

1. At an activation, R2/R1 read k and 0, R9 compares; cost (2,0)+H(k,0). R10 selects .1 iff k=0 (both natural, the only remaining order is greater); otherwise else. No wrong-choice or unmatched branch reachable.
2. If k=0, R2 returns a with (1,0); I gives a=S(n).
3. If k>0, R8 on reads k and 1 yields k−1, cost (2,0)+D(k,1). R7 on reads a and k yields a+k, cost (2,0)+A(a,k). Each call argument obtained in order, then R4 pays (1,0). New state (k−1,a+k), preserving I by S recurrence; M=k decreases. The self call is whole-result through selected else. No extra cost to forward eventual return.
4. By induction n iterations (strictly decrements by 1) and one terminal activation prove Q and totality. Exact body pair recurrence:
   ```
   T(0,a) = (3,0) + H(0,0)
   T(k,a) = (7,0) + H(k,0) + D(k,1) + A(a,k)
                    + T(k-1,a+k)   for k>0
   q_sum(n) = (4,0) + T(n,0)
   ```
   Invariant implies all naturals read or produced ≤max(1,n,S(n)). Put B=β(max(1,n,S(n))), U=U(B). Sufficient allowance:
   W >= 4 + (n+1)(2+U) + n(5+2U) + 1;
   C >= 2(n+1) + 2n(B+1).
   These follow by summing the comparison on all n+1 activations, recursive child reads+rows+call on n steps, final read 1. The base n=0 gives r=0 and exact q=(7+H(0,0).work,2), no subtraction/adder reached. A smaller actual allowance may fund a shorter prefix but cannot falsify Q for an ordinary return.

### 5.2 GCD by subtraction (including zero inputs)

```
gcd_entry(t) = gcd(get(t, 0), get(t, 1))
gcd(x, y) =
  case compare(x, 0) of order
    .1(z) => y
    else =>
      case compare(y, 0) of order
        .1(z) => x
        else =>
          case compare(x, y) of order
            .0(z) => gcd(x, sub(y, x))
            .1(z) => x
            .2(z) => gcd(sub(x, y), y)
```

P(t): exactly ⟨X,Y⟩ with X,Y naturals. Define gcd(0,0)=0 conventionally; for one zero gcd equals the other, for positive pair gcd is the greatest positive common divisor. Q: returns gcd(X,Y). Invariant x,y natural, gcd(x,y)=gcd(X,Y), x+y≤X+Y. Entry wrapper costs (12,0): 1 entry; each get has two reads and in-range index width 1, cost 2+3=5; 1 call. Both get commits serve distinct positions. Recursive call uses one fresh local payment and one fresh subtraction payment; other reads belong to that argument evaluation, not an assignment twice.

1. R9/R10 on x and 0 costs (2,0)+H(x,0). If x=0 return y via R2; by definition Q, including both-zero.
2. Otherwise test y against 0 for (2,0)+H(y,0); if zero, return x, establishing Q.
3. With both positive compare x,y for (2,0)+H(x,y) and exhaustive three arms. If equal return x, their gcd. If x<y, evaluate x local and sub(y,x) from two reads; R8 gives y−x>0. New pair x,y−x preserves common divisors: d|x and d|y iff d|x and d|(y−x), since y=(y−x)+x. The sum drops by x>0. If x>y, symmetrical argument for x−y,y and drop by y>0. Neither subtraction uses a negative or wrong kind. Call cost on either branch is (4,0)+D(larger,smaller): three reads and one Commit, with one sub row; self replacement stages both values first.
4. Measure M=x+y decreases by at least 1 at each recursive step. At M=0 terminal zero branch; at equality or any zero terminal. Thus at most M0=X+Y recursive steps and M0+1 activations. I and terminal facts prove Q. Exact branch recurrence set J(x,y)=(2,0)+H(x,y):
   ```
   G(0,y) = J(0,0)+(1,0)
   G(x,0) = J(x,0)+J(0,0)+(1,0)           x>0
   G(x,x) = 2 J(x,0)+J(x,x)+(1,0)         x>0
   G(x,y) = J(x,0)+J(y,0)+J(x,y)+(4,0)+D(y,x)+G(x,y-x)   0<x<y
   G(x,y) = J(x,0)+J(y,0)+J(x,y)+(4,0)+D(x,y)+G(x-y,y)   0<y<x
   q_gcd(X,Y) = (12,0)+G(X,Y)
   ```
   Here formula names J are for actual ordered comparison pairs, not extra operations; 2 J is pair addition. With B=β(max(1,X,Y)), all encountered natural values have width ≤B; M0 used only mathematically. Sufficient W >= 12+(M0+1)·3(2+U)+M0(4+U)+1, C >= 6(M0+1)+M0(B+1). Costs deliberately generous for early zero/equality. For (6,4) steps (6,4)→(2,4)→(2,2) return 2; (0,0) returns 0, not unmatched or N.

### 5.3 First occurrence search in a list of naturals

Represent list as ordered immutable tuple xs=⟨x_0,…,x_{j-1}⟩, input t=⟨xs,key⟩. Return option.1(first index) if found, option.0(ε) if absent. This is a chosen paper representation, not a claim about the cost of unrelated linked-list representations.

```
find_entry(t) = find(get(t, 0), get(t, 1), 0)
find(xs, key, i) =
  case compare(i, length(xs)) of order
    .0(z) =>
      let y = get(xs, i);
      case compare(y, key) of order
        .1(z) => option.1(i)
        else  => find(xs, key, add(i, 1))
    else => option.0(tuple())
```

P(t): two fields, tuple xs of naturals and natural key. Q: result is option.1(ℓ) where (0\le\ell<j\), x_ℓ=key and every q<ℓ mismatches, or N exactly when no field equals key. Empty list allowed; repeated values allowed. Invariant I: xs,key unchanged, 0≤i≤j, all positions p<i mismatch. Variant M=j−i. Entry wrapper cost (13,0): same two in-range get arguments as gcd, literal zero, paid call, top. Distinct get/get/literal producers; recursive xs and key are separate local read commits and increment is its own primitive paid commit. Let body retains its actual producer; no structural case result used as call argument.

1. R12 after read xs returns natural j and cost (1,0)+(1+β(j),β(j)); R2 reads i first, R9 compares i,j. Combined initial check pair E(i,j)=(3+β(j),β(j))+H(i,j). I limits order to .0 or .1. R10 chooses .0 iff i<j.
2. Otherwise i=j and all positions mismatch; empty tuple formation R5=(1,1), then R6 constructs option.0 at (3,2). This returns N as **normal result**; cost (4,3), even if N exists in the admitted pool. No slot read when j=0 or after last position.
3. If i<j, R13 on local xs and local i reads exactly existing x_i, cost (4+β(i),0), let binds y structurally. Read y and key and compare via R9, combined post-entering branch check L(i,x_i,key)=(6+β(i),0)+H(x_i,key). Result natural equality means x_i=key. On .1, R2 reads i then R6 forms option.1(i), cost (β(i)+3,2); by I this is first index, proves Q. On else (a known unequal natural order), R4 after reads xs,key and R7 of i,1 advances to i+1, cost (5,0)+A(i,1) including call. I holds by unequal test and i+1≤j, M decreases by one. Self call is through selected continuation and let body, whole-result. Continue with unchanged tuple/key.
4. Thus at most j recursion steps and j+1 activations. Exact pair recurrence:
   ```
   F(j) = E(j,j)+(4,3)
   F(i) = E(i,j)+L(i,x_i,key)+(β(i)+3,2)     if i<j and x_i=key
   F(i) = E(i,j)+L(i,x_i,key)+(5,0)+A(i,1)+F(i+1) otherwise i<j
   q_find(xs,key) = (13,0)+F(0)
   ```
   Let B=max(β(j),β(key),1, max_{v in xs}β(v)), empty inner max omitted; all naturals have width ≤B. Initial test per activation ≤(3+B+U,B+2); post-enter test ≤(6+B+U,2); next call ≤(5+U,B+1); finishing branch extra ≤(B+4,3). Charge all four conservatively in each activation: W >= 13+(j+1)(18+3B+3U), C >= (j+1)(2B+8). Proof follows by componentwise sum, independent of where first match is. (For exact accounting no extra constructing length on a miss beyond the last length call.) Empty ⟨⟩ returns N; [5,2,5], key5 returns option.1(0), not 2; [1,5,5],key5 returns option.1(1). None, failure and cut are distinct.

## 6. Completeness, limits, and proposed use

**INFERENCE.** Operational rule completeness for finite normal evaluations (Section 2) is much weaker than proving every true mathematical assertion. We have rules to compose evaluations, prove contracts under user-provided invariants and natural/other well-founded measures, and calculate safe bounds. They do not provide an automatic termination test, an invariant discovery method, a complete assertion theory, or proof of a reader/compiled result. Bare normal-return implications for programs such as `p(x)=p(x)` are vacuous; no finite grant makes that program return. E3 calls cost work and recursion does not silently terminate at a repeated input. This separates PC from TC independently of undecidability claims.

**Concrete gap in a finite rule book.** Even a `return x` program's postcondition can be enlarged by a true arithmetic statement independent of a chosen effective incomplete assertion theory. If we restrict allowed derivations to a fixed consistent recursively axiomatized theory strong enough for arithmetic, Gödel-style incompleteness prevents all true arithmetic postconditions from being derivable generally; this is conditional on the theory and standard interpretation, not an assertion E3 itself has a specified proof kernel. Without fixing such logic, there is no well-defined set of which true contracts are provable; cannot assert a particular true Loom theorem unprovable. The constructive gap here is needing a supplied invariant/measure and discharge of all arithmetic obligations plus A1/A4/A5. Proof by bounded examples alone cannot discharge ∀n. A proof may also intentionally establish only termination on restricted inputs, not universally. A mathematical bound on C counts cumulative logical cells, not peak resident physical bytes; W counts specified tariffs, not host time. No bound here covers private trace size, library admission, host build or source conversion unless independently established.

**SOURCE scope:** E3-f describes checking actual witness files, not proof of general mathematical contracts. OBSERVATION.md V3: “Without a checker record no field is checked.” RESULT.md “An accepting record alone supplies no checked-action totality, literal-check execution or field-admission proof.” Accordingly no installed/compiled equivalence, full resource safety, totality of checker programs or independent review claim is made from this paper.

**PROPOSED next step.** Separate a small assertion-language checker (on resolved trees, with explicit cost recurrence and decreasing proof obligation) from the evaluator. Give it first-match failure and paid-origin side conditions as proof inputs, not a Boolean “good program”. Add source-to-tree and descriptor evidence independently. A useful small regression is two identical content results, one correctly paid and one with a repeated producer or an unpaid tuple position: mathematical value proof agrees, evidence checker must refuse the latter. Prove evaluator refinement separately before advertising that the checker certifies actual source runs.

## 7. One-page desk rules (copy this page)

**Statement:** inputs satisfy P; admitted a3b-pair, no-external-interruption, physical/record capacity separately. PC: if normal return, Q. TC: PC plus prove finite derivation with total allowance <= B (both W,C), no failure. Normal none is a value; pre-entry, unmatched failure, fuel cut, host stop and incomplete record never count as return.

**Recipe:** resolve every binder/choice/head and establish domain. Every child evaluated in written order; concatenate costs, actual references and supplying payments. Any nonreturn stops later premises and parent quote. One price per newly reached priced event, even repeated aliases and intern hits. Never use free structural moves as a paid call producer. Only Commit adds debit. A sufficient total pair covers every prefix.

| Form | Premise / result | Add to ordered child costs |
|---|---|---|
| top entry / literal / name | admitted input or known constant/binding; pass/select reference | (1,0) |
| let | init obtains v; body with x=v, forward body | 0 plus init/body |
| plain call | k>0 arguments, distinct unused valid paid producers; fresh/replaced activation | (1,0) plus body |
| tuple | j obtained fields in order | (∑ h+j+1,j+1) |
| tagged A.j(e) | valid tag, obtained payload | (h+2,2) |
| add natural | x+y | A |
| sub natural | max(x-y,0), including natural zero | D |
| compare natural | order.0/.1/.2 over empty | H |
| wrong-kind binary | admitted none | (h(x)+h(y)+1,0) |
| case analysis | same tag branch with bound payload; same-choice absent branch else; outside returns N | selected body only, no event |
| ordered rules | all earlier heads fail, selected whole head matches; else unmatched paid failure | call (1,0), selected body only |
| length | tuple arity j else N | (1+bits(j),bits(j)) else (h+1,0) |
| get | zero-based field iff tuple and natural index in range, else N | (h(t)+h(i)+1,0) |

h=natural bits, 0 has one bit, every tuple/case contributes 1. a,b natural widths; m=max(a,b); p=bits(2(a+b+2)). A=(a+b+3(m+1)+4p,bits(x+y)); D=(a+b+a+4p+2(m+1),bits(max(x-y,0))); H=(a+b+4+4p+2m·[a=b],2). All rows E3-b. Work checked first; only funded natural arithmetic measures exact construction. No debit from unpaid event; prior paid events stand. Return propagation free; selected binder read paid.

**Recursion:** use decreasing well-founded measure, preserve domain, establish each branch contract, sum actual children plus their bounds. For whole-result self loop: invariant I, natural variant M, step and final cost; future B <= supplied allowance by potential inequalities. Never assume termination merely from self-tail syntax. Separate proof of value from proof of admission, origin, record/native correspondence and physical capacity. Paper theorems are not installed evaluator evidence.

## 8. Reproduction and evidence discipline

Read only the 17 sealed source files and public input manifest; source excerpts were located with line-numbered sed/grep. No repo code imported or run, no C/OCaml build, no network, no solver. Source quotations are from those pinned files. A bounded independent arithmetic cross-check of all three price recurrences and bounds is documented in the closing annex below; it is a sanity check, not the proof itself. The proof obligations discharged above are mathematical under A1–A6; unproved implementation correspondence is not a missing mathematical conclusion. Output binds all delivered text files.

### Annex A · Small separating paper cases for non-value rules

These are deductions from R0–R13, not executed evaluator fixtures.

| Paper case | Required distinction |
|---|---|
| `sub(2,3)` | Returns natural 0; constructed width 1 and two read premises, distinct from selecting N on a wrong kind. |
| `sub(3,2)` with ordered operands | Returns 1; reversing operands changes the returned result. |
| `get(tuple(7,7),1)` | Returns 7 with the second field reference; both written 7 reads charged; tuple form pays three construction cells; get has zero construction. |
| `get(tuple(N),0)` vs. index 1 | First selects stored N, second selects admitted N without a field access; same content not same origin. |
| `case option.0(tuple()) of order ... else => 7` | Subject is not of order; returns structural N, even with else. |
| `case order.2(tuple()) of order .1(z)=>0 else=>7` | Same-choice unmapped ordinal runs else, returns 7. |
| Ordered rules `f(option.0())=1; f(v)=2` | For received option.0(empty), first rule returns 1; for option.0(9), empty-child constructor mismatch applies, second yields 2. For a definition retaining only the first head, option.0(9) yields paid unmatched failure. Empty-child pattern is not a wild card. |
| `g(let x=5; 7)` | Literal 5 still executes, but the paid 7 read supplies the argument; never substitute initializer origin. |
| Same successful call argument content in two positions | Two distinct earlier commits, not one origin counted twice. |
| Finite grant that cuts natural arithmetic before measurement | Do not infer an observed construction size from the mathematical result; only width-derived deficit set/status and exact symbolic expression on the work cut. |

For the first-match example, if the ready call is unaffordable the outcome is a work cut **before** inspecting heads. A head order swap changes option.0(empty)'s result from 1 to 2, with matching itself free in E3; shape tests therefore matter even where the charge agrees.

### Annex B · Bounded arithmetic replay (actual, independent desk sanity check)

Command: `flock queue-check.lock bash -c 'ulimit -v 1048576; python -B <script>'` (shared lock at workspace root; script below). Compared an ordered event list against grouped pair recurrence, the returned mathematical answer against an independent formula/std-library gcd/list search, and exact pairs against all claimed safe bounds. No imported evaluator. Both calculations share the source-derived tariff function; independence is in the event-list versus grouped recurrence accounting and the answer oracle. Finite controls only, not full proof. SUM n=0..128; GCD all X,Y=0..32; FIND every tuple length 0..5 from each of two 3-element alphabets, four keys per tuple (including absent key 999). This covers zero/empty, first/last/absent matches, repeated values, several widths and many subtraction steps.

```text
sum, gcd, find: [129, 1089, 2912] PASS 4130 of 4130
source hashes 17
43 source quotations exactly matched across 17 sealed input files
```

Full bounded script:
```python
# Desk-only arithmetic check. No compiler or repository imports.
from itertools import product
from math import gcd
def bits(x): return max(1,x.bit_length())
def total(*qs): return tuple(sum(q[i] for q in qs) for i in (0,1))
def price(op,x,y):
    a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
    if op=="a": return (a+b+3*(m+1)+4*p,bits(x+y))
    if op=="d": return (2*a+b+4*p+2*(m+1),bits(max(x-y,0)))
    return (a+b+4+4*p+(2*m if a==b else 0),2)
def A(x,y): return price("a",x,y)
def D(x,y): return price("d",x,y)
def H(x,y): return price("h",x,y)
def U(b): return 5*b+4*bits(4*b+4)+4
def dominates(bound,q): return bound[0]>=q[0] and bound[1]>=q[1]
# Event ledger independently enumerates written reads, calls, primitives
# and formations in left-to-right reach order; recurrence sums groups.
def ledger_sum(n):
    out=[(1,0)]*4
    k,a=n,0
    while True:
        out.extend([(1,0),(1,0),H(k,0)])
        if k==0:
            out.append((1,0)); return a,total(*out)
        out.extend([(1,0),(1,0),D(k,1),(1,0),(1,0),A(a,k),(1,0)])
        k,a=k-1,a+k
def recur_sum(k,a):
    if k==0: return total((3,0),H(0,0))
    return total((7,0),H(k,0),D(k,1),A(a,k),recur_sum(k-1,a+k))
def ledger_gcd(x,y):
    out=[(1,0),(1,0),(1,0),(3,0),(1,0),(1,0),(3,0),(1,0)]
    while True:
        out.extend([(1,0),(1,0),H(x,0)])
        if x==0: out.append((1,0)); return y,total(*out)
        out.extend([(1,0),(1,0),H(y,0)])
        if y==0: out.append((1,0)); return x,total(*out)
        out.extend([(1,0),(1,0),H(x,y)])
        if x==y: out.append((1,0)); return x,total(*out)
        if x<y:
            out.extend([(1,0),(1,0),(1,0),D(y,x),(1,0)]); y-=x
        else:
            out.extend([(1,0),(1,0),D(x,y),(1,0),(1,0)]); x-=y
def J(x,y): return total((2,0),H(x,y))
def recur_gcd(x,y):
    if x==0: return total(J(0,0),(1,0))
    if y==0: return total(J(x,0),J(0,0),(1,0))
    q=total(J(x,0),J(y,0),J(x,y))
    if x==y: return total(q,(1,0))
    if x<y: return total(q,(4,0),D(y,x),recur_gcd(x,y-x))
    return total(q,(4,0),D(x,y),recur_gcd(x-y,y))
def ledger_find(xs,key):
    j=len(xs); i=0
    out=[(1,0),(1,0),(1,0),(3,0),(1,0),(1,0),(3,0),(1,0),(1,0)]
    while True:
        out.extend([(1,0),(1,0),(1+bits(j),bits(j)),H(i,j)])
        if i==j:
            out.extend([(1,1),(3,2)])
            return ("none",),total(*out)
        out.extend([(1,0),(1,0),(2+bits(i),0),(1,0),(1,0),H(xs[i],key)])
        if xs[i]==key:
            out.extend([(1,0),(bits(i)+2,2)])
            return ("found",i),total(*out)
        out.extend([(1,0),(1,0),(1,0),(1,0),A(i,1),(1,0)])
        i+=1
def recur_find(xs,key,i):
    j=len(xs)
    q=total((3+bits(j),bits(j)),H(i,j))
    if i==j: return total(q,(4,3))
    q=total(q,(6+bits(i),0),H(xs[i],key))
    if xs[i]==key: return total(q,(bits(i)+3,2))
    return total(q,(5,0),A(i,1),recur_find(xs,key,i+1))
counts=[0,0,0]
for n in range(129):
    v,q=ledger_sum(n); s=n*(n+1)//2
    b=bits(max(1,n,s)); u=U(b)
    assert v==s and q==total((4,0),recur_sum(n,0))
    assert dominates((4+(n+1)*(2+u)+n*(5+2*u)+1,2*(n+1)+2*n*(b+1)),q)
    counts[0]+=1
for x,y in product(range(33),repeat=2):
    v,q=ledger_gcd(x,y); m=x+y; b=bits(max(1,x,y)); u=U(b)
    assert v==gcd(x,y) and q==total((12,0),recur_gcd(x,y))
    assert dominates((12+(m+1)*3*(2+u)+m*(4+u)+1,6*(m+1)+m*(b+1)),q)
    counts[1]+=1
for alphabet in ((0,1,2),(0,128,255)):
    for j in range(6):
        for xs in product(alphabet,repeat=j):
            for key in (*alphabet,999):
                v,q=ledger_find(xs,key)
                expected=("found",xs.index(key)) if key in xs else ("none",)
                b=max([bits(j),bits(key),1]+[bits(x) for x in xs]); u=U(b)
                assert v==expected and q==total((13,0),recur_find(xs,key,0))
                assert dominates((13+(j+1)*(18+3*b+3*u),(j+1)*(2*b+8)),q)
                counts[2]+=1
print("sum, gcd, find:",counts,"PASS",sum(counts),"of",sum(counts))

```
