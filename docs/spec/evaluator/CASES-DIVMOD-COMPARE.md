# Batch 8 · fixed natural-primitive inputs

Use the tables and rows in the given order. For each row derive ordinary and then linked-exact on separate fresh copies. Record the reached phase and the evidence applicable at that phase.

[Records and composition](B8-RECORDS.md) · [Positive division](DIVMOD.md) · [Zero divisor](DIVMOD-ZERO.md) · [Natural comparison](COMPARE.md) · [Wrong-kind operands](WRONG-KIND-B8.md)

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0 and paired profile T0 at export b. One serial root scope supplies W and C. Both are required, with no defaults. A grant map supplies only its listed keys. Work and construction grants are exact naturals.

The initial committed debit and outstanding hold are both (0,0). The committed prefix, request and trail prefix, holdings and memo are empty. Calls are unmarked and optional reuse is off. Admission and the starting pool precede execution. Definitions, values, occurrences and binders are scoped to each start.

## Observer and schedule

Select definition d0, site n0, visit 1. A visit counts reaches of the written site from one in its run.

- Ordinary projects the returned value or the visible stop with its primary allowance axis or scheduled physical cause. The other slot is absent. Public actions and later-readable state are empty.
- Linked-exact adds the selected debit and the available pair immediately after the selected Commit when present. On a stop before selected Commit it adds (0,0) and the pair after stop cleanup. A return without a selected Commit has an unspecified sample. A pre-entry report has no event projection under either observer.

The intervention column supplies any exogenous host stop. Its site, visit and stage condition the schedule. Stage after_full_hold means after the full paired reservation and before staging. Stage after_commit means immediately after publication. A dash supplies no intervention. Keep private record evidence separate from purchased fields.

## Complete admission maps

Resolve offered handles in order through the named complete map. Reusing a printed identifier in another start makes no cross-start identity assertion. Pool widths are validated input metadata.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 3 | 2 |
| v3 | natural | 7 | 3 |
| v4 | natural | 8 | 4 |
| v5 | natural | 9 | 4 |
| v6 | natural | 12 | 4 |
| v7 | natural | 1208925819614629174706179 | 81 |
| v8 | natural | 1208925819614629174706178 | 81 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | `{"h0":"v3"}` |
| A02 | `{"h0":"v0"}` |
| A03 | `{"h0":"v1"}` |
| A04 | `{"h0":"v4"}` |
| A05 | `{"h0":"v5"}` |
| A06 | `{"h0":"v6"}` |
| A07 | `{"h0":"v7"}` |
| A08 | `{}` |

Built-in choice descriptors `{"order":3,"truth":2,"option":2}`.

| Pool reference | Built-in value |
|---|---|
| u0 | `{"kind":"tuple","fields":[]}` |
| u1 | `{"kind":"case","choice":"option","ordinal":0,"payload":"u0"}` |

## Resolved programs

Use the written order of child sites. A local names a resolved binder and a literal names a pool reference. A let names its initializer and body. A tuple names its ordered fields. A case constructor names its resolved choice, ordinal and payload site. A case_of node names its subject, resolved choice, ordered ordinal-and-body pairs and else site when supplied. The branch binder d0.nK.bJ uses its branch position J in that list, counted from zero. A let binder is named by its site. Child sites belong to their definition.

| Program | Declarations | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|---|
| P01 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v0"]}` |
| P02 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]}` |
| P03 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v2"]}` |
| P04 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v4"]}` |
| P05 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P06 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["tuple",[]],"n2":["literal","v0"]}` |
| P07 | `[]` | d0 | d0 | p0 | n3 | `{"n0":["prim","divmod",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v4"],"n3":["let","n0","n4"],"n4":["tuple",["n5","n6"]],"n5":["local","d0.n3"],"n6":["local","d0.n3"]}` |
| P08 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","compare",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v4"]}` |
| P09 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","compare",["n1","n2"]],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P10 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","compare",["n1","n2"]],"n1":["tuple",[]],"n2":["literal","v0"]}` |
| P11 | `[]` | d0 | d0 | p0 | n3 | `{"n0":["prim","compare",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v4"],"n3":["case_of","n0","order",[[0,"n4"],[1,"n5"],[2,"n6"]],null],"n4":["local","d0.n3.b0"],"n5":["literal","v0"],"n6":["literal","v1"]}` |
| P12 | `[]` | d0 | d0 | p0 | n3 | `{"n0":["prim","compare",["n1","n2"]],"n1":["local","d0.p0"],"n2":["local","d0.p0"],"n3":["let","n4","n0"],"n4":["case","order",1,"n5"],"n5":["tuple",[]]}` |
| P13 | `[]` | d0 | d0 | p0 | n0 | `{"n0":["prim","compare",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v8"]}` |

## Table A

