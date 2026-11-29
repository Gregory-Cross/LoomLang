# The narrower use-once check

**Words.** A *term* here is a finite tree of nodes, each with a kind and an ordered list of children. The *written order* of a tree's nodes is its preorder: a node, then its children's subtrees from left to right. A *binder* is a node y⃗ ↦ u that binds the variables y⃗ in its *body* u. A variable is *bound outside* a subtree when the node that binds it is not inside that subtree. A *context* maps each variable to its sort and to its use-once standing. A *scope* is one of three kinds of subtree, defined below; the check gives one answer per scope. A *site* of a value in a scope is one occurrence of it there. #_D(a) is the number of sites of a in the scope D, read in {0, 1, ≥2}.

**SOURCE · Domain.** A sort marked use-once has no law to copy or to drop its values (L01, proposed). A scope is the body of a binder, the right-hand side of a rule or a whole term. Use-once values of the scope include bound or pattern variables and nodes of a use-once sort (L02, decided). Clauses (a) and (b) govern the occurrences of made and bound values (L03, working rule and proposed, and L04, decided). Clause (d) restricts the position of a use-once function (L06, decided). Use the narrower rule and placement tests below (L07). The answer is accept or refuse(value, clause, place) (L08). Report a source violation by rule and place and an unsupported form by form and trial scope (L09).

