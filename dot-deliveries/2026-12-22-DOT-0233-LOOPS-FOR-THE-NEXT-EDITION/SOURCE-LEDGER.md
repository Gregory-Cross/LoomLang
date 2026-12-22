# Source sentence ledger (SOURCE excerpts with standing)

Current pin and 0221 predecessor in INPUT_BINDINGS. Context lines retained verbatim to avoid stripping paragraph tags. Entire LOOP and CASES-LOOP are reproduced with line anchors (including fixtures), since their statements are jointly relevant. Keyword candidates outside the selected list are enumerated separately as non-operative or incidental; general companions are included at rules referenced by the proposal. TURN.md, RECORD-CONTRACT and other links absent from 14 inputs not accessed.

## docs/design/DESIGN.md

- L140 (strict call example (decided)):

    At a term not yet a value a rule is used only where §8.6 lets the planner move, share or drop that term. Putting a body in place of a call keeps each argument bound: arguments run in the reference order and the body sees their values; a binding is removed only as §8.6 allows for its term. Derivations, and $\mathsf{yes}$ by computation (§14.8), use rules in this reading only. Case: `f(0) = 0`, `f(x) = 1` read with no condition give `0 = 1`; `discard(x) = unit` makes `discard(loop())` return where its run never does. `[decided]` Read rightly, the second rule of `f` has no instance at 0, and `discard(loop())` runs its argument, which never returns.

- L285 (meaning/run agreement illustration (mixed proposed/decided/open)):

    Each law $\varphi$ of $T$ becomes a claim with statement $\hat\iota(\varphi)$: the law's statement, with the definitions it uses, carried through the map; never given by the map. Where $\iota$ gives a defined symbol $g$ its own image, that $\iota(g)$ agrees with $g$'s definition carried through is a further claim. `[decided]` Open: what this claim says where $g^{\iota}$ does not exist (§1.40). `[open]` Until that is settled the claim reads unknown there. `[proposed]` If $d$ derives $\psi$ from laws $\varphi_1, \dots, \varphi_n$ of $T$, $\hat\iota(d)$ is evidence for $\hat\iota(\psi)$ with assumptions $\hat\iota(\varphi_1), \dots, \hat\iota(\varphi_n)$. `[decided]` Its assumptions also hold what $d$ took from the declarations of $T$: for each case split, that the declaration gives every value; for each induction, that every value is built from the constructors; for each direct use, that two constructors or declared values differ, or that a constructor is one to one. At home the declarations settle these. At $\iota$ each is a claim, owed only by a derivation that used it. A step by a rule of a defined symbol needs again at $\iota$ what let the rule apply. A yes that a run gave at home is not carried. `[decided]` For such a step this is the carried premises of §1.5: the arguments have values, the call is ready, the pattern matches, and no earlier rule does. The step's own conclusion is never its support (§4.5). Where the symbol has an image of its own, the step also rests on the claim that this image agrees with the definition carried through. Case: `f(A) = 0`, `f(x) = 1`, with $A$ and $B$ sent to one value. The step `f(B) = 1` finds that the earlier rule now matches, and gives no support. Wherever $d$ used that a term has a value, in the sense given below, its image must have one in that same sense. Case: $c = c$ holds at home for a constructor $c$, and is false where $\iota$ sends $c$ to a term that never returns. `[proposed]` A term $t$ *has the value* $v$ at given values of its variables when every run of $t$ there returns $v$, from every state of the sequences and of the counts that name new things, and the run makes no request, writes no sequence that existed before it, and consumes no use-once value bound outside $t$. An equation $s = t$ in a law is true at given values when one value is the value of both sides there. Otherwise it is false there. So $t = t$ says that $t$ has a value. $s \simeq t$ is another statement: the two runs agree as §8.10 compares runs. "Equal where either side has a value" is written $(s = s \lor t = t) \Rightarrow s = t$. (the project owner's choice) `[decided]` For $s \simeq t$ each side runs on its own from the same state. Every run that either side allows must agree with some run of the other, with the names of new things matched (§21.8). `[proposed]` Two runs that never end agree when their whole sequences of requests agree, in order, and their consumption does; a run that ends agrees with no run that never ends. Two runs that end must also leave the same contents, names matched, in every sequence that existed before them, that their result or payload reaches, or that is held, at any depth, in the contents of such a sequence. One matching of names serves the whole comparison: it is one to one, fixes every sequence that existed before the runs, and keeps the order of those compared that were made in them (as in §18.2). This says when $s \simeq t$ is true. It changes neither the conclusions of a comparison (§8.10) nor what §3.18 leaves open. Controls: `write(s, 0, 1) ≃ write(s, 0, 2)` is false, and so is `write(s, 0, make(1, 0)) ≃ write(s, 0, make(1, 1))`; printing `a` for ever does not agree with printing it once and then looping. `[proposed]` Open: what $s \simeq t$ asks of the contents at a request, which a handler may read or change before it replies. `[open]` A fuel cut or a resource stop by itself settles neither $s = t$ nor $s \simeq t$; what the completed part of the run already shows stands (§8.10). `[proposed]` A derivation that uses $t = t$, or puts $t$ for a variable, needs "$t$ has a value": either it derives this from its other assumptions, or this is among its assumptions $\varphi_i$. (derived from the reading of $=$ above) `[decided]` One claim for each symbol that $t$ applies (constructor, operation or defined symbol), that its image has a value at all values, gives this for terms without binders. `[proposed]`

- L649 (loop-code tracking relation OPEN):

    Open: where one side takes steps the other does not, the relation holds across them, and a measure $\mu$ in a well-founded order falls at each, so neither side stalls the other for ever. Code for a term with a loop is a name for it only under this clause. `[open]`

- L1491 (block lowering PROPOSED (paragraph standing)):

    - A block states its entry locals and uses only those and its own. It ends in an exit or a branch (on a case number or not) to a block of the same definition, handing over exactly that block's stated locals. A loop is a block branching back; an evaluated definition's counted loop is lowered so, without a call.

- L1497 (tail-call eligibility PROPOSED; excludes counted loops):

    **Self tail calls.** Judge each site once on the admitted program, including its guards and checks, independently of the build. A call whose resolved target is the enclosing definition is a *self tail call* exactly when it lies outside bound arguments and counted loops, gives the whole body’s value and leaves no operation, binding, guard, result check, memo installation or handler to run in the calling activation. Start at the root of the definition or of each rule body and descend only into a let body or the arms and else of a case analysis. Finishing a use-once value counts as an operation. Giving up an ordinary local handle (§10.9) leaves no operation of the program to run. `[proposed]` A result map requires a [check](../spec/evaluator/RESULT.md) on return and a memo mark requires a [completion record](../spec/evaluator/COMPLETION.md) on a successful miss, so calls to either kind of definition never qualify. `[proposed]`

- L1609 (positive events and finite free work PROPOSED):

    For a paired invocation, each reached reference event spends at least one unit of work when committed. A finite administrative transition such as forwarding an obtained value may be folded into that event. Between paid events, including before the first one, the admitted syntax and the profile give a finite bound on control and price calculation. No recursive entry, loop turn, unbounded preparation or publication can occur on a cycle of free transitions. Thus there are at most $W_0$ committed events and at most one terminal unpaid attempt. Waiting for an external answer leaves a recorded request; no wall-clock deadline follows. Construction can end the reference run earlier. Either allowance cut in a checker gives unknown. `[proposed]`

- L1825 (future test OPEN):

    | Owed: higher-order terms, local state, non-termination and effects in the theorem that a representation carries through a term. | The same search with those term shapes. The clauses of §3.15, §3.17 and §3.18 are tried there for the first time: a handler that resumes twice, one that never resumes, a realiser that runs out, a loop, and a run that does not end `[open]` |

- L1865 (counted loop core DECIDED; other clauses mixed):

    Definitions are first-order. Core expressions are variables, values, primitive applications, calls, let and the counted loop. `[decided]` The evaluator includes left and right shift, AND, OR and XOR. `[decided]` Their rules and charges await review. The rule text for the six kinds of value (§16.1, where four of the kinds are adopted), `tuple(e, ..)`, `name.j(e)` and the primitive table are proposed; `compare` gives a case of `order`, `same` and `member` a case of `truth`, `divmod` the tuple (quotient, remainder). `[proposed]` The evaluator holds finite sequences, not arrays: a sequence is mathematics, an array a representation of one, which belongs to representation; bytes stay as they are, not decided by this. `[decided]` For the first build the sequence rules are out under §19.2, with the starting-state part of the run record: no `make`, `contents`, read at a position, write or `same`; linked immutable tuples carry the frames, the state and the trail. `[decided]` Here the values used as expressions are the occurrences $u$ for which $\mathrm{Lit}(u,v)$ holds. This means the applicable profile admits that occurrence as a literal denoting the already identified value $v$ (§15.11). This includes natural and byte literals and any supported literal reference to a composite. The letters $u$ and $v$ are notation in the rules only. In expression position a written `tuple(e, .., e)` or `name.j(e)` is always a formation, even with literal operands or an existing equal node. Neither form nor a variable satisfies $\mathrm{Lit}$. In value position the full grammar of $v$ remains, including nested data, sets and sequences (§16.1). Where admitted, a set literal keeps its members in value position. A program literal contains no sequence (§17.3). `[proposed]`

