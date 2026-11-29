# Certificate and fueled evaluation · fixed trial inputs

A start fixes the resolved program, offered handles and admission map, grant, prior state, schedule and observers. A site is a written occurrence in its definition. A visit counts reaches of that site across the run, starting at one. An event is one reached transition at a site and visit. Its price is a pair (work, construction). An observer projects specified fields of the record. (L01)

Use the tables and rows in the order given. For each first-table start derive the judgment and its applicable records using [CERTIFICATE.md](CERTIFICATE.md). For each second-table offer use [FUELED-RUN.md](FUELED-RUN.md). Run ordinary first and linked-exact second on separate identical starts. Derive the reached phase, private record, projection and check-reader report for each. (L01)

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0 and paired descriptor b13-pair. Use the applicable candidate prices and unary call rule in [Entry, reads and calls](CASES-CERTIFICATE-RUN.md#entry-reads-and-calls) and [Candidate subtraction rule](FUELED-RUN.md#candidate-subtraction). There is no price row for a loop turn in b13-pair. At export b the single serial root scope supplies W and C as exact natural numbers. Both limits are required with no defaults. Only keys in the grant map are supplied. Values are exact naturals. The interruption column supplies the schedule, with none meaning no external interruption. (L01, L02)

Initially committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked and optional reuse is off. Handles, definitions, occurrences and binders are local to the start. Each called definition has its own parameter environment. Admission and the starting pool precede execution. (L01)

## Observers

**SOURCE · B13 sampling.** Claude A chose the Commit-or-cleanup sample under the owner's delegation for this revisable trial. The owner's later end-sample decision specifies the return case with the selection unreached.

The certificate reader buys the selected definition’s judgment, its number of written counted loops, and the distinct definitions its body calls with their program positions. Its private pass is defined on the certificate page. (L03)

Ordinary buys the natural in the result slot or the visible stop in the stop slot, with its primary allowance axis or scheduled physical cause. The other slot is absent. Public actions are empty and later-readable state is empty at b. Propagation preserves the original reason. (L04)

Linked-exact adds the selected event’s paired debit and one available pair. The selected event is d0.n0, visit 1, the root of the entry definition. If it committed, sample immediately after its Commit, even if another event later stops the run. If it committed nothing and the run stops, use debit (0,0) and sample after stop cleanup. On an admitted return with the selection unreached, use debit (0,0) and the final settled pair. This is the trial end-sample rule under Observers in `MEMO-CONTRACT.md`. A pre-entry refusal has no event projection under either observer. Bind each observation separately from the private record. (L04, L05)

The check reader reports the invocation’s answer under each observer and the claim its record supports. Use the statement and codes below. For a program with no statement, report a returned natural unchanged. See [FUELED-RUN.md](FUELED-RUN.md) for other ends and the rule for claims. (L06)

| Program | Statement | Accept code | Reject code |
|---|---|---:|---:|
| P01 | Input is zero | 1 | 0 |
| P02 | Input is zero | 1 | 0 |
| P03 | Input is zero | 1 | 0 |
| P04 | None | — | — |
| P05 | None | — | — |
| P06 | None | — | — |

## Complete lookup maps

Each run row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Program literals name references in the same pool. Reusing an ID in another start makes no cross-start identity assertion.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 5 | 3 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v0"} |
| A02 | {"h0":"v1"} |
| A03 | {"h0":"v2"} |
| A04 | {} |

## Resolved programs

Each program map and each definition’s site map is complete. Every program’s entry definition is d0. Position gives program order, the order of the definitions in the certificate judgment; definition IDs carry no order. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition’s root. A local node names its resolved binder and a literal names its pooled reference. A call names a resolved definition and an ordered child-site list. A prim node names its primitive and an ordered child-site list; sub is truncated subtraction. A let names its initializer site and then its body site. A for node names its bound site, its seed site and its body site, the e1, e2 and e3 of `for x < e1 from y = e2 do e3`. A let binder is identified by its definition and its own node site. A for node at site nZ of definition dK binds its counter as dK.nZ.x and its accumulator as dK.nZ.y. Each such binder is in scope only in its body. Node IDs in child lists are local to the definition. Parameter positions are listed in declaration order. (L01, L07, L15)

| Program | Position | Definition | Parameters | Root | Site map |
|---|---:|---|---|---|---|
| P01 | 1 | d0 | p0 | n0 | `{"n0":["prim","sub",["n1","n2"]],"n1":["literal","v1"],"n2":["local","d0.p0"]}` |
| P02 | 1 | d1 | p0 | n0 | `{"n0":["prim","sub",["n1","n2"]],"n1":["literal","v1"],"n2":["local","d1.p0"]}` |
| P02 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P03 | 1 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P03 | 2 | d1 | p0 | n0 | `{"n0":["prim","sub",["n1","n2"]],"n1":["literal","v1"],"n2":["local","d1.p0"]}` |
| P04 | 1 | d1 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d1.p0"]}` |
| P04 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P05 | 1 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d1.p0"],"n2":["local","d1.p0"],"n3":["call","d1",["n4"]],"n4":["local","d1.n0.y"]}` |
| P05 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P06 | 1 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["literal","v0"],"n2":["local","d1.p0"],"n3":["call","d1",["n4"]],"n4":["local","d1.n0.y"]}` |
| P06 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P07 | 1 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d1.p0"],"n2":["literal","v0"],"n3":["call","d1",["n4"]],"n4":["local","d1.n0.x"]}` |
| P07 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P08 | 1 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["local","d0.p0"],"n3":["prim","sub",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["literal","v1"]}` |
| P09 | 1 | d0 | p0 | n0 | `{"n0":["let","n1","n7"],"n1":["for","n2","n3","n4"],"n2":["local","d0.p0"],"n3":["local","d0.p0"],"n4":["prim","sub",["n5","n6"]],"n5":["local","d0.n1.y"],"n6":["literal","v1"],"n7":["for","n8","n9","n10"],"n8":["local","d0.n0"],"n9":["local","d0.n0"],"n10":["prim","sub",["n11","n12"]],"n11":["local","d0.n7.y"],"n12":["literal","v1"]}` |
| P10 | 1 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["local","d0.p0"],"n3":["for","n4","n5","n6"],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.y"],"n6":["prim","sub",["n7","n8"]],"n7":["local","d0.n3.y"],"n8":["literal","v1"]}` |
| P11 | 1 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d1.p0"],"n2":["local","d1.p0"],"n3":["prim","sub",["n4","n5"]],"n4":["local","d1.n0.y"],"n5":["literal","v1"]}` |
| P11 | 2 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["local","d0.n0.y"]}` |
| P12 | 1 | d1 | p0 | n0 | `{"n0":["let","n1","n7"],"n1":["for","n2","n3","n4"],"n2":["local","d1.p0"],"n3":["local","d1.p0"],"n4":["prim","sub",["n5","n6"]],"n5":["local","d1.n1.y"],"n6":["literal","v1"],"n7":["for","n8","n9","n10"],"n8":["local","d1.n0"],"n9":["local","d1.n0"],"n10":["prim","sub",["n11","n12"]],"n11":["local","d1.n7.y"],"n12":["literal","v1"]}` |
| P12 | 2 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |
| P13 | 1 | d1 | p0 | n0 | `{"n0":["call","d2",["n1"]],"n1":["local","d1.p0"]}` |
| P13 | 2 | d2 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d2.p0"]}` |
| P13 | 3 | d0 | p0 | n0 | `{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}` |

