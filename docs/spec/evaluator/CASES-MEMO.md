# Start data

Derive the ordinary and then the linked-exact observation on separate, identical copies of each paper start. Use the supplied table and row order. IDs are local labels.

## Parameters and starting state

The following objects fix the export, grant parameters and schedule for each start. Each grant map supplies only its written entries.

`{"build":"B0","admission":"A0","canonical":"K0","hash":"H0","profile":"b5-pair","export":"b","required":["W","C"],"defaults":{},"optional_reuse":"off"}`

`{"execution":"serial","interruption":null,"order":"table_then_row"}`

Each paper start uses the common scope, committed pair, outstanding hold and prefixes below. Its cache-map column selects the complete map stipulated for the judgment. Each entry gives a resolved definition, its argument node, and either a pending tag or a completed tag with a result node. The [common rules](MEMO-CONTRACT.md) give the domain of fresh execution.

`{"scope":"root","committed":[0,0],"hold":[0,0],"committed_prefix":[],"request_trail":[],"holdings":[]}`

| Cache map | Entries |
|---|---|
| M00 | `[]` |
| M01 | `[{"definition":"d1","argument":"v1","entry":["completed","v1"]}]` |
| M02 | `[{"definition":"d1","argument":"v1","entry":["pending"]}]` |
| M03 | `[{"definition":"d1","argument":"v2","entry":["completed","v2"]}]` |

## Complete admission lookup tables

Each row offers references in order. Its map supplies every handle-to-pool correspondence for that start. The pool lists immutable natural contents and their validated widths. The same pool reference denotes the same node within a start. Separate starts have separate reference identities.

| Pool reference | Kind | Content | Validated width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 2 | 2 |

| Admission map | Handle-to-pool map |
|---|---|
| A01 | `{"h0":"v1"}` |
| A02 | `{}` |
| A03 | `{"h0":"v2"}` |

## Observer contract

The selected occurrence is definition, site and one-based visit in the run. The entry site is written entry. Ordinary observes a returned natural in the result slot or the visible primary allowance axis in the stop slot, together with public actions and later-readable state. The latter two are empty at this export.

Linked-exact adds the selected debit and available pair as specified by the [observer rules](MEMO-CONTRACT.md#observers). A refused or unreached selection in an admitted judgment has selected debit (0,0). A pre-entry refusal has no event projection under either observer.

## Resolved programs

Each definition lists formal parameters, its root written site, the complete node map and its memo mark. A call node lists its target definition and the written argument sites in order. A let node lists its binder, initializer site and body site. A tuple node lists its written field sites in order. A literal names a pool reference. A local names its resolved binder or parameter.

### P01

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |

### P02

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["literal","v1"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |

### P03

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["literal","v2"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |

### P04

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["tuple",["n5"]],"n3":["call","d1",["n4"]],"n4":["tuple",["n6"]],"n5":["local","d0.p0"],"n6":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["literal","v1"]},"memo":"marked"}` |

### P05

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d2",["n4"]],"n4":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |
| d2 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["literal","v2"]},"memo":"marked"}` |

### P06

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["local","d1.p0"]},"memo":"marked"}` |

### P07

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["literal","v1"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"unmarked"}` |

### P08

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0","p1"],"root":"n0","nodes":{"n0":["local","d1.p0"]},"memo":"marked"}` |

### P09

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0","p1"],"root":"n0","nodes":{"n0":["local","d1.p0"]},"memo":"unmarked"}` |

### P10

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n5"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["local","d0.p0"],"n5":["call","d2",["n3"]]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |
| d2 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["local","d2.p0"]},"memo":"unmarked"}` |

### P11

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["literal","v2"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d2",["n1"]],"n1":["local","d1.p0"]},"memo":"unmarked"}` |
| d2 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["local","d2.p0"]},"memo":"unmarked"}` |

### P12

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["call","d1",["n4"]],"n4":["literal","v1"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["call","d2",["n1"]],"n1":["local","d1.p0"]},"memo":"unmarked"}` |
| d2 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["local","d2.p0"]},"memo":"unmarked"}` |

### P13

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"],"n3":["let","b1","n4","n6"],"n4":["call","d1",["n5"]],"n5":["local","d0.p0"],"n6":["call","d1",["n7"]],"n7":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["local","d1.p0"]},"memo":"marked"}` |

