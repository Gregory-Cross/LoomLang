# Input grid

Each table gives fresh starts. Use the tables and rows in order, with ordinary and then linked-exact observation on separate identical starts. IDs label inputs. Derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor T0. Its rows appear in [the account and dispatch rules](#account-and-dispatch), [get](BYTE-GET.md), [length](BYTE-LENGTH.md) and [concat](CONCAT.md). At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, bytes, tuples and cases. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Definitions are unmarked. Optional reuse is off. All handles, definitions, occurrences and binders are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices and the built-in none.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is a get, a length, a concat, a slice or a hash, at the entry definition's root or in the body position of a let at the root. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- Ordinary projects the returned value in the result slot, written as its full content in value notation, or the visible primary allowance axis in the stop slot. A natural is written in decimal. Bytes are written B[…], each octet as two lowercase hexadecimal digits, in order and separated by single spaces; empty bytes are B[]. A tuple is written ⟨…⟩ and a case name.j(payload); the built-in none is option.0(⟨⟩). Ordinary also projects public actions and later-readable state, both empty at this export. A stop carries its axis even when an enclosing expression propagates it.
- Linked-exact projects ordinary plus the selected event's paired debit and the available pair after its commit or after run-stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

A reached selected event records accesses at their actual phases and the source of any returned reference. Bind each access to the operand and phase where it occurred. These records belong to private evidence; neither observer buys them.

The convention below lists logical fragments of private evidence for event kinds in this descriptor. Implementations may encode them differently. Derive the phases and fragments of get, length, concat, slice and hash. Quote an event when its prerequisite evaluations have produced their values. A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or constructed value, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |
| Tuple formation | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |

A refusal check ends the refusal branch. Retain the pre-attempt balances and the original site/visit. A refusal before a hold has no release fragment. On the paid branch of an entry or read the constant construction test is included in affordability, and settlement is recorded with Commit. Pure steps here append no semantic request, trail item or holding. Preserve earlier commits. A primitive's operands and a tuple's fields are evaluated in written order before the event is quoted; their fragments come first. A let concatenates initializer and body fragments with a lexical binding between them. A forward of an obtained value, or propagation of a return or cut, adds no separate event fragment. Pre-entry checks precede the event sequence. Further physical instrumentation, including interning, is private.

## Complete lookup maps

Each row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Reusing an ID in another start makes no cross-start identity assertion. A natural's width is its count of binary digits, one for zero. A bytes value's length is its count of octets.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 2 | 2 |
| v3 | natural | 3 | 2 |
| v4 | natural | 4 | 3 |
| v5 | natural | 19 | 5 |
| v6 | natural | 20 | 5 |
| v7 | natural | 97 | 7 |
| v8 | natural | 18446744073709551618 | 65 |

| Pool reference | Kind | Exact content | Validated input length |
|---|---|---|---:|
| v9 | bytes | B[] | 0 |
| v10 | bytes | B[00] | 1 |
| v11 | bytes | B[ff] | 1 |
| v12 | bytes | B[61 62 63] | 3 |
| v13 | bytes | B[00 01 80 ff] | 4 |
| v14 | bytes | B[61] | 1 |
| v15 | bytes | B[62 63] | 2 |
| v16 | bytes | B[00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f 10 11 12 13] | 20 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v9"} |
| A02 | {"h0":"v10"} |
| A03 | {"h0":"v11"} |
| A04 | {"h0":"v12"} |
| A05 | {"h0":"v16"} |
| A06 | {"h0":"v0"} |
| A07 | {"h0":"v1"} |
| A08 | {"h0":"v2"} |
| A09 | {"h0":"v3"} |
| A10 | {"h0":"v4"} |
| A11 | {"h0":"v5"} |
| A12 | {"h0":"v6"} |
| A13 | {"h0":"v8"} |
| A14 | {} |

## Choices

Every program has the built-in choices below, and no program here declares another. A choice is identified by its name and count together. The built-in none is case 0 of option, holding the empty tuple.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A let node names its initializer site and then its body site; its binder is identified by its definition and its own node site and is in scope only in its body. A tuple node names its ordered field sites; an empty field sequence forms the empty tuple. A get node names the site of the value it reads and then the site of the position. A length node names the site of the value it measures. A concat node names its two operand sites in written order. A slice node names the site of the value it reads, then the site of the start and then the site of the length. A hash node names the site of its operand. Each site except the root is a child of exactly one site, once. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Declarations | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|---|
| P01 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["local","d0.p0"],"n2":["literal","v0"]}` |
| P02 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["literal","v12"],"n2":["local","d0.p0"]}` |
| P03 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["literal","v13"],"n2":["local","d0.p0"]}` |
| P04 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["literal","v16"],"n2":["local","d0.p0"]}` |
| P05 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P06 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["literal","v12"],"n2":["tuple",[]]}` |
| P07 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["concat","n3","n4"],"n2":["literal","v1"],"n3":["literal","v14"],"n4":["literal","v15"]}` |
| P08 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["tuple",["n3"]],"n2":["literal","v0"],"n3":["literal","v12"]}` |
| P09 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["local","d0.p0"]}` |
| P10 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["concat","n2","n3"],"n2":["literal","v14"],"n3":["literal","v15"]}` |
| P11 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["tuple",["n2"]],"n2":["literal","v12"]}` |
| P12 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["literal","v14"],"n2":["literal","v15"]}` |
| P13 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["literal","v15"],"n2":["literal","v14"]}` |
| P14 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["local","d0.p0"],"n2":["literal","v9"]}` |
| P15 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["literal","v9"],"n2":["local","d0.p0"]}` |
| P16 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["local","d0.p0"],"n2":["local","d0.p0"]}` |
| P17 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["concat","n3","n4"],"n2":["literal","v15"],"n3":["literal","v14"],"n4":["literal","v9"]}` |
| P18 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["literal","v14"],"n2":["concat","n3","n4"],"n3":["literal","v9"],"n4":["literal","v15"]}` |
| P19 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["local","d0.p0"],"n2":["literal","v7"]}` |
| P20 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["literal","v7"],"n2":["local","d0.p0"]}` |
| P21 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["tuple",[]],"n2":["local","d0.p0"]}` |
| P22 | `{}` | d0 | d0 | p0 | n1 | `{"n0":["concat","n3","n4"],"n1":["let","n2","n0"],"n2":["concat","n5","n6"],"n3":["local","d0.n1"],"n4":["local","d0.n1"],"n5":["literal","v14"],"n6":["literal","v15"]}` |
| P23 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["concat","n1","n2"],"n1":["concat","n3","n4"],"n2":["concat","n5","n6"],"n3":["literal","v14"],"n4":["literal","v15"],"n5":["literal","v14"],"n6":["literal","v15"]}` |
| P24 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["slice","n1","n2","n3"],"n1":["literal","v12"],"n2":["local","d0.p0"],"n3":["literal","v2"]}` |
| P25 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["hash","n1"],"n1":["local","d0.p0"]}` |

## Get

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":40,"C":8}` |
| G02 | P01 | h0 | A02 | `{"W":40,"C":8}` |
| G03 | P01 | h0 | A01 | `{"W":40,"C":0}` |
| G04 | P01 | h0 | A02 | `{"W":40,"C":0}` |
| G05 | P01 | h0 | A06 | `{"W":40,"C":8}` |
| G06 | P01 | h0 | A14 | `{"W":40,"C":8}` |
| G07 | P01 | h0 | A02 | `{"C":8}` |
| G08 | P02 | h0 | A07 | `{"W":40,"C":8}` |
| G09 | P02 | h0 | A07 | `{"W":2,"C":8}` |
| G10 | P02 | h0 | A07 | `{"W":3,"C":8}` |
| G11 | P02 | h0 | A07 | `{"W":5,"C":8}` |
| G12 | P02 | h0 | A07 | `{"W":6,"C":8}` |
| G13 | P02 | h0 | A07 | `{"W":7,"C":8}` |
| G14 | P02 | h0 | A07 | `{"W":8,"C":8}` |
| G15 | P02 | h0 | A07 | `{"W":9,"C":8}` |
| G16 | P02 | h0 | A07 | `{"W":14,"C":8}` |
| G17 | P02 | h0 | A07 | `{"W":16,"C":8}` |
| G18 | P02 | h0 | A07 | `{"W":5,"C":0}` |
| G19 | P02 | h0 | A07 | `{"W":5,"C":4}` |
| G20 | P02 | h0 | A07 | `{"W":40,"C":6}` |
| G21 | P02 | h0 | A07 | `{"W":40,"C":7}` |
| G22 | P02 | h0 | A07 | `{"W":40,"C":0}` |
| G23 | P02 | h0 | A08 | `{"W":40,"C":8}` |
| G24 | P02 | h0 | A09 | `{"W":40,"C":8}` |
| G25 | P02 | h0 | A09 | `{"W":12,"C":0}` |
| G26 | P02 | h0 | A10 | `{"W":40,"C":8}` |
| G27 | P02 | h0 | A13 | `{"W":200,"C":8}` |
| G28 | P02 | h0 | A02 | `{"W":40,"C":8}` |
| G29 | P03 | h0 | A06 | `{"W":40,"C":0}` |
| G30 | P03 | h0 | A06 | `{"W":40,"C":1}` |
| G31 | P03 | h0 | A08 | `{"W":40,"C":7}` |
| G32 | P03 | h0 | A08 | `{"W":40,"C":8}` |
| G33 | P04 | h0 | A11 | `{"W":60,"C":8}` |
| G34 | P04 | h0 | A12 | `{"W":60,"C":8}` |
| G35 | P05 | h0 | A04 | `{"W":40,"C":8}` |
| G36 | P06 | h0 | A06 | `{"W":40,"C":8}` |
| G37 | P07 | h0 | A06 | `{"W":60,"C":12}` |
| G38 | P08 | h0 | A06 | `{"W":60,"C":12}` |

