# Bound arguments: declarations and placement

**Words.** A *sort* is a named set of values; a *profile* (A₁, …, Aⱼ ⇒ B)^m is the triple of an ordered list of argument sorts, a result sort and a multiplicity m. A *binder* y⃗ ↦ u is a term node that binds the variables y⃗ in its *body* u. A *bound parameter* is a parameter whose declaration is a profile, not a sort. A *bound-pattern variable* is a rule's pattern variable at a bound parameter. An *application* z(u⃗) is a node whose operator z is a bound-pattern variable or a binder and whose operands are u⃗. A *context* Γ is a finite map from variables to sorts or profiles, with each variable's use-once standing. An *obligation* is a statement member(n, A, Γ) (node n in context Γ belongs to sort A) or literal(v, A). The *generation inventory* of a scope is the finite sequence of obligations its syntax emits, in emission order. A *structural test* is a check on a node's shape (profile, arity, binder count, placement) that emits no obligation. A *scope* is the body of a binder, the right-hand side of a rule or a plain definition's root. A *certificate* is the syntactic totality judgment of one definition. Labels: SOURCE (quoted), INFERENCE, PROPOSED. Read the labels Lnn with the [label directory](CASES-FUNCTION-VALUES.md#source-labels).

Apply the rules below in their stated order.

**SOURCE · Domain.** A bound argument's profile is given by L01, and its multiplicity is written (L02). A binder carries no sort of its own (L04). A binder stands at the function place of an application or at a bound parameter (L05). A bound-pattern variable may stand as the function of an application (L06) or as a bound argument whose profile agrees node for node (L07). Its other placements are refused (L08). The profile rule admits a binder at a profile (L09). The direct application rule admits a binder at the function place (L10). An evaluated symbol is defined in the evaluator's language (L11).

**SOURCE · Batch standing.** The owner adopted M-a (written multiplicities 1 and any), Z-a (positive declared arity), P-a (direct binder application), T-a (certificate reading) and V-a (the narrower restriction) in the verified f3-and-b18a-leans record. The b18a-nullary-refuse-subtree-stage record extends Z-a to a directly applied empty binder before execution. DESIGN's wider zero-variable and none multiplicity questions remain open. Claude Arch proposed Arch-C2 and Arch-C4 for this batch's declared parameter and pattern forms. The rule-author premise C2-port covers a port's last parameter for this trial. This source trial concerns bound arguments at internal operations. Slice 1's proposed export scope has no parameter taking a function (D209).

**PROPOSED · Trial boundary.** Use the declaration and placement table of [the grid](CASES-FUNCTION-VALUES.md). A start with initial state I05 is a judgment: no input, grant or run. The judgment reads the resolved program, its declaration set and the built-in choices. The pool's natural references are literals written at sort nat; this is a premise of the trial. Apply the admission walk and the use-once check below.

## Stages and their order

**PROPOSED · Three stages.** A program passes three stages in this order. Each runs only when every earlier stage admitted the program.

1. **Declaration admission.** Check the declarations and the resolved constructor and parameter fields, then the profile rules below, definition by definition in position order and parameter by parameter.
2. **Term admission.** The walk below, scope by scope in program order, with the following first-stop rule: the record reads obligations in emission order up to and including the first refusal; every later row stays in the generation inventory, marked *unvisited after stop*.
3. **The use-once check.** Check every scope in order, including binder bodies.

A refusal at stage 1 answers with the declaration and field and no scope. A refusal at stage 2 answers with the refused node, the clause and the place; the use-once check then answers no scope. INFERENCE: the check reads each variable's use-once standing from its context; a refused profile or placement leaves it undefined.

**PROPOSED · Generation.** Generate the inventory from the term's syntax in the walk's emission order, independently of the answers to structural tests. Record a test at its node and its result when reached. A refusal does not erase obligations generated inside that node or later in the walk. Mark every later generated obligation *unvisited after stop*. Beyond the last parameter there is no requested sort for an operand membership, but the operand still emits its own obligations. Other forms emit exactly the obligations specified by their walk rules, including the rule that generates nothing below a misplaced binder.

## Declaration admission: profiles

**PROPOSED · Profile rules.** For each bound parameter of each definition:

1. **Multiplicity written.** A profile with no written multiplicity is refused, naming the definition and the parameter (L02).
2. **Multiplicity domain.** Admit 1 and any. Refuse every other written value as a form unsupported in this trial, naming the definition, parameter and value (L13).
3. **Variables.** Refuse a profile with no argument variables as a form unsupported in this trial, naming the definition and parameter.
4. **Declarations with bound parameters (Arch-C2).** Admit a bound parameter on an operation defined by rules. Refuse a bound parameter on an evaluated symbol, a closed host operation or a non-last parameter of a port, naming the definition and parameter. For the port prefixes in this trial, C2-port supplies the last parameter as a bound continuation with its written multiplicity. Its request occurrence is reached after its operands. The [holdings rule](FUNCTION-HOLDINGS.md#interruption-markers) gives the marker rule at that boundary.
5. **Pattern at a bound parameter.** The pattern there must be a variable; a constructor pattern is refused, naming the definition, the rule and the parameter.
6. **No constructor with a bound parameter** (L14).

A declaration refusal names the declaration (the definition's signature), the field (the parameter) and the rule broken. The stage 2 generation inventory is still formed, every row unvisited after stop.

## Term admission: the walk

**PROPOSED · Emission.** For an ordinary call, visit its arguments in parameter order. Emit each child’s obligations before its membership at the corresponding parameter sort, with earlier arguments substituted. A variable emits nothing. A literal at sort A emits literal(v,A). A rule emits the obligations of its right-hand side and then membership of that side at the instantiated result sort. A plain definition is admitted as one rule whose head is a variable at each parameter, so its root emits member(root, B, Γ) last. A *let* emits its initializer's obligations, then its body's in Γ extended by the let binder at the initializer's checked sort. A *case formation* name.j(e) emits e's obligations, then member(e, held sort, Γ). A *tuple formation* with no field emits nothing; its checked sort is unit.

1. **Application of a bound-pattern variable** z(u₁, …, uₖ), Γ(z) = (C₁, …, Cⱼ ⇒ D). First the arity test: k = j, else refuse at the application's site, naming it and its operand count; the test precedes the operands. Then for i = 1 to k: everything checking uᵢ emits, then member(uᵢ, Cᵢ, Γ) when i ≤ j. These rows are generated whatever the arity test's result (*Generation*). Its checked sort is D; it emits nothing for itself (L06).
2. **Bound-pattern variable at a bound parameter:** the profile test, argument sorts and result sort agreeing node for node, else refuse at its site (L07). Multiplicity is not part of this test. No membership.
3. **Bound-pattern variable elsewhere:** refused at its site (L08).
4. **Binder at a bound parameter:** obligations of u in Γ, y⃗:C⃗, then member(u, D, Γ, y⃗:C⃗) (L09). Its variable count must equal the profile's argument count, else refuse at its site.
5. **Binder at the function place** (y⃗ ↦ u)(t⃗). Admit it by L10 with at least one bound variable. Refuse an empty binder as unsupported in this trial at its site, before walking operands or body. Otherwise walk t₁, …, tₖ in order, each emitting its own obligations with no membership and each yᵢ taking tᵢ's checked sort (L04). The operand count must equal the variable count, else refuse at the binder's site. Then emit u's obligations in Γ, y⃗:A⃗. The checked sort is u's.
6. **Binder elsewhere:** refused at its site; nothing below it is checked or emitted, including the membership of a rule whose right-hand side it is.

**PROPOSED · Readings of obligations.** A member row reads yes when the checked and asked sorts are one node; with distinct nodes it reads unknown. An unknown member with no applicable test is a refusal, at an operand and at a right-hand side or bound body alike. No test is supplied. A literal row of a pooled natural at nat reads yes on the pool premise. Profile, arity and placement tests are structural and are listed beside the obligations with their result.

## The use-once check on bound arguments

**SOURCE.** The check counts applications as sites, makes a variable at a bound parameter declared 1 a use-once function, and tests its placement (L15).

**SOURCE · Use-once introduction.** D162 (decided) states:

> A use-once value $a$: a bound or pattern variable of a use-once sort, or a node of a use-once sort (the result of an operation returning one, or a function made by clause (c)).

**INFERENCE · Sites and Record.** A local read of an existing marked variable is a site of that binding. It introduces no additional use-once value or Record entry. The purchased Record adds a scope's introduced values and their sites in that scope. A body’s read of an outside value identifies the same binding in private capture evidence. The introduction at a marked operation result or function made by clause (c) follows D162. A binding and the operation result that supplies it retain their respective records where they apply.

**SOURCE · Inherited check.** B17 supplies the underlying narrower judgment, including the conditional-use test for case analysis.

**PROPOSED · Additions.** A directly applied binder has a body scope after the scope it stands in. In each scope, a binder capturing an outside use-once value is refused at the binder (L16). A local read or application naming the resolved variable counts as a site in that scope. Count sites independently in each scope. Answer scopes in definition and rule order, visiting nested binder bodies in written order after their enclosing scope. Use D162 for the use-once variables and introduced result nodes. Include a let binder when its initializer has a marked sort. A let body belongs to the enclosing scope. For a use-once value, require exactly one site, with the second site as the place of refusal for excess uses and the scope result for zero uses. A count refusal names clause (b) for a head variable or a plain parameter and clause (a) for a let or branch binder, a binder parameter or a result node. Clause (d) governs function placement. The sole site of a use-once function must take it as an operator or as a parameter declared 1 (L15). Report a capture-form refusal before a count or placement refusal. The enclosing scope reports the refusal at the binder. The separate body scope records the outside site and checks its own local values. For a marked result node, its site is its place in its parent or the scope result. A port's bound parameter declared 1 is placed like any bound parameter declared 1.

## Totality certificate

**PROPOSED.** In increasing definition position, totality requires at most one written loop and every written callee to be earlier and total. Calls written inside a binder body count for the definition in which the binder is written. A definition with an application through a bound-pattern variable is not total. The failed clause names the application through the variable and its site. The manifest keeps possible non-termination.

## Price and evidence

**SOURCE · Price standing.** D1898 places reading, resolution and checking in the milestone B first-order driver outside execution fuel (built, partial). This paper trial also performs its narrower check before execution. The profile equation is proposed (L01, L02). The binder has no sort of its own under L04 (decided), with placement from L05 and L08 (proposed). The generation inventory and first-stop reading are the trial clauses above.

**PROPOSED · Evidence.** Bind each answer to the program, declaration set, scope locator and context; each obligation row to its statement, site, context and reading or mark; each structural test to its node and the profiles compared.
