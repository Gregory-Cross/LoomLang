# First match and unmatched call · fixed trial inputs

Each row gives a fresh start. Use the tables and rows in order, with ordinary and then linked-exact on separate identical starts. IDs label inputs. Derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor b4-pair with the case-formation price row enabled. Use the applicable paired candidate prices and the ordinary-call rule in the [trial dependencies](CASES-MATCH.md#match-dependencies). At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption. (L41, L22)

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences, binders and declarations are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices and the program's declaration descriptors. No program here has a membership guard or a condition test, and no value here is of a use-once sort.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is the read of the root let's binder, the entry definition's last expression; the let's initializer is a call. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- The ordinary projection contains exactly one of the returned-value, failure and visible primary allowance stop slots. The failure slot contains its payload and what it held. The stop slot contains the visible primary allowance axis. Public actions and later-readable state are also projected and are empty at this export. Render values by full content. Write a natural in decimal, a tuple as ⟨its fields in order⟩, and a case as choice.number(payload). Render the fields and payload recursively. Write an empty tuple as ⟨⟩. The logical failure payload names the failing definition and the retained arguments in parameter order. Its encoding is open. A stop or failure is visible through propagation. (L24, L25, L26, L27, L28, L35, L36)
- Linked-exact projects ordinary plus the selected event's paired debit, and the available pair after the selected event's commit or, when the selected event is not committed, at the run's end after any stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

The proposed convention below gives the logical fragments of private evidence for the events it names. Implementations may encode them differently. Quote the event when its prerequisite evaluations have produced their values. A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or call entry, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Ordinary call | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

A refused event retains the pre-attempt balances and the original site and visit. A refusal before a hold has no release. On the paid branch the constant construction test is part of affordability and Commit records settlement. Pure steps append no request, trail item or holding. Preserve earlier commits. Use the [let rule](CASES-MATCH.md#match-let) for the lexical binding and the [call rule](CASES-MATCH.md#match-call) for argument order and the call quote. Use [MATCH.md](MATCH.md) and [UNMATCHED.md](UNMATCHED.md) for the position and fragments of matching and failure. Returning an obtained value and propagating a failure or cut add no separate fragment. Pre-entry checks precede the event sequence. Physical instrumentation, including interning evidence, is private. (L07, L42, L14, L18, L19, L20, L21)

## Complete lookup maps

Each row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Reusing an ID in another start makes no cross-start identity assertion. A tuple's fields and a case's payload name pool references; a case value carries its choice's name and count, its case number and its payload.

| Pool reference | Kind | Exact content | Validated metadata |
|---|---|---|---|
| v0 | natural | 2 | width 2 |
| v1 | natural | 5 | width 3 |
| v2 | tuple | ⟨⟩ | arity 0 |
| v3 | case | ch0.1(v0) | choice ch0 with count 2 |
| v4 | case | ch1.1(v0) | choice ch1 with count 2 |
| v5 | case | ch0.0(v2) | choice ch0 with count 2 |
| v6 | case | option.0(v2) | choice option with count 2 |
| v7 | case | ch1.0(v1) | choice ch1 with count 2 |
| v8 | case | ch0.1(v7) | choice ch0 with count 2 |
| v9 | case | ch0.1(v4) | choice ch0 with count 2 |
| v10 | case | ch0.1(v3) | choice ch0 with count 2 |
| v11 | case | option.1(v0) | choice option with count 2 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v3"} |
| A02 | {} |
| A03 | {"h0":"v5"} |
| A04 | {"h0":"v8"} |
| A05 | {"h0":"v9"} |
| A06 | {"h0":"v0"} |
| A07 | {"h0":"v6"} |
| A08 | {"h0":"v10"} |
| A09 | {"h0":"v11"} |
| A10 | {"h0":"v4"} |

## Choices

Every program has the built-in choices below. A program's own declarations are given with it, in written order, as (name, count) pairs; each declaration sequence is complete for its program.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A let names its initializer site and then its body site; its binder is identified by its definition and its own node site and is in scope only in its body. A call node names its target definition and its argument sites in written order.

The entry d0 is a plain definition with a root. Every other definition is defined by rules: its parameters in order, and its rules in written order, each with its patterns as written and a body site; an admitted rule has one pattern per parameter position. A pattern is a variable, `["var", x]`, or a constructor pattern, `["con", choice, case number, subpatterns]`, where the subpatterns are written in order. A constructor pattern with no subpattern names a constructor that holds nothing; one with one subpattern names a constructor of one field, and the subpattern stands for the value the case holds. The variable x of the rule at position i (from zero, in written order) of definition d is identified as d.ri.x and is in scope only in that rule's body. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Declarations | Entry | Definition | Parameters | Root or rules | Site map |
|---|---|---|---|---|---|---|
| P01 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P01 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | `{"n0":["literal","v0"],"n1":["literal","v1"]}` |
| P02 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P02 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",1,[["con","ch1",0,[["var","x0"]]]]]],"body":"n0"},{"patterns":[["con","ch0",1,[["var","x0"]]]],"body":"n1"},{"patterns":[["var","x0"]],"body":"n2"}]` | `{"n0":["local","d1.r0.x0"],"n1":["local","d1.r1.x0"],"n2":["local","d1.r2.x0"]}` |
| P03 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["literal","v4"]}` |
| P03 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0, p1 | `[{"patterns":[["con","ch0",1,[["var","x0"]]],["con","ch1",1,[["var","x1"]]]],"body":"n0"},{"patterns":[["con","ch0",1,[["var","x0"]]],["var","x1"]],"body":"n1"},{"patterns":[["var","x0"],["var","x1"]],"body":"n2"}]` | `{"n0":["local","d1.r0.x0"],"n1":["local","d1.r1.x1"],"n2":["literal","v1"]}` |
| P04 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["literal","v7"]}` |
| P04 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0, p1 | `[{"patterns":[["con","ch0",1,[["var","x0"]]],["con","ch1",1,[["var","x1"]]]],"body":"n0"},{"patterns":[["con","ch0",1,[["var","x0"]]],["var","x1"]],"body":"n1"},{"patterns":[["var","x0"],["var","x1"]],"body":"n2"}]` | `{"n0":["local","d1.r0.x0"],"n1":["local","d1.r1.x1"],"n2":["literal","v1"]}` |
| P05 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P05 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"}]` | `{"n0":["literal","v0"]}` |
| P06 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["literal","v1"]}` |
| P06 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0, p1 | `[{"patterns":[["con","ch0",0,[]],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d1.r0.x1"]}` |
| P07 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P07 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",1,[["con","ch1",0,[["var","x0"]]]]]],"body":"n0"}]` | `{"n0":["local","d1.r0.x0"]}` |
| P08 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P08 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","option",0,[]]],"body":"n0"},{"patterns":[["con","option",1,[["var","x0"]]]],"body":"n1"}]` | `{"n0":["literal","v1"],"n1":["local","d1.r1.x0"]}` |
| P09 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d2",["n3","n4"]],"n3":["call","d1",["n5"]],"n5":["local","d0.p0"],"n4":["literal","v1"]}` |
| P09 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"}]` | `{"n0":["literal","v0"]}` |
| P09 | `[["ch0",2],["ch1",2]]` | d0 | d2 | p0, p1 | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d2.r0.x1"]}` |
| P10 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d2",["n4","n3"]],"n4":["literal","v1"],"n3":["call","d1",["n5"]],"n5":["local","d0.p0"]}` |
| P10 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",0,[]]],"body":"n0"}]` | `{"n0":["literal","v0"]}` |
| P10 | `[["ch0",2],["ch1",2]]` | d0 | d2 | p0, p1 | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P11 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P11 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",1,[["var","x0"]]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n2"}]` | `{"n0":["call","d1",["n1"]],"n1":["local","d1.r0.x0"],"n2":["local","d1.r1.x0"]}` |
| P12 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P12 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["var","x0"]],"body":"n0"}]` | `{"n0":["call","d2",["n1"]],"n1":["local","d1.r0.x0"]}` |
| P12 | `[["ch0",2],["ch1",2]]` | d0 | d2 | p0 | `[{"patterns":[["con","ch1",1,[["var","x0"]]]],"body":"n0"}]` | `{"n0":["local","d2.r0.x0"]}` |
| P13 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P13 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[]` | `{}` |
| P14 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["literal","v1"]}` |
| P14 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0, p1 | `[{"patterns":[["var","x0"],["var","x0"]],"body":"n0"}]` | `{"n0":["local","d1.r0.x0"]}` |
| P15 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P15 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch2",0,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | `{"n0":["literal","v0"],"n1":["local","d1.r1.x0"]}` |
| P16 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P16 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["con","ch0",2,[]]],"body":"n0"},{"patterns":[["var","x0"]],"body":"n1"}]` | `{"n0":["literal","v0"],"n1":["local","d1.r1.x0"]}` |
| P17 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}` |
| P17 | `[["ch0",2],["ch1",2]]` | d0 | d1 | p0 | `[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}]` | `{"n0":["local","d1.r0.x0"]}` |