## Length

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G39 | P09 | h0 | A01 | `{"W":40,"C":8}` |
| G40 | P09 | h0 | A02 | `{"W":40,"C":8}` |
| G41 | P09 | h0 | A03 | `{"W":40,"C":8}` |
| G42 | P09 | h0 | A04 | `{"W":40,"C":8}` |
| G43 | P09 | h0 | A05 | `{"W":60,"C":8}` |
| G44 | P09 | h0 | A06 | `{"W":40,"C":8}` |
| G45 | P09 | h0 | A01 | `{"W":40,"C":0}` |
| G46 | P09 | h0 | A01 | `{"W":40,"C":1}` |
| G47 | P09 | h0 | A04 | `{"W":40,"C":1}` |
| G48 | P09 | h0 | A04 | `{"W":40,"C":2}` |
| G49 | P09 | h0 | A05 | `{"W":60,"C":4}` |
| G50 | P09 | h0 | A04 | `{"W":1,"C":5}` |
| G51 | P09 | h0 | A04 | `{"W":2,"C":5}` |
| G52 | P09 | h0 | A04 | `{"W":3,"C":5}` |
| G53 | P09 | h0 | A04 | `{"W":4,"C":5}` |
| G54 | P09 | h0 | A04 | `{"W":5,"C":5}` |
| G55 | P09 | h0 | A04 | `{"W":6,"C":5}` |
| G56 | P09 | h0 | A04 | `{"W":7,"C":5}` |
| G57 | P09 | h0 | A04 | `{"W":8,"C":5}` |
| G58 | P09 | h0 | A04 | `{"W":3,"C":1}` |
| G59 | P10 | h0 | A06 | `{"W":60,"C":12}` |
| G60 | P11 | h0 | A06 | `{"W":60,"C":12}` |

