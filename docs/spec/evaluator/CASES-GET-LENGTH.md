# Tuple get and length · fixed trial inputs

Each table gives fresh starts. Use the tables and rows in order, with ordinary and then linked-exact observation on separate identical starts. IDs label inputs. Derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor b11-pair. Apply the prices in [Operand rules](CASES-GET-LENGTH.md#operand-rules), [GET.md](GET.md) and [LENGTH.md](LENGTH.md), with the case-formation row enabled. At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Definitions are unmarked. Optional reuse is off. All handles, definitions, occurrences and declarations are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices, the built-in none and the program's declaration descriptors.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is the entry definition's root, a get or a length. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- Ordinary projects the returned value in the result slot, written as its full content in value notation, or the visible primary allowance axis in the stop slot. A tuple is written ⟨…⟩ and a case name.j(payload); the built-in none is option.0(⟨⟩). Ordinary also projects public actions and later-readable state, both empty at this export. A stop carries its axis even when an enclosing expression propagates it.
- Linked-exact projects ordinary plus the selected event's paired debit and the available pair after its commit or after run-stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

A reached selected event records accesses at their actual phases and the source of any returned reference. Bind each access to the operand and phase where it occurred. The rules for recording accesses are in [GET.md](GET.md) and [LENGTH.md](LENGTH.md). These records belong to private evidence.

The convention below lists logical fragments of private evidence for the listed event kinds. Implementations may encode them differently. Derive the phases and fragments of get, length and add. Quote an event when its prerequisite evaluations have produced their values. A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or constructed value, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |
| Tuple formation | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |
| Case formation | Quote → PairCheck | Quote → PairCheck → hold → stage case header and payload slot → Commit |

A refusal check ends the refusal branch. Retain the pre-attempt balances and the original site/visit. A refusal before a hold has no release fragment. On the paid branch of an entry or read the constant construction test is included in affordability, and settlement is recorded with Commit. Pure steps here append no semantic request, trail item or holding. Preserve earlier commits. A primitive's operands, a tuple's fields and a case's payload are evaluated in written order before the event is quoted; their fragments come first. A forward of an obtained value, or propagation of a return or cut, adds no separate event fragment. Pre-entry checks precede the event sequence. Further physical instrumentation, including interning, is private.

## Complete lookup maps

Each row offers its handles in order. The chosen A0 map resolves handles to starting-pool references. Each map below is complete. Reusing an ID in another start makes no cross-start identity assertion.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 2 | 2 |
| v3 | natural | 3 | 2 |
| v4 | natural | 5 | 3 |
| v5 | natural | 6 | 3 |
| v6 | natural | 18446744073709551618 | 65 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v0"} |
| A02 | {"h0":"v1"} |
| A03 | {"h0":"v2"} |
| A04 | {"h0":"v3"} |
| A05 | {"h0":"v6"} |
| A06 | {} |

## Choices

Every program has the built-in choices below. A program's own declarations are given with it; each declaration map is complete for its program. A choice is identified by its name and count together. The built-in none is case 0 of option, holding the empty tuple.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A tuple node names its ordered field sites; an empty field sequence forms the empty tuple. A case node names a choice, a case number and its payload site. An add node names its two operand sites in written order. A get node names the site of the value it reads and then the site of the position. A length node names the site of the value it measures. Each site except the root is a child of exactly one site, once. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Declarations | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|---|
| P01 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n7"],"n1":["tuple",["n2","n3","n4"]],"n2":["literal","v4"],"n3":["literal","v5"],"n4":["add","n5","n6"],"n5":["tuple",[]],"n6":["literal","v0"],"n7":["local","d0.p0"]}` |
| P02 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n6"],"n1":["tuple",["n2","n3","n4"]],"n2":["literal","v4"],"n3":["literal","v5"],"n4":["case","option",0,"n5"],"n5":["tuple",[]],"n6":["local","d0.p0"]}` |
| P03 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n4"],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["local","d0.p0"],"n4":["literal","v0"]}` |
| P04 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n4"],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["local","d0.p0"],"n4":["literal","v1"]}` |
| P05 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n6"],"n1":["tuple",["n2","n5"]],"n2":["tuple",["n3","n4"]],"n3":["local","d0.p0"],"n4":["local","d0.p0"],"n5":["local","d0.p0"],"n6":["literal","v0"]}` |
| P06 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n2"],"n1":["local","d0.p0"],"n2":["literal","v0"]}` |
| P07 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["get","n1","n3"],"n1":["tuple",["n2"]],"n2":["local","d0.p0"],"n3":["tuple",[]]}` |
| P08 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["tuple",[]]}` |
| P09 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["tuple",["n2","n3"]],"n2":["local","d0.p0"],"n3":["local","d0.p0"]}` |
| P10 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["tuple",["n2","n5"]],"n2":["tuple",["n3","n4"]],"n3":["local","d0.p0"],"n4":["local","d0.p0"],"n5":["local","d0.p0"]}` |
| P11 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["tuple",["n2","n3","n4"]],"n2":["literal","v4"],"n3":["literal","v5"],"n4":["add","n5","n6"],"n5":["tuple",[]],"n6":["literal","v0"]}` |
| P12 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["local","d0.p0"]}` |
| P13 | `{}` | d0 | d0 | p0 | n0 | `{"n0":["length","n1"],"n1":["add","n2","n3"],"n2":["tuple",[]],"n3":["literal","v0"]}` |