- L1869 (judgment parameterized, price open PROPOSED):

    **§15.3 Judgment.** Write $\eta,\sigma\vdash e\Downarrow^{k\to k'}r\dashv\sigma'$. The environment, sequence state and run-local memo pass through the judgments in written order. In the paired profile $k=(W,C)$, $k'=(W',C')$, and $r$ is a value, an allowance cut with its reason and held account, or, where a reached call can fail (§10.1, §10.3), a failure with its payload and held account. The charges $q,c_{\mathsf{var}},c_{\mathsf{lit}},c_{\mathsf{call}},c_{\mathsf{turn}},c_{\mathsf{tup}},c_{\mathsf{con}}$ in these rules are pairs. A scalar work-only event fee $n$ abbreviates $(n,0)$. The fee for a loop turn may depend on the index of that turn (§15.4). Affordability $q\le k$ means both component inequalities. Subtraction is componentwise and is defined for payment only when both hold. Failure of affordability is $\neg(q\le k)$, including incomparable pairs. The judgment is parameterized by the meter profile. In the scalar milestone B profile $k,k'\in\mathbb N$ are the fuel before and after and $r ::= v \mid \mathsf{oof}$ (out of fuel). Its charges are naturals of the meter. These abstract rules leave $c_{\mathsf{var}}$, $c_{\mathsf{lit}}$, $c_{\mathsf{tup}}$ and $c_{\mathsf{con}}$ to the applicable table. An unspecified charge cannot be read as zero. The provisional §15.6 table gives prices for the local read, literal and tuple in the partial first build. General case construction is outside that build. In the paired profile, $\mathsf{oof}$ in these rules and elsewhere in the design names either allowance cut. `[proposed]`

- L1885 (meter propagation PROPOSED; primitive decisions separate):

    (P-Con) If $e \Downarrow^{k \to k_1} v$ and $k_1 \ge c_{\mathsf{con}}(v)$, then `name.j(e)` $\Downarrow^{k \to k_1 - c_{\mathsf{con}}(v)}$ `name.j(v)`. `[proposed]` In P-Prim $s_1$ is the state after the arguments, including sequence contents, the fresh-name count and the trail where applicable. On payment, $\delta$ yields $w$ and the conclusion returns state $s_2$ (§§16.5–16.6, 17.4). A pure primitive preserves that state. `[proposed]` No primitive fails. `[decided]` Under the stated meter profile the result is $\mathsf{oof}$ when a premise gives $\mathsf{oof}$ or the fuel left is below the charge of the event reached: a variable, a literal, a tuple, a case, a call or a loop turn. `[proposed]` It is $\mathsf{oof}$, with nothing built, when a primitive's charge exceeds $k_1$ or cannot be worked out. `[decided]`

- L1889 (bound then seed DECIDED with P-For):

    **§15.4 The counted loop.** $e_1$, then $e_2$, run once before the loop.

- L1891 (P-For DECIDED (following tag)):

    $$\frac{\eta \vdash e_1 \Downarrow^{k \to k_a} n \quad \eta \vdash e_2 \Downarrow^{k_a \to k_0} w_0 \quad n \in \mathbb{N} \quad \forall i < n:\ k_i \ge c_{\mathsf{turn}},\ \eta[x := i, y := w_i] \vdash e_3 \Downarrow^{k_i - c_{\mathsf{turn}} \to k_{i+1}} w_{i+1}}{\eta \vdash \mathtt{for}\ x < e_1\ \mathtt{from}\ y = e_2\ \mathtt{do}\ e_3 \Downarrow^{k \to k_n} w_n}\ \textsf{(P-For)}$$

- L1893 (index order DECIDED):

    `[decided]` Case: a loop with bound 2 records its counter as 0, then 1 (other bounds: §16.6). `[decided]`

- L1895 (paired positive turn construction PROPOSED; numeric work OPEN):

    In the paired profile P-For reads $c_{\mathsf{turn}}$ as the pair $c_{\mathsf{turn}}(i)$ for turn $i$, determined for the actual turn before the body starts. Its work is positive, with the work schedule still to be chosen. Its construction includes the logical digits of the natural index supplied to the body. A zero bound has no turn or index construction. The case above and the rule for a bound outside the naturals keep their original scope. `[proposed]`

- L1903 (flat scalar fee PROPOSED; exact loop-turn charge left to specification DECIDED):

    **§15.6 The meter.** A call and a loop turn each charge 1, that is $c_{\mathsf{call}} = c_{\mathsf{turn}} = 1$; a primitive charges by the bit length of its arguments (numbers under review). `[proposed]` The charge for a loop turn is left to the evaluator's specification. `[decided]` For the full per-primitive tariff, let $a_p(v)$ denote the argument contribution for that value and operand in profile $p$. For a natural this can be its bit length. The active primitive, profile and state are implicit:

- L1954 (default loop DECIDED, smaller recursive alternative OPEN):

    **§15.10 Walking a term.** The counted loop is the default. No primitive gives the size of everything a case or a tuple holds below its top, so a total definition walks a term only when handed a bound, or the term as a tuple of its nodes in order, since a tuple has a length. Otherwise the kernel's graph walks are checkers run with fuel. `[decided]` Open: the alternative, a definition that may call itself on what one case or tuple argument holds, or on a smaller natural; test in §14.10. `[open]`

- L1971 (private counter versus constructed index PROPOSED):

    A sequence position overwrite changes an existing slot. Any new payload constructed beforehand pays at its own event. The write's history record must fit §15.13 before publication. The snapshot returned by contents is a logical tuple copy, including every position. Scope and fresh-name identity still follow §§17.2–17.4. A control counter that stays private belongs to the frame account. A turn that presents its new natural index to the body counts that natural once for that turn. Sets, sequences, general memo and host interaction keep their existing build scope. `[proposed]`

- L2071 (zero bound DECIDED):

    | `for x < 0 from y = 7 do ..` | no turns; the value is 7 | `[decided]` |

- L2072 (nonnatural result DECIDED):

    | A loop bound that is not a natural | the loop does not run; its value is `none` | `[decided]` |

- L2075 (none identity DECIDED; bound/seed order on wrong kind PROPOSED):

    `none` is the built-in `option.none` holding the empty tuple. A read returning a stored `none` cannot be told by its result from an out-of-range read, so a program that stores `none` checks the length first. `[decided]` An edge result is charged its arguments and one. `[proposed]` A loop whose bound is not a natural has still run $e_1$ and then $e_2$, once each, and what they did stands; only its turns are left out: if $e_1 \Downarrow^{k \to k_a} v_1 \notin \mathbb{N}$ and $e_2 \Downarrow^{k_a \to k'} w_0$, the loop gives `none` with fuel $k'$ (Q-ForNone). `[proposed]`

- L2077 (general paired none/edge pricing PROPOSED (not Q0 override)):

    For the paired schedule an edge that selects the already admitted none pays the specified argument and work charge and has zero construction. An edge that builds a value gives that construction's exact logical size and reserves the result and any scratch under its own row. Thus the tuple returned by division by zero still pays for its header and both slots. An out-of-range write publishes no trail entry. `[proposed]`

- L2144 (deferred replay schedule account PROPOSED):

    The meter schedule specifies the four parts of a primitive charge, its four charging stages, the charged comparison and search events (§16.7), and rules for an edge result and a loop bound that is not a natural. The write and `contents` entries above are owed. They use no last-place state, initial position or charge. `[proposed]`

- L2170 (recovery/restored loop state deferred/proposed):

    In the deferred account, a kept point $K$ is the rest of the run from there, as a value. Restored at $K$: bindings, frames, loop state, handlers, activation and use-once information, the memo's entries, the result so far, and the contents $\sigma_K(\xi)$ of every sequence $\xi$ reachable at the point, where $\sigma_K$ is the sequence state there. Never restored: the count that names new sequences.

- L2543 (maker provenance PROPOSED; outside unrestricted fragment):

    - the projection must distinguish different production occurrences even when constructor, payload and final counts are equal, repeated occurrences in a loop included; constructor kind or creation ordinal alone is insufficient;

- L2835 (OPEN work invoice and safe advance bound):

    - What should both builds charge for a loop turn, and in the paired profile, which work invoice and safe advance bound apply to a turn that supplies its index to the body? (§§15.4, 15.6, 15.11)

- L2839 (OPEN recursion replacement):

    - Should recursion on a component or smaller natural replace the default counted loop given a bound or the nodes? (§§14.10, 15.10)

- L2946 (future test, not loop rule):

    - For higher-order transport, local state, effects and nontermination, extend that search to a handler resuming twice or never, an exhausted realiser, a loop and a run without end. Exercise unilateral steps, resource stops and the whole-run relation. (§§3.15–3.18, 14.4, 14.10)

## reference/ocaml/PROGRAM-INPUT.md

- L68 (SOURCE reader/form restriction; not loop semantics):

    A **tool error** exits with code 2 and a diagnostic on stderr. A reader refusal reports the first byte after which no suffix could make the document valid, or the end offset if input ended too soon. Coordinates count original bytes from zero. The JSON Pointer names the pending or just-completed child. Before a member name closes it names the object. At the closing quote of a repeated name it names the repeated child. A missing colon or value names the pending child. A bad delimiter after a value names the completed child. After an array comma the next index is pending. Trailing input names the root. The root pointer is empty, and member names escape tilde as ~0 and slash as ~1. Earlier completed values may already have produced probe steps. A fault established before execution produces zero canonical records. A guard can also receive a malformed truth value during execution. In that case stdout can already contain private records. Exit 2 voids the entire prefix. Consume a program purchase only after exit 0 and its complete projection or pre-entry report. The regular image writes its diagnostic to stderr. The probe writes the steps already taken and the diagnostic as its last line, with no closing count. This includes multiple established pre-entry faults (including missing rows at multiple operations, one faulty catalogue case reached from a root, including a reserved root, along two paths, an unresolved analysis choice together with a repeated branch number, and a linked-exact selection with both an unknown occurrence and a visit of zero), a local whose written name is the name of two binders in scope (a branch binder and a rule variable, as above: the written form does not say which is read), nullary calls under a call profile, non-unary calls in the B4 trial without `rule_mode`, a constructor pattern with more than one subpattern, and crossing any of the following root bounds. With `admission_mode`, the offered inputs and literals share one walk of at most 100,000 entries. Each visit counts, including another visit to the same label. The reserved walk has its own limit of 100,000 fresh labels. It also counts grounds along reserved paths, with a separate saturation limit of 100,000 grounds. The first addition above that limit gives the walk error. When neither walk exceeds its bounds, the multiple-fault diagnostic gives the exact sum of the offered and literal grounds, the reserved grounds and any other established grounds. This sum can exceed 100,000. For example, one offered ground and 100,000 reserved grounds give a count of 100,001. Moving the offered ground to the reserved list gives the walk error instead. Each path from a root to a faulty case gives that case's grounds once, including paths through catalogue labels shared by paths from the same root or from different roots. For B4 programs with formations, the tool classifies the start before entry by one procedure, in this order after the document check. It collects the established grounds, each from the document alone: no ground reads an operand's form, the order in which anything is read, or another fault of the document (the one dependence is the pages': a name without a single declaration establishes no ground that needs its count). It reads the argument forms from the resolved syntax and call contexts, starting at the entry, and classifies every formation operand. It decides by one table: the number of grounds against the kinds of operand present. The pass records diagnostics at formation operands. Without rule_mode it also records a diagnostic for a call back into an open context, even when no operand uses the result. The table's covered column applies when neither diagnostic kind is present. One is an operand with an uncovered contribution outside G28: an ordinary case, for which the descriptor has no row. The G28 report is frozen for its program offered a natural, at its outer operation alone; the same program with any other offer, a program that differs from it in any name, and any other operand get this diagnostic. The other is an operand whose form this text does not establish: what an analysis or a rule body returns; what a branch binder or a rule variable holds; the result of a constructor that admission refuses or whose choice has no single declaration (its payload is an operand like any other, and a fault in one constructor leaves every other operand's kind as it is); a root that admission refuses, of which no form is read; `option.0` of a payload of such a form, which is a case, the built-in none or an ordinary one (so `option.0` of that case in turn is an ordinary case, an uncovered contribution); and, with `rule_mode`, what a call returns into a context, a definition with the forms of its arguments, that is still open on the call's own path from the entry. That last is this text's limit on recursion: it makes no calculation of what a recursion returns. Nothing obtained below such a call is used anywhere else: what a context returned is kept for another call only if reading it met no context open above it, and only for a call path that holds none of the contexts read; otherwise the context is read again on the new path. Every formation operand is classified on every call path the written calls give from the entry, and the kinds a program has are those found on any path, so they do not depend on the order of its operands, of its definitions, or of the calls that reach a definition; the diagnostic named is the first met in written order. The entry counts as the first context evaluation. Each subsequent cache miss that starts reading a body counts once. An open-context cut or a usable cached answer costs zero evaluations. Attempting evaluation 100,001 gives a tool error before that body is read. Where the offered handle is unadmitted, which is a ground of its own, no input is known: the entry's parameter then has no established form (the installed text, whose trials offer naturals, reads a natural there), so the pass holds an uncovered contribution only where one stands whatever is offered, and the G28 report needs the admitted natural. Neither diagnostic is a ground. With no established ground, the diagnostic is the tool error. Beside exactly one established ground, a form that is not established does not withhold that ground's report: the ground stands whatever the form is (CHOICE.md: "Independently established grounds may still be reported"), and the start does not enter either way. An uncovered contribution does withhold it, and its diagnostic stays: it is a candidate for a second refusal whose report the pages fix for G28 only, and a report of the one ground would rank that ground first. Beside several established grounds the diagnostic of several grounds is given. The pass carries no semantic ordering or rule for counting failures across call contexts. A definition the entry does not reach has no operand obligation (a fault of one of its constructors is a ground all the same), and neither has the body of a rule that no run can select (the live sites, below). With `rule_mode`, neither has a recursion whose result no operand takes. Without `rule_mode`, a call that recurs with the same argument forms into a definition still being traversed has a diagnostic of the second kind, as in the installed text, whatever takes its result.

- L73 (SOURCE unmatched-call protection; loop-operand failure propagation not yet specified):

    - An operand of a live primitive or arithmetic operation, or the bound, seed or body of a live loop, in a reached definition, may end in an unmatched call. The pages give no propagation rule for those positions. UNMATCHED.md does cover a tuple field, case payload or analysis subject. There the same committed failure goes outward with its arguments, held values, prefix and balances. No later field, enclosing formation quote, branch selection or payload binding follows the failure. Propagation adds no event, charge or unwind record. The separate argument-form check still applies. A call may end so when its target may: a definition none of whose rules has an unconditional head, or one that calls, at a live site, a definition that may. One kind of call is decided before entry instead. An argument site that is a literal, or a read of the entry's parameter while no reached call targets the entry, names the same catalogue value in every activation. A call to a definition by rules whose argument sites are all of that kind selects the same rule in every run, the first whose head matches those values as the run's matcher decides it; the call is then judged by that rule's body alone, and it ends unmatched when no head matches. An argument that reaches the call any other way (through a let, a definition with a root, a branch binder or a rule variable) is not decided before entry, and such a call is judged by its target. So is every call to a definition with a root, also when that definition only wraps a decided call. A rule that stands before the first unconditional head counts as live, also when every written call selects another rule, and so do every branch and the fallback of a live analysis, whatever its subject. Where the profile prices calls, the arity check examines every retained call, live or not. On B8 a retained call lacks an operation row. A written site outside the B8 walk is discarded before the operation-row check. The unmatched-call check protects these operand positions if a future profile admits both the operation and calls that can fail this way.

- L178 (SOURCE historical transport/profile boundary):

    A start with the member `reading` uses the `program` transport and either `b13-pair` or `a1-add-pair`. The latter requires `reading` equal to `metered` and excludes counted loops. The B13 rules are in [Fueled runs](../../docs/spec/evaluator/FUELED-RUN.md), its cases in [B13 cases](../../docs/spec/evaluator/CASES-CERTIFICATE-RUN.md). Every definition is unary and has a root. The forms are `local`, `literal`, `call`, `let` and the three forms below. Any other form is a tool error. It has none of the modes `admission_mode`, `rule_mode`, the guarded forms or `builtin_pool`.

- L180 (SOURCE historical forms table):

    | Node | Meaning |

- L181 (SOURCE historical forms table):

    |---|---|

- L182 (SOURCE historical forms table):

    | `["prim", "sub", [left, right]]` | Evaluate the left site, then the right site, then subtract, stopping at zero. |

- L183 (SOURCE historical forms table):

    | `["prim", "add", [left, right]]` | This spelling of Add requires the `metered` reading, including for diagnosis on `b13-pair`. Evaluate left, then right, then add on `a1-add-pair`. On `b13-pair` each written Add lacks a price row, even in an unused definition. |

- L184 (SOURCE historical forms table):

    | `["for", bound, seed, body]` | Evaluate the bound site, then the seed site, each once. The body site would run once for each index below the bound, with the binders `<site>.x` (the index) and `<site>.y` (the value so far). |

- L188 (SOURCE A/B unpriced reading, not installed paid turn):

    | `reading` | `metered` for a program that writes no counted loop. On `b13-pair`, use `A` or `B` for a program that writes one. The profile gives a turn, one pass through a loop's body, no price, and the two readings of that gap are two starts. The evaluator refuses a reading that its program does not call for, so neither stands in for the other. |

- L191 (SOURCE historical hook restriction):

    | `context.schedule` | `"no-external-interruption"`, or `{"selection": [definition, occurrence, visit], "after": "before-quote", "cause": …}`: the visit is reached and the run is interrupted before its quote. Select a positive visit to a priced site (top entry, local, literal, call, Sub, or Add on `a1-add-pair` only). The visit need never occur. Neither metered profile accepts a stop after hold or commit. |

- L193 (SOURCE E1 loop-free):

    The [E1 edition](../../compiler/m2/editions/E1/EDITION.md) adds one executable row to the loop-free metered operations. For an otherwise valid metered start with no other ground, a single missing Add row on `b13-pair` yields a located `missing-operation-row` profile report before entry, without a projection or reader answer. Two such occurrences give two faults and a tool error. Observer selection does not buy a price row. For metered mixed examples the replay harness checks the descriptor digest in the qualified key before invocation.

- L199 (SOURCE A: conditional boundary, no projection):

    *Reading A* runs the program. A zero bound returns the seed. A reached turn ends the records with an `unpriced-boundary` line, which holds what the run established and, beside it, what holds under every price the assumptions T1 to T4 allow. There is then no public projection. Where the turn itself may be paid, the line also gives the stop of the least such price. If under that least price the run returns or meets the scheduled stop, a higher price still cuts at the turn, and the pages define no conditional answer. The boundary line then keeps everything the run established, its `continuation` and `conditional_purchase` have the status `conditional answer undecided`, and the `check-reader` line has that status and a null `answer`. The search for that stop counts its events. Past 4,004 it gives up, and the same three places have the status `CAPPED` and the bound instead. Neither status is an answer. The exit code is 0 in both cases, because the records are complete: read the status.

- L201 (SOURCE B: pre-entry missing row):

    *Reading B* asks for a price row of every written operation before entry, so a program that writes a loop is refused as a missing configuration row.

## compiler/m2/editions/E3/EDITION.md

- L11 (SOURCE E3 offer exclusions: rejects loop; trial extension NOT installed):

    One M2-offer-1 document per file, as in mixed/MixA.json and MixB.json. Use the image child framing from E2, nonempty UTF-8 JSON followed by LF and EOF, at most 8,000,000 bytes including LF. A non-LF after 7,999,999 payload bytes ends intake incomplete (3). Empty, missing LF within bounds or trailing data is invalid (2). Preserve independent transport and storage faults. No corresponding new reference limit. Bind batch/start, one serial-root context, export b, one admission map, one offered handle, a required grant object containing any subset of W and C with natural values, one plain unary entry, descriptors and schedule. K0 and H0 are labels. The receipt binds actual bytes. Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters. Resolve both profiles' entire documents before checking rows. Apply PI 15’s reader rules and preserve written member order. Require selection [definition,occurrence,visit] with two strings and a natural, for both observers. Retain the ordinary document and context fields of the examples. Require builtin_pool as a list of reserved catalogue labels, possibly empty. Every label must resolve. This list does not select the B8 reader. Use the bare batch/start key. Omit fixture_key, statement and result_maps as well as the three mode fields and reading. Reject their presence. In the start document the top-level object, its context, descriptors, grant and program, each definition and each rule admit only the members that this edition names or keeps from PI 15 and 19–31. This edition's exclusions still apply. Any other member is a document error. The image offer keeps its own framing and fields. Reuse rooted constants first, then install any absent constant under E3-c. The descriptor digest is bound outside the purchase key.

- L116 (PROPOSED record envelope; linked sample vs final balance):

    PROPOSED · Bind source, exact offer, conversion, descriptor, required rows, program and map identities, image, build, variant, observer, schedule and expected bytes separately on both receipts. Require exact canonical record bytes including terminal LF and successful completion for each recorded comparison. Keep private events, pending frames and accesses per A12, independent cleanup evidence, then projection with every repeated path expanded. Ordinary has no sample. Linked-exact adds the selected Commit debit and availability immediately after it, or zero debit and final availability if it never committed. Preserve cut axis, interruption cause or full failure vector. No reader here. Copy the context with offered, selection, choices, entry, grant and admitted_input once each. Include canonical_zero only for a zero seeded from the catalogue and meaning_manifest only for a3b-pair. Include no reading. Use REF 5275–79’s public-projection envelope with private_projection_accesses beside projection. Retain public_actions [] and later_readable_state {}. Use result for returned content, stop with axis for a cut or cause for interruption, or failure with held [] and payload containing definition and arguments in order. Render a top-level natural or natural failure argument as a JSON number. Render tuples and cases as full text following REF 5221–46. Preserve every repeated access, marking each access for a failure argument with its one-based failure_argument. Only the linked projection adds selected_debit and available.

## docs/spec/evaluator/ANALYSIS.md

- L33 (PROPOSED R23 scope):

    - The events whose fee the fuel must cover are a variable, a literal, a tuple, a case, a call or a loop turn (R23, proposed). The case there is P-Con, construction.

- L94 (PROPOSED R23 quoted):

    > R23 · Under the stated meter profile the result is $\mathsf{oof}$ when a premise gives $\mathsf{oof}$ or the fuel left is below the charge of the event reached: a variable, a literal, a tuple, a case, a call or a loop turn.

## docs/spec/evaluator/LOOP.md

- L1 (SOURCE: trial proposed except expressly decided portions): # Counted loop

- L3 (SOURCE: trial proposed except expressly decided portions): **SOURCE / PROPOSED.** The counted-loop relation P-For governs natural bounds. The paired profile and its record conventions apply at trial standing. [Inputs and observer contract](CASES-LOOP.md) · [Paid turn](TURN.md)

- L5 (SOURCE: trial proposed except expressly decided portions): ## L01 · Bindings and order

- L7 (SOURCE: trial proposed except expressly decided portions): A *reference* identifies a value in this start. A *binder* is a resolved variable position. An *activation* is one invocation of a definition with its own binder-to-reference map. A *site* identifies an occurrence within a definition. A *visit* counts reaches of that event site, starting at one over the entire run, including all activations. A *turn* is the event before one pass through the body.

- L9 (SOURCE: trial proposed except expressly decided portions): The natural-bound loop order, zero-bound result and non-natural result are decided. The order of obtaining a non-natural bound and its seed and the paired composition are proposed. Claude A chose Q0, WD and C1 under the owner’s delegation for this revisable trial. In `for x < e1 from y = e2 do e3`, evaluate the bound `e1` once and then the seed `e2` once, under the balances and state left by its predecessor. Neither new binder is in scope in those premises. A stop propagates immediately with its original witness. An unreached premise contributes no fragments. After both values are obtained, inspect the validated kind of the bound. This kind test reads no payload digit and has no event.

- L11 (SOURCE: trial proposed except expressly decided portions): For natural bound n, let the initial accumulator be the obtained seed reference. Visit the indices i with 0 ≤ i < n in increasing order. A turn at a loop written at dK.nZ has event site dK.nZ.turn. Each committed turn binds dK.nZ.x to the constructed index and dK.nZ.y to the current accumulator. Evaluate the body in that extended map. Only a returned body supplies the next accumulator. Forward the final accumulator on completion. At a zero bound, forward the seed without a turn or index construction. No separate event arises from binding an obtained reference, ending the loop or forwarding a result. Nested loops maintain separate binding environments and control state. Use the originating entry, call or turn when recording a binder read.

- L13 (SOURCE: trial proposed except expressly decided portions): ## L02 · Q0

- L15 (SOURCE: trial proposed except expressly decided portions): When the obtained bound is outside the naturals and the seed has returned, the loop forwards the admitted built-in `none` with the pair left by the seed. This end has no turn, quote, hold, stage, fragment or debit. The built-in `none` is the option alternative carrying the empty tuple. Events reached while obtaining the bound and seed retain their own prices and records.

- L17 (SOURCE: trial proposed except expressly decided portions): <a id="loop-control"></a>

- L19 (SOURCE: trial proposed except expressly decided portions): ## L04 · C1

- L22 (SOURCE: trial proposed except expressly decided portions): The loop control tests whether the current counter c is below the obtained natural bound n. Its bounded reachability reads are auxiliary work outside both allowances. They add no event, fragment or price.

- L24 (SOURCE: trial proposed except expressly decided portions): Let Wₛ be the work remaining at this loop’s first control decision, b = bits(Wₛ) and u = bits(n). Use the width metadata prepared at admission or at paid construction of the bound. The read bound assumes a normalized binary width count in a sized sequential header. Inspect at most bits(b) count digits and an end indicator to classify u as exact u ≤ b or wide u > b. In the wide case keep only the flag. Every reachable c satisfies c ≤ Wₛ < 2ᵇ ≤ n. This branch reads no digit of n and stores no position u−1.

- L26 (SOURCE: trial proposed except expressly decided portions): In the exact-width branch with u ≥ 2, the implicit top position h = u−1 distinguishes c = 0 from n. With u = 1, read the single digit to determine equality or the live position. In a live state c and n agree above h, with zero in c and one in n at h. After a body returns, increment c and maintain its width. When the carry reaches h, examine lower bound digits in descending order. The first one becomes the new h. Exhausting the scan gives equality. The scans are disjoint. For u ≥ 2 they begin only after at least 2^(u−1) committed turns.

- L28 (SOURCE: trial proposed except expressly decided portions): Each loop execution inspects at most b bound digits, in addition to the capped header access. With bounded sequential header and digit access, each decision and increment uses O(b) bit operations and O(b) extra private frame bits beyond the bound-reference slot. The invoice uses the width of c, distinct from the bound width u. An implementation must account for its actual header, backing, cursor and frame costs.

- L30 (SOURCE / INFERENCE): **INFERENCE · Bounds of the comparison account.** A bound-digit read inspects one digit of the obtained natural's payload. A flip is one change of a private counter digit during an increment. With the normalized header and sequential backing assumptions above, each bound digit is read at most once per loop execution and a wide bound needs no payload read. For t committed turns of that execution there are at most min(b, 1+t) digit reads and at most 2t counter flips. Only returns of bodies increment the counter. Each increment sets one zero digit and resets trailing ones, so total resets cannot exceed the number of settings.

- L32 (SOURCE / INFERENCE): **INFERENCE · Run bound.** Let W₀ be the initial work grant. In this expression model each completed seed evaluation starts with a paid event disjoint from turns. These first seed events are distinct across loop executions. If two seed evaluations are nested, the inner bound reaches an event in the outer seed before the inner seed's first event. Disjoint seed evaluations have distinct first events directly. These seed events and all committed turns each cost at least one work unit. The number of control executions plus their total committed turns is therefore at most W₀. The resulting bounds are W₀ bound-digit reads, 2W₀ counter flips and W₀ control decisions for the run. Reached phases during an interruption must account for the work actually performed. The bounds are for the stated bit-access model. [Private records](CASES-LOOP.md#record-contract)

## docs/spec/evaluator/CASES-LOOP.md

- L1 (SOURCE fixture/notation): # Counted loop · fixed trial inputs

- L3 (SOURCE fixture/notation): A *start* fixes the resolved program and its definition order, supplied input map, grants, schedule and selection. Run ordinary then linked-exact on separate identical starts. Use the [loop](LOOP.md) and [turn](TURN.md) rules and the [scoped operations](CASES-LOOP.md#operations) and [record contract](CASES-LOOP.md#record-contract) below.

- L5 (SOURCE fixture/notation): ## L13 · Common state

- L7 (SOURCE fixture/notation): Use build B0, admission state A0, canonical descriptor K0, hash descriptor H0, and paired meter M0 at export b. A single serial root supplies the work and construction grants. W and C are required and have no defaults. Inputs and program literals are exact naturals. Each call here has one argument. The schedule is supplied per start. The entry `none` in the intervention column schedules no external interruption.

- L9 (SOURCE fixture/notation): The initial committed debit and outstanding hold are both (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. The definitions are unmarked and optional reuse is off. Identities and bindings are scoped to the start. Admission and the starting pool are outside execution.

- L11 (SOURCE fixture/notation): ## L14 · Complete lookup maps

- L13 (SOURCE fixture/notation): Each offered handle resolves through the specified complete map to a starting-pool reference. A program literal names a pooled reference directly. Reuse of a printed identifier in another start makes no cross-start identity assertion.

- L15 (SOURCE fixture/notation): | Pool reference | Kind | Exact value | Validated input width |

- L16 (SOURCE fixture/notation): |---|---|---:|---:|

- L17 (SOURCE fixture/notation): | v0 | natural | 0 | 1 |

- L18 (SOURCE fixture/notation): | v1 | natural | 1 | 1 |

- L19 (SOURCE fixture/notation): | v2 | natural | 2 | 2 |

- L20 (SOURCE fixture/notation): | v3 | natural | 3 | 2 |

- L21 (SOURCE fixture/notation): | v4 | natural | 5 | 3 |

- L22 (SOURCE fixture/notation): | v5 | natural | 7 | 3 |

- L24 (SOURCE fixture/notation): | A0 map | Complete handle-to-pool map |

- L25 (SOURCE fixture/notation): |---|---|

- L26 (SOURCE fixture/notation): | A01 | `{"h0":"v0"}` |

- L27 (SOURCE fixture/notation): | A02 | `{"h0":"v1"}` |

- L28 (SOURCE fixture/notation): | A03 | `{"h0":"v2"}` |

- L29 (SOURCE fixture/notation): | A04 | `{"h0":"v3"}` |

- L30 (SOURCE fixture/notation): | A05 | `{"h0":"v4"}` |

- L31 (SOURCE fixture/notation): | A06 | `{}` |

- L33 (SOURCE fixture/notation): ## L15 · Resolved programs

- L35 (SOURCE fixture/notation): Each program and definition map below is complete. Begin with entry d0, at event d0.entry, visit 1, then evaluate the entry definition’s root. Use the supplied definition order. Any syntactic certificate comparison uses that order and requires a called definition to occur earlier than its caller. Execution consumes no certificate. A local node names its resolved binder. A literal names its pooled reference. A call names a definition and an ordered list of argument sites. A prim node names its operation and ordered operands. The label `sub` denotes truncated subtraction. A tuple node lists its field sites in order. A for node lists its bound, seed and body sites, in that order. At loop dK.nZ the body binds dK.nZ.x and dK.nZ.y. Its turn site is dK.nZ.turn. Child site names belong to their enclosing definition. Parameter positions follow declaration order.

- L37 (SOURCE fixture/notation): | Program | Entry | Definition | Parameters | Root | Site map |

- L38 (SOURCE fixture/notation): |---|---|---|---|---|---|

- L39 (SOURCE fixture/notation): | P01 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["literal","v0"],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |

- L40 (SOURCE fixture/notation): | P02 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["tuple",[]],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |

- L41 (SOURCE fixture/notation): | P03 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |

- L42 (SOURCE fixture/notation): | P04 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["prim","sub",["n6","n7"]],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"],"n6":["tuple",[]],"n7":["literal","v0"]}` |

- L43 (SOURCE fixture/notation): | P05 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["local","d0.n0.y"]}` |

- L44 (SOURCE fixture/notation): | P06 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["local","d0.n0.x"]}` |

- L45 (SOURCE fixture/notation): | P07 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v1"],"n3":["local","d0.n0.x"]}` |

- L46 (SOURCE fixture/notation): | P08 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["call","d1",["n4"]],"n4":["local","d0.n0.x"]}` |

- L47 (SOURCE fixture/notation): | P08 | d0 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d1.p0"],"n2":["literal","v5"],"n3":["local","d1.n0.y"]}` |

- L49 (SOURCE fixture/notation): ## L16 · Loop bound and seed

- L51 (SOURCE fixture/notation): Use the supplied order. For every row in this table, the selection is d0.n2, visit 1. Run the ordinary observer and then linked-exact on separate identical starts.

- L53 (SOURCE fixture/notation): | ID | Program | Offered handles in order | A0 map | Supplied grant | Interruption |

- L54 (SOURCE fixture/notation): |---|---|---|---|---|---|

- L55 (SOURCE fixture/notation): | G01 | P01 | h0 | A01 | `{"W":10,"C":4}` | none |

- L56 (SOURCE fixture/notation): | G02 | P02 | h0 | A01 | `{"W":10,"C":4}` | none |

- L57 (SOURCE fixture/notation): | G03 | P03 | h0 | A01 | `{"W":10,"C":4}` | none |

- L58 (SOURCE fixture/notation): | G04 | P04 | h0 | A01 | `{"W":10,"C":4}` | none |

- L59 (SOURCE fixture/notation): | G05 | P01 | h0 | A01 | `{"W":3,"C":0}` | none |

- L60 (SOURCE fixture/notation): | G06 | P01 | h0 | A01 | `{"W":2,"C":0}` | none |

- L61 (SOURCE fixture/notation): | G07 | P02 | h0 | A01 | `{"W":3,"C":1}` | none |

- L62 (SOURCE fixture/notation): | G08 | P02 | h0 | A01 | `{"W":2,"C":1}` | none |

- L63 (SOURCE fixture/notation): | G09 | P02 | h0 | A01 | `{"W":3,"C":0}` | none |

- L64 (SOURCE fixture/notation): | G10 | P03 | h0 | A01 | `{"W":3,"C":0}` | none |

- L65 (SOURCE fixture/notation): | G11 | P03 | h0 | A01 | `{"W":1,"C":0}` | none |

- L66 (SOURCE fixture/notation): | G12 | P03 | h0 | A06 | `{"W":10,"C":4}` | none |

- L67 (SOURCE fixture/notation): | G13 | P03 | h0 | A01 | `{"C":4}` | none |

- L68 (SOURCE fixture/notation): | G14 | P03 | h0 | A01 | `{"W":0,"C":4}` | none |

- L69 (SOURCE fixture/notation): | G15 | P04 | h0 | A01 | `{"W":7,"C":1}` | none |

- L71 (SOURCE fixture/notation): ## L17 · Loop turn

- L73 (SOURCE fixture/notation): For every row in this table, the selection is d0.n0.turn, visit 3. Use the same observer order and fresh starts.

- L75 (SOURCE fixture/notation): | ID | Program | Offered handles in order | A0 map | Supplied grant | Interruption |

- L76 (SOURCE fixture/notation): |---|---|---|---|---|---|

- L77 (SOURCE fixture/notation): | G16 | P05 | h0 | A04 | `{"W":1000,"C":3}` | none |

- L78 (SOURCE fixture/notation): | G17 | P05 | h0 | A04 | `{"W":1000,"C":4}` | none |

- L79 (SOURCE fixture/notation): | G18 | P05 | h0 | A05 | `{"W":1000,"C":8}` | none |

- L80 (SOURCE fixture/notation): | G19 | P05 | h0 | A05 | `{"W":1000,"C":9}` | none |

- L81 (SOURCE fixture/notation): | G20 | P05 | h0 | A02 | `{"W":3,"C":5}` | none |

- L82 (SOURCE fixture/notation): | G21 | P05 | h0 | A02 | `{"W":1000,"C":0}` | none |

- L83 (SOURCE fixture/notation): | G22 | P05 | h0 | A02 | `{"W":3,"C":0}` | none |

- L84 (SOURCE fixture/notation): | G23 | P05 | h0 | A03 | `{"W":1000,"C":1}` | none |

- L85 (SOURCE fixture/notation): | G24 | P06 | h0 | A03 | `{"W":1000,"C":1}` | none |

- L86 (SOURCE fixture/notation): | G25 | P07 | h0 | A03 | `{"W":1000,"C":1}` | none |

- L87 (SOURCE fixture/notation): | G26 | P06 | h0 | A04 | `{"W":1000,"C":4}` | none |

- L88 (SOURCE fixture/notation): | G27 | P03 | h0 | A04 | `{"W":1000,"C":15}` | none |

- L89 (SOURCE fixture/notation): | G28 | P03 | h0 | A04 | `{"W":1000,"C":14}` | none |

- L90 (SOURCE fixture/notation): | G29 | P08 | h0 | A04 | `{"W":1000,"C":7}` | none |

- L91 (SOURCE fixture/notation): | G30 | P08 | h0 | A04 | `{"W":1000,"C":6}` | none |

- L92 (SOURCE fixture/notation): | G31 | P08 | h0 | A04 | `{"W":1000,"C":4}` | none |

- L93 (SOURCE fixture/notation): | G32 | P05 | h0 | A04 | `{"W":1000,"C":10}` | host stop (memory guard) at d0.n0.turn, visit 3, after its hold |

- L94 (SOURCE fixture/notation): | G33 | P05 | h0 | A04 | `{"W":1000,"C":10}` | host stop (memory guard) at d0.n0.turn, visit 3, after its commit |

- L96 (SOURCE trial rule; paragraph standing as written): <a id="operations"></a>

- L98 (SOURCE trial rule; paragraph standing as written): ## Scoped operation rules

- L100 (SOURCE trial rule; paragraph standing as written): ### L05 · Entry and reads

- L102 (SOURCE trial rule; paragraph standing as written): The starting pool contains the admitted inputs, literals and built-ins. Configuration and admission precede the event sequence. Resolve the supplied export limits and program and look up the ordered offered handles in the complete map named by the start. A missing required limit gives a pre-entry configuration report. An offered handle absent from its complete map gives a pre-entry admission report. Record the subject, locus and cause. The rules give no priority between simultaneous pre-entry faults. Zero is a valid grant on either axis.

- L104 (SOURCE trial rule; paragraph standing as written): The entry, read, tuple and arithmetic prices used here are candidate trial rows. The ordinary-call work rate and run-wide prepayment check come from a scoped decision. Applying them here to unary calls with zero construction is proposed. At the top entry, quote (1,0) for binding the admitted input reference to the entry parameter. A literal occurrence quotes (1,0) for selecting its pooled reference. A local occurrence quotes (1,0) for selecting its resolved binder’s reference in the current activation. Each event applies WorkCheck. On payment, hold the pair, stage the indicated binding or selection and commit. Only a paid entry runs the entry body. Repeated written occurrences are evaluated separately.

- L106 (SOURCE trial rule; paragraph standing as written): ### L06 · Ordinary call

- L108 (SOURCE trial rule; paragraph standing as written): Evaluate the arguments once each from left to right. A stopped argument propagates before a call quote. For an obtained argument vector at a reached call, quote (1,0) and apply WorkCheck. At every reached quote, including a refused one, each ordered argument position of the written call requires a distinct earlier paid event from the successful evaluation of that argument. The assignment is injective across all reached written calls, visits and activations in the run. A literal or local argument uses its own Commit. A returned call used as an argument can use its caller-site call Commit once it returns. A missing or repeated assignment leaves this evidence unverified. Record the assignment at Quote.

- L110 (SOURCE trial rule; paragraph standing as written): On payment hold the pair, stage the ordered parameter bindings and commit them together with the debit and record. Enter the callee in a fresh activation under the remaining pair. Body transfer has no second entry charge. A returned result forwards the particular reference obtained by the callee. Distinguish the call Commit that installed its parameters from the event that obtained the returned reference. A callee stop preserves its original witness.

- L112 (SOURCE trial rule; paragraph standing as written): ### L07 · Tuple formation

- L114 (SOURCE trial rule; paragraph standing as written): Evaluate each written field once in order, including repeated positions. Propagate a stopped field. For the j obtained fields accumulate s, counting each position. A natural contributes its validated binary width. A tuple or built-in none contributes one. Read j and the accumulated sum at the quote. Request (s+j+1, j+1) and apply PairCheck. On payment hold the pair, stage a header with j slots referring to the field nodes in order, and commit. Formation pays the full logical construction on every occurrence, even if the contents are already interned.

- L116 (SOURCE trial rule; paragraph standing as written): ### L08 · Arithmetic on an admitted wrong kind

- L118 (SOURCE trial rule; paragraph standing as written): Evaluate the two ordered operands once. For binary addition, truncated subtraction or multiplication on the admitted forms, a non-natural operand selects this rule. Inspect validated kind headers. Define h(z) as the binary width for a natural and one for a tuple or built-in none. The request is (h(left)+h(right)+1, 0). Apply WorkCheck. After a successful hold select the existing built-in none and commit. The selection constructs nothing. Bind the specific operation and both operand identities. An unsupported descriptor or input combination is a pre-entry matter.

- L120 (SOURCE trial rule; paragraph standing as written): ### L09 · Natural addition

- L122 (SOURCE trial rule; paragraph standing as written): For obtained naturals x and y, let a = bits(x), d = bits(y), m = max(a,d), p = bits(2(a+d+2)), R = m+1 and T = 4p. Use the validated widths to quote work w = a+d+R+T+2(m+1). Exact construction is bits(x+y).

- L124 (SOURCE trial rule; paragraph standing as written): - On insufficient work, report the work deficit. Use only the headers to form the possible widths S = {a+1} if a=d and a≥2, or {m,m+1} otherwise. With available construction C keep the deficit image {max(0,s−C) for s in S}, its minimum and the symbolic max(0,bits(x+y)−C) bound to both ordered operand identities. Report sufficient if the maximum of the image is zero, short if its minimum is positive, and undetermined otherwise. A singleton certifies the deficit. No exact size pass, hold or debit occurs.

- L125 (SOURCE trial rule; paragraph standing as written): - On sufficient work, hold work and perform the read-only size pass, including at zero construction balance. If the measured construction exceeds C, report the measured size and deficit, release the work hold and preserve both pre-attempt balances.

- L126 (SOURCE trial rule; paragraph standing as written): - If affordable, reserve the full pair, stage the natural, then commit the result, debit and mandatory record together. Only a successful commit publishes the value. Apply an interruption at its reached stage.

- L128 (SOURCE trial rule; paragraph standing as written): <a id="record-contract"></a>

- L130 (SOURCE trial rule; paragraph standing as written): ## Records and observations

- L132 (SOURCE trial rule; paragraph standing as written): ### L10 · Settlement and fragments

- L134 (SOURCE trial rule; paragraph standing as written): An *event* is a reached transition at a particular site and visit. A *fragment* records one logical stage of that event. A *grant* is a pair (W,C) of remaining work and construction credits. A *hold* privately reserves credit. A *commit* publishes the result or bindings, paired debit and mandatory record together.

- L136 (SOURCE trial rule; paragraph standing as written): The separate allowances, zero debit on refusal, work priority when both are short and atomic Commit are decided. This trial’s fragment grammar and scheduled physical-stop rules are proposed. Quote after obtaining all prerequisite values. WorkCheck tests work affordability. PairCheck is one fragment that tests work first and then tests the construction demand known at quote time. It takes no hold until both tests pass. At a refusal record both deficits where known, with each deficit equal to the excess of request over available credit, floored at zero. Work is primary if both are short. Preserve earlier commits. A refusal before a hold ends at its check. A failure after a provisional hold releases that hold. Each refusal debits (0,0). At a settled boundary the grant at the start of the run equals the cumulative committed debit plus the remaining pair. While a hold is live its credit is unavailable.

- L138 (SOURCE trial rule; paragraph standing as written): | Reached event | On work refusal | On construction refusal | On payment |

- L139 (SOURCE trial rule; paragraph standing as written): |---|---|---|---|

- L140 (SOURCE trial rule; paragraph standing as written): | Top entry | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage entry binding → Commit |

- L141 (SOURCE trial rule; paragraph standing as written): | Literal read | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage pooled reference → Commit |

- L142 (SOURCE trial rule; paragraph standing as written): | Local read | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |

- L143 (SOURCE trial rule; paragraph standing as written): | Ordinary call | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

- L144 (SOURCE trial rule; paragraph standing as written): | Natural addition | Quote → WorkCheck, with the width check | Quote → WorkCheck → work hold → size pass → ConstructionCheck → release | Quote → WorkCheck → work hold → size pass → full hold → stage natural → Commit |

- L145 (SOURCE trial rule; paragraph standing as written): | Arithmetic on a wrong kind | Quote → WorkCheck | — | Quote → WorkCheck → hold → select the admitted none → Commit |

- L146 (SOURCE trial rule; paragraph standing as written): | Tuple formation | Quote → PairCheck | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |

- L147 (SOURCE trial rule; paragraph standing as written): | Loop turn | Quote → PairCheck | Quote → PairCheck | Quote → PairCheck → hold → stage the index natural and the counter and accumulator bindings → Commit |

- L149 (SOURCE trial rule; paragraph standing as written): In an argument or field list concatenate the child fragments in written order. A call contributes its own fragments after its argument and before its callee body. A primitive or tuple follows its operands or fields. An iteration contributes bound, then seed, then each reached turn and that turn’s reached body. Forwarding, entering the called body after call commit, and propagating a stop add no separate fragment.

- L151 (SOURCE trial rule; paragraph standing as written): ### L11 · Evidence and interruption

- L153 (SOURCE trial rule; paragraph standing as written): For each attempted event bind the build and descriptors, admitted identities, program, definition, activation, site and visit, prior prefix, ordered operand or binding sources, available balances and grant supplier. Retain the reached fragments, request or available width evidence, provisional and full holds, terminal phase, stage or publication, debit, settled balances and committed prefix as applicable. Keep the loop’s bound, seed and their origins, the turn indices and widths, binder origins, and returned body references. A refusal binds its limiting scope, requested components, deficits and original site and visit. Identity sharing preserves the charge for each logical construction.

- L155 (SOURCE trial rule; paragraph standing as written): Apply the supplied intervention only if its site, visit and stage are reached. On a turn stopped after its hold, record the physical cause, site, visit, stage, outstanding reservation, committed pair and prior prefix. Stop before staging, release the hold as the final fragment and publish no binding or debit. On a turn stopped after Commit, retain the debit, bindings and visible prefix. There is no outstanding reservation. Both interventions precede entry to that turn’s body. Distinguish the scheduled physical cause from an allowance stop.

- L157 (SOURCE trial rule; paragraph standing as written): ### L12 · Observation

- L159 (SOURCE trial rule; paragraph standing as written): An *observer* selects fields from the run’s record. Ordinary projects the returned value in the result slot or the visible stop in the stop slot with its allowance axis or scheduled physical cause. It also projects the public actions and later-readable state, both empty at this export.

- L161 (SOURCE trial rule; paragraph standing as written): Linked-exact projects ordinary plus the selected event’s paired debit and the available pair under [linked-exact sampling](LINKED-EXACT.md). A pre-entry report has no event sequence or projection under either observer. Keep private witnesses separate from purchased fields.

- L163 (SOURCE trial rule; paragraph standing as written): The trial operational relation is proposed and supplies starts, steps and ends. The required direction is actual-to-reference inclusion. Evidence from actual execution remains open. When checking a contract, compare the actual purchased record with the reference records at the same start, grant and observer. A paper derivation gives the reference record for the supplied rules.

## Remaining keyword candidates

- compiler/m2/editions/E3/EDITION.md L128: **B08 comparer.** Match enter and select using site, visit and activation from the verified prefix. At stop let n be the remaining open subjects. Accept exactly their n cuts in reverse nesting order, one interrupted projection and one reader iff the original purchase has reading. The ceiling n+2 never authorizes a missing cut or extra line. Only proven output failure permits a strict prefix, always incomplete. Verify storage or transport at the next record, actual bytes, complete publications and separate cleanup. Preserve the failed send even when publication preceded it. Never turn incomplete into return. CMP 262–284 and 321–333 need this before A-3b. Use the same rule if the stop record itself matched the expected bytes. A failed send may leave a partial next line and counts its prior private publication. A failed storage attempt publishes no such line.

- docs/design/DESIGN.md L198: **§1.25 Outcome B, chosen for now: no take.** A catcher may not reach into a failed part and take back what it held. It may go on (its rule return) only where the failed part held nothing that may not be dropped, or handed back what it held openly in its result, every caller's obligations still owed; otherwise the failure carries on, the values retained and named in the outcome. What must survive a failure may be kept by an owner outside the part that may fail. A rule answering a failure may always fail in its turn; a stop holds what it held (§1.23). Slice 1 has no handlers, so nothing there waits on this. Bring outcome A to the project owner at any of these triggers: (1) the declared-residue test on its frozen fixtures refuses an eligible positive encoding under the present check, accepts a control with an independently supported wrong account, or needs a new operation in the reference run (report unresolved and unrun tests to the project coordinator; neither alone triggers A); (2) real programs show unplanned failures while holding live values to be common; (3) before any rule letting a catcher return after a failed part held a live value is drafted (handlers arrive in slice 2); (4) at the latest, at slice 2's review. Evidence: the test has run and its partial, finite author evidence was independently reviewed as sound; for those frozen encodings and declared premises no new operation in the reference run was needed and (1) has not fired. Two callback probes remain unresolved; how often real programs meet the unrecovered failure is unmeasured; the general translation is not checked (for now). `[decided]`

- docs/design/DESIGN.md L202: **§1.27 Outcome A, set aside for now: take.** A is set aside for now. `[decided]` Under the proposal, $\mathrm{take}(K, A)$, defined only for the never-runnable $K$ of a caught failure that takes no answer, gives the live values of sort $A$ that $K$ holds, each once, innermost first, and what is left of $K$. A value inside a datum is taken with its datum. The rule owes each taken value what any holder owes: to finish it by an operation of its theory, use it, or hand it on. It may leave $K$ and return only when every taken obligation is used, finished or handed on through a permitted operation and nothing that may not be dropped is left in $K$. A function, or a value of a sort the rule cannot name, cannot be taken: over those the rule can only fail in its turn, and whatever answers that failure receives a continuation holding them. No general recovery rule for resource stops or running out of fuel is given. A possible failure's manifest entry (§10.1, §1.43) would give the sorts of the values that may be held when it happens and may not be dropped; a rule returning after a failure would be admitted over a body only if it takes every sort the body's manifest gives for the failures it answers. Cost: one more operation in the reference run, which is trusted text (§9.14); the check's pass at failing points reports sorts; a compiled program must know at each call that may fail which slots hold live values. Also depending on A: the failure in a task (§9.13), and §8.8, whose held values take would have to find. `[proposed]`

- docs/design/DESIGN.md L813: Until the foundation of slice 4 names a core, only rows 1 and 4 are used. `[decided]` Owed with it: the grammar of the core; which definitions are unfolded, by a procedure that ends, with a bound past which a statement takes row 4; which evidence each row requires; and for row 2 the program or derivation that turns each run that answers no into a proof in the theory. Cases the reader of evidence must then pass: a statement and its unfolding take the same row; a definition that hides a quantifier is found; a definition that names itself does not keep the reader unfolding for ever; two kinds of evidence for one statement take different rows. The answer not taken: rows 2 and 3 are used now. `[proposed: working rule]`

- docs/design/DESIGN.md L1076: A test may reject values at which its condition holds. Then a yes for the condition does not show that the test accepts, and a plan that removed it could turn the reference run's failure at such a value into another outcome, such as a return. It is removed only with a claim that the test accepts at that call. Put this refinement to the project owner because it qualifies the existing guard decision. `[proposed]` Illustration: the test $x > 0$ for the condition $x \ge 0$; at $x = 0$ the condition holds and the test rejects.

- docs/design/DESIGN.md L1306: These alone do not check the correspondence between a runtime entry's actual acts and its reports. Independent validation of it must bind the exact watch, runtime entries and compared subject, name its premises and finite subjects, and include controls that perform an act twice inside an entry while reporting it once, omit an act's report, or report an act without performing it. Until it is checked for the compared run, the record is "use not checked". Once it is checked, the comparison records the route, code bindings and named inputs it covers; no conclusion extends beyond them (§4.16). The watch and each unverified checker keep their soundness dependencies in the root manifest under the lowering, by name; passing controls does not turn those assumptions into proved claims (§13.8, §13.4). This item does not choose the consuming and fresh-production account: §21.7 records one for the decided cases and leaves the case of a function promised to be used once unwritten and open. (a local repair; not a qualification result) `[proposed]`

- docs/design/DESIGN.md L1415: Open: the task-failure rule. Under outcome B of §1.24 the proposed rule goes on only where the failed task held nothing, and otherwise fails in its turn, with the queue and the task held at the stop. `[open]`

- docs/design/DESIGN.md L1417: Alternative set aside for now (outcome A): the scheduler would take what the task held and may not be dropped, from the never-runnable continuation of a caught failure that takes no answer. Where the theory names someone who looks after the task, the rule would hand them the payload with what it took, end the task and go to $\mathsf{next}$, and the others would run on. Where there is nobody to hand to, or something held cannot be taken, it would fail in its turn, with the queue and the task held at the stop. Going on would still require every taken obligation to be used, finished or permissibly handed on, with nothing owed left in the residual continuation; functions and unnameable sorts remain outside take. It supplies no general recovery rule for resource or fuel stops. Tasks as written names nobody, so a later choice of A would not by itself let the others go on. (set aside for now) `[decided]`

- docs/design/DESIGN.md L1445: A program $P$ is admitted when (i) each membership is $\mathsf{yes}$, guarded or assumed by name where allowed (§7.6: permission controls from slice 2, never under rule 10); (ii) every application it can reach has a way to run; (iii) its meaning manifest $\mathcal{M}$ fits the bound. A way to run is (1) a rule that matches, (2) an evaluated definition, (3) an implementation in the host, (4) a selected interpretation whose image in turn has a way to run, or (5) for a symbol with rules, the failure of a call no rule matches: a failure with a stated payload (§10.3), observed as any failure. A declared symbol with no rules and none of (2) to (4) is refused; (5) gives it nothing. Where rules are not shown to match every admitted call, the possible failure is an effect in $\mathcal{M}$ (a call may fail; not: one does) and the bound decides admission. `[decided]` An otherwise admitted call can therefore fail cleanly for no match when it runs. Not taken: refusal at admission unless the rules are shown to cover every case. `[decided]`

- docs/design/DESIGN.md L1534: No test added here turns an ordinary result an entry permits into a runtime fault. Examples, only where the entry's specified preconditions require them: at a runtime entry, that a handle it reads is not empty, a value has the kind the entry requires, an ordinal or index is below its count; at an allocation, that the size fits and it was granted; at a call, that the stack reserved is enough; at activation, that the run is on one thread. The whole set of tests per entry is the runtime interface's to give. A failed test is never a failure of the meaning and is in no payload. A refused allocation is a stop for memory; a failed test at a runtime entry is a fault of the build (§8.12). In a comparison the fault is never agreement and never a permitted stop; earlier requests and semantic records remain. A checked violation no continuation could remove establishes mismatch; without one the comparison is incomplete, and incompleteness never withdraws an established mismatch (§8.10). `[proposed]`

- docs/design/DESIGN.md L1814: Under the evidence rules available in slice 3, reports on infinite objects would mostly be candidates. Run: the loop of abducing and then generalising, on one family of polynomials, its counts confirmed independently (§23.2 row 27): the invariant with a parameter is among the schemas kept, with many others, in a language of hypotheses that already contained it. The general lift is not done: there is no covering fact, no admitted hypothesis with a quantifier, and no checked derivation. `[proposed]`

- docs/design/DESIGN.md L2377: **§20.18 SkeinLab's loop.**

- docs/design/DESIGN.md L2404: Move the penalty of 3 from $AB$ to $BC$: the three tour costs become 17, 19, 18, although the mean absolute edge error stays 0.5. A quarter-turn about $A$ preserves distances, sends $AB$ from $(4,0)$ to $(0,4)$ and, under the fixed axes, changes the rightmost set from $\{B, C\}$ to $\{A, B\}$; state the convention if one city must be chosen. The two fits share inputs, and the exact calculation reads all six original weights. The example locates a disagreement and its threshold. Any claim of a speedup needs a workload and a comparison, and any broader claim about the travelling salesman problem needs its own evidence. `[proposed]`

- docs/design/DESIGN.md L2735: - Which program or derivation turns a finite run answering no into a proof in the theory? (§4.12)

- docs/design/DESIGN.md L2789: - Which maker provenance and lowered-event mapping distinguish equal-payload productions across sites and iterations? (§§8.13, 21.8)

- docs/spec/evaluator/OBSERVATION.md L3: **Words.** A *record* is a finite map from field names to values that a named *producer* supplies for a named *observer* and *matched start*. A *fact* is one element of a record's ordered list of facts. An *observation* is the finite tuple this page derives from one record. A *request list* is a finite sequence of requests, each a port, an occurrence and an ordered list of argument values. A *prefix* of a sequence is an initial segment. A *use map* u is a finite map from pairs (name, activation) to natural counts; its *per-value total* is u(x) = Σ_α u(x, α). A *holdings map* is a finite map from names to holder activations. A *manifest* is a finite set of resource names; a *bound* is a finite set of permitted resource names. A *guard* is a prepared runtime check that turns a resource shortage into a controlled stop. A *window* is a pair of endpoints over one run's trace; its *delta* is the componentwise sum of the debits of the events it contains. A *partition* of a set is a family of pairwise disjoint subsets whose union is the set.