## Concat

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G61 | P12 | h0 | A06 | `{"W":80,"C":16}` |
| G62 | P13 | h0 | A06 | `{"W":80,"C":16}` |
| G63 | P12 | h0 | A04 | `{"W":80,"C":16}` |
| G64 | P14 | h0 | A04 | `{"W":80,"C":16}` |
| G65 | P15 | h0 | A04 | `{"W":80,"C":16}` |
| G66 | P14 | h0 | A01 | `{"W":80,"C":16}` |
| G67 | P16 | h0 | A04 | `{"W":80,"C":16}` |
| G68 | P12 | h0 | A06 | `{"W":80,"C":3}` |
| G69 | P12 | h0 | A06 | `{"W":80,"C":4}` |
| G70 | P14 | h0 | A04 | `{"W":80,"C":0}` |
| G71 | P14 | h0 | A04 | `{"W":80,"C":3}` |
| G72 | P14 | h0 | A04 | `{"W":80,"C":4}` |
| G73 | P15 | h0 | A04 | `{"W":80,"C":0}` |
| G74 | P14 | h0 | A01 | `{"W":80,"C":0}` |
| G75 | P14 | h0 | A01 | `{"W":80,"C":1}` |
| G76 | P12 | h0 | A06 | `{"W":2,"C":16}` |
| G77 | P12 | h0 | A06 | `{"W":3,"C":16}` |
| G78 | P12 | h0 | A06 | `{"W":5,"C":16}` |
| G79 | P12 | h0 | A06 | `{"W":6,"C":16}` |
| G80 | P12 | h0 | A06 | `{"W":7,"C":16}` |
| G81 | P12 | h0 | A06 | `{"W":8,"C":16}` |
| G82 | P12 | h0 | A06 | `{"W":9,"C":16}` |
| G83 | P12 | h0 | A06 | `{"W":13,"C":16}` |
| G84 | P12 | h0 | A06 | `{"W":15,"C":16}` |
| G85 | P12 | h0 | A06 | `{"W":5,"C":0}` |
| G86 | P17 | h0 | A06 | `{"W":80,"C":6}` |
| G87 | P18 | h0 | A06 | `{"W":80,"C":6}` |
| G88 | P18 | h0 | A06 | `{"W":80,"C":7}` |
| G89 | P19 | h0 | A04 | `{"W":80,"C":0}` |
| G90 | P20 | h0 | A04 | `{"W":80,"C":0}` |
| G91 | P21 | h0 | A04 | `{"W":80,"C":1}` |
| G92 | P22 | h0 | A06 | `{"W":80,"C":11}` |
| G93 | P23 | h0 | A06 | `{"W":80,"C":14}` |
| G94 | P23 | h0 | A06 | `{"W":80,"C":15}` |

