# Batch 4 · trial case inputs

Each table gives fresh starts. Use the tables and rows in order, with ordinary and then linked-exact observation on separate identical starts. IDs label inputs. Derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor b4-pair. Its prices are the applicable candidate rows of DESIGN §15.12, with the case row enabled. At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences, binders and declarations are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices and the program's declaration descriptors.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is the entry definition's tail construction: the root, or the body of the root let. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- Ordinary projects the returned value in the result slot, written as its full content using the notation below, or the visible primary allowance axis in the stop slot. It also projects public actions and later-readable state, both empty at this export. A stop carries its axis even when an enclosing expression propagates it.
- Linked-exact projects ordinary plus the selected event's paired debit and the available pair after its commit or after run-stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

The proposed b4-pair convention below gives the logical fragments of private evidence. Implementations may encode them differently. Quote the event when its prerequisite evaluations have produced their values. PairCheck tests both components of the quoted pair together (DESIGN §15.3, §15.12). A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or constructed value, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Tuple formation | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |
| Case formation | Quote → PairCheck | Quote → PairCheck → hold → stage case header and payload slot → Commit |
| Ordinary unary call (composition table only) | Quote → WorkCheck | Quote → WorkCheck → hold → stage parameter binding → Commit |

A refusal check ends the refusal branch. Retain the pre-attempt balances and the original site/visit. A refusal before a hold has no release fragment. On the paid branch of a read, entry or call, the constant construction test is included in affordability, and settlement is recorded with Commit. Pure steps here append no semantic request, trail item or holding. Preserve earlier commits. A tuple's fields and a case's payload are evaluated in written order before the construction is quoted; their fragments come first. A let concatenates initializer and body fragments with a lexical binding between them. A call adds its own fragments after its argument and before its body. A forward of an obtained value, transfer into a called body, or propagation of a return or cut adds no separate event fragment. Pre-entry checks precede the event sequence. Further physical instrumentation, including interning, is private.

**PROPOSED · Reading rule.** Compare work first. Use the exact construction size from the header, including on a work refusal, and retain the exact deficits on both axes. A work shortfall is primary. A construction shortfall alone refuses on construction. Take the full hold only after both tests pass, followed by staging and Commit. These rows have no sizing-pass hold. Apply the ordinary and linked-exact projections defined on this page. [D1927, D1952, D1956]

**PROPOSED · Rendering.** Write a natural in decimal, a tuple as ⟨v₁,…,vⱼ⟩ in field order (⟨⟩ for empty), and a case as `name.j(v)` with its payload written by the same rules. Resolve each case name from the start's complete declarations and built-ins.

**PROPOSED · Composition.** Use the composition clauses in the [tuple rule](TUPLE.md) and apply the [case rule](CASE.md) to case formation. This page supplies the start, schedule, selection and observers for the composition table.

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
| A03 | {"h0":"v1"} |

## Choices

Every program has the built-in choices below. A program's own declarations are given with it; each declaration map is complete for its program. A choice is identified by its name and count together.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A tuple node names its ordered field sites; an empty field sequence forms the empty tuple. A case node names a choice, a case number and its payload site. A call names a resolved definition and an ordered argument site sequence. A let names its initializer site and then its body site. A let binder is identified by its definition and its own node site and is in scope only in its body. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Declarations | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|---|
| P01 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1","n2"]],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P02 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1","n2"]],"n1":["local","d0.p0"],"n2":["literal","v1"]}` |
| P03 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",[]]}` |
| P04 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1"]],"n1":["literal","v1"]}` |
| P05 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1","n4"]],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["local","d0.p0"],"n4":["local","d0.p0"]}` |
| P06 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch0",1,"n1"],"n1":["local","d0.p0"]}` |
| P07 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch0",0,"n1"],"n1":["tuple",[]]}` |
| P08 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["case","option",1,"n1"],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["literal","v1"]}` |
| P09 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch0",0,"n1"],"n1":["case","ch0",1,"n2"],"n2":["local","d0.p0"]}` |
| P10 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch9",0,"n1"],"n1":["local","d0.p0"]}` |
| P11 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch0",2,"n1"],"n1":["local","d0.p0"]}` |
| P12 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1","n4"]],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["literal","v1"],"n4":["tuple",["n5","n6"]],"n5":["local","d0.p0"],"n6":["literal","v1"]}` |
| P13 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["tuple",["n1","n4"]],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["literal","v1"],"n4":["tuple",["n5","n6"]],"n5":["literal","v1"],"n6":["local","d0.p0"]}` |
| P14 | `{}` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n2":["tuple",["n3","n4"]],"n3":["local","d0.p0"],"n4":["local","d0.p0"],"n0":["tuple",["n5","n6"]],"n5":["local","d0.n1"],"n6":["local","d0.n1"]}` |
| P15 | `{"ch0":2}` | d0 | d0 | p0 | n0 | `{"n0":["case","ch0",1,"n1"],"n1":["call","d1",["n2"]],"n2":["local","d0.p0"]}` |
| P15 | `{"ch0":2}` | d0 | d1 | p0 | n0 | `{"n0":["tuple",["n1","n2"]],"n1":["local","d1.p0"],"n2":["local","d1.p0"]}` |

