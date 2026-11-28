# Batch 6 · input grid

Each table gives fresh starts. Use the tables and rows in order, with ordinary and then linked-exact observation on separate identical starts. IDs label inputs. Derive the phase reached and the records applicable at that phase.

## Common start

Build B0, admission state A0, canonical descriptor K0, hash descriptor H0, paired trial descriptor b4-pair. Its prices are the applicable candidate rows in [the analysis rule](ANALYSIS.md) and [the case formation clause](#case-formation), with the case row enabled. At export b a single serial root scope supplies the balances. W and C are required, have no defaults and are supplied only when present in the grant map. Values are exact naturals, tuples and cases. The schedule has no external interruption.

At the start both committed debit and outstanding hold are (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. Calls are unmarked. Optional reuse is off. All handles, definitions, occurrences, binders and declarations are scoped to the start. Admission and the starting pool are outside execution. The starting pool holds the admitted input, the program literals, the built-in choices and the program's declaration descriptors.

## Observer and record contracts

The selected event is d0.n0, visit 1, for every start. It is the read of the root let's binder, the entry definition's last expression; the let's initializer is the case analysis. Visits at a site are numbered from one over the run. Returning the selected event's value entails no further scheduled event.

- Ordinary projects the returned value in the result slot, written as full content using [the value notation below](#value-notation), or the visible primary allowance axis in the stop slot. It also projects public actions and later-readable state, both empty at this export. A stop carries its axis even when an enclosing expression propagates it.
- Linked-exact projects ordinary plus the selected event's paired debit and the available pair after its commit or after run-stop cleanup. For an admitted run with a refused or unreached selection, the selected debit is (0,0). A pre-entry refusal has no event projection. Bind the private event record and the observation separately.

The proposed b4-pair convention below gives the logical fragments of private evidence for the events it names. Implementations may encode them differently. Quote the event when its prerequisite evaluations have produced their values. PairCheck records one fragment. Test work first, then construction using the exact demand from the header. On shortage retain both deficits against the pre-attempt balances. A hold reserves available credit privately. A commit publishes the paired debit, binding, selection or constructed value, and the mandatory record, together.

| Reached event | On refusal | On payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Case formation (composition table only) | Quote → PairCheck | Quote → PairCheck → hold → stage case header and payload slot → Commit |

A refusal check ends the refusal branch. Retain the pre-attempt balances and the original site/visit. A refusal before a hold has no release fragment. On the paid branch of a read or entry, the constant construction test is included in affordability, and settlement is recorded with Commit. Pure steps here append no semantic request, trail item or holding. Preserve earlier commits. A let concatenates initializer and body fragments with a lexical binding between them. A case analysis evaluates its subject first. Use [the analysis rule](ANALYSIS.md) and the [lexical let clause](#lexical-let) for the structural transitions and their private evidence. A forward of an obtained value or propagation of a return or cut adds no separate event fragment. Pre-entry checks precede the event sequence. Further physical instrumentation, including interning, is private.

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
| v7 | case | ch0.1(v0) | choice ch0 with count 3 |
| v8 | case | ch0.2(v0) | choice ch0 with count 2 |
| v9 | case | ch0.1(v10) | choice ch0 with count 2 |
| v10 | case | ch1.0(v1) | choice ch1 with count 2 |
| v11 | case | ch1.3(v0) | choice ch1 with count 2 |
| v12 | case | ch0.1(v11) | choice ch0 with count 2 |
| v13 | case | truth.1(v2) | choice truth with count 2 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | {"h0":"v3"} |
| A02 | {} |
| A03 | {"h0":"v4"} |
| A04 | {"h0":"v5"} |
| A05 | {"h0":"v0"} |
| A06 | {"h0":"v6"} |
| A07 | {"h0":"v7"} |
| A08 | {"h0":"v8"} |
| A09 | {"h0":"v9"} |
| A10 | {"h0":"v12"} |
| A11 | {"h0":"v2"} |
| A12 | {"h0":"v13"} |

## Choices

Every program has the built-in choices below. A program's own declarations are given with it, in written order, as (name, count) pairs; each declaration sequence is complete for its program.

| Built-in choice | Count |
|---|---:|
| order | 3 |
| truth | 2 |
| option | 2 |

## Resolved programs

Each program map and each definition's site map is complete. The top-entry event has site d0.entry, visit 1. Evaluation then starts at the entry definition's root. A local node names its resolved binder and a literal names its pooled reference. A let names its initializer site and then its body site; its binder is identified by its definition and its own node site and is in scope only in its body. A case node, `case`, names a choice, a case number and its payload site. A case analysis node, `case_of`, names its subject site, the choice it names, its branches in written order as (case number, body site) pairs, and its else site or null when else is left out. The binder of the branch at position i (from zero, in written order) of the case analysis at site n is identified as d0.n.bi and is in scope only in that branch's body. Node IDs are local to the definition. Parameter positions are in declaration order.

| Program | Declarations | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|---|
| P01 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[0,"n4"],[1,"n5"]],null],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"]}` |
| P02 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch1",[[0,"n4"],[1,"n5"]],null],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"]}` |
| P03 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],"n5"],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["literal","v1"]}` |
| P04 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],"n5"],"n3":["local","d0.p0"],"n4":["literal","v1"],"n5":["local","d0.p0"]}` |
| P05 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","truth",[[1,"n4"]],"n5"],"n3":["local","d0.p0"],"n4":["literal","v1"],"n5":["literal","v0"]}` |
| P06 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],"n5"],"n3":["local","d0.p0"],"n5":["literal","v0"],"n4":["case_of","n6","ch1",[[0,"n7"]],"n8"],"n6":["local","d0.n2.b0"],"n7":["local","d0.n4.b0"],"n8":["literal","v0"]}` |
| P07 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],"n5"],"n3":["local","d0.p0"],"n5":["literal","v0"],"n4":["case_of","n6","ch1",[[0,"n7"]],"n8"],"n6":["local","d0.n2.b0"],"n7":["local","d0.n2.b0"],"n8":["literal","v0"]}` |
| P08 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch9",[[0,"n4"]],"n5"],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["literal","v0"]}` |
| P09 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"],[2,"n5"]],"n6"],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"],"n6":["literal","v0"]}` |
| P10 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"],[1,"n5"]],"n6"],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["literal","v1"],"n6":["literal","v0"]}` |
| P11 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],null],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"]}` |
| P12 | `[["ch0",2],["ch0",3]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[0,"n4"],[1,"n5"]],null],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"]}` |
| P13 | `[["truth",2],["ch0",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[0,"n4"],[1,"n5"]],null],"n3":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"]}` |
| P14 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[0,"n4"],[1,"n5"]],null],"n3":["local","d0.p0"],"n4":["literal","v8"],"n5":["local","d0.n2.b1"]}` |
| P15 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[1,"n4"]],"n5"],"n3":["case","ch0",1,"n6"],"n6":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["literal","v1"]}` |
| P16 | `[["ch0",2],["ch1",2]]` | d0 | d0 | p0 | n1 | `{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["case_of","n3","ch0",[[0,"n4"],[1,"n5"]],null],"n3":["case","ch1",1,"n6"],"n6":["local","d0.p0"],"n4":["local","d0.n2.b0"],"n5":["local","d0.n2.b1"]}` |

