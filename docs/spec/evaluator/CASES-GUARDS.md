# Guards, conditions and checked results · fixed trial inputs

Each start is fresh. Follow the execution order in the schedule table, looking up its rows in the start input tables. For each start run ordinary and then linked-exact on separate identical starts. Derive the reached phase and its applicable records.

| Schedule input | Start IDs in execution order |
|---|---|
| Trial run order | G10, G11, G01, G02, G03, G04, G05, G06, G07, G08, G09, G12, G13, G14, G15, G16, G17, G18, G19, G20, G21, G22, G23, G24, G25, G26, G27, G28, G29, G30, G31, G32, G33, G34, G35, G36, G37, G38, G39, G40, G41, G42 |

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0 and paired trial descriptor b4-pair. The case price row is enabled. See the [local rule index](CASES-GUARDS.md#guarded-dependencies) for the applicable prices. A single serial root at export b supplies the balances. Both W and C are required. They have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption. (L01)

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences, binders and declarations are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices and the program's declaration descriptors. No value here is of a use-once sort.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is the read of the root let's binder, the entry definition's last expression; the let's initializer is a call. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- Ordinary has exactly one of the returned-value, failure and stop slots for a run. The failure slot contains its payload and held account. The stop slot contains the visible primary allowance axis. Write a natural as its numeral, a tuple as ⟨fields in order⟩ and a case as choice.number(payload), rendering contained values recursively. Write the empty tuple as ⟨⟩. An unmatched call or guard rejection names the failing definition and retains the observed arguments in parameter order. A guard rejection names its check. A rejected [result check](RESULT.md) names its check and retains the checked result under RJ1. Payload bytes are open. Public actions and later-readable state are also projected and both are empty here. Propagation preserves a failure or stop and its purchased content. (L02, L03, L04)
- Linked-exact adds the selected event's paired debit and the available pair after its Commit. If it does not commit in an admitted run, use debit (0,0) and the settled execution pair after terminal cleanup. A pre-entry refusal has no event projection under either observer. Bind the private event record separately. (L02, L03, L04)

Every parameter position of every definition here is at an observed sort, and none is of a use-once sort, so a call's observed positions are all its positions. Grid positions, of parameters, conditions and rules, are counted from zero in written order; a payload's logical positions are counted from one.

The proposed convention below gives the logical fragments of private evidence for the events it names. Implementations may encode them differently. Quote the event when its prerequisite evaluations have produced their values. A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or call entry, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Ordinary call | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

A refusal keeps the pre-attempt balances and the original site and visit, with no release before a hold. On the paid branch record settlement with Commit. Pure steps add no request, trail item or holding. Keep all prior commits. Use the [evaluation rules](CASES-GUARDS.md#guarded-evaluation) for the let and the ordinary event phases, the [guards](GUARDS.md) for the test and written-call order, and [rule selection](CASES-GUARDS.md#guarded-matching) and [checked results](RESULT.md) for their terminal records. Forwarding and propagation add no separate event fragment. Pre-entry checks precede the event sequence. Physical instrumentation is private. (L05)

## Complete lookup maps

Each row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete, and each is a set of key-to-entry pairs. Reusing an ID in another start makes no cross-start identity assertion. A tuple's fields and a case's payload name pool references; a case value carries its choice's name and count, its case number and its payload.

| Pool reference | Kind | Exact content | Validated metadata |
|---|---|---|---|
| v0 | tuple | ⟨⟩ | arity 0 |
| v1 | natural | 0 | width 1 |
| v2 | natural | 1 | width 1 |
| v3 | case | truth.0(v0) | choice truth with count 2 |
| v4 | case | truth.1(v0) | choice truth with count 2 |
| v5 | case | ch0.0(v0) | choice ch0 with count 2 |
| v6 | case | ch0.1(v0) | choice ch0 with count 2 |
| v7 | case | ch0.1(v5) | choice ch0 with count 2 |
| v8 | case | ch0.1(v7) | choice ch0 with count 2 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v5"} |
| A02 | {"h0":"v6"} |
| A03 | {"h0":"v7"} |
| A04 | {"h0":"v8"} |
| A05 | {"h0":"v1"} |
| A06 | {} |

Each result-check map gives a supplied record for every pool reference under the check's own allowance. The record is accepted, rejected or exhausted. Use [RESULT.md](RESULT.md) for its interpretation. The map does not identify the checking mechanism. (L47)

| Result-check record map | Complete pool-to-record map |
|---|---|
| R1 | {"v0":"accepted","v1":"accepted","v2":"accepted","v3":"accepted","v4":"accepted","v5":"accepted","v6":"accepted","v7":"accepted","v8":"accepted"} |
| R2 | {"v0":"accepted","v1":"accepted","v2":"rejected","v3":"accepted","v4":"accepted","v5":"accepted","v6":"accepted","v7":"accepted","v8":"accepted"} |
| R3 | {"v0":"accepted","v1":"accepted","v2":"exhausted","v3":"accepted","v4":"accepted","v5":"accepted","v6":"accepted","v7":"accepted","v8":"accepted"} |
| R4 | {"v0":"accepted","v1":"accepted","v2":"accepted","v3":"accepted","v4":"accepted","v5":"accepted","v6":"rejected","v7":"accepted","v8":"accepted"} |

## Choices

Every program has the built-in choices below. A program's own declarations are given with it, in written order, as (name, count) pairs; each declaration sequence is complete for its program.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A let names its initializer site and then its body site; its binder is identified by its definition and its own node site and is in scope only in its body. A call node names its target definition, its argument sites in written order, and its membership map.

A definition is plain, with a root, or defined by rules: its parameters in order, and its rules in written order, each with one pattern per parameter position, as written, and a body site. A pattern is a variable, `["var", x]`, or a constructor pattern, `["con", choice, case number, subpatterns]`, where the subpatterns are written in order. A constructor pattern with no subpattern names a constructor that holds nothing; one with one subpattern names a constructor of one field, and the subpattern stands for the value the case holds. The variable x of the rule at position i (from zero, in written order) of definition d is identified as d.ri.x and is in scope only in that rule's body. Node IDs are local to the definition. Parameter positions are in declaration order, from zero.

Admission's settlement of each membership at a call is supplied. A call's membership map gives, for each parameter position it names, a test definition, when that argument's membership is unknown and the admission put a guard in with that test; or null, when the membership is unknown and no test is specified for it. A position the map does not name has its membership settled at build by evidence, with no guard. A definition's conditions are given in written order; each names its test definition and the parameter positions whose obtained values that test takes, in order. Treat a condition as unknown before the run. Invoke its supplied test when the [guard order](GUARDS.md) reaches that condition. A test definition is used only as a test. A test accepts exactly when it returns truth.1(⟨⟩), yes, and rejects when it returns truth.0(⟨⟩), no (L37). A definition's result check names a result-check record map, or is absent; a definition whose result check is absent has no result check in this trial. A definition with no conditions shows them as empty.

| Program | Declarations | Entry | Definition | Parameters | Root or rules | Conditions | Result check | Site map |
|---|---|---|---|---|---|---|---|---|
| P01 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d2"}],"n3":["local","d0.p0"]}` |
| P01 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P01 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |
| P02 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"],{"1":"d3","0":"d2"}],"n3":["local","d0.p0"],"n4":["local","d0.p0"]}` |
| P02 | `[["ch0",2]]` | d0 | d1 | p0, p1 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P02 | `[["ch0",2]]` | d0 | d2 | p0 | n0 | empty | absent | `{"n0":["literal","v4"]}` |
| P02 | `[["ch0",2]]` | d0 | d3 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |
| P03 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"],{"1":"d2","0":"d3"}],"n3":["local","d0.p0"],"n4":["local","d0.p0"]}` |
| P03 | `[["ch0",2]]` | d0 | d1 | p0, p1 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P03 | `[["ch0",2]]` | d0 | d2 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P03 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P04 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"],{"0":"d3","1":"d3"}],"n3":["local","d0.p0"],"n4":["call","d2",["n5"],{}],"n5":["local","d0.p0"]}` |
| P04 | `[["ch0",2]]` | d0 | d1 | p0, p1 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P04 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["var","x0"]],"body":"n0"}]` | empty | absent | `{"n0":["call","d2",["n1"],{}],"n1":["local","d2.r0.x0"]}` |
| P04 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P05 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"],{"0":"d3","1":"d3"}],"n3":["local","d0.p0"],"n4":["call","d2",["n5"],{}],"n5":["local","d0.p0"]}` |
| P05 | `[["ch0",2]]` | d0 | d1 | p0, p1 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P05 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",1,[]]],"body":"n0"}]` | empty | absent | `{"n0":["literal","v1"]}` |
| P05 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P06 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d2"}],"n3":["local","d0.p0"]}` |
| P06 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | `[{"test":"d3","on":[0]}]` | absent | `{"n0":["local","d1.p0"]}` |
| P06 | `[["ch0",2]]` | d0 | d2 | p0 | n0 | empty | absent | `{"n0":["literal","v4"]}` |
| P06 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P07 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d2"}],"n3":["local","d0.p0"]}` |
| P07 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | `[{"test":"d3","on":[0]}]` | absent | `{"n0":["local","d1.p0"]}` |
| P07 | `[["ch0",2]]` | d0 | d2 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P07 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P08 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P08 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | `[{"test":"d2","on":[0]},{"test":"d3","on":[0]}]` | absent | `{"n0":["local","d1.p0"]}` |
| P08 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |
| P08 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P09 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d2"}],"n3":["local","d0.p0"]}` |
| P09 | `[["ch0",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"}]` | empty | absent | `{"n0":["literal","v1"]}` |
| P09 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |
| P10 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d2"}],"n3":["local","d0.p0"]}` |
| P10 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P10 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"}]` | empty | absent | `{"n0":["literal","v4"]}` |
| P11 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":"d3"}],"n3":["local","d0.p0"]}` |
| P11 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | absent | `{"n0":["call","d2",["n1"],{"0":"d4"}],"n1":["local","d1.p0"]}` |
| P11 | `[["ch0",2]]` | d0 | d2 | p0 | n0 | empty | absent | `{"n0":["local","d2.p0"]}` |
| P11 | `[["ch0",2]]` | d0 | d3 | p0 | n0 | empty | absent | `{"n0":["literal","v4"]}` |
| P11 | `[["ch0",2]]` | d0 | d4 | p0 | n0 | empty | absent | `{"n0":["literal","v3"]}` |
| P12 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P12 | `[["ch0",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",1,[["var","x0"]]]],"body":"n1"},{"patterns":[["var","x0"]],"body":"n0"}]` | empty | absent | `{"n1":["call","d1",["n2"],{"0":"d2"}],"n2":["local","d1.r0.x0"],"n0":["literal","v1"]}` |
| P12 | `[["ch0",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |
| P13 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P13 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | R1 | `{"n0":["literal","v2"]}` |
| P14 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P14 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | R2 | `{"n0":["literal","v2"]}` |
| P15 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P15 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | R3 | `{"n0":["literal","v2"]}` |
| P16 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P16 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | R4 | `{"n0":["local","d1.p0"]}` |
| P17 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{"0":null}],"n3":["local","d0.p0"]}` |
| P17 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P18 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"],{}],"n3":["local","d0.p0"]}` |
| P18 | `[["ch0",2]]` | d0 | d1 | p0 | n0 | empty | absent | `{"n0":["local","d1.p0"]}` |
| P19 | `[["ch0",2]]` | d0 | d0 | p0 | n1 | empty | absent | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"],{}],"n3":["local","d0.p0"],"n4":["literal","v5"]}` |
| P19 | `[["ch0",2]]` | d0 | d1 | p0, p1 | n0 | `[{"test":"d2","on":[0,1]}]` | absent | `{"n0":["local","d1.p0"]}` |
| P19 | `[["ch0",2]]` | d0 | d2 | p0, p1 | `[{"patterns":[["con","ch0",0,[]],["var","x0"]],"body":"n0"},{"patterns":[["var","x0"],["var","x1"]],"body":"n1"}]` | empty | absent | `{"n0":["literal","v4"],"n1":["literal","v3"]}` |