## Slice

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G95 | P24 | h0 | A07 | `{"W":80,"C":16}` |
| G96 | P24 | h0 | A10 | `{"W":80,"C":16}` |

## Hash

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G97 | P25 | h0 | A01 | `{"W":200,"C":40}` |
| G98 | P25 | h0 | A04 | `{"W":200,"C":40}` |

## Account and dispatch

A descriptor is a choice of rules and prices. A header is validated metadata about a value. A backing read inspects an operand's stored data beyond that metadata. A hold reserves allowance privately. A commit publishes a debit, the binding or result and the mandatory record together. Work pays for reaching and performing the event. Construction counts cells of the logical result.

**SOURCE / PROPOSED · Trial scope.** The common account uses the adopted value kinds and the selected trial rows. The imported entry and literal rows admit bytes at their inherited prices. Local reads, lets and tuple fields use their scoped composition clauses. The inherited case row retains its payload domain.

### Values and admission

Naturals, finite octet strings, ordered tuples and cases are immutable. An octet is a natural in 0 through 255. Equal content identifies one node. A case holds one value and its choice identity and zero-based alternative distinguish it from its payload. The admitted none is option.0(⟨⟩). Let bits(n) be the count of binary digits of a natural, with bits(0)=1. The argument contribution a(v) is bits(v) for a natural and one for a tuple, a bytes value of any length or the built-in none, however obtained. Another case has no contribution.