## Tuple construction

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":10,"C":3}` |
| G02 | P01 | h0 | A01 | `{"W":10,"C":2}` |
| G03 | P01 | h0 | A01 | `{"W":9,"C":3}` |
| G04 | P01 | h0 | A01 | `{"W":9,"C":2}` |
| G05 | P01 | h0 | A01 | `{"W":2,"C":3}` |
| G06 | P01 | h0 | A01 | `{"W":0,"C":3}` |
| G07 | P01 | h0 | A03 | `{"W":10,"C":3}` |
| G08 | P01 | h0 | A03 | `{"W":12,"C":3}` |
| G09 | P01 | h0 | A02 | `{"W":10,"C":3}` |
| G10 | P01 | h0 | A01 | `{"C":3}` |
| G11 | P02 | h0 | A01 | `{"W":11,"C":3}` |
| G12 | P02 | h0 | A01 | `{"W":10,"C":3}` |
| G13 | P03 | h0 | A01 | `{"W":2,"C":1}` |
| G14 | P03 | h0 | A01 | `{"W":2,"C":0}` |
| G15 | P04 | h0 | A01 | `{"W":7,"C":2}` |
| G16 | P04 | h0 | A01 | `{"W":7,"C":1}` |
| G17 | P05 | h0 | A01 | `{"W":17,"C":6}` |
| G18 | P05 | h0 | A01 | `{"W":17,"C":5}` |
| G19 | P05 | h0 | A01 | `{"W":10,"C":6}` |

## Case construction

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G20 | P06 | h0 | A01 | `{"W":6,"C":2}` |
| G21 | P06 | h0 | A01 | `{"W":6,"C":1}` |
| G22 | P06 | h0 | A01 | `{"W":5,"C":2}` |
| G23 | P06 | h0 | A03 | `{"W":6,"C":2}` |
| G24 | P07 | h0 | A01 | `{"W":5,"C":3}` |
| G25 | P07 | h0 | A01 | `{"W":5,"C":2}` |
| G26 | P08 | h0 | A01 | `{"W":14,"C":5}` |
| G27 | P08 | h0 | A01 | `{"W":13,"C":5}` |
| G28 | P09 | h0 | A01 | `{"W":20,"C":10}` |
| G29 | P10 | h0 | A01 | `{"W":6,"C":2}` |
| G30 | P11 | h0 | A01 | `{"W":6,"C":2}` |

## Equal content

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G31 | P12 | h0 | A01 | `{"W":26,"C":9}` |
| G32 | P12 | h0 | A01 | `{"W":26,"C":8}` |
| G33 | P13 | h0 | A01 | `{"W":26,"C":9}` |
| G34 | P13 | h0 | A01 | `{"W":26,"C":8}` |
| G35 | P12 | h0 | A01 | `{"W":26,"C":5}` |
| G36 | P13 | h0 | A01 | `{"W":26,"C":5}` |
| G37 | P12 | h0 | A01 | `{"W":25,"C":9}` |

## Composition

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G38 | P14 | h0 | A01 | `{"W":17,"C":6}` |
| G39 | P14 | h0 | A01 | `{"W":17,"C":5}` |
| G40 | P15 | h0 | A01 | `{"W":15,"C":5}` |
| G41 | P15 | h0 | A01 | `{"W":15,"C":4}` |