## Starts 1

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G08 | P04 | h0 | A01 | `{"W":6,"C":0}` |
| G01 | P01 | h0 | A03 | `{"W":5,"C":0}` |
| G02 | P01 | h0 | A01 | `{"W":5,"C":0}` |
| G03 | P02 | h0 | A04 | `{"W":5,"C":0}` |
| G04 | P02 | h0 | A05 | `{"W":5,"C":0}` |
| G05 | P02 | h0 | A03 | `{"W":5,"C":0}` |
| G06 | P02 | h0 | A06 | `{"W":5,"C":0}` |
| G07 | P03 | h0 | A01 | `{"W":6,"C":0}` |
| G09 | P03 | h0 | A03 | `{"W":6,"C":0}` |
| G10 | P08 | h0 | A07 | `{"W":5,"C":0}` |
| G11 | P08 | h0 | A09 | `{"W":5,"C":0}` |

## Starts 2

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G12 | P05 | h0 | A01 | `{"W":5,"C":0}` |
| G13 | P05 | h0 | A03 | `{"W":5,"C":0}` |
| G14 | P06 | h0 | A01 | `{"W":6,"C":0}` |
| G15 | P06 | h0 | A03 | `{"W":6,"C":0}` |
| G16 | P07 | h0 | A05 | `{"W":5,"C":0}` |
| G17 | P07 | h0 | A04 | `{"W":5,"C":0}` |
| G18 | P08 | h0 | A03 | `{"W":5,"C":0}` |
| G19 | P05 | h0 | A06 | `{"W":5,"C":0}` |
| G20 | P12 | h0 | A01 | `{"W":7,"C":0}` |
| G21 | P12 | h0 | A10 | `{"W":7,"C":0}` |