## Starts 1

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P02 | h0 | A01 | `{"W":20,"C":0}` |
| G02 | P02 | h0 | A02 | `{"W":20,"C":0}` |
| G03 | P03 | h0 | A01 | `{"W":20,"C":0}` |
| G04 | P06 | h0 | A01 | `{"W":20,"C":0}` |
| G05 | P07 | h0 | A01 | `{"W":20,"C":0}` |
| G06 | P08 | h0 | A01 | `{"W":20,"C":0}` |
| G07 | P08 | h0 | A02 | `{"W":20,"C":0}` |
| G08 | P19 | h0 | A01 | `{"W":20,"C":0}` |
| G09 | P19 | h0 | A02 | `{"W":20,"C":0}` |

## Starts 2

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G10 | P04 | h0 | A01 | `{"W":20,"C":0}` |
| G11 | P04 | h0 | A01 | `{"W":4,"C":0}` |
| G12 | P05 | h0 | A01 | `{"W":20,"C":0}` |
| G13 | P05 | h0 | A02 | `{"W":20,"C":0}` |

## Starts 3

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G14 | P01 | h0 | A01 | `{"W":20,"C":0}` |
| G15 | P01 | h0 | A02 | `{"W":20,"C":0}` |
| G16 | P09 | h0 | A01 | `{"W":20,"C":0}` |
| G17 | P09 | h0 | A02 | `{"W":20,"C":0}` |
| G18 | P10 | h0 | A01 | `{"W":20,"C":0}` |
| G19 | P10 | h0 | A02 | `{"W":20,"C":0}` |
| G20 | P11 | h0 | A01 | `{"W":20,"C":0}` |
| G21 | P12 | h0 | A03 | `{"W":20,"C":0}` |
| G22 | P12 | h0 | A04 | `{"W":20,"C":0}` |
| G23 | P18 | h0 | A01 | `{"W":20,"C":0}` |

