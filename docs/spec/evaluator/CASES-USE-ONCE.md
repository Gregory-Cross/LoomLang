# Input grid

Each table gives fresh starts. Use the tables and rows in order. In the check table take the verdict and then the record observer; in the run table take ordinary, then linked-exact, then account; each on a separate identical start. IDs label inputs. For a check start derive the answer of the use-once check at each scope of the program. For a run start derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0 and hash descriptor H0. Use paired profile E0 from [the execution rules](CASES-USE-ONCE.md#execution-rules). At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings, memo map and consumption counts are empty. The initial activation is activation 0, the next activation count is 1 and the next name count is 0. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences, binders, declarations and names are scoped to the start. Admission and the starting pool are outside execution. No program has a membership guard, a condition test, an effect or a handler.

A check start has no input, no grant and no execution: it is a judgment on the resolved program under its declaration set.

**Sort premises.** The sorts are nat (the naturals), unit (the empty tuple ⟨⟩) and one data sort for each choice, named as the choice, whose constructors are its cases. A declaration set gives each declared choice its count, whether its sort carries the use-once mark, and the sort of the value each case holds. Each definition gives the sort of each parameter and of its result. A bound parameter is written (sorts of its variables; result sort)^m, with its multiplicity m, 1 or any. Every program is supplied as admitted in sort under the declaration set of its start: each argument, payload, rule body and root has, by identity of sort node, the sort its position asks for, and no guard is put in. This premise says nothing about any use-once rule, for a declaration set or for a program.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every run start. It is the read of the root let’s binder, the entry definition’s last expression. Visits at a site are numbered from one over the run. Returning the selected event’s value entails no further scheduled event.

Check observers:

- Verdict projects, for each scope of the program, keyed by its locator, the check’s answer: accept, or refuse with the value, the clause and the place it names. Where a declaration is refused it projects that refusal with the declaration and field it names. A scope is located as d.root for the root term of a plain definition, d.ri for the right-hand side of rule i of d, and d.n for the body of the binder at site n.
- Record projects Verdict plus, for each scope, each use-once value the check finds there, with how that value arises and the list of its sites in that scope. A place is written as the site of the occurrence, or as result for the place of the scope’s result.

Run observers:

- Ordinary projects exactly one of the returned-value, failure and stop slots. The returned-value slot holds the value by full content. The failure slot holds its payload and the names of the values held. The stop slot holds the visible primary allowance axis and the names of the values held. Public actions and later-readable state are also projected and are empty at this export. Write a natural in decimal, the empty tuple as ⟨⟩ and a case as choice.number(payload), recursively; a value of a sort marked use-once is followed by @ and its name. The logical failure payload names the failing definition and the retained arguments in parameter order. A stop or failure is visible through propagation.
- Linked-exact projects ordinary plus the selected event’s paired debit, and the available pair after the selected event’s commit or, when the selected event is not committed, at the run’s end after any stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0).
- Account projects ordinary plus one entry for each use-once value the run had, in the order the run came to have them: its name; how the run came to have it, either made, with the maker’s site, visit and activation, or given at entry; each consuming of it in run order, with the activation it happens in; and its state at the outcome, which is consumed, handed on with the result, held with the activation that holds it, or none of these.

A pre-entry refusal has no event projection under any run observer. Bind the private record and the observation separately. A value given at entry has the name its admission map supplies. A value the run makes has the name made.j, where j is the name count it took. An activation is written by its count.