Resolve admissibility and configuration before entry. Missing a required axis gives a configuration report naming the missing axis. An offered handle absent from its complete map gives an admission report naming the handle. A zero limit is valid. An absent operation row gives a profile report naming the descriptor and the program as subject, with the operation and its occurrence (definition and site) as a separate locus. There is no row for slice or hash. A required argument form with no contribution rejects the profile for that operation before execution. Pre-entry reports have no execution, allowance cut, return, event witness, debit or event projection. The rules give no priority between simultaneous pre-entry faults.

### Execution and records

Use the values, evaluation order, selection and observations in the [input grid above](#input-grid). Obtain operands in written order before quoting. Resolve locals by binder identity. Propagate a child cut at its original site and visit with the paid prefix intact. Returning or forwarding an obtained value adds no event. Retain program, activation, definition, site, visit, profile, starting grant, prior prefix and balances, identities of ordered operand sources, checked kinds and relevant widths or lengths, branch and reached phases, quoted amounts, holds, actual accesses and their phases, result source, debit and settled balances. Keep the two operand positions separate when both refer to one node. Distinguish an unreached selection from a reached refusal. A refusal marks subsequent phases and the result source unreached.

Let (W,C) be available work and construction just before an attempt. A WorkCheck tests the requested work. A PairCheck is one fragment testing work first and exact construction second. Record both positive-part shortfalls and give work priority when both are positive. A failed check before a hold takes none. On any refusal, release only existing provisional holds, settle the attempted debit to (0,0), and retain the pre-attempt balances and all earlier commits. On success take the prescribed holds, stage, then commit the full pair in one settlement, even when equal content is pooled. Outstanding credit is then zero and Commit is the final fragment. A quoted header does not authorize a backing read. Record only reads allowed at the reached phase.

### Dispatch

| Event or obtained operands | Rule |
|---|---|
| Top entry, admitted natural or bytes | (1,0). Quote without inspecting the value, WorkCheck, hold, stage the parameter binding to the input reference, Commit. |
| Literal, natural or bytes | (1,0). Quote, WorkCheck, hold, stage the admitted literal reference, Commit. Admission pooled literals with their validated headers. |
| Local | (1,0). Quote, WorkCheck, hold, stage the resolved binding's reference, Commit. Entry and both reads inspect no backing digits or octets. |
| Let | Evaluate the initializer once, bind the obtained reference at the let's resolved site, evaluate the body under the remainder and forward its result. Binding and forwarding add no fragments. |
| Tuple formation | For j ordered fields with contribution sum s, quote (s+j+1,j+1), counting each position, including repeated references. PairCheck, hold, stage one header and j slots in order, Commit. A bytes field contributes one. Store a reference per slot without traversing any field's payload. |
| Explicit case formation | Resolve its declared or built-in choice and check its alternative against the count before entry. For an obtained natural, tuple or built-in none payload v, quote (a(v)+2,2), PairCheck, hold, stage the case header and its payload reference, Commit. This row has no bytes payload. Selecting the admitted none merely takes its reference. |
| Get, first value bytes | Use [get on bytes](BYTE-GET.md) for every admitted position kind. |
| Get, tuple and natural | With arity j quote (a(t)+a(i)+1,0). WorkCheck, hold, position check, stage, Commit. For i<j read the single field slot i at stage and select its reference. Otherwise stage the admitted none. At position check, reading i is permitted for j=0 or bits(i)>bits(j), required otherwise. No field content is read. |
| Get, other contributing pair | Quote (a(t)+a(i)+1,0), WorkCheck, hold, stage the admitted none, Commit. This includes a tuple with a nonnatural position. No position check or backing read. |
| Length, tuple or bytes | Use [length](BYTE-LENGTH.md) with arity or octet count respectively. |
| Length, other contributing operand | Quote (a(t)+1,0), WorkCheck, hold, stage the admitted none, Commit. No backing read. |
| Concat, two obtained operands with contributions | Use [concat](CONCAT.md). |

These rows apply to the kinds actually obtained after operand evaluation. The spelling of the occurrence alone does not choose its row. On a WorkCheck or PairCheck refusal in the table, stop at that check.