## Get

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P01 | h0 | A03 | `{"W":40,"C":5}` |
| G02 | P01 | h0 | A04 | `{"W":40,"C":5}` |
| G03 | P01 | h0 | A01 | `{"W":40,"C":5}` |
| G04 | P01 | h0 | A02 | `{"W":40,"C":5}` |
| G05 | P01 | h0 | A05 | `{"W":200,"C":5}` |
| G06 | P01 | h0 | A04 | `{"W":18,"C":5}` |
| G07 | P01 | h0 | A04 | `{"W":19,"C":5}` |
| G08 | P01 | h0 | A03 | `{"W":20,"C":5}` |
| G09 | P01 | h0 | A04 | `{"W":20,"C":5}` |
| G10 | P01 | h0 | A03 | `{"W":21,"C":5}` |
| G11 | P01 | h0 | A04 | `{"W":21,"C":5}` |
| G12 | P01 | h0 | A03 | `{"W":22,"C":5}` |
| G13 | P01 | h0 | A04 | `{"W":22,"C":5}` |
| G14 | P01 | h0 | A03 | `{"W":23,"C":5}` |
| G15 | P01 | h0 | A04 | `{"W":23,"C":5}` |
| G16 | P01 | h0 | A03 | `{"W":24,"C":5}` |
| G17 | P01 | h0 | A04 | `{"W":24,"C":5}` |
| G18 | P01 | h0 | A03 | `{"W":40,"C":4}` |
| G19 | P01 | h0 | A06 | `{"W":40,"C":5}` |
| G20 | P01 | h0 | A04 | `{"C":5}` |
| G21 | P02 | h0 | A03 | `{"W":40,"C":7}` |
| G22 | P03 | h0 | A03 | `{"W":20,"C":3}` |
| G23 | P04 | h0 | A03 | `{"W":20,"C":3}` |
| G24 | P05 | h0 | A03 | `{"W":30,"C":6}` |
| G25 | P06 | h0 | A03 | `{"W":10,"C":0}` |
| G26 | P06 | h0 | A03 | `{"W":6,"C":0}` |
| G27 | P06 | h0 | A03 | `{"W":7,"C":0}` |
| G28 | P07 | h0 | A03 | `{"W":20,"C":3}` |