## Syntactic totality

| ID | Program | Selected definition |
|---|---|---|
| G01 | P05 | d1 |
| G02 | P05 | d0 |
| G03 | P01 | d0 |
| G04 | P08 | d0 |
| G05 | P09 | d0 |
| G06 | P10 | d0 |
| G07 | P02 | d0 |
| G08 | P03 | d0 |
| G09 | P03 | d1 |
| G10 | P11 | d0 |
| G11 | P12 | d0 |
| G12 | P04 | d1 |
| G13 | P04 | d0 |
| G14 | P13 | d1 |
| G15 | P13 | d2 |
| G16 | P13 | d0 |
| G17 | P06 | d1 |
| G18 | P07 | d1 |

## Bounded checker answer

| ID | Program | Offered handles in order | A0 map | Supplied grant | Interruption |
|---|---|---|---|---|---|
| G19 | P05 | h0 | A01 | `{"W":5,"C":0}` | none |
| G20 | P05 | h0 | A02 | `{"W":5,"C":0}` | none |
| G21 | P05 | h0 | A01 | `{"W":4,"C":0}` | none |
| G22 | P05 | h0 | A02 | `{"W":1000,"C":1000}` | none |
| G23 | P06 | h0 | A03 | `{"W":5,"C":0}` | none |
| G24 | P01 | h0 | A02 | `{"W":25,"C":1}` | none |
| G25 | P01 | h0 | A02 | `{"W":26,"C":1}` | none |
| G26 | P01 | h0 | A01 | `{"W":25,"C":1}` | none |
| G27 | P01 | h0 | A01 | `{"W":26,"C":1}` | none |
| G28 | P01 | h0 | A02 | `{"W":26,"C":0}` | none |
| G29 | P01 | h0 | A02 | `{"W":0,"C":1}` | none |
| G30 | P01 | h0 | A02 | `{"W":1,"C":1}` | none |
| G31 | P01 | h0 | A02 | `{"C":1}` | none |
| G32 | P01 | h0 | A04 | `{"W":26,"C":1}` | none |
| G33 | P01 | h0 | A02 | `{"W":30,"C":4}` | none |
| G34 | P01 | h0 | A02 | `{"W":26,"C":1}` | host stop (memory guard) at d0.n0, visit 1, before its quote |
| G35 | P02 | h0 | A02 | `{"W":27,"C":1}` | none |
| G36 | P02 | h0 | A02 | `{"W":28,"C":1}` | none |
| G37 | P03 | h0 | A02 | `{"W":28,"C":1}` | none |
| G38 | P04 | h0 | A03 | `{"W":5,"C":0}` | none |
| G39 | P04 | h0 | A03 | `{"W":8,"C":0}` | none |
| G40 | P04 | h0 | A03 | `{"C":0}` | none |