## Starts 4

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G24 | P01 | h0 | A01 | `{"W":7,"C":0}` |
| G25 | P01 | h0 | A01 | `{"W":6,"C":0}` |
| G26 | P01 | h0 | A01 | `{"W":3,"C":0}` |
| G27 | P01 | h0 | A02 | `{"W":4,"C":0}` |
| G28 | P01 | h0 | A02 | `{"W":3,"C":0}` |
| G29 | P01 | h0 | A02 | `{"W":2,"C":0}` |
| G30 | P06 | h0 | A01 | `{"W":4,"C":0}` |
| G31 | P06 | h0 | A01 | `{"W":6,"C":0}` |
| G32 | P08 | h0 | A02 | `{"W":4,"C":0}` |

## Starts 5

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G33 | P13 | h0 | A01 | `{"W":20,"C":0}` |
| G34 | P14 | h0 | A01 | `{"W":20,"C":0}` |
| G35 | P15 | h0 | A01 | `{"W":20,"C":0}` |
| G36 | P16 | h0 | A01 | `{"W":20,"C":0}` |
| G37 | P16 | h0 | A02 | `{"W":20,"C":0}` |
| G38 | P13 | h0 | A01 | `{"W":5,"C":0}` |

## Starts 6

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G39 | P17 | h0 | A01 | `{"W":20,"C":0}` |
| G40 | P18 | h0 | A06 | `{"W":20,"C":0}` |
| G41 | P18 | h0 | A01 | `{"W":20}` |
| G42 | P01 | h0 | A05 | `{"W":20,"C":0}` |