**PROPOSED · Trial boundary.** Use the check table, resolved programs and declaration sets of [the input grid](CASES-USE-ONCE.md), read with [the scope premises](CASES-USE-ONCE.md#scope-premises). A check start is a judgment on one resolved program under one declaration set. It has no input, grant, schedule or run, and it reads nothing beyond the program, its declarations and its sorts. The sort premises of the input grid are supplied as admitted: each argument, payload, rule body and root has the sort its position asks for. This page adds no sort rule. The check is a stage of admission, writing its result scope by scope (L10, proposed), and like reading and checking before execution it is outside execution fuel (L11, built for the partial driver). The narrower check supplies a reference judgment for these starts (L12).

## Scopes and their values

**PROPOSED · Scopes.** A program has these scopes, in this order. For each definition in program order: its root term if it is a plain definition, located as d.root, or else the right-hand side of each rule in written order, located as d.ri. Each scope is followed by the bodies of the binders standing in it, in written order and located as d.n for the binder's site n, each followed in turn by the binder bodies inside it. Node IDs are unique within a definition ([the input grid](CASES-USE-ONCE.md)), so d.n names one binder. The body of a let is no scope: it belongs to the scope the let stands in (L02, decided; L13, decided). The branches of a case analysis belong to the scope containing the analysis (L14, proposed).

**PROPOSED · Variables bound by a scope.** A plain definition's root scope binds its parameters, with their declared sorts; a plain definition is read as one rule whose head is a variable at each parameter, so its parameters fall under clause (b) as head variables do. A rule's scope binds the variables of its head. A variable standing at a parameter has that parameter's sort. A variable inside a constructor pattern has the sort that the matched case holds, as the declaration set gives it. A binder body's scope binds the binder's variables, with the sorts of the bound parameter's profile. A let binder and a branch binder are bound inside the scope where the let or the analysis stands.

**PROPOSED · The use-once values of a scope D** (L02, L04, L15, L16). A node or variable is *in D* when it lies in D's subtree and not in the body of a binder standing in D. The use-once values of D are:

1. each variable that D binds whose sort is marked use-once;
2. each let binder in D whose initializer has a sort marked use-once (L16, proposed);
3. each branch binder of a case analysis in D whose held sort is marked use-once;
4. each head variable that D binds standing at a bound parameter declared 1, a *use-once function* (L04, decided). A variable at a bound parameter declared any is not use-once, since any permits any number of calls, including zero (L17, proposed);
5. each node in D that is an operation returning a sort marked use-once: a call of a definition whose result sort is so marked, a case formation of a choice so marked, or an application whose profile's result sort is so marked (L02, decided; L15, proposed); and each let in D whose sort is so marked, as the let's own result, whose one site is where the let stands (L16, proposed).

A local read, a case analysis and a binder are not values of their own, and a let is one only as item 5 says. The *introduction order* of D's values is this: first the variables D binds, in head order, and then a walk of D in written order, with three adjustments. A node's value comes after its children. A let binder comes after its initializer and before its body. A branch binder comes at the start of its branch.

**PROPOSED · Sites** (L03, L18, L15). A variable value's sites in D are the local reads and applications in D that name its resolved binder, taken in written order, each written as its node's site. A node value's one site is the place where the node stands, written as that place. That place is an argument position of its parent call or application; the initializer or the body of a let; the payload of a case formation; the subject, a branch or the else of an analysis; or the place of D's result, written *result* (L18: "the place of a scope's result is a site though no argument position"). Each node in these tree-shaped site maps has one parent, so a node value has exactly one site. A node reached along two paths (L03, L15) cannot be written in these maps.

**PROPOSED · Captures.** A binder standing in D *captures* a variable bound outside the binder when the binder's body, read as a scope, has a site of that variable. The binder's site is not a site of what it captures. Sites are never gathered across two binders (L03).

## The check

**PROPOSED · Tests.** For a scope D in its context, the check runs the tests below. Each failing test gives a refusal that names a value, a clause and a place.

1. **Narrower rule.** A binder in D refuses when it captures a use-once value: a parameter, head variable, let binder, branch binder or binder variable whose sort is marked use-once, or a head variable standing at a bound parameter declared 1 (L02, proposed; L07, decided). The value named is the first such captured value, by the written order of its sites in the body. The place is the binder's site. The clause is the narrower rule, a form unsupported in this trial (L08, L09).
2. **Analysis form.** A case analysis in D refuses when its subject has a sort marked use-once (L04, decided). The value named is the subject's variable when the subject is a local read, and otherwise the subject node, written as its site, even where that node is not itself one of D's use-once values (a case analysis is not one). The place is the analysis's site. The clause is clause (b): such an analysis is written as rules.
3. **Count.** Each use-once value of D has exactly one site in D. The clause is clause (a) (L03, L16) for a let binder, a branch binder, a binder's variable and a node value. It is clause (b) (L04) for a variable of a rule's head or of a plain definition's parameter list, including a use-once function. With no site the place is *result*: the value reaches the end of its scope neither consumed nor handed on. A variable's sites are always written as node sites and a node value always has one site, so a refusal whose place is *result* always means no site. With two or more sites the place is the second site in written order.

   **Conditional use (test 3a).** The adopted amendment to the slice 1 narrower check (D209) refuses a use-once value of D with exactly one site when an arm of a case analysis in D encloses that site and adds a branch condition absent at the value's introduction. An arm is one branch or the else. Use the first such enclosing analysis in written order. The refusal names the value, the clause test 3 assigns to it and the site of that analysis as the place. The subject is outside its analysis's arms, and a branch binder is introduced in its own branch. This conservative test serves the return obligation of D182, including where an arm is unavoidable.
4. **Placement.** The one site of a use-once function is the function of an application, or an argument at a bound parameter declared 1. At any other site the clause is clause (d) (L06, decided; L07, proposed) and the place is that site.

**PROPOSED · Answer of a scope.** The answer is accept when no test fails. Otherwise it is refuse(value, clause, place) for the first failure in this order. First come the form refusals of tests 1 and 2, by the written order of their binder or analysis nodes. Then come the values in introduction order, each with its count failure, then its conditional-use failure, then its placement failure. The answer gives no count (L08). Each scope is answered on its own: no answer depends on another scope's answer, and a refused binder's body is still checked as a scope, with its own values. The program is refused when declaration admission refuses a declaration or when any scope refuses.

**PROPOSED · Declaration admission.** The declaration rule runs as declaration admission, in the declaration account (L48, proposed), before the check. Each declared choice not marked use-once is admitted only if none of its cases holds a sort marked use-once. Otherwise declaration admission refuses the choice, and the refusal names the choice and the value the offending case holds (L01, proposed. L19 and L48, decided). Select the field of the offending case with the least case number. Identify it by the resolved choice and case number. The project owner's B17 reply 127626 adopts the least-case convention for this check. The built-in choices hold no sort marked use-once. A declaration-admission refusal is not an answer of the check: the check then answers no scope, because the scopes' values depend on the marks the declarations give.

**PROPOSED · Purchased Record and private evidence.** For each scope the purchased Record contains its Verdict and its use-once values in introduction order, how each arises and its sites. Read the [observer contracts](CASES-USE-ONCE.md#observer-and-record-contracts). Private check evidence carries each capture (binder, captured value and its sites inside the body) and each refused analysis. A value's locator is its resolved binder (d.p for a parameter, d.ri.x for a head variable, d.n for a let binder, d.n.bi for branch i's binder, d.n.y for a binder's variable) or its node's site. A let's own result has the let's site as its locator, the same as its binder's, and the record tells the two apart by how each arises.

## Relation to execution

**SOURCE / INFERENCE.** The check counts occurrences (L03). Its comparison with consumption in a run is one-way (L21, proposed). Refusal alone supplies no run conclusion.
**PROPOSED · Cost.** The check walks each scope once in written order. Each node of the program lies in exactly one scope, and a count stops at two, since three answers suffice (L03). The work is therefore bounded by a constant times the number of nodes and values of the admitted program. The walk keeps a stack of enclosing arms and records its depth at each value's introduction. The path to a resolved site extends the introduction's arm path. When a site's path extends beyond that depth, its first additional arm gives the conditional-use locator. Keep that locator for the sole-site case. It reads no grant and no value and needs no allowance, so it cannot be cut short. A shared graph that the check reads by path (L22, working rule) would need its own bound. This trial's site maps are trees.

## Price and evidence

**SOURCE · Rule standing.**

| Rule | Class | Source |
|---|---|---|
| Scopes, use-once values and sites | Governing equation only: the count of clause (a) is a working rule; the domain and the let's scope are adopted rules with their bound scope | L02, L13 (decided); L03 (working rule and proposed); L15, L14, L16 (proposed) |
| Clause (b) and the analysis form | Adopted rule | L04 (decided) |
| Conditional use of an already introduced value | Adopted amendment to the slice 1 narrower check | N1 (A), project owner's B17 reply 127626. D182 decides the return obligation. |
| Narrower rule and the placement (d) | Adopted rule (narrower rule) with a proposed scope for clause (d) | L07 (decided; proposed) |
| Clause (d) | Adopted rule | L06 (decided) |
| Answer form | Governing equation only, at proposed standing; a report's rule and place, or form and trial scope, is an adopted rule | L08 (proposed); L09 (decided) |
| Declaration rule | Governing equation only, at proposed standing; its refusal naming the field is an adopted rule; it runs as declaration admission before the check | L01, L48 (proposed); L19, L48 (decided) |
| The check's run | Not a price edge: a judgment before execution, outside execution fuel; no row is required, so none is missing | L10 (proposed); L11 (built) |

**PROPOSED · Evidence.** Bind each answer to the program, the declaration set, the scope's locator and the context. Bind a refusal to the named value, the clause and the place. Bind the record to each value's introduction and sites and to each capture. The check has no event, fragment, debit or grant.

## Governing excerpts

**SOURCE.** Read the excerpts with the [local label directory](CASES-USE-ONCE.md#source-labels).

> L01 · use-once, $\mathrm{uo}(A)$, means $T$ has no law to copy or to drop values of $A$.

> L19 · If the declaration omits the mark, refuse it and name the field.

> L02 · The check runs on every use-once value, scope by scope.

> L02 · The body of a core let is no scope: it belongs to the scope the let stands in […].

> L03 · Sites are never gathered across two binders.

> L03 · A consuming site here is any site: occurrences are counted, not whether the run consumes the value there or only moves it […].

> L04 · So a case analysis on a use-once value is written as rules taking it as an argument.

L04 places the use-once function’s single site under the restrictions of clause (d).

> L06 · A use-once function may stand only where its taker calls it exactly once: as the function of an application, or as a bound argument declared $\mathbf{1}$.

> L18 · Handing on a scope's result is one site.

> L15 · In the check a use-once value that is an operation's result is an occurrence of its node: one node reached along two paths is two values, each with the one site it stands at; a variable reached along two paths is one value with two sites […].

L07 binds the narrower scope rule used here, including the refusal of a binder that refers to an outside use-once value.

L07 also binds the scope of the use-once-function placement check here.

> L09 · For a source violation give the rule and place.

L08 treats a refused binder as an unsupported form in this trial.

> L13 · A let's body is not a scope of its own: $e$ and $b$ belong to the scope the let stands in, and that scope's sites are counted through both.

> L16 · Where $e$ was checked at a use-once sort, $x$ is a use-once value of that scope and has exactly one site in $b$.

> L16 · A value standing as the whole of $b$ has that body position as its one site, and the let's own result has its site where the let stands.

> L48 · The proposed declaration account allows a constructor parameter of a use-once sort only where its data sort is declared use-once.

> L48 · A refusal under that rule names the field […].