<a id="entry-reads-and-calls"></a>

## Entry, reads and calls

An activation is one invocation’s environment of resolved bindings. A reference identifies a value already obtained. A hold reserves credit privately. A fragment is one logical step of a reached event’s private record. Commit publishes the staged item, debit and required evidence together. (L12, L13)

**SOURCE / PROPOSED · Before entry.** Resolve the export’s limits, admit the resolved program and look up each offered handle in the complete admission map. Only a present entry supplies an admitted reference and validated metadata. Admission interns natural values by content, places literals in the starting pool and resolves local occurrences to their binders. Missing required limits, an out-of-range selection or an unresolvable profile cause a configuration refusal. A rejected program or input gives an admission refusal. Record the refusal kind, cause and subject before entry. The report format and the priority of concurrent configuration and admission faults are unspecified. Zero on either axis is valid, decided. These checks take place outside the execution grant. A refusal begins no invocation and buys no observer fields. The handle-map convention is proposed. (L02, L14)

**PROPOSED · Constant rows.** Entry, literal and local reads have candidate price (1,0). Their quote uses no value, header or payload. For these events and the unary call, compare 1 with W and 0 with C. With W=0 stop at WorkCheck with requested (1,0), debit (0,0), deficits (1,0) and unchanged balances. No hold, stage or release occurs. With sufficient credit reserve the pair and requisite workspace and record capacity, stage privately, then Commit. Available becomes (W−1,C) and outstanding hold is (0,0). Holds and copies needed only by the implementation do not buy additional public fields. (L12, L13, L16)

| Event | Work refusal | Payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |
| Ordinary call | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

At d0.entry visit 1, proposed P-Top binds the parameter to the admitted reference. Entry has no evaluated argument. Evaluate the root with the remaining pair. A paid literal selects the reference assigned to that occurrence in the initial pool. A paid local read selects its resolved binding’s reference in its current activation. Retain the occurrence and origin even when two references denote the same natural. Every reached read has its own visit and debit. Reading a parameter of an invoked definition or an enclosing let uses the extended local rule. A loop binder uses the counted-loop rule. (L12, L16, L17)

**SOURCE / PROPOSED · Ordinary call.** Evaluate arguments once in written order in the caller. A stop during an argument preserves its site, cause and paid prefix. Later arguments and the quote for that call are then unreached. At the ready written call quote retain the ordered references and the argument-witness assignment. For each argument position, numbered from one, assign an actual earlier committed event of its evaluation in this run. The assignment is injective over reached quote/position pairs across visits, activations and nested calls, including a refused quote. Aliasing preserves separate positions. The decision for the ordinary-call profile covers work 1 for ordinary positive arity and the prepayment check. The owner’s prepayment requirement applies to written quotes. Applying it to the unary calls of b13-pair is proposed, as is zero construction for binding obtained references. (L18, L19)

**INFERENCE · Witness choice.** For a read use the occurrence’s own Commit as its argument witness. For a nested call that returns, use its caller-site call Commit. For a let use the designated witness of its returned body recursively. **PROPOSED · Evidence.** Verify origin, ordering and distinctness. The assignment belongs to Quote and adds no event, debit or observer field. (L19)

On payment, publish the ordered parameter bindings with the call debit before evaluating the callee’s root in a fresh activation. Body entry incurs no second fee. The caller’s pending continuation retains its own bindings. Forward the body’s return or propagate its original stop. A stop inside a called body preserves the already committed call debit and its argument witnesses. (L13, L18)

**SOURCE / PROPOSED · Let.** Evaluate the initializer, then the body in the same activation with the resolved let binder bound to the obtained reference. An initializer stop prevents the binding and the body. Preserve the original cause and prefix of a body stop. Concatenate reached initializer and body fragments. Lexical extension, returning the obtained reference and lexical exit add no event or charge. Let sequencing is decided and this paired record is proposed. (L20)