<a id="guarded-dependencies"></a>

## Rules used in this trial

**SOURCE / PROPOSED.** The reference relation is the allowed steps and terminal records at the same program, supplied admission premises and pool, grant, schedule and observer. The inclusion obligation for an actual observed record uses those indices. Actual event origin and reached evidence must be established separately. Local labels mark the clauses they accompany. (L06)

| Needed rule | Standing | Local page |
|---|---|---|
| Entry, pooled literal and resolved local at (1,0) | Candidate paired rows. Cases as input and pooled literals, and pattern binder reads, are proposed trial extensions. | [Evaluation rules](CASES-GUARDS.md#guarded-evaluation) |
| Ordinary positive-arity calls and paid witnesses | Adopted work rate and run-wide assignment for written quotes. Proposed zero construction for binding references. Implicit test quotes are exempt under decision 1a. | [Evaluation rules](CASES-GUARDS.md#guarded-evaluation) |
| Lexical let and forwarding | Decided lexical sequence. Proposed paired record and propagation in this trial. | [Evaluation rules](CASES-GUARDS.md#guarded-evaluation) |
| Guard and condition order, test and ordinary call placement | The order of checks is decided. An earlier test failure or fuel cut keeps its own outcome under the adopted precedence rule. T1, GC1 and the truth-valued verdict convention are trial readings. | [GUARDS.md](GUARDS.md) |
| Guard selection premise and refusal with missing required test | The settlements are supplied premises. Failure on membership-guard rejection and refusal of an unknown membership without a specified test are adopted rules for this slice. The build must report each inserted guard, its test and charging rule. The report form is open. The owner permits build-inserted guard failure under the bound. | [MEMBERSHIP.md](MEMBERSHIP.md) |
| Rule selection and inspected non-match | Whole-head first match is decided. Structural inspection is proposed. Pay-first and zero construction for the unmatched report carry the owner's stated scope. | [Rule selection and unmatched calls](CASES-GUARDS.md#guarded-matching) |
| Checked result and exhaustion | Decision 2a gives the terminal outcomes. The obligation to record the checked action’s outcomes in its manifest is adopted. RC0 is a paper convention and RJ1 is the chosen payload form for this trial. | [RESULT.md](RESULT.md) |
| Inputs and purchase | Fixed programs, descriptors, map entries, grants, schedule and observer fields. | [Case inputs](CASES-GUARDS.md) |

**PROPOSED · Scope.** A pattern examines a supplied reference. Tuple and case formation and case analysis have separate rules. Other invocation forms have separate tariffs. The paired rows here describe the necessary events at their applicable premises. (L06, L07)

<a id="guarded-evaluation"></a>

## Evaluation rules for these inputs

**SOURCE / PROPOSED.** A *site* is a written event position. A *visit* numbers reaches of an event at that position, starting at 1. An *activation* is one invocation with its own map from resolved binders to references. This map is its *environment*. A *witness* identifies an actual earlier paid event. A *prefix* is the ordered evidence accumulated so far. A *quote* fixes a reached event's requested pair. A *hold* reserves it privately. A *commit* publishes the paired debit, the staged reference or binding, and the mandatory record together. (L08)

### Before entry

**SOURCE / PROPOSED.** Resolve the required W and C limits and admit the program and offered handle before spending any execution grant. Zero is a valid grant on either axis. An absent required grant gives a configuration refusal. An offered handle absent from its complete admission map gives an admission refusal. Its map entry, when present, supplies the admitted reference and validated metadata. Apply the [membership checks](MEMBERSHIP.md) and [head checks](CASES-GUARDS.md#guarded-matching) before evaluation. Report the subject, cause and pre-entry phase. An initial refusal has no event, paid witness, debit, allowance cut or bought projection. The trial supplies no precedence when multiple pre-entry faults apply together. (L09, L10)

### Entry and reads

**PROPOSED · Candidate paired rows.** Top entry, a reached literal and a reached local each quote (1,0). After admission reach d0.entry, visit 1, in the initial activation. On payment bind its parameter to the admitted input reference and evaluate the entry root with the remainder. Entry already pays for that transfer. Reaching a literal selects its resolved pooled reference on payment. Pool preparation and literal checking during admission stand outside execution. Equal-content interning is decided. A written local reads the reference at its resolved binder in the relevant activation on payment. The binder can be a parameter, a let or a selected pattern variable. A read is its own reached event each time its occurrence runs. Offered cases, pooled case literals and pattern-binder reads are proposed trial extensions. (L11, L12, L13, L14)

### Ordinary call price and earlier witnesses

**SOURCE / PROPOSED.** The owner chose one work unit per ordinary call of arity at least two and retained the one-unit unary rate. Use the proposed paired instance (1,0) for a reached ordinary positive-arity call with existing reference bindings. The quote carries the ordered references and the effective balances. A successful call's Commit pays once for that ordered binding and entry to a fresh callee activation. Aliased references keep all their positions. The caller's pending evaluation and bindings remain distinct. Follow [GUARDS.md](GUARDS.md) for when a written call reaches the quote and when an implicit test invokes this event. (L15, L16, L17)

**SOURCE · Decision 1a.** Assign each obtained position of a reached written call quote a paid event of that argument's evaluation committed earlier in the same run. The assignment is injective over all written call-quote positions, including nested calls, different visits and activations, and a final refused written quote. A test that reuses the guarded call's references is implicit and exempt. Its quote carries no assignment. This exemption leaves its price and execution intact. The enclosing written quote still carries its full assignment when reached. (L18, L19)

**INFERENCE / PROPOSED.** For a returned literal or local use that occurrence's Commit. For a returned nested call use the Commit at that call's caller site and visit. For a returned let use its body's designated witness, recursively. Keep the assignments in parameter order and check availability, origin, and distinctness against every earlier assignment in the run. Missing or repeated evidence leaves the prepayment check unverified without adding an event or outcome. The witness belongs to Quote and is private. (L20, L18)

### Settlement and evidence

**SOURCE / PROPOSED.** For these rows the work test is 1 ≤ W and the constant construction test is 0 ≤ C. The price is constant and the quote does not read a digit, header or payload. The fragment sequence on an allowance refusal is Quote → WorkCheck. If W is 0, report work at the original site and visit with deficit (1,0), debit (0,0), unchanged pair (0,C), and no hold, stage or release. Keep every prior commit. The refusal ends the run. On an affordable event follow Quote → WorkCheck → hold → stage → Commit. Reserve the pair and required workspace and record space before staging. Stage the entry binding, pooled reference, resolved local reference or ordered bindings as appropriate. Atomic successful publication is decided. The settled available pair is (W−1,C), with no outstanding hold. A constant invoice does not bound the total frame, record or backing storage. (L11, L12, L13, L15, L21)

**PROPOSED.** Record program, definition, actual site, kind, visit, activation, resolved identity and origin, exact request, phase and prior prefix, limiting serial root, pre-attempt balances, deficit, hold and stage, terminal phase, debit and settled balances. The paid prefix determines the latest debit and cumulative pair. A read names the pooled node or the resolved binder and where its bound reference came from. An ordinary call keeps its ordered obtained vector and quote witnesses when applicable. For physical access evidence, bind any tag or reference read to its actual occurrence and phase. (L21, L22)

### Core let and propagation

**SOURCE / PROPOSED.** The decided lexical sequence evaluates the initializer, binds its obtained reference in the same activation, then evaluates the body from the initializer's state and balances. If the initializer stops or fails, propagate its original record and leave the binding and body unreached. Otherwise bind the resolved let occurrence with the initializer's reference and witness. Scope ends on exit from the body. A written body read does not run the initializer again. The let binding itself supplies no paid event. The let's fragments are the initializer's followed by any reached body fragments. Binding, lexical exit and forwarding add no event or release. (L23, L24)

**PROPOSED.** During argument evaluation a cut or failure suppresses later arguments, all guards and the quote of that enclosing call. A failure or cut from a paid callee's body propagates with that body's original record, preserving the paid caller prefix, call debit and matcher record. It triggers no new evaluation or rollback. Forward an obtained result only after its applicable [result check](RESULT.md) accepts, or directly when there is no supplied check. (L15, L25, L26, L27, L24)

<a id="guarded-matching"></a>

## Rule selection and unmatched calls

**SOURCE.** A *head* is a rule's vector of parameter patterns. A *substitution* maps its variables to obtained references. Every variable occurs once across the head. The governing rule takes the least written index whose whole head matches. Rule indices start at zero. The first complete match is the decided rule. (L41)

**PROPOSED · Dispatch.** Inspect the heads in the callee's activation after a paid invocation. The caller executes any applicable guards before the written call's quote under the trial placement. (L38, L22)

### Tests of a head

**SOURCE / PROPOSED.** A choice has its declared name and count, with alternatives numbered from zero. Name uniqueness is decided. A case holds one value, with an empty tuple for the empty payload under the proposed representation. The built-in none is option alternative 0 holding the empty tuple. Choice declarations and built-ins are given in [Case inputs](CASES-GUARDS.md). (L42)

**PROPOSED.** A variable matches the given reference. A constructor pattern matches a case of the same declared choice and alternative. With zero subpatterns require the empty tuple as the held payload. With one subpattern match it recursively against the payload reference. A different tag or a non-case is a miss at a constructor pattern in this trial. Test corresponding positions in parameter order for the private record. All positions must match. Discard the tentative substitution on an unsuccessful head and continue to the next rule. A successful head gives the body's environment, binding each d.ri.x to the selected reference. Logical inspection is non-consuming at proposed standing. Trying, selection and these bindings reach no separate event or fragment. (L07, L41)

### Evidence and failure

**PROPOSED.** For a refused rule-defined call record selection unreached at terminal WorkCheck. For a paid call record the selected rule and substitution after Commit, with the first failing position of each earlier head and its discarded bindings. Number failing parameter positions from 1. If the inspected rules all miss, record the failing definition and obtained positions. A plain body uses the ordered parameter bindings of the paid call. A scoped pattern-bound read uses its selected substitution, as in [Evaluation rules](CASES-GUARDS.md#guarded-evaluation). (L22, L13, L15)

**SOURCE · Unmatched call.** One way a symbol with rules can run is failure with no match, within a bound admitting that possible effect. This bound admits it. The affordable ready unmatched call pays its one ordinary work unit before trying rules. The unmatched report of references already held has zero logical construction charge, by owner decision. Under the trial's all-observed and non-use-once premises, the logical payload is (f, ⟨obtained arguments in parameter order⟩), held empty. Render the values by full content as in [Case inputs](CASES-GUARDS.md). Payload bytes and concrete decoding remain open. (L39, L24, L02)

**PROPOSED.** If no head matches after the call's Commit, fail with that report, adding no fragment or debit and preserving the paid prefix. A work refusal at the call's quote prevents inspection. An unmatched test's own failure propagates through its guard with its original failing definition and arguments. A failure during argument evaluation suppresses later arguments and the enclosing quote. A failure in a paid callee's body preserves that caller's debit. (L24, L26)

### Before execution

**SOURCE / PROPOSED.** Check head arity and linearity, and ensure each constructor pattern names a declared or built-in choice with the alternative in range. The constructor head validation is a proposed trial extension. A symbol with no rules and no other way to run is refused. Where coverage is unestablished, the possible unmatched failure belongs to the meaning manifest and the bound determines permission. A head-admission refusal gives a pre-entry report without an execution witness or bought projection. (L43, L09)