## Length

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G29 | P08 | h0 | A03 | `{"W":10,"C":1}` |
| G30 | P08 | h0 | A03 | `{"W":10,"C":2}` |
| G31 | P09 | h0 | A03 | `{"W":20,"C":5}` |
| G32 | P09 | h0 | A03 | `{"W":20,"C":4}` |
| G33 | P09 | h0 | A03 | `{"W":20,"C":3}` |
| G34 | P09 | h0 | A03 | `{"W":10,"C":5}` |
| G35 | P09 | h0 | A03 | `{"W":11,"C":5}` |
| G36 | P09 | h0 | A03 | `{"W":12,"C":5}` |
| G37 | P09 | h0 | A03 | `{"W":13,"C":5}` |
| G38 | P09 | h0 | A03 | `{"W":14,"C":5}` |
| G39 | P10 | h0 | A03 | `{"W":30,"C":8}` |
| G40 | P11 | h0 | A03 | `{"W":40,"C":8}` |
| G41 | P12 | h0 | A03 | `{"W":10,"C":0}` |
| G42 | P12 | h0 | A03 | `{"W":2,"C":0}` |
| G43 | P12 | h0 | A03 | `{"W":4,"C":0}` |
| G44 | P12 | h0 | A03 | `{"W":5,"C":0}` |
| G45 | P13 | h0 | A03 | `{"W":20,"C":1}` |
| G46 | P13 | h0 | A03 | `{"W":20,"C":2}` |

<a id="operand-rules"></a>

## Rules used to evaluate operands

**SOURCE / PROPOSED · Evidence.** A start fixes the admitted state, balances and preceding prefix. An observer selects the purchased fields. The reference evaluator is a relation giving possible steps and records. For a fixed descriptor and its rows, admitted identities, header bindings, grant, account, prefix, site, visit, actual phase, schedule and observer, each actual projected record must belong to the reference records at the same indices. The relation and its adequacy are separate obligations. The converse inclusion and general adequacy remain open. Establish that an event actually reached its recorded phase before projecting it. (L38, L39, L40, L41, L44, L45, L46)