## Choice identity

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":4,"C":0}` |
| G02 | P02 | h0 | A01 | `{"W":4,"C":0}` |
| G03 | P02 | h0 | A03 | `{"W":4,"C":0}` |
| G04 | P01 | h0 | A03 | `{"W":4,"C":0}` |
| G05 | P01 | h0 | A07 | `{"W":4,"C":0}` |
| G06 | P05 | h0 | A06 | `{"W":4,"C":0}` |
| G07 | P05 | h0 | A12 | `{"W":4,"C":0}` |
| G08 | P05 | h0 | A05 | `{"W":4,"C":0}` |
| G09 | P01 | h0 | A11 | `{"W":4,"C":0}` |

## Declarations and values

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G10 | P08 | h0 | A01 | `{"W":4,"C":0}` |
| G11 | P09 | h0 | A01 | `{"W":4,"C":0}` |
| G12 | P10 | h0 | A01 | `{"W":4,"C":0}` |
| G13 | P11 | h0 | A01 | `{"W":4,"C":0}` |
| G14 | P12 | h0 | A01 | `{"W":4,"C":0}` |
| G15 | P13 | h0 | A01 | `{"W":4,"C":0}` |
| G16 | P14 | h0 | A01 | `{"W":4,"C":0}` |
| G17 | P01 | h0 | A08 | `{"W":4,"C":0}` |
| G18 | P01 | h0 | A10 | `{"W":4,"C":0}` |
| G19 | P01 | h0 | A02 | `{"W":4,"C":0}` |
| G20 | P01 | h0 | A01 | `{"C":0}` |