## Starts 3

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G22 | P09 | h0 | A03 | `{"W":8,"C":0}` |
| G23 | P09 | h0 | A01 | `{"W":8,"C":0}` |
| G24 | P10 | h0 | A03 | `{"W":8,"C":0}` |
| G25 | P10 | h0 | A01 | `{"W":8,"C":0}` |
| G26 | P11 | h0 | A08 | `{"W":9,"C":0}` |
| G27 | P11 | h0 | A05 | `{"W":7,"C":0}` |

## Starts 4

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G28 | P05 | h0 | A01 | `{"W":2,"C":0}` |
| G29 | P05 | h0 | A01 | `{"W":1,"C":0}` |
| G30 | P05 | h0 | A03 | `{"W":2,"C":0}` |
| G31 | P02 | h0 | A03 | `{"W":4,"C":0}` |
| G32 | P03 | h0 | A03 | `{"W":5,"C":0}` |
| G33 | P11 | h0 | A08 | `{"W":5,"C":0}` |
| G34 | P09 | h0 | A01 | `{"W":1,"C":0}` |
| G35 | P10 | h0 | A01 | `{"W":2,"C":0}` |
| G36 | P12 | h0 | A01 | `{"W":4,"C":0}` |

## Starts 5

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G37 | P13 | h0 | A01 | `{"W":5,"C":0}` |
| G38 | P14 | h0 | A01 | `{"W":6,"C":0}` |
| G39 | P15 | h0 | A03 | `{"W":5,"C":0}` |
| G40 | P16 | h0 | A03 | `{"W":5,"C":0}` |
| G41 | P17 | h0 | A01 | `{"W":5,"C":0}` |
| G42 | P05 | h0 | A02 | `{"W":5,"C":0}` |
| G43 | P05 | h0 | A01 | `{"W":5}` |

<a id="match-dependencies"></a>

## Trial dependencies

**SOURCE / PROPOSED.** A *reference relation* gives allowed steps with their starts and ends. At fixed start, grant, schedule and observer, each purchased record of an actual execution must belong to the reference relation's projected records. This is the inclusion obligation. Evidence that a private event actually reached its claimed phase is a separate obligation. L-number labels identify the clauses they accompany. (L38, L39, L23)