Use the priced rows and fragments in [the execution rules](CASES-USE-ONCE.md#execution-rules) and the ownership account in [the run rules](OWNERSHIP.md).

## Complete lookup maps

Each run row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Reusing an ID in another start makes no cross-start identity assertion. A case’s payload names a pool reference; a case value carries its choice’s name and count, its case number and its payload. Equal content is one pool reference. An A0 entry also gives, for each value of the input whose sort is marked use-once under the start’s declaration set, the name that value comes with.

| Pool reference | Kind | Exact content | Validated metadata |
|---|---|---|---|
| v0 | natural | 2 | width 2 |
| v1 | natural | 5 | width 3 |
| v2 | tuple | ⟨⟩ | arity 0 |
| v3 | case | option.0(v2) | choice option with count 2 |
| v4 | case | option.1(v0) | choice option with count 2 |
| v5 | case | tk.0(v0) | choice tk with count 1 |
| v6 | case | bx.0(v5) | choice bx with count 1 |

| A0 map | Complete handle-to-pool map | Supplied names |
|---|---|---|
| A01 | `{"h0":"v0"}` | `{"h0":{}}` |
| A02 | `{}` | `{}` |
| A03 | `{"h0":"v3"}` | `{"h0":{}}` |
| A04 | `{"h0":"v4"}` | `{"h0":{}}` |
| A05 | `{"h0":"v5"}` | `{"h0":{"v5":"e0"}}` |
| A06 | `{"h0":"v6"}` | `{"h0":{"v5":"e0"}}` |
| A07 | `{"h0":"v6"}` | `{"h0":{"v6":"e0","v5":"e1"}}` |

## Choices and declaration sets

Every program has the built-in choices. No built-in choice is marked use-once. Each declaration set is complete and in written order.

| Built-in choice | Count | Held sort by case number |
|---|---:|---|
| order | 3 | unit, unit, unit |
| truth | 2 | unit, unit |
| option | 2 | unit, nat |

| Declaration set | Choice | Count | Use-once mark | Held sort by case number |
|---|---|---:|---|---|
| T01 | tk | 1 | yes | nat |
| T02 | tk | 1 | no | nat |
| T03 | tk | 1 | yes | nat |
| T03 | bx | 1 | no | tk |
| T04 | tk | 1 | yes | nat |
| T04 | bx | 1 | yes | tk |

## Resolved programs

Each program map and each definition’s site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition’s root. A local node names its resolved binder and a literal names its pooled reference. A let names its initializer site and then its body site; its binder is identified by its definition and its own node site and is in scope only in its body. A call node names its target definition and its argument sites in written order. A case node names a choice, a case number and its payload site. A case_of node names its subject site, a choice, its branches in written order as pairs of a case number and a body site, and its else site or null; the binder of the branch at position i is d.n.bi for the node’s site n, stands for the held value, and is in scope only in that branch’s body. A bind node stands at a bound parameter’s position in a call; it names its variables and its body site, and its variable y is d.n.y for the node’s site n, in scope only in that body. An apply node names the resolved binder of a variable that stands for a bound argument, and its argument sites in written order.

The entry d0 is a plain definition with a root. Every other definition is defined by rules: its parameters in order, and its rules in written order, each with its patterns as written and a body site, one pattern per parameter position. A pattern is a variable, `["var", x]`, or a constructor pattern, `["con", choice, case number, subpatterns]`; a constructor pattern with no subpattern names a case that holds nothing, and one with one subpattern stands for the value the case holds. The variable x of the rule at position i (from zero, in written order) of definition d is d.ri.x and is in scope only in that rule’s body. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Entry | Definition | Parameters | Result | Root or rules | Site map |
|---|---|---|---|---|---|---|
| P01 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P01 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["call","d3",["n2"]],"n2":["call","d4",["n3"]],"n3":["local","d1.r0.x0"]}` |
| P01 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P01 | d0 | d3 | p0: tk | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P01 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P02 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P02 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d4",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d2",["n4"]],"n4":["call","d3",["n5"]],"n5":["local","d1.n0"]}` |
| P02 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P02 | d0 | d3 | p0: tk | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P02 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P03 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P03 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d4",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d3",["n4","n6"]],"n4":["call","d2",["n5"]],"n5":["local","d1.n0"],"n6":["call","d2",["n7"]],"n7":["local","d1.n0"]}` |
| P03 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P03 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P03 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P04 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P04 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d2",["n2"]],"n2":["local","d1.r0.x0"],"n3":["local","d1.r0.x0"]}` |
| P04 | d0 | d2 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d2.r0.x0"]}` |
| P05 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P05 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["call","d3",["n2"]],"n2":["local","d1.r0.x0"]}` |
| P05 | d0 | d2 | p0: tk | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["literal","v1"]}` |
| P05 | d0 | d3 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}` |
| P06 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P06 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["call","d5",["n2"]],"n2":["local","d1.r0.x0"]}` |
| P06 | d0 | d2 | p0: tk | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d4",["n1","n3"]],"n1":["call","d3",["n2"]],"n2":["local","d2.r0.x0"],"n3":["call","d3",["n4"]],"n4":["local","d2.r0.x0"]}` |
| P06 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P06 | d0 | d4 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d4.r0.x0"]}` |
| P06 | d0 | d5 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d5.r0.x0"]}` |
| P07 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P07 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1","n4"]],"n1":["call","d2",["n2"]],"n2":["call","d4",["n3"]],"n3":["local","d1.r0.x0"],"n4":["call","d2",["n5"]],"n5":["call","d4",["n6"]],"n6":["local","d1.r0.x0"]}` |
| P07 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P07 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P07 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P08 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P08 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d4",["n2"]],"n2":["local","d1.r0.x0"],"n3":["let","n4","n6"],"n4":["call","d4",["n5"]],"n5":["local","d1.r0.x0"],"n6":["call","d3",["n7","n9"]],"n7":["call","d2",["n8"]],"n8":["local","d1.n3"],"n9":["call","d2",["n10"]],"n10":["local","d1.n0"]}` |
| P08 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P08 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P08 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P09 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P09 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["call","d3",["n2"]],"n2":["local","d1.r0.x0"]}` |
| P09 | d0 | d2 | p0: tk | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["local","d2.r0.x0"]}` |
| P09 | d0 | d3 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}` |
| P10 | d0 | d0 | p0: option | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P10 | d0 | d1 | p0: option | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1","n2","n4"]],"n1":["literal","v1"],"n2":["call","d4",["n3"]],"n3":["literal","v0"],"n4":["local","d1.r0.x0"]}` |
| P10 | d0 | d2 | p0: nat, p1: tk, p2: option | nat | `[{"patterns":[["var","x0"],["var","x1"],["con","option",0,[]]],"body":"n0"}]` | `{"n0":["call","d3",["n1"]],"n1":["local","d2.r0.x1"]}` |
| P10 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P10 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P11 | d0 | d0 | p0: option | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P11 | d0 | d1 | p0: option | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1","n4"]],"n1":["call","d3",["n2"]],"n2":["call","d4",["n3"]],"n3":["literal","v0"],"n4":["local","d1.r0.x0"]}` |
| P11 | d0 | d2 | p0: nat, p1: option | nat | `[{"patterns":[["var","x0"],["con","option",0,[]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P11 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P11 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P12 | d0 | d0 | p0: option | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P12 | d0 | d1 | p0: option | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v0"],"n3":["case_of","n4","option",[[0,"n5"],[1,"n7"]],null],"n4":["local","d1.r0.x0"],"n5":["call","d2",["n6"]],"n6":["local","d1.n0"],"n7":["call","d2",["n8"]],"n8":["local","d1.n0"]}` |
| P12 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P12 | d0 | d3 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}` |
| P13 | d0 | d0 | p0: option | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P13 | d0 | d1 | p0: option | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1","n2"]],"n1":["local","d1.r0.x0"],"n2":["call","d4",["n3"]],"n3":["literal","v0"]}` |
| P13 | d0 | d2 | p0: option, p1: tk | nat | `[{"patterns":[["con","option",0,[]],["var","x1"]],"body":"n0"},{"patterns":[["con","option",1,[["var","x0"]]],["var","x1"]],"body":"n2"}]` | `{"n0":["call","d3",["n1"]],"n1":["local","d2.r0.x1"],"n2":["call","d3",["n3"]],"n3":["local","d2.r1.x1"]}` |
| P13 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P13 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P14 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P14 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d2",["n2"]],"n2":["local","d1.r0.x0"],"n3":["case_of","n4","tk",[[0,"n5"]],null],"n4":["local","d1.n0"],"n5":["local","d1.n3.b0"]}` |
| P14 | d0 | d2 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d2.r0.x0"]}` |
| P15 | d0 | d0 | p0: nat | tk | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P15 | d0 | d1 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["call","d3",["n2"]],"n2":["local","d1.r0.x0"]}` |
| P15 | d0 | d2 | p0: tk | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P15 | d0 | d3 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}` |
| P16 | d0 | d0 | p0: tk | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P16 | d0 | d1 | p0: tk | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["local","d1.r0.x0"]}` |
| P16 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P17 | d0 | d0 | p0: tk | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P17 | d0 | d1 | p0: tk | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1","n3"]],"n1":["call","d2",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d2",["n4"]],"n4":["call","d4",["n5"]],"n5":["literal","v0"]}` |
| P17 | d0 | d2 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P17 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P17 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P18 | d0 | d0 | p0: bx | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P18 | d0 | d1 | p0: bx | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1","n3"]],"n1":["call","d2",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d2",["n4"]],"n4":["local","d1.r0.x0"]}` |
| P18 | d0 | d2 | p0: bx | nat | `[{"patterns":[["con","bx",0,[["con","tk",0,[["var","x0"]]]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P18 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P19 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P19 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["let","n1","n3"],"n1":["call","d4",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d2",["n4"]],"n4":["bind",["y0"],"n5"],"n5":["call","d3",["n6"]],"n6":["local","d1.n0"]}` |
| P19 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["apply","d2.r0.x0",["n1"]],"n1":["literal","v1"]}` |
| P19 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P19 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P20 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P20 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["call","d3",["n3"]],"n3":["call","d4",["n4"]],"n4":["local","d1.n1.y0"]}` |
| P20 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["apply","d2.r0.x0",["n1"]],"n1":["literal","v1"]}` |
| P20 | d0 | d3 | p0: tk | nat | `[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P20 | d0 | d4 | p0: nat | tk | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}` |
| P21 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P21 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}` |
| P21 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1"]],"n1":["local","d2.r0.x0"]}` |
| P21 | d0 | d3 | p0: (nat; nat)^any | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d4",["n1","n3"]],"n1":["apply","d3.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d3.r0.x0",["n4"]],"n4":["literal","v1"]}` |
| P21 | d0 | d4 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d4.r0.x0"]}` |
| P22 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P22 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}` |
| P22 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["apply","d2.r0.x0",["n3"]],"n3":["local","d2.n1.y0"]}` |
| P22 | d0 | d3 | p0: (nat; nat)^any | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d4",["n1","n3"]],"n1":["apply","d3.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d3.r0.x0",["n4"]],"n4":["literal","v1"]}` |
| P22 | d0 | d4 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d4.r0.x0"]}` |
| P23 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P23 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}` |
| P23 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d3",["n1","n3"]],"n1":["apply","d2.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d2.r0.x0",["n4"]],"n4":["literal","v1"]}` |
| P23 | d0 | d3 | p0: nat, p1: nat | nat | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d3.r0.x0"]}` |
| P24 | d0 | d0 | p0: nat | nat | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P24 | d0 | d1 | p0: nat | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}` |
| P24 | d0 | d2 | p0: (nat; nat)^1 | nat | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["literal","v1"]}` |

## Narrower use-once check

| ID | Program | Declaration set |
|---|---|---|
| G01 | P01 | T01 |
| G02 | P03 | T01 |
| G03 | P12 | T01 |
| G04 | P19 | T01 |
| G05 | P02 | T01 |
| G06 | P03 | T02 |
| G07 | P04 | T01 |
| G08 | P05 | T01 |
| G09 | P06 | T01 |
| G10 | P07 | T01 |
| G11 | P08 | T01 |
| G12 | P09 | T01 |
| G13 | P10 | T01 |
| G14 | P11 | T01 |
| G15 | P13 | T01 |
| G16 | P14 | T01 |
| G17 | P15 | T01 |
| G18 | P16 | T01 |
| G19 | P17 | T01 |
| G20 | P18 | T03 |
| G21 | P18 | T04 |
| G22 | P20 | T01 |
| G23 | P21 | T01 |
| G24 | P22 | T01 |
| G25 | P23 | T01 |
| G26 | P24 | T01 |

## Reference activation and ownership account

| ID | Program | Declaration set | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|---|
| G27 | P01 | T01 | h0 | A01 | `{"W":15,"C":2}` |
| G28 | P03 | T01 | h0 | A01 | `{"W":19,"C":2}` |
| G29 | P12 | T01 | h0 | A03 | `{"W":15,"C":2}` |
| G30 | P12 | T01 | h0 | A04 | `{"W":15,"C":2}` |
| G31 | P01 | T01 | h0 | A01 | `{"W":14,"C":2}` |
| G32 | P01 | T01 | h0 | A01 | `{"W":13,"C":2}` |
| G33 | P01 | T01 | h0 | A01 | `{"W":12,"C":2}` |
| G34 | P01 | T01 | h0 | A01 | `{"W":10,"C":2}` |
| G35 | P01 | T01 | h0 | A01 | `{"W":9,"C":2}` |
| G36 | P01 | T01 | h0 | A01 | `{"W":15,"C":1}` |
| G37 | P02 | T01 | h0 | A01 | `{"W":16,"C":2}` |
| G38 | P03 | T01 | h0 | A01 | `{"W":14,"C":2}` |
| G39 | P03 | T02 | h0 | A01 | `{"W":19,"C":2}` |
| G40 | P04 | T01 | h0 | A01 | `{"W":12,"C":2}` |
| G41 | P05 | T01 | h0 | A01 | `{"W":13,"C":2}` |
| G42 | P06 | T01 | h0 | A01 | `{"W":20,"C":2}` |
| G43 | P07 | T01 | h0 | A01 | `{"W":24,"C":4}` |
| G44 | P08 | T01 | h0 | A01 | `{"W":26,"C":4}` |
| G45 | P08 | T01 | h0 | A01 | `{"W":21,"C":4}` |
| G46 | P09 | T01 | h0 | A01 | `{"W":20,"C":2}` |
| G47 | P09 | T01 | h0 | A01 | `{"W":21,"C":2}` |
| G48 | P10 | T01 | h0 | A03 | `{"W":17,"C":2}` |
| G49 | P10 | T01 | h0 | A04 | `{"W":17,"C":2}` |
| G50 | P10 | T01 | h0 | A04 | `{"W":12,"C":2}` |
| G51 | P10 | T01 | h0 | A02 | `{"W":17,"C":2}` |
| G52 | P10 | T01 | h0 | A03 | `{"C":2}` |
| G53 | P11 | T01 | h0 | A03 | `{"W":16,"C":2}` |
| G54 | P11 | T01 | h0 | A04 | `{"W":16,"C":2}` |
| G55 | P13 | T01 | h0 | A03 | `{"W":16,"C":2}` |
| G56 | P13 | T01 | h0 | A04 | `{"W":16,"C":2}` |
| G57 | P14 | T01 | h0 | A01 | `{"W":13,"C":2}` |
| G58 | P15 | T01 | h0 | A01 | `{"W":13,"C":2}` |
| G59 | P16 | T01 | h0 | A05 | `{"W":7,"C":0}` |
| G60 | P16 | T01 | h0 | A05 | `{"W":0,"C":0}` |
| G61 | P17 | T01 | h0 | A05 | `{"W":18,"C":2}` |
| G62 | P18 | T03 | h0 | A06 | `{"W":12,"C":0}` |
| G63 | P18 | T04 | h0 | A07 | `{"W":12,"C":0}` |

## Scope premises

Read these scope premises together with [the starts](CASES-USE-ONCE.md).

1. **Two tables.** Each start in the check table asks for the use-once check's verdict and record for one program under one declaration set ([USE-ONCE.md](USE-ONCE.md)). Each start in the run table asks for one run, its three observations and its account ([OWNERSHIP.md](OWNERSHIP.md)). A program may appear in both tables, and each start is read on its own. Declaration admission runs before the check; where it refuses a declaration, the verdict projects that refusal and no scope's answer.
2. **The check does not gate the runs.** A run start's program is run whatever the check answers for it. Its pre-entry checks are those of the installed pages: the configuration, the offered handle, and the program's rule heads and choices. The sort premises are supplied as admitted.
3. **Held starts.** A run start is held when it passes a use-once value across the entry boundary: its admission map supplies a name for a value of its input, or its entry definition's result has a sort marked use-once under the start's declaration set. The hold leaves the run and its projections unissued. Release requires a defined host ownership interface for use-once values crossing entry, including an admitted value nested in a container.
4. **Programs with a binder.** A program with a binder or an application of a variable appears only in the check table. No run is asked of it.
5. **Sort premises.** The grid supplies each definition's parameter and result sorts and the declaration sets' marks and held sorts, and it supplies every program as admitted in sort. A bound parameter's multiplicity is the use-once standing of its variable, not part of its sort, so the sort premise compares the variables' sorts and the result sort only. These premises are this trial's, PROPOSED, and are not an installed admission rule.
6. **Reads and names.** A read of a pattern variable or a branch binder is a local read, at the (1,0) row. In the account, made.j names the value made at the run's making count j, from 0. Activations are written by count, with the top entry's body in activation 0.

## Scoped execution clauses

Paired profile E0 uses the priced rows below. Read it with [the starts](CASES-USE-ONCE.md) and [the scope premises](CASES-USE-ONCE.md#scope-premises). A *start* fixes the input, declaration set, balances and initial state. An *observer* projects the result to the fields its contract buys.

## Execution rules

Admission resolves the program's choices, heads and bindings from its complete declarations, and looks up the offered handle and required limits. Zero is an allowed limit. A missing required limit gives a configuration refusal, and an absent offered handle gives an admission refusal. Before entry, these reports have no reached event or projection (I01, I04, I05). Use the supplied sort premises. For a check start apply the declaration admission rule on [the check page](USE-ONCE.md) before answering any scope. For a run start apply the entry-boundary hold from [the scope premises](CASES-USE-ONCE.md#scope-premises).

| Reached event | Paired price | Refusal fragments | Paid fragments |
|---|---:|---|---|
| Top entry, literal read, or local read (I01) | (1,0) | Quote → WorkCheck | Quote → WorkCheck → hold → stage binding or reference → Commit |
| Ordinary call, any positive arity (I02, I04) | (1,0) | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |
| Case formation with obtained payload v (I03) | (a(v)+2, 2) | Quote → PairCheck | Quote → PairCheck → hold → stage header and payload reference → Commit |

Entry binds the input already admitted. A literal selects the pooled reference. A local selects its resolved binding, including a pattern or branch binder. For a case payload, a(v) is the validated digit width of a natural, including width one for zero, or one for a tuple or the admitted built-in none. These are the supported payload forms. Formation pays on each committed occurrence, including when content is already interned. The case header names its resolved choice and number, and the slot names the obtained payload (I01, I03).

Evaluate operands in written order. A stop or failure propagates with its original site and prevents later operands and the enclosing quote. A let evaluates its initializer, binds the obtained value for the body and forwards the body result. For WorkCheck compare work. At PairCheck compare work first and the exact construction amount second, recording both deficits. Refusal has no hold, staging or debit. Work is primary if both axes fall short. After a passed check hold the pair, stage the binding, selection or result, and commit it with the debit and mandatory evidence. Earlier commits stand. Transfer, return, propagation and a let binding add no event (I01, I02, I03).

At every reached call quote, bind each ordered argument position to a distinct earlier paid event belonging to that argument's evaluation. Use its committed read when a literal or local returns, the returned nested call's own caller-site Commit, or the body witness of a structural let. A refused call quote participates. Preserve the ordered witnesses even for aliased values and compare against all earlier assignments in the run. The record's association adds no price (I02, I03, I05).

A paid ordinary call creates one fresh activation before trying any rule. Test heads in written order, each in parameter order. A variable matches and binds its reference. A constructor pattern tests the resolved choice, by name and count, and the case number. A pattern with no subpattern requires an empty tuple payload. With a subpattern, continue on the held reference. A failed head discards all its tentative bindings and consumes nothing. Use the first matching rule and its resolved bindings. For no match, the failure retains the failing definition and the arguments in parameter order except positions of a use-once sort, which it leaves out; a name from a left-out position is held only if the run has not consumed it. The call's paid prefix stands. Trying, selecting, reporting and propagating add no fragment or debit (I04). [The run rules](OWNERSHIP.md) specify ownership across these boundaries.

An analysis evaluates its subject before selecting. Resolve its choice, branch numbers and else target before execution. When the subject has that choice and a listed number, bind the payload reference in the unique named branch of that number. If the number is unlisted, use its else with the incoming environment. A different choice or a non-case selects the admitted none without evaluating either a branch or else. Subject and arm events pay their own rows. Select, bind and forward structurally with no further event or debit (I05).

The run table uses the listed event kinds and the account rules. The check table supplies bound-parameter sort premises for its binder and application nodes. Declaration checks and structural selection add no execution charge. The [observer contracts](CASES-USE-ONCE.md#observer-and-record-contracts) specify what to project. The writing of a name beside a value follows [the run rules](OWNERSHIP.md).

## Further clauses relied on

**SOURCE.** Passages referred to by local labels.

> L17 · permits any number of calls, including zero.

> L17 · The signature must state it; one that states none is refused, with no default

> L03 · A site of $a$ in $D$ is an occurrence: an argument position reached along one path from the root of $D$; a node reached along two paths gives each of its sites twice.

> L18 · the place of a scope's result is a site though no argument position.

> L10 · Mean writes the membership claims of […] and, scope by scope, the use-once result […].

> L37 · consumed: a count for each use-once value

> L45 · outcome ::= returned(value) | failed(payload, held) | asked(request, continuation)

> L33 · Use: $r_c$ consumes each use-once value as $r_r$ does, value for value and activation for activation

> L46 · a log the runtime keeps of three events, each with the name of the value and the activation it happens in.

> L11 · Reading, resolution, checking, interning the input and literals before execution, and reporting are outside execution fuel.

> L47 · which values used only once were consumed, value for value and activation for activation

> L39 · Before committing a request, reply, visible write, ownership change or other recorded action, secure the bounded capacity for its required record and jointly funded value constructions.

> L12 · the use-once check, which may be the narrower rule of […]

> L08 · For a scope in its context the check answers $\mathsf{accept}$ or $\mathsf{refuse}(w, \textit{clause}, \textit{place})$, naming the value, the clause and the place; it gives no count.

> L21 · Agreement, check (3) of […], is one-way, because the narrower rule refuses right terms by its make […].

L14 places branch occurrences in the enclosing use-once scope.

> L32 · No operation gives a program a use-once value's name: it is seen in outcomes, records and comparisons only.

> L30 · In the proposed accounting, a run *makes* a use-once value at each run of a constructor of a data sort declared use-once […]

> L36 · An operation with no rules that is closed (implemented in the host, or an evaluated definition) takes no use-once value

## Source labels

| Label | Local file and line (excerpt: a quoted passage; otherwise a local restatement or use, not a quotation) |
|---|---|
| I01 | CASES-USE-ONCE.md 283 |
| I02 | OWNERSHIP.md 11 |
| I03 | OWNERSHIP.md 15 |
| I04 | OWNERSHIP.md 30 and 37, restating MATCH.md and UNMATCHED.md |
| I05 | OWNERSHIP.md 11 |
| L01 | USE-ONCE.md 72, excerpt |
| L02 | USE-ONCE.md 76, excerpt |
| L03 | USE-ONCE.md 80, excerpt |
| L04 | USE-ONCE.md 84, excerpt |
| L06 | USE-ONCE.md 88, excerpt |
| L07 | USE-ONCE.md 5, 94 and 96 |
| L08 | CASES-USE-ONCE.md 333, excerpt |
| L09 | USE-ONCE.md 98, excerpt |
| L10 | CASES-USE-ONCE.md 315, excerpt |
| L11 | CASES-USE-ONCE.md 325, excerpt |
| L12 | OWNERSHIP.md 131, excerpt |
| L13 | USE-ONCE.md 102, excerpt |
| L14 | CASES-USE-ONCE.md 337 |
| L15 | USE-ONCE.md 92, excerpt |
| L16 | USE-ONCE.md 104, excerpt |
| L17 | CASES-USE-ONCE.md 307, excerpt |
| L18 | USE-ONCE.md 90, excerpt |
| L19 | USE-ONCE.md 74, excerpt |
| L21 | CASES-USE-ONCE.md 335, excerpt |
| L22 | USE-ONCE.md 49 |
| L23 | OWNERSHIP.md 87, excerpt |
| L24 | OWNERSHIP.md 5 |
| L25 | OWNERSHIP.md 89, excerpt |
| L26 | OWNERSHIP.md 91, excerpt |
| L27 | OWNERSHIP.md 101, excerpt |
| L28 | OWNERSHIP.md 109, excerpt |
| L29 | OWNERSHIP.md 111, excerpt |
| L30 | OWNERSHIP.md 105, excerpt |
| L31 | OWNERSHIP.md 95, excerpt |
| L32 | OWNERSHIP.md 97, excerpt |
| L33 | CASES-USE-ONCE.md 321, excerpt |
| L34 | OWNERSHIP.md 125, excerpt |
| L35 | OWNERSHIP.md 115, excerpt |
| L36 | CASES-USE-ONCE.md 343, excerpt |
| L37 | CASES-USE-ONCE.md 317, excerpt |
| L38 | OWNERSHIP.md 119, excerpt |
| L39 | CASES-USE-ONCE.md 329, excerpt |
| L40 | OWNERSHIP.md 123, excerpt |
| L41 | OWNERSHIP.md 121, excerpt |
| L42 | OWNERSHIP.md 72 |
| L43 | OWNERSHIP.md 117, excerpt |
| L45 | CASES-USE-ONCE.md 319, excerpt |
| L46 | CASES-USE-ONCE.md 323, excerpt |
| L47 | CASES-USE-ONCE.md 327, excerpt |
| L48 | USE-ONCE.md 108, excerpt |
| L49 | OWNERSHIP.md 133, excerpt |
| L50 | OWNERSHIP.md 135, excerpt |
| L51 | OWNERSHIP.md 137, excerpt |