### P14

Entry d0

| Definition | Resolved definition |
|---|---|
| d0 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["call","d1",["n2"]],"n2":["tuple",["n5"]],"n3":["call","d1",["n4"]],"n4":["tuple",["n6"]],"n5":["local","d0.p0"],"n6":["local","d0.p0"]},"memo":"unmarked"}` |
| d1 | `{"parameters":["p0"],"root":"n0","nodes":{"n0":["let","b0","n1","n3"],"n1":["tuple",["n2"]],"n2":["literal","v0"],"n3":["literal","v1"]},"memo":"unmarked"}` |

## Table A

| ID | Program | Offered | Admission map | Cache map | Grant | Definition | Site | Visit |
|---|---|---|---|---|---|---|---|---:|
| G01 | P01 | `["h0"]` | A01 | M01 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G02 | P01 | `["h0"]` | A01 | M02 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G03 | P01 | `["h0"]` | A01 | M00 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G04 | P01 | `["h0"]` | A01 | M03 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G05 | P01 | `["h0"]` | A01 | M01 | `{"W":1,"C":2}` | d0 | n1 | 1 |
| G06 | P01 | `["h0"]` | A01 | M01 | `{"W":2,"C":2}` | d0 | n1 | 1 |
| G07 | P01 | `["h0"]` | A01 | M01 | `{"W":2,"C":2}` | d0 | n0 | 1 |
| G08 | P01 | `["h0"]` | A01 | M01 | `{"W":3,"C":2}` | d1 | n3 | 1 |
| G09 | P01 | `["h0"]` | A02 | M00 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G10 | P01 | `["h0"]` | A03 | M01 | `{"W":3,"C":2}` | d0 | n0 | 1 |
| G11 | P03 | `["h0"]` | A01 | M00 | `{"W":15,"C":4}` | d0 | n3 | 1 |
| G12 | P05 | `["h0"]` | A01 | M00 | `{"W":15,"C":4}` | d0 | n3 | 1 |
| G13 | P04 | `["h0"]` | A01 | M00 | `{"W":14,"C":6}` | d0 | n4 | 1 |
| G14 | P04 | `["h0"]` | A01 | M00 | `{"W":15,"C":6}` | d0 | n4 | 1 |
| G15 | P04 | `["h0"]` | A01 | M00 | `{"W":15,"C":5}` | d0 | n4 | 1 |
| G16 | P04 | `["h0"]` | A01 | M00 | `{"W":15,"C":6}` | d0 | n3 | 1 |
| G17 | P04 | `["h0"]` | A01 | M00 | `{"W":16,"C":6}` | d0 | n3 | 1 |
| G48 | P01 | `["h0"]` | A01 | M01 | `{"W":8,"C":2}` | d1 | n3 | 1 |
| G49 | P01 | `["h0"]` | A01 | M02 | `{"W":8,"C":2}` | d1 | n3 | 1 |

## Table B

| ID | Program | Offered | Admission map | Cache map | Grant | Definition | Site | Visit |
|---|---|---|---|---|---|---|---|---:|
| G18 | P01 | `["h0"]` | A01 | M00 | `{"W":2,"C":0}` | d0 | n0 | 1 |
| G19 | P01 | `["h0"]` | A01 | M00 | `{"W":3,"C":0}` | d0 | n0 | 1 |
| G20 | P06 | `["h0"]` | A01 | M00 | `{"W":5,"C":0}` | d1 | n0 | 2 |
| G21 | P06 | `["h0"]` | A01 | M00 | `{"W":6,"C":0}` | d1 | n0 | 2 |
| G22 | P06 | `["h0"]` | A01 | M00 | `{"W":7,"C":0}` | d1 | n0 | 2 |
| G23 | P08 | `["h0"]` | A01 | M00 | `{"W":8,"C":0}` | d0 | n0 | 1 |
| G24 | P09 | `["h0"]` | A01 | M00 | `{"W":8,"C":0}` | d0 | n0 | 1 |
| G25 | P01 | `["h0"]` | A01 | M00 | `{"C":2}` | d0 | entry | 1 |
| G26 | P01 | `["h0"]` | A01 | M00 | `{"W":0,"C":2}` | d0 | entry | 1 |
| G27 | P01 | `["h0"]` | A01 | M00 | `{"W":1,"C":2}` | d0 | entry | 1 |

## Table C

| ID | Program | Offered | Admission map | Cache map | Grant | Definition | Site | Visit |
|---|---|---|---|---|---|---|---|---:|
| G28 | P02 | `["h0"]` | A01 | M00 | `{"W":6,"C":1}` | d1 | n1 | 1 |
| G29 | P02 | `["h0"]` | A01 | M00 | `{"W":8,"C":1}` | d1 | n1 | 1 |
| G30 | P02 | `["h0"]` | A01 | M00 | `{"W":7,"C":2}` | d1 | n3 | 1 |
| G31 | P02 | `["h0"]` | A01 | M00 | `{"W":8,"C":2}` | d1 | n3 | 1 |
| G32 | P02 | `["h0"]` | A01 | M00 | `{"W":8,"C":2}` | d0 | n4 | 1 |
| G33 | P02 | `["h0"]` | A01 | M00 | `{"W":9,"C":2}` | d0 | n4 | 1 |
| G34 | P02 | `["h0"]` | A01 | M00 | `{"W":9,"C":2}` | d0 | n3 | 1 |
| G35 | P02 | `["h0"]` | A01 | M00 | `{"W":10,"C":2}` | d0 | n3 | 1 |
| G36 | P07 | `["h0"]` | A01 | M00 | `{"W":10,"C":2}` | d0 | n3 | 1 |
| G37 | P07 | `["h0"]` | A01 | M00 | `{"W":15,"C":4}` | d0 | n3 | 1 |
| G38 | P02 | `["h0"]` | A01 | M00 | `{"W":15,"C":4}` | d0 | n3 | 1 |
| G39 | P10 | `["h0"]` | A01 | M00 | `{"W":10,"C":2}` | d0 | n5 | 1 |
| G40 | P10 | `["h0"]` | A01 | M00 | `{"W":11,"C":2}` | d0 | n5 | 1 |
| G41 | P13 | `["h0"]` | A01 | M00 | `{"W":12,"C":2}` | d0 | n6 | 1 |
| G42 | P13 | `["h0"]` | A01 | M00 | `{"W":12,"C":2}` | d1 | n3 | 2 |
| G50 | P14 | `["h0"]` | A01 | M00 | `{"W":16,"C":6}` | d0 | n3 | 1 |
| G51 | P14 | `["h0"]` | A01 | M00 | `{"W":21,"C":8}` | d0 | n3 | 1 |

## Table D

| ID | Program | Offered | Admission map | Cache map | Grant | Definition | Site | Visit |
|---|---|---|---|---|---|---|---|---:|
| G43 | P07 | `["h0"]` | A01 | M00 | `{"W":14,"C":4}` | d1 | n3 | 2 |
| G44 | P07 | `["h0"]` | A01 | M00 | `{"W":15,"C":4}` | d1 | n3 | 2 |
| G45 | P11 | `["h0"]` | A01 | M00 | `{"W":9,"C":0}` | d1 | n0 | 2 |
| G46 | P12 | `["h0"]` | A01 | M00 | `{"W":9,"C":0}` | d1 | n0 | 2 |
| G47 | P12 | `["h0"]` | A01 | M00 | `{"W":10,"C":0}` | d1 | n0 | 2 |