| Rule or premise | Standing | Local rule |
|---|---|---|
| Guard and test premises, written argument order and whole-vector first match | Governing equations and decided first match | [MATCH.md](MATCH.md) |
| Top entry, literal read and local read at (1,0) | Candidate paired reference rows. Case inputs, pooled case literals and pattern-binder reads are proposed extensions. | [Entry](CASES-MATCH.md#match-entry), [Literal read](CASES-MATCH.md#match-literal), [Local read](CASES-MATCH.md#match-local) |
| Ordinary positive-arity work rate and earlier paid witnesses | Owner decision. Zero construction for reference bindings is the paired trial instance. | [Ordinary call](CASES-MATCH.md#match-call) |
| Let binding and forwarding | Decided sequencing with a proposed paired record | [Let](CASES-MATCH.md#match-let) |
| Unmatched-call payment before selection and zero construction for its report | Owner decisions. Structural trying, binding and propagation are the trial's proposed transitions. | [MATCH.md](MATCH.md), [UNMATCHED.md](UNMATCHED.md) |
| Case identity, payload convention and head checks | Name uniqueness and the built-in none are decided. The single held value convention and its use in head admission are proposed. | [MATCH.md](MATCH.md) |
| Program, pool, maps, grants, schedule and two observations | Fixed trial inputs and purchase contract | [Case inputs](CASES-MATCH.md) |

**PROPOSED · Scope.** A constructor pattern inspects an obtained case reference under the match rule. The trial provides no case or tuple formation price, separate case analysis or matching fee as part of that inspection. The report's payload encoding and physical capacity stay open. An event with a missing required price needs a tariff decision. (L07, L40, L08, L36)

## Rules used by these inputs

<a id="match-entry"></a>

### Admission, configuration and top entry

**SOURCE / PROPOSED.** A *start* fixes a program, offered handle, complete admission map, export, grant, schedule and observer. A *site* is a written event position. A *visit* numbers reaches of that site within the run from 1. A *witness* records evidence of a reached event. The *starting pool* holds the immutable value nodes supplied before execution. (L43, L44, L23)

#### Before execution

**SOURCE / PROPOSED.** Resolve the export's required limits outside execution. Zero is valid on either axis, decided. An absent required limit gives a configuration refusal at export b. Admit the resolved program, checking its rules as in [MATCH.md](MATCH.md), and admit each offered input only through its entry in the complete map. An absent offered handle gives an admission refusal for that handle and map. The map gives the admitted value reference and validated metadata. The trial treats this handle admission as proposed and supplies no ordering between simultaneous pre-entry faults. (L43, L44)

Report the program, separate locus, cause and pre-entry phase of a configuration or admission refusal under the [pre-entry record convention](MATCH.md#admission-of-rule-definitions). It supplies no reached event, paid witness, debit, allowance cut or bought projection. A complete resolved program and its pooled references enter evaluation only after those checks. (L44, L23)

#### P-Top

**PROPOSED.** After admission, reach the entry at d0.entry, visit 1, in the initial activation. Quote the candidate pair (1,0). Affordability is componentwise. The quote depends on the row and balances and reads no payload, header or body node. Use the entry sequence in [MATCH.md](MATCH.md). If W = 0, report work at the entry site with the balances unchanged. If W ≥ 1, hold the pair, stage the unary parameter's binding to the admitted reference, and commit the debit, binding and record. Evaluate the entry's root with the remainder (W−1,C). Body entry adds no second debit. The body's return, failure or stop propagates with its own record and the paid entry remains in the prefix. Case-valued input is the proposed extension of the entry rule. (L16, L45, L18, L44, L20, L21, L22, L46)

<a id="match-literal"></a>

### Pooled literal read

**PROPOSED · P-Val.** A *literal read* is a reach of a written literal occurrence. Admission resolves the occurrence to its value reference in the starting pool. Equal content is interned, decided. Preparing the pool and any literal checks are outside the execution grant. A literal read in the run is a separate event on each reach. Use the given pool, including the trial extension to pooled case literals. (L47, L06, L07, L48, L44, L49, L50)

The reached occurrence quotes the candidate pair (1,0) without a digit, header or payload read. Use the literal sequence in [MATCH.md](MATCH.md). If W = 0, stop for work at that occurrence and visit with the balances and earlier prefix intact. If W ≥ 1, hold the pair, stage the resolved pooled reference and commit it with the debit and mandatory record. Settle to (W−1,C). The read selects a reference and constructs nothing. Record its definition, literal occurrence and visit, current activation and actual pooled reference. (L16, L48, L17, L18, L19, L49, L21, L22, L46)

<a id="match-local"></a>

### Resolved local read

**SOURCE / PROPOSED · P-Var.** An *environment* is a map from resolved binders in one activation to obtained references. A *local read* is a reach of a written occurrence that selects its target by resolved binder identity. Entry or call can supply a parameter binding. A let supplies its lexical binding and a selected rule supplies its pattern bindings. The earlier parameter and let-binder rule carries into this trial. Pattern-binder reads are a proposed extension. Use the frame and scope named by the resolved occurrence. (L51, L07, L48, L42, L49)

The reached occurrence quotes the candidate pair (1,0) without a digit, header or payload read. Use the local sequence in [MATCH.md](MATCH.md). If W = 0, stop for work at its site and visit with the balances and paid prefix unchanged. If W ≥ 1, hold the pair, stage the bound reference and commit it together with the debit and mandatory record. Settle to (W−1,C). This selects an existing reference. Record the definition, occurrence, visit and activation, along with the resolved binder, the binding's origin and its bound reference. Every reached written read is separate from the event or structural step that supplied its binding. (L16, L07, L48, L17, L18, L19, L49, L21, L22, L46)

<a id="match-call"></a>

### Ordinary call on obtained arguments

**SOURCE.** An *activation* is one invocation with its own map of resolved bindings. At a call, the caller's activation evaluates arguments in written order. Each ordinary unmarked call keeps its declared arity and target identity. Each successful argument contributes an obtained reference, its witness, and the state and allowances then available. A stop or failure in an argument propagates with its original site, visit, cause and paid prefix. In that branch the rest of the arguments and the enclosing call quote are unreached. (L01, L04, L07, L45, L13, L14, L52)

#### Price and transfer

**SOURCE / PROPOSED.** The owner chose one work unit at arity at least two and retained the one-unit unary rate. The reference-binding trial pairs that rate for ordinary positive arity with zero construction. After all arguments return, Quote at the caller's call occurrence and visit with the ordered references, earlier witnesses and available pair. Affordability of (1,0) is componentwise. Before payment, refusal for work preserves the earlier commits and both balances. It supplies no hold, debit, staged binding or callee activation. (L16, L45, L18, L19, L20, L21, L22, L53)

At an affordable quote, hold (1,0) and reserve the required space privately. Stage one binding per ordered formal parameter from its corresponding argument. Preserve positions for aliased references. Commit publishes the pair debit, bindings and mandatory record together, creating the fresh callee activation and transferring control. The same debit pays for entry to that activation. At a rule-defined callee, [MATCH.md](MATCH.md) governs selection after Commit. The caller's pending continuation and its bindings stay distinct. Forward a returned body reference or propagate its original failure or stop. Forwarding adds no event. A recursive call uses a fresh activation and the next visit to its written site. (L07, L45, L13, L14, L18, L52, L21, L22)

#### Earlier paid witnesses

**SOURCE.** In one run, index each reached written call quote by caller definition, site and visit. Assign each obtained argument position an event from that argument's evaluation that committed earlier in the same run. The assignment is injective over all these quote-position pairs, including distinct visits, activations, nested calls and a final refused call. Check each assignment against the other positions and all prior reached quotes in this run. An enclosing call whose argument cuts or fails makes no assignment of its own. The owner exempted implicit guard tests that reuse those already paid values from this written-call check. The supplied programs have no guard. (L53)

**INFERENCE / PROPOSED.** A returned literal or local contributes that occurrence's Commit. A returned nested call contributes the Commit at its own caller-site occurrence and visit. A returned let contributes the designated witness of its body result. These are assignment rules for obtained arguments, with reference identity kept separately from witness identity. Preserve each ordered assignment in the Quote evidence and check its actual origin and earlier paid phase. The prepayment association has no separate debit or public field. The constant quote needs no value content, and a physical access, when present, needs evidence at its own phase. (L54, L19, L55, L53)

<a id="match-let"></a>

### Lexical let

**SOURCE · P-Let.** A *binder* identifies the local name introduced by a resolved occurrence. A let evaluates its initializer, binds that obtained value in the same activation and evaluates the body with that binding and the balances the initializer left. The lexical sequencing rule is decided. (L56, L42, L57)

**PROPOSED.** An initializer stop or failure propagates unchanged with its prior fragments. It produces neither a binding nor a reached body. On initializer return, extend the current environment with the resolved let binder mapped to the obtained reference. Use the initializer's witness as the binding's source. Evaluate the body under that extension, with the initializer's state and remainder. The lexical binding ends with the body scope. A body return or terminal propagation carries the body's state and balances. Each reached body local read selects the bound reference at its own written occurrence. The initializer runs even when its binder is unused. (L07, L42, L14, L18, L58)

**INFERENCE / PROPOSED.** The reached fragments concatenate in initializer-then-body order. Binding, forwarding and lexical exit neither construct a node nor make a priced event or fragment. A returned let used as an argument contributes its body's designated witness under [Ordinary call](CASES-MATCH.md#match-call). A reached binding has no paid event of its own. A let that propagates a stop appends no release. General record layout and inlining remain open. (L42, L14, L18, L19, L59)
