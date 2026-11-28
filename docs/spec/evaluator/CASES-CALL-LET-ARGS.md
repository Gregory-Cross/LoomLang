# Batch 3 · trial case inputs

**SOURCE.** A start fixes the offered state, grant and schedule. An observer projects a run to the fields it purchases. Use the tables and rows in order, with ordinary and then linked-exact observation on separate identical starts.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor b3-pair. Use the entry, literal read and local read trial prices alongside the ordinary-call rate and the trial construction price. [Ordinary call](CALL.md) · [Let forwarding](LET.md) · [Ordered arguments](ARGS.md) At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences and binders are scoped to the start. A definition call introduces its own parameter environment. Admission and the starting pool are outside execution.

## Observer and record contracts

The selected event is d1.n0, visit 1, for every start. Use its written site in the resolved program. Visits at a site are numbered from one over the run. The selected local, if reached, is in tail position, so returning its value entails no further scheduled event.

- Ordinary projects the returned natural in the result slot or the visible primary allowance axis in the stop slot. It also projects public actions and later-readable state, both empty at this export. A stop carries its axis even when an enclosing call or expression propagates it.
- Linked-exact projects ordinary plus the selected event’s paired debit and the available pair after its commit or after run-stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

The [B3 call rule](CALL.md#fragments-and-projections-for-this-trial) gives the private evidence and settlement used by these inputs.

## Complete lookup maps

Each row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Reusing an ID in another start makes no cross-start identity assertion.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 2 | 2 |
| v1 | natural | 5 | 3 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v0"} |
| A02 | {} |

## Resolved programs

Each program map and each definition’s site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition’s root. A local node names its resolved binder and a literal names its pooled reference. A call names a resolved definition and an ordered child-site list. A let names its initializer site and then its body site. A let binder is identified by its definition and its own node site and is in scope only in its body. Node IDs in child lists are local to the definition. Parameter positions are listed in declaration order.

| Program | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|
| P01 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]}` |
| P01 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P02 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n2","n1"]],"n1":["local","d0.p0"],"n2":["literal","v1"]}` |
| P02 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P03 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P03 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P04 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n1","n2"]],"n1":["call","d2",["n3"]],"n2":["call","d2",["n4"]],"n3":["local","d0.p0"],"n4":["local","d0.p0"]}` |
| P04 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P04 | d0 | d2 | p0 | n0 | `{"n0":["local","d2.p0"]}` |
| P05 | d0 | d0 | p0 | n1 | `{"n0":["call","d1",["n4","n5"]],"n1":["let","n2","n0"],"n2":["call","d2",["n3"]],"n3":["local","d0.p0"],"n4":["local","d0.n1"],"n5":["local","d0.n1"]}` |
| P05 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P05 | d0 | d2 | p0 | n0 | `{"n0":["local","d2.p0"]}` |
| P06 | d0 | d0 | p0 | n1 | `{"n0":["call","d1",["n4","n5"]],"n1":["let","n2","n0"],"n2":["call","d2",["n3"]],"n3":["local","d0.p0"],"n4":["literal","v1"],"n5":["literal","v1"]}` |
| P06 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P06 | d0 | d2 | p0 | n0 | `{"n0":["local","d2.p0"]}` |
| P07 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n1","n2"]],"n1":["call","d2",["n3"]],"n2":["literal","v1"],"n3":["local","d0.p0"]}` |
| P07 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P07 | d0 | d2 | p0 | n0 | `{"n0":["call","d2",["n1"]],"n1":["local","d2.p0"]}` |
| P08 | d0 | d0 | p0 | n0 | `{"n0":["call","d1",["n1","n2"]],"n1":["call","d2",["n3"]],"n2":["literal","v1"],"n3":["local","d0.p0"]}` |
| P08 | d0 | d1 | p0, p1 | n0 | `{"n0":["local","d1.p0"]}` |
| P08 | d0 | d2 | p0 | n0 | `{"n0":["call","d3",["n1"]],"n1":["local","d2.p0"]}` |
| P08 | d0 | d3 | p0 | n0 | `{"n0":["call","d2",["n1"]],"n1":["local","d3.p0"]}` |

## Ordered arguments

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":2,"C":0}` |
| G02 | P01 | h0 | A01 | `{"W":3,"C":0}` |
| G03 | P02 | h0 | A01 | `{"W":2,"C":0}` |
| G04 | P02 | h0 | A01 | `{"W":3,"C":0}` |
| G05 | P01 | h0 | A01 | `{"W":5,"C":0}` |
| G06 | P02 | h0 | A01 | `{"W":5,"C":0}` |
| G07 | P03 | h0 | A01 | `{"W":2,"C":0}` |
| G08 | P03 | h0 | A01 | `{"W":5,"C":0}` |

## Ordinary call

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G09 | P01 | h0 | A01 | `{"W":3,"C":2}` |
| G10 | P01 | h0 | A01 | `{"W":4,"C":2}` |
| G11 | P01 | h0 | A01 | `{"W":5,"C":2}` |
| G12 | P01 | h0 | A02 | `{"W":5,"C":2}` |
| G13 | P01 | h0 | A01 | `{"W":0,"C":0}` |
| G14 | P01 | h0 | A01 | `{"W":1,"C":0}` |
| G15 | P01 | h0 | A01 | `{"C":2}` |
| G16 | P07 | h0 | A01 | `{"W":5,"C":0}` |
| G17 | P08 | h0 | A01 | `{"W":8,"C":0}` |

## Let forwarding

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G18 | P04 | h0 | A01 | `{"W":8,"C":0}` |
| G19 | P05 | h0 | A01 | `{"W":8,"C":0}` |
| G20 | P04 | h0 | A01 | `{"W":9,"C":0}` |
| G21 | P05 | h0 | A01 | `{"W":9,"C":0}` |
| G22 | P05 | h0 | A01 | `{"W":2,"C":0}` |
| G23 | P05 | h0 | A01 | `{"W":3,"C":0}` |
| G24 | P05 | h0 | A01 | `{"W":4,"C":0}` |
| G25 | P05 | h0 | A01 | `{"W":7,"C":0}` |
| G26 | P04 | h0 | A01 | `{"W":7,"C":0}` |
| G27 | P06 | h0 | A01 | `{"W":8,"C":0}` |
| G28 | P06 | h0 | A01 | `{"W":2,"C":0}` |

## Evidence

**SOURCE.** These fixed inputs are the R3 edition used for the row 07 paper comparison. Row 08 outside execution remains open.