| Operation | Applicable rule |
|---|---|
| Admitting the start and entering the unary definition | [Entry](CASES-GET-LENGTH.md#selector-entry) |
| Reading an admitted natural literal | [Literal read](CASES-GET-LENGTH.md#selector-literal) |
| Reading the resolved parameter | [Local read](CASES-GET-LENGTH.md#selector-local) |
| Forming a tuple of obtained fields | [Tuple formation](CASES-GET-LENGTH.md#selector-tuple) |
| Resolving a choice and forming a case | [Case formation](CASES-GET-LENGTH.md#selector-case) |
| Selecting a tuple field | [GET.md](GET.md) |
| Measuring tuple arity | [LENGTH.md](LENGTH.md) |

**SOURCE / PROPOSED · Add on a wrong kind.** For add with a tuple and a natural, evaluate the two operands in written order. Each returns its reference and remaining pair. A cut propagates with its original witness and paid prefix. When both operands are obtained, the wrong-kind result is the built-in none (decided). The paired trial imports the edge quote q = (a(left)+a(right)+1, 0). A natural contributes its validated binary width, including width one for zero. A tuple contributes one. The quote reads the kinds and needed width metadata. It consumes no operand payload. (L09, L14, L18, L26, L43, L59)

**PROPOSED · Add fragments.** WorkCheck compares the work component with W. Construction is zero. On refusal the fragments are Quote → WorkCheck, the work deficit is q.work−W, the construction deficit is zero and the pre-attempt balances stand. On payment the fragments are Quote → WorkCheck → hold → stage the admitted none’s reference → Commit. Commit publishes the reference, the debit and the record. Apply the record and settlement conventions in [Case inputs](CASES-GET-LENGTH.md). (L42, L59)

**SOURCE / PROPOSED · Public and private evidence.** Apply the ordinary and linked-exact purchases specified in [Case inputs](CASES-GET-LENGTH.md). Both require actual-to-reference inclusion for the individual operation. Logical selection, physical sharing and a build’s backing reads have distinct evidence. The general access rules for get and length apply at the phase reached. (L32, L39, L41, L44, L45, L46)

## Operand transitions

<a id="selector-entry"></a>

### Top entry

**PROPOSED · Candidate paired row.** A site identifies a program occurrence. A visit counts reaches of that site within the run from one. A price is a pair of exact work units and construction cells. Top entry applies to an admitted, unmarked unary definition, an admitted natural input and the single serial scope at export b. Its first event is the definition’s entry at visit 1. For a price q and effective balances k, affordability means q ≤ k componentwise. (L47)

**PROPOSED · Before entry.** Resolve the export’s required limits and admit the program and input handle under the complete map. Bind the input to its immutable reference and validated metadata, each program literal to its pooled node, and each local occurrence to its resolved parameter. Intern admitted naturals by content. An absent required limit, an invalid selection or an unresolvable profile produces a configuration report. An inadmissible input or program produces an admission report. A zero grant is valid. A pre-entry refusal produces its report without an event, debit, allowance cut, return or event projection. There is no specified priority between simultaneous pre-entry faults. (L48)

**PROPOSED · Transition.** Quote q = (1,0), inspecting no node, kind, width or payload. At W = 0 the entry ends at WorkCheck with deficits (1,0). It takes no hold and does not enter the body. At W ≥ 1, hold q, stage the binding of the parameter to the admitted input reference, and commit the binding, debit and mandatory record together. Continue in the body with (W−1,C). The body’s result and remainder are the run’s. A cut in the body retains its original site and visit and the earlier entry debit. (L47)

**PROPOSED · Private evidence.** Record the admitted start, descriptors, schedule, observer, limiting scope, activation, definition, site, visit and event kind. Keep the checked binding and references, prior prefix, request, pre-attempt balances, ordered fragments through the reached phase, deficits on refusal, live and released holds, debit, remaining balances, committed account, request/trail prefix and holdings. Capture actual accesses by reference and phase. A recoverable checked reference may represent a field. Entry and the two leaf reads add no semantic request, trail item or holding. With no live hold, grant = committed + remaining. The first unpaid event ends the run with its paid prefix intact. See [Case inputs](CASES-GET-LENGTH.md) for the observations. (L49)

<a id="selector-literal"></a>

### Reading a pooled literal

**SOURCE / PROPOSED.** Admission checks the natural literal and binds its resolved occurrence to a pooled node outside the execution grant. Interning by content is decided. Reaching the written literal during execution is charged. The paired rule is proposed and uses the candidate price q = (1,0). (L50)

**PROPOSED · Transition.** Quote the constant pair at the occurrence and its current visit without inspecting the value, header, width or digits. At W = 0, end at WorkCheck with the pre-attempt balances (0,C), deficits (1,0), no hold or selection, and zero attempted debit. At W ≥ 1, hold q, stage the pooled reference and commit the selection, paired debit and mandatory record. The remainder is (W−1,C). No value is constructed. (L50)

Bind the literal occurrence, visit, kind and pooled reference in the private record. Use the common evidence fields in [Entry](CASES-GET-LENGTH.md#selector-entry) and the fragments and purchases in [Case inputs](CASES-GET-LENGTH.md). (L49, L50)

<a id="selector-local"></a>

### Reading a resolved parameter

**SOURCE / PROPOSED.** The environment maps the bound parameter identity to the input reference supplied at entry. Reaching a written local occurrence reads this binding at its own site and visit. Resolution fixes the binder before execution. Each written read pays its own candidate paired price q = (1,0). (L51)

**PROPOSED · Transition.** Quote the constant pair without inspecting the bound value’s header, width or digits. At W = 0, end at WorkCheck with the pre-attempt balances (0,C), deficits (1,0), no hold or selection, and zero attempted debit. At W ≥ 1, hold q, stage the reference from the resolved binding and commit the selection, paired debit and mandatory record. The remainder is (W−1,C). No value is constructed. (L51)

Bind the local occurrence, visit, kind, resolved parameter and reference supplied by the entry binding. Use the common evidence fields in [Entry](CASES-GET-LENGTH.md#selector-entry) and the fragments and purchases in [Case inputs](CASES-GET-LENGTH.md). (L49, L51)

<a id="selector-tuple"></a>

### Forming a tuple

**SOURCE / PROPOSED · Premises.** A tuple is an ordered product with immutable fields at fixed positions. Its arity j counts the positions. Evaluate the written field occurrences from left to right in the current activation, including repetitions. Each supplies its obtained reference and the remaining pair to the next field. A field cut propagates at its original site and visit with the paid prefix, before the enclosing quote. (L01, L52, L54)

**PROPOSED · Candidate paired price.** For each position use the contribution a(v) of the obtained field. A natural contributes its validated binary width with bits(0)=1. A tuple or a value equal to the built-in none contributes one. Apply the form-admission rule in [Case formation](CASES-GET-LENGTH.md#selector-case). With s the sum of these contributions, counting every position, quote q = (s+j+1, j+1). For an empty field list the sum and arity are both zero. The quote uses the resolved arity and validated size metadata accumulated as the fields are obtained. No payload traversal or preliminary sizing hold is needed. (L09, L52, L57)

**PROPOSED · PairCheck.** Compare work with W first, then construction with C. On refusal keep both deficits max(0,s+j+1−W) and max(0,j+1−C). Work is primary if work is short. Otherwise a short construction allowance is primary. End at PairCheck with the pre-attempt balances, zero attempted debit and no hold, staging or release. (L52, L54)

**PROPOSED · Commit.** Only after both checks pass, take the separate hold and reserve space for private staging and the mandatory record. Stage a header and j slots in position order. Each slot refers to its field node. Commit the exact debit, tuple reference and record together at (W−s−j−1,C−j−1), with no credit outstanding. Each construction pays even when equal content already exists (decided). Repeated references occupy and pay for their separate slots. Physical interning does not generate an additional semantic fragment. (L06, L27, L52, L53)

Record the field sources in order, the contribution sum, arity, prior prefix, actual phases, held pair, staged header and slots as reached, and returned node at Commit. Apply [Entry](CASES-GET-LENGTH.md#selector-entry) for common record fields and [Case inputs](CASES-GET-LENGTH.md) for fragments and projections. Physical backing and access claims require their own evidence. (L53, L54)

<a id="selector-case"></a>

### Forming a case

**SOURCE / PROPOSED · Choice and payload.** The written constructor name.j(e) marks its payload with alternative j of the declared choice. Choice identity consists of name and count. Alternatives count from zero. A program gives a name to a single choice and its declarations have distinct names from each other and the built-ins (decided). A case holds one value, using the empty tuple when there is nothing to hold (proposed). [Case inputs](CASES-GET-LENGTH.md) supplies the built-in choices and program declarations. (L05, L55)

**PROPOSED · Admission.** Resolve every constructor occurrence against its declaration and the built-ins before entry. Check declared identity and 0 ≤ j < count. Check held cases in literals, inputs and starting state recursively at every depth. An invalid constructor yields an admission report identifying the occurrence and failed condition. The run has no reached event or event projection. Priority among simultaneous pre-entry faults is unspecified. (L55)

**PROPOSED · Operand forms.** For the resolved trial fragment, classify each tuple field and case payload using the syntax, resolved declarations and admitted input. Contributions are the validated width of a natural and one for a tuple or the built-in none. Recognize the built-in none from admitted choice identity, alternative and validated empty-tuple metadata. Its contribution is independent of how it was obtained. Any other case in a field or payload position lacks a contribution in this descriptor. Before execution report the missing row with descriptor, enclosing operation and operand occurrence. There is no reached event or projection. A general contribution for other case operands remains open. (L04, L09, L12, L57)

**SOURCE / PROPOSED · Paired formation.** The owner enabled the candidate case-formation price in b4-pair. The b11-pair descriptor imports that enabled row. Evaluate the payload in the current activation. A cut propagates with its site, visit and paid prefix. When the payload supplies v, quote q = (a(v)+2, 2) using validated metadata, with no digit or payload read or size pass. (L56, L58)

**PROPOSED · Settlement.** PairCheck tests work then construction. On refusal record both deficits max(0,a(v)+2−W) and max(0,2−C), with work primary if short. Preserve the pre-attempt balances. The event ends at the check with no hold, stage, debit or release. On affordability take the separate hold and reserve private staging and record capacity. Stage one header carrying the resolved choice and alternative tag and one slot referring to the obtained payload. Commit the pair, constructed case reference and mandatory record at (W−a(v)−2,C−2) with no outstanding hold. Construction pays in full even when content is already held. (L53, L58)

Bind the occurrence, visit, activation, resolved tag, payload origin and actual phases. No declaration name bytes are copied for the already accounted tag. Use [Tuple formation](CASES-GET-LENGTH.md#selector-tuple) for equal content and [Case inputs](CASES-GET-LENGTH.md) for fragments and projections. (L58)