## Branch selection and binding

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G21 | P03 | h0 | A01 | `{"W":4,"C":0}` |
| G22 | P03 | h0 | A04 | `{"W":4,"C":0}` |
| G23 | P04 | h0 | A01 | `{"W":4,"C":0}` |
| G24 | P04 | h0 | A04 | `{"W":4,"C":0}` |
| G25 | P01 | h0 | A04 | `{"W":4,"C":0}` |
| G26 | P06 | h0 | A09 | `{"W":5,"C":0}` |
| G27 | P07 | h0 | A09 | `{"W":5,"C":0}` |
| G28 | P06 | h0 | A01 | `{"W":5,"C":0}` |

## Grant variations

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G29 | P01 | h0 | A01 | `{"W":3,"C":0}` |
| G30 | P01 | h0 | A01 | `{"W":2,"C":0}` |
| G31 | P01 | h0 | A01 | `{"W":1,"C":0}` |
| G32 | P01 | h0 | A01 | `{"W":0,"C":0}` |
| G33 | P02 | h0 | A01 | `{"W":3,"C":0}` |
| G34 | P01 | h0 | A01 | `{"W":4,"C":5}` |

## Composition

| ID | Program | Offered handles in order | A0 map | Supplied grant |
|---|---|---|---|---|
| G35 | P15 | h0 | A05 | `{"W":8,"C":2}` |
| G36 | P15 | h0 | A05 | `{"W":8,"C":1}` |
| G37 | P15 | h0 | A05 | `{"W":7,"C":2}` |
| G38 | P16 | h0 | A05 | `{"W":7,"C":2}` |

<a id="value-notation"></a>

## Value notation

**PROPOSED.** Write a returned natural in decimal, a tuple as ⟨v₁,…,vⱼ⟩ in order (empty ⟨⟩), and a case recursively as name.j(payload). The bare constant may be written none and denotes option.0(⟨⟩). Retain choice name and count in the private identity.

## Composed transitions

**PROPOSED · Leaf events.** Resolve the required grant and admit the program, input and applicable starting data before entry. Enter d0 through its top-entry event and bind its parameter to the admitted input reference at Commit. Each reached literal selects its admitted pooled reference. Each reached local selects the reference of its resolved parameter, let binder or branch binder in scope. Every leaf quotes (1,0), holds only on affordability and commits its staged binding or selection with the debit and record. A refusal keeps the original site, visit and paid prefix. The constant quote inspects no data content. Use the [analysis rule](ANALYSIS.md) for the trial settlement and event fields.

<a id="lexical-let"></a>

### Lexical let

**SOURCE / PROPOSED.** Evaluate the initializer with the incoming balances. If it returns, bind its obtained reference to the resolved let binder in the same activation, then evaluate the body with that remainder. Record the initializer's reference and origin, the activation, the binder and the paid prefix position of the extension. Exit the lexical scope on return or cut. An initializer cut propagates with the original witness and prefix, before any binding or body read. Binding, scope exit, forwarding and propagation add the empty fragment sequence.