| ID | Program | Offered handles in order | A0 map | Supplied grant | Intervention |
|---|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":4096,"C":3}` | — |
| G02 | P01 | h0 | A01 | `{"W":4096,"C":2}` | — |
| G03 | P01 | h0 | A01 | `{"W":4096,"C":7}` | — |
| G04 | P01 | h0 | A01 | `{"W":0,"C":3}` | — |
| G05 | P01 | h0 | A01 | `{"W":1,"C":3}` | — |
| G06 | P01 | h0 | A01 | `{"W":2,"C":3}` | — |
| G07 | P01 | h0 | A01 | `{"W":3,"C":2}` | — |
| G08 | P01 | h0 | A01 | `{"W":6,"C":3}` | — |
| G09 | P01 | h0 | A01 | `{"W":7,"C":3}` | — |
| G10 | P01 | h0 | A01 | `{"W":10,"C":3}` | — |
| G11 | P01 | h0 | A01 | `{"W":11,"C":3}` | — |
| G12 | P01 | h0 | A08 | `{"W":4096,"C":3}` | — |
| G13 | P01 | h0 | A01 | `{"C":3}` | — |
| G14 | P05 | h0 | A02 | `{"W":4096,"C":3}` | — |
| G15 | P06 | h0 | A01 | `{"W":4096,"C":1}` | — |

## Table B

| ID | Program | Offered handles in order | A0 map | Supplied grant | Intervention |
|---|---|---|---|---|---|
| G16 | P04 | h0 | A01 | `{"W":4096,"C":3}` | — |
| G17 | P04 | h0 | A01 | `{"W":4096,"C":6}` | — |
| G18 | P04 | h0 | A01 | `{"W":4096,"C":7}` | — |
| G19 | P04 | h0 | A01 | `{"W":70,"C":7}` | — |
| G20 | P04 | h0 | A01 | `{"W":71,"C":7}` | — |
| G21 | P04 | h0 | A01 | `{"W":195,"C":7}` | — |
| G22 | P04 | h0 | A01 | `{"W":196,"C":7}` | — |
| G23 | P02 | h0 | A01 | `{"W":4096,"C":7}` | — |
| G24 | P03 | h0 | A01 | `{"W":4096,"C":5}` | — |
| G25 | P03 | h0 | A01 | `{"W":4096,"C":6}` | — |
| G26 | P05 | h0 | A01 | `{"W":4096,"C":5}` | — |
| G27 | P04 | h0 | A07 | `{"W":8192,"C":83}` | — |
| G28 | P07 | h0 | A01 | `{"W":72,"C":10}` | — |
| G29 | P07 | h0 | A01 | `{"W":197,"C":10}` | — |
| G30 | P07 | h0 | A01 | `{"W":4096,"C":9}` | — |
| G31 | P07 | h0 | A01 | `{"W":4096,"C":10}` | — |
| G32 | P04 | h0 | A01 | `{"W":4096,"C":7}` | `{"kind":"host_stop","cause":"memory guard","definition":"d0","site":"n0","visit":1,"stage":"after_full_hold"}` |
| G33 | P04 | h0 | A01 | `{"W":4096,"C":7}` | `{"kind":"host_stop","cause":"memory guard","definition":"d0","site":"n0","visit":1,"stage":"after_commit"}` |
| G34 | P04 | h0 | A01 | `{"W":4096,"C":0}` | — |

## Table C

| ID | Program | Offered handles in order | A0 map | Supplied grant | Intervention |
|---|---|---|---|---|---|
| G35 | P08 | h0 | A03 | `{"W":4096,"C":0}` | — |
| G36 | P08 | h0 | A03 | `{"W":4096,"C":1}` | — |
| G37 | P08 | h0 | A03 | `{"W":4096,"C":2}` | — |
| G38 | P08 | h0 | A03 | `{"W":4096,"C":3}` | — |
| G39 | P08 | h0 | A03 | `{"W":27,"C":3}` | — |
| G40 | P08 | h0 | A03 | `{"W":28,"C":3}` | — |
| G41 | P08 | h0 | A03 | `{"W":35,"C":3}` | — |
| G42 | P08 | h0 | A03 | `{"W":36,"C":3}` | — |
| G43 | P08 | h0 | A04 | `{"W":4096,"C":3}` | — |
| G44 | P09 | h0 | A04 | `{"W":4096,"C":3}` | — |
| G45 | P08 | h0 | A05 | `{"W":4096,"C":3}` | — |
| G46 | P08 | h0 | A06 | `{"W":4096,"C":3}` | — |
| G47 | P10 | h0 | A01 | `{"W":4096,"C":1}` | — |
| G48 | P11 | h0 | A03 | `{"W":4096,"C":3}` | — |
| G49 | P12 | h0 | A04 | `{"W":4096,"C":3}` | — |
| G50 | P12 | h0 | A04 | `{"W":4096,"C":5}` | — |
| G51 | P13 | h0 | A07 | `{"W":8192,"C":3}` | — |