<a id="case-formation"></a>

### Case formation

**SOURCE · Standing of the price.** DESIGN gives the case row as a candidate that applies when enabled (R27, under R51, proposed). The owner enabled it in `b4-pair` as a trial price revisable before installation. This page uses that row.

**PROPOSED · Admission.** Resolve each constructor against the program declarations and built-ins before entry. Refuse an undeclared choice or an out-of-range case ordinal. [the choice rule](CHOICE.md) gives the B6 roots, checks for held cases at every depth, and the standing of external descriptors. Admission and configuration precede all reached events. [R52, R53, R04]

**SOURCE.** For naturals use their digit counts, and for an obtained tuple or the built-in none use one (R51). *These are the partial driver's admitted argument forms. Extending the example case row to additional payload forms requires argument contributions for each one.* (R51, proposed). *A missing row rejects the profile for that operation before execution.* (R25, proposed). That pre-entry refusal supplies no reached-event witness.

**INFERENCE.** R54 identifies the built-in none with option.none holding the empty tuple, written `option.0(⟨⟩)` here (R55). R12 gives this immutable content one node. Its contribution is one whether it was selected or explicitly constructed. The admitted choice identity, alternative and validated empty-tuple metadata suffice to recognize it. Any other case, including another choice's alternative zero holding an empty tuple, has no argument contribution in this descriptor. This applies when that case is used as a tuple field or case payload.

**PROPOSED · Operand forms.** For these fixed programs and starts, classify each constructor payload from its resolved source and admitted input metadata before execution. The enabled formation row requires an argument contribution for that form. Refuse a profile whose required row is missing before entry (R25, R51). The ordinary case payload contribution and any broader pre-run classifier remain open.

**SOURCE · Premises.** Evaluate the payload in the current activation; it contributes its obtained reference and the updated pair. A cut in the payload propagates from its original site and visit. [R56, R23, R53]

**PROPOSED · Paired instance of P-Con.** Let the payload deliver v with remaining pair K = (W,C). Its argument contribution a(v) is the validated width of a natural, one for a tuple, and one for the built-in none (above). Quote q = (a(v)+2, 2). PairCheck is one recorded fragment that runs DESIGN's order: first the work test against W; then, with the exact construction size the header gives, the construction test against C; and only when both pass, the hold. No hold is taken before both tests pass. If the work test fails, the event is refused with work as the primary axis; if only the construction test fails, it is refused on construction. On either refusal nothing is held, staged, debited or built, and the record keeps both deficits, max(0, a(v)+2−W) and max(0, 2−C). If both pass, hold q, stage the case header, which refers to the admitted declaration and alternative as one identified tag, and one payload slot referring to v's node, and commit q, the value and the mandatory record together. The returned reference is the node holding `name.j(v)`. The quote reads a(v) from validated size metadata and the size 2 from the header: no digit or payload read and no size pass. [R12, R22, R23, R19, R25, R08, R57, R28, R58, R51, R27, R59, R54]

**PROPOSED · Equal content.** Charge the full formation quote on each occurrence, including when the resulting node is already held. [R12, R20]

**PROPOSED · Resource and origin.** A paid case formation stages one header and one reference slot and reserves the mandatory record privately. The case tag stands for an already accounted identity, so no name bytes are read or copied. Physical backing and clean host-stop qualification need their own evidence. [R08, R28, R58]

**PROPOSED · Private fragments.** On refusal retain pre-attempt balances, both deficits and the earlier committed prefix. No hold, release or debit occurs. On payment reserve the quoted pair, stage the header and payload reference, then commit the pair, value and record together. The remaining pair is (W−a(v)−2, C−2) and the outstanding hold is zero. Commit is the terminal fragment. [R19, R25, R28, R58]
