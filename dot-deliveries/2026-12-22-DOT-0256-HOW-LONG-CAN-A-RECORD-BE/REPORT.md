# 0256 · How long can a record be?

**PARTIAL — a conditional, source-directed capacity theorem for the ordinary compiled E3 subset, with a complete finite desk panel.** The replacement closes the previous missing Compare/Case/analysis printers and decimal conversion. The ordinary runtime line algebra, count theorem, conservative bound, per-form refinement, static tightness example, and 648 healthy model programs are delivered. All 648 model runs and all 3,042 individual modeled lines passed the appropriate bound; 36 exact small local-return refinements agree byte for byte in length. Actual compiled record replay, complete child-wrapper emission qualification, and independent reviewer comparison are not established. The proposed ruled-function/failure rows are distinguished from the current printer, not silently treated as installed. A named child-wrapper assumption is needed; it is permitted by this replacement card.

## 1. Binding and domain

SOURCE. The 42 named public blobs were acquired individually by Git at LoomLang pin `7bae139e15a710fc57c1136afbb8a795c8b267cc`. INPUT_BINDINGS.json binds those repository paths and their checked SHA-256 values, not private routing records. No compiler imports, native execution, fixture runs, or unlisted files were used. The commands and exact hashes of this author's own model artifacts are separately recorded.

SOURCE. E3/EDITION.md:9–15,23–49 distinguishes the a3a-pair and a3b-pair rows, with root bodies, entry, literal/local, call, Add/Sub/Compare, tuple, Case, Get, Length, let and analysis. A written call pays once, not once for the call and once for entry to the callee (26,43,46). There are proposed rules and unmatched effects in a3b-pair. At the pinned actual printer a1_records.c:521–522 explicitly says “Only a program without rules runs yet” and constructs an empty meaning_manifest; a1.h:101–105 has no paid rule-selection op. This is a conditional result for compiled ordinary root-bodied programs, not a bound for a future ruled-function serializer, native qualification, or evidence that all E3 prose has already been implemented.

SOURCE. Ordinary production and development flags differ in the guard selector (machine/calls.py:1323–1325, machine/a1_bundle.py:17–24). In healthy runs the semantic serializer is shared. The selected observer, build name, profile and offered context are data, and their lengths are included. The plant-only A1_OBSERVE/A1_FAIL_KIND forms are not ordinary development printing. For example the observation diagnostic form at a1.h:225–229 is not a semantic event; it is excluded from the ordinary theorem. Neither developer nor production profile implies that every launch is accepted.

SOURCE. machine/a1_bundle.py:6–9 names an additional integration child source that was not among the sealed inputs. **Named assumption ChildMain** (the integration child entry/wrapper; its actual symbol spelling and body are not asserted): for one ordinary admitted/located E3 start, normal stdout semantic records are exactly the dispatch through a1_record, a1_extension, subject_line, a1_project or a1_report. If the child produces further framing/diagnostic lines or repeats a dispatch, its separately supplied upper bound is `B_child`; no claim is made that it vanishes until the wrapper is reviewed. The live channel is separate and bounded below, under the additional assumption that the wrapper invokes live_send at most once. A missing child entry-body bound is not an alleged implementation error. On a nonordinary/unknown tool abort, only the already intended semantic prefix and documented caps are covered; an external interface may supply separate diagnostics. No output-failure or adversarial executions were made.

SOURCE. The normal record source is the pinned a1_records.c with a1_order.h, a1_case.h, a1_analysis.h printers. The runtime's existing default 4,000,000 bytes per event/structure/projection is explicit and provisional (a1_records.c:7–20,561,813–834,893–895; case.h:11 and analysis.h:23). It includes LF on successfully sent lines (716–725; a1_record:689). This is a limit of a tool, **not** the size of a mathematical record or a theorem of successful completion. The normal launcher default stream limit is 8,000,000 bytes (machine/launcher.py:22,51–82,245–249,328–330). The larger-run planning example below does not imply this launcher can accept it, and changes no limit.

## 2. The exact byte algebra and line inventory

INFERENCE. Write `L(s)` for the number of bytes appended by the source string writer of a UTF-8 string, excluding its surrounding delimiters; use byte length, not character count. Specifically, a1_records.c:40–60 emits 2 quotes plus, per non-NUL raw byte, 2 bytes for quote, backslash, backspace, form feed, LF, CR or tab; 6 for another control byte below 32; and 1 otherwise. Thus for a string `Q(s)=2+sum weight(byte)`. Puts of literal punctuation use their actual byte lengths, direct decimal text has length `D(n)=1+floor(log10 n)` for positive n, 1 for zero (integer division by 10, source:61–65, m1_nat.c:93–118). Raw quantity fields supplied as decimal text use their **actual textual lengths**. Boolean tokens have length 4 or 5; null has length 4. A reference is one of a quoted pool name, `["builtin",Q(label)]`, `["canonical",Q(label)]` or `["formed",D(k)]`; fixed overheads respectively 0,12,14,11 bytes beside the value (a1_records.c:104–114). Binding metadata is not just the visible value.

The exact finite formulas, with the members selected by the source branch, are:

* For an object with ordered keys k_i and values of lengths b_i, `O=2+sum(Q(k_i)+1+b_i)+max(0,n−1)`. Each quoted key is followed by one colon. For source constant ASCII keys Q(k)=|k|+2. Thus the **fixed key/braces/commas** total is `2+sum(|k_i|+3)+max(0,n−1)`. For an array with n elements of lengths b_i, `A=2+sum b_i+max(0,n−1)`.
* In a helper that adds a member to an already open object, count the key, colon and one comma, not another pair of braces. Raw copied slices such as the size-pass read text and a cut's stop member are counted only where appended, with the enclosing list/object punctuation accounted once. Each complete line has one additional byte LF.
* The remaining scalar substitutions in the source are only string encodings (Q), machine numbers (D), natural decimal numbers (D), raw decimal fields, fixed labels, binary-digit text (one byte per digit), and exact recursively formatted value text. No actual measured record lengths are needed for those formulas.

`SCHEMA-FIXED.tsv` gives the complete top-level and nested field skeletons, their fixed key/punctuation byte counts, precise source ranges and conditional members (a row for an optional member group is not a separate emitted line). `FIXED-ATOMS.tsv` gives the pinned source emitter's literal atoms with decoded byte lengths: 611 direct literal and 78 conditional alternative tokens, plus one nonordinary trace format string as a **format** rather than a rendered size (690 total). A ternary row is not summed across alternatives. These two tables plus the scalar formula above give the exact fixed-and-variable decomposition without copying a compiled stream. Bounds.py implements the same O/A length algebra rather than estimating field sizes by host object size.

### Complete ordinary compiled line types

| Source line type | Exact decomposition using O/A and scalar sizes | Multiplicity |
|---|---|---|
| private-event, a1_records.c:550–690 | outer skeleton; fragments; pending arguments/primitive/construction groups; source; terminal; start_context; LF. Ordinary paid path includes one Stage and one Commit publication; natural arithmetic uses additional WorkHold and SizePass. | one per paid attempt, optional one terminal unpaid attempt |
| let-extension, a1_case.h:8–19 | one private-structure with context, binding information, initializer origin, location and availability, LF | one per reached let extension; not a paid event |
| analysis-enter, analysis-select, analysis-subject-cut, a1_analysis.h:15–65 | shared base private-structure, context, subject site, choice and enter prefix; select adds header, access/binding/body/reference/origin members; cut appends the exact terminal stop member copied from the already sent stop, with one enclosing comma; LF | one enter and at most one select or cut per reached analysis |
| pre-entry, a1_records.c:733–804 | outer five fields, report object, LF. Root ground contains path label array and one locus. Other grounds use category/cause/detail/locus/subject and optionally operations. Generated program-only sole ground embeds the statically determined JSON halves from machine/calls.py:1262–1281. | at most one, instead of body/projection |
| public-projection, a1_records.c:805–921 | outer fields including accesses list; projection has result (natural unquoted, compound quoted with raw text as the source emits), OR stop; ordinary always has public_actions/later_readable_state; linked-exact adds selected_debit and available; LF | at most one per body run |
| legacy check-reader, a1_records.c:926–952 | answer; optional claim and statement premise; private claim access; reading, etc. | zero for E3: E3-a excludes reading and answer adapters, project:926 returns when absent |
| live closure, live.c:156–219 | live JSON object independent of observer projection, integer counters and quoted metadata, LF | at most one by ChildMain assumption; 4,096-byte fixed buffer including LF at live.c:114–143,195,213–216 |
| ordinary tool-wrapper/diagnostic | named `B_child`; no exact schema without the missing child wrapper | separate assumption; not a private-event or public-projection |

Quoted nested references: `origin` or `paid_event`, `prepaid`, `binding`, `completed`, pending `child`/position/target or op, and the repeated context occur on multiple lines. Counting them once per program is incorrect. The `binary_digits` value is high-first text, not a decimal count; the same arithmetic value also appears as an unquoted decimal in publication at 393–406. Compare digits when equal width appear in both publications at a1_order.h:17–29 and 480–482 of a1_records.c. A natural result from Length does not print a second binary-digit field there (selection_publication:308–322).

### Branch grammar of the private event

SOURCE, a1_records.c:409–483. `Q` here is the Quote object, not the string-length function; `W` in this small table denotes a WorkCheck fragment, not the user allowance. Commas and list brackets use A above.

| route | Quote variable subobjects | successful fragment sequence | last unpaid possibilities |
|---|---|---|---|
| entry/local/literal | request only | Q, WorkCheck, FullHold, Stage, Commit | before-quote empty fragments; work check; controlled host stop/release |
| call | prepayment list of each written argument's paid or independent structural origin/binding | same as plain, publication of activation/bindings | incomplete arguments suppress this entire attempt (E3-b:25); otherwise same cut forms |
| natural Add/Sub | natural price and both operand headers | Q, WorkCheck, WorkHold, SizePass with digit list, FullHold, Stage, Commit | work cut appends width_evidence and size_pass=unreached; funded construction cut has size list then ConstructionCheck+Release; host stop/release |
| Compare natural | b8_price and headers | Q, PairCheck, FullHold, Stage, Commit (order publication contains its witness) | PairCheck or host stop/release; no digit reads before hold |
| arithmetic wrong kind | wrong_kind_add/sub_price or b8_price and headers | Q, WorkCheck, FullHold, Stage, Commit | work or host stop |
| tuple/Case | arity and contribution_reads | Q, PairCheck, FullHold, Stage, Commit | PairCheck or host stop |
| Get | headers | Q, WorkCheck, FullHold, optional PositionCheck, Stage, Commit | work or host stop |
| Length | headers (arity when measured) | Q, PairCheck if tuple, else WorkCheck, FullHold, Stage, Commit | same governing refusal or host stop |

The three pending lists are disjoint categories along each active frame's written ancestor chain (a1_records.c:194–239). Each pending entry contains already completed positions and their actual reference origins, and a slotted parent additionally contains contributions. Counts are bounded by the syntax arity, not by some unique-reference count. Stage/Commit publication is a pair of separate objects; their common fields are written twice. A pending analysis rests in the structural records, not another private event. The event terminal may be commit, stop, or both after_commit, but still one outer record.

SOURCE. For a private stop, a1_runtime.c:1120–1135 makes a fallback line, and 1481–1561 builds/commits then chooses *one* line to send. Preallocating a fallback is not printing a second line. Transport: a1_records.c:691–725 performs ordered write chunks, short writes final, no retry. A transport failure sends at most an intended prefix; a failed record construction is not a newly emitted complete record.

### Scalar maximum table (from the text and allowance, before a run)

Let `W,C` be the natural allowances, `G` the maximum decimal length of either grant, `Z` the maximum length of raw selection/schedule indices or other decimal text in the start and choice declarations, `N=20` (pinned target size_t=8 bytes, a1_runtime.c:11). Let `S` be the largest escaped byte length of any text/name printed in the program and start metadata, INCLUDING generated `definition.occurrence` and `...b{k}` and reserved strings. This can be found by inspecting the finite written definitions, sites, binders, pool labels, choice names, observer/profile/build/export metadata and optional schedule. A simple fallback is `S=max(66,6M+2)` where M bounds the raw UTF-8 length of every such name. From the complete written text length T, one may safely allow M≥2T+32 for concatenated site and binder names (generated concatenation at calls.py:1291–1296 and arms.py:36–37); include metadata lengths if supplied separately. A choice name or pool label may be empty; no minimum length assumed. A constant 64-byte hash string is not an upper bound for arbitrary context labels.

| variable part | proved maximal quantity used |
|---|---|
| printed machine natural fields (activation, visit, ordinals, ticket positions, sizes, prices/checks/widths etc.) | N decimal bytes. Can tighten to digits of an upper bound on all such integers; do not narrow input arbitrary decimal metadata to size_t. |
| initial/remaining/unreserved/settled availability | pair of decimal strings of length ≤ G because subtraction only decreases a nonnegative granted amount; pair punctuation 3 bytes, a1_records.c:80–103 |
| direct decimal counts, selected visit, scheduled visit, raw tag/declaration counts | ≤ Z from offered text; count of choice alternatives need not fit a word (a1_case.h:22–26) |
| references | `Rname=max(S,S+14,N+11)` including formed, canonical, builtin and ordinary |
| location (definition, occurrence, site) | O of 3 S-sized values; paid origin adds 3 N-sized counters; structural origin adds fixed Q-CaseNone label |
| choice map | O with exactly k known quoted names and raw count text, k≥3 built-ins; each name ≤S, count≤Z |
| per-argument or slot array | j≤A, where A=max(2, all written arities, all admitted pool tuple arities); each slot position counts separately |
| pending ancestor arrays | at most frame bound F times max lexical ancestor count H; each ancestor enters one category only; each pending row contains ≤A completed/slot contributions |
| arithmetic/Compare digit arrays | for successful funded natural arithmetic exactly a+b digit accesses from q.a/q.b (a1_nat.c:49–67); equal-width Compare ≤2m from a1_order.h:47–83; unequal no digits; actual funded work tariff bounds these counts |
| natural decimal payload in arithmetic publication | ≤ actual natural bit width b, since 0≤value<2^b≤10^b for b≥1; construction charge c=b. Binary string b exactly. Two copies maximum. |
| final natural decimal leaf in projection | ≤ B=max(1, maximum initial natural bit width, C), since each newly made natural has width paid as construction. Initial catalogue/offer is **not** charged by C. Inputs bound from explicit binary widths or use 4 times decimal length (10^d<16^d). |
| compound result text | tuple contributes two UTF-8 delimiter tokens of 3 bytes each and one comma between slots; case contributes raw choice name, dot, decimal alternative, two parentheses; recurse on every child occurrence, not just every distinct identity; quotation adds 2 bytes for a compound root |
| root fault path | ≤ number of nodes in admitted catalogue (unique root-to-node acyclic path), each label ≤ S |
| copied subject stop | excludes outer event's other fields; exactly the stop member's bytes, bounded by the stop O schema |
| live counters | unsigned 64-bit decimal length ≤20, fixed challenge length 32 (live_channel.py:25–27), supplied metadata; whole line at most 4096 |
| arbitrary child wrapper fields | separately named B_child; exact child source not sealed |

For the final projection, a static shape calculation on a finite acyclic program can be much tighter than the tool cap. For a natural leaf let (a,t)=(1,decimal-byte bound). For a tuple with j children with summaries (a_i,t_i), set (a,t)=(1+j+∑a_i,6+max(0,j−1)+∑t_i). For a case with one child, use (2+a_i,|choice|+D(alternative)+3+t_i). Use componentwise maxima when multiple result forms are possible. An access recorded by walk_value is exactly one header/natural or one slot access per occurrence; the source 844–885 explains this expansion. A Get selects one existing child or none, hence can be bounded by the whole subject summary and none; Compare returns one of three order cases with empty payload, arithmetic/Length returns a natural or none, and let/analysis/call propagate their computed body summary. With a recursive call graph or an unavailable shape inference, use the existing cap, not a fabricated summary of unique blocks. An initial catalogue also may have shared children; shape accounting is by occurrence without running a traversal of any large hypothetical value. Inference proof and bounded desk checks only.

## 3. Number of emitted records

Let p be the number of paid events in a body run (entry included). Each request on the paid domain has work ≥1 by the tariff table, hence `p≤W`; the compiled prefix is also checked against A1_LIMIT (a1.h:6, a1_runtime.c:1521). Define `P=min(W,A1_LIMIT)` or any tighter proved paid-event count, e.g. finite acyclic expansion of the written root including its calls. There are at most p+1 private-event lines, since the last one may be an unpaid terminal attempt and an after-commit stop is in that paid record. Transient fallback construction is not an extra line. There is a maximum of one projection line, or a sole pre-entry line instead of all these. The projection is an unpaid operation.

Let `L0` be a maximum number of let nodes in one expanded within-definition syntax, and `A0` a maximum number of analysis nodes. Count duplicate permitted repeated primitive argument positions as separate positions rather than sharing. For an analysis, choose the maximum branch work or conservatively sum the alternative subtrees. An activation performs one selected traversal of its written body; tail jumps count as new logical activations by the call rule. Every body activation needs entry/call payment (E3-b:26,46; a1_runtime.c:1405–1479,1510–1544). Thus at most P activations. Let extensions send one unpaid line each; each entered analysis has at most one following select OR its one subject-cut (a1_analysis.h:3–4,58–65,107–116,157–164). Total unpaid structural lines `T_s≤P(L0+2A0)`, not p by itself. This bound also covers nesting at a stop; no extra per-frame sweep stdout record is present in the ordinary code. A static full finite acyclic call expansion yields a tighter global `T_s`. The per-event active-path maximum F×H uses F≤P+1 or the smaller admitted compiler stack depth, and H the longest written path within one definition. F is an upper bound on physically open frames, not activations in total. We keep it separate from P to avoid multiplying by irrelevant finished frames when planning a run.

**Conditional count theorem.** Under the ordinary dispatch and emission assumptions, the complete body stream has at most `P+1+T_s+1` semantic lines; pre-entry only has at most one. One optional live line is separate. A structured result's access list is in a single projection line, not separately paid events. A read/use of that value may have a large text relative to its admission/return payment; this is why output is not implied by number of paid steps alone. We do not construct or execute inputs to maximise output; the theorem is an upper bound for capacity planning.

## 4. Exact sum and usable upper bounds

For one complete run, let E be the ordered event-record instances, J the ordered extension/analysis instances (including the cuts), X its projection if present, R its pre-entry record if present. For each concrete ordered record instance z, let `b(z)` be the exact sum obtained by substituting the scalar lengths in section 2 and adding LF. Then the exact **stdout** semantic byte count is

```
S_run = sum_{z in E} b(z) + sum_{z in J} b(z) + 1_X b(X) + 1_R b(R).
```

Here R is mutually exclusive with E,J,X, and X is optional. There is no multiplication of a shared instance by the number of different observers; each observer is a separate purchase. Add separately the live record and any ChildMain wrapper bytes when the accounting scope includes their streams. If a stream is incomplete, the prefix byte count rather than the above equality for a complete stream applies.

### Broad source envelope

Define constants from section 2 using `O` and a repeated-element array envelope `A(j,b)=2+jb+max(j−1,0)`. The executable integer expression is Envelope in bounds.py. It is a direct composition of the source record schemas, NOT a fitted constant. Important terms:

* `L_loc=O(definition:S, occurrence:S, site:S)`; `L_paid=O(activation:N,commit_ordinal:N,definition:S,occurrence:S,site:S,visit:N)`. Structural origin may use a Q-CaseNone literal instead of commit ordinal: take the maximum of these two object lengths. Complete and prepaid position rows combine those, reference Rname, position N and optional site. A prepaid structural origin may include both origin and paid_event. Bound a list by its written arity A.
* Pending row p combines completed and optional contribution lists and the parent/child/location labels and counters. The **sum** of the three bounded pending arrays is ≤ `6+F H(L_pending+1)`: brackets for three arrays, up to one item per ancestor, disjoint categories, one comma per entry as a safe overcount. Use the source-key skeleton to add the three names. This uses a path bound H, not the total number of earned events as the number of ancestors.
* `L_ctx` includes all metadata, the k actual declared/built-in choice counts, raw grant text, admitted input, schedule, selection, and the empty ruled manifest where applicable. No definition's entire textual graph is serialized there. If all static context bytes are known, their exact O/A expression can replace this envelope.
* `L_digit=O(digit:1,index:N,position:1,reference:Rname,sweep:Q("compare"))`; arithmetic digit item may omit sweep. For each event structure count all possible fixed keys/fields with its alternatives. `event_base` in Envelope uses the sum of all possible fragment objects as a conservative envelope even for mutually exclusive paths, includes one byte for a natural decimal placeholder and the two quotes of an empty binary string, but leaves every digit_reads array empty. Numerical fields, all form-specific sources, terminal with optional commit and stop, and pending arrays are included. Lengths of all *nonlinear lists* and of context are derived explicitly there. `structural_line=max(L_let,L_analysis)`, with both optional access/selection data and the terminal stop member included.
* The selected `route_bound` implementation gives a strictly smaller per-op, per-arity fixed envelope by using the maximum of alternate chronological fragment paths instead of their sum, and the corresponding source/primitive subobjects. For acyclic finite syntax with a static count upper vector m_o of each form and arity (including entry), replace `(P+1) event_base` by `min(sum m_o * route_bound(o,arity), (P+1)*max_o route_bound(o,arity))`. A final unpaid attempt occupies a written site in that expansion, not an extra site. In a recursive program use the latter maximum over supported forms without the acyclic term.

Variable arithmetic/Compare text is bounded **globally**, not multiplied by P times maximum input width.

1. On a funded natural Add/Sub, at most a+b digits read; Compare equal-width at most 2m. Both are ≤ work quote (a1_nat.c:7–27 and scan:54–67; a1_order.h:39–44,77–83). For a completed paid prefix the sum of those work prices is ≤ W. A single remaining funded but unpaid attempt cannot introduce arbitrarily many such digits: its funded quote is itself ≤ W; before-work refusal has no read list. Therefore total read items in all intended event records ≤ 2W before copying. Arithmetic SizePass includes its list once; Compare publication may duplicate its list in Stage and Commit; thus ≤ 4W appended items, each ≤ L_digit plus one comma. This is deliberately conservative and includes headroom for one final funded attempt. No claim that each event costs the same.
2. Every constructed natural in the arithmetic publication carries exact bit width c as construction debit on Commit (E3-b:23,44 and a1_records.c:393–406). Its binary text has c bytes and decimal text at most c bytes. Stage and Commit write them twice. Thus at most 4C variable bytes across all successful arithmetic publications. The host/cut paths do not emit successful Stage/Commit arithmetic publication. A Length result has only width/reference fields at selection_publication:308–322; the final value text is bounded separately.
3. Every let/analysis selected record is an ordinary capped line. A copied stop member is bounded by the stop shape itself, not the full digit list; the printer copies from stop->from to stop->to (analysis.h:48; a1_records.c:673–687). Therefore each structural line bounded by `min(Mrec,L_structural)`.
4. Projection is a single capped line even when the returned data are large. When a static occurrence-shape bound (a,t) is known, its tighter envelope adds at most a times the maximum construction-slot access object and t plus two quotation bytes for result, plus fixed projection members and LF. Without this inference use Mproj.

Taking Mrec=Mproj=4,000,000 for the pinned default recipe, and `Ebase`, `Jbase`, `Rdig` defined by the integer algebra, the practical conservative result is

```
B_body = min((P+1)*Mrec,
             (P+1)*Ebase + 4W*(Rdig+1) + 4C)
         + T_s*min(Mrec,Jbase)
         + B_projection,
B_projection = min(Mproj, known_shape_bound) or Mproj.
```

Where the program text contains no Add/Sub/Compare, the digit term is exactly zero; where there is no Add/Sub, the arithmetic result digit term is zero. This is a **text-directed** refinement, not an after-the-run decision. If there are any other declared paths, use the maximum over supported operations and no unsourced omission. If W is enormous, the caps are mathematical integers above; the implementation of a planning calculator must also use exact integers. All estimates here use ordinary Python integer arithmetic, only for symbolic size accounting.

For pre-entry, `B_pre=1+O(batch:S,kind:Q("pre-entry"),observer:S,report:max(Rroot,Rlocal,Rgenerated),start:S)`:

* Rroot uses the exact root_report skeleton at a1_records.c:733–748, path length at most the finite pool size, and largest of literal/input/builtin locus shapes. Choice/raw count fields use Z.
* Rlocal uses ordinary report skeleton at 769–790 including the selection, export/profile or handle locus maximum, one optional operations entry and subject.
* Rgenerated is the statically computable maximum generated sole-ground JSON body length from machine/calls.py:1262–1281 and machine/choices.py:286–363. One may conservatively include the union of extras (choice, alternative, count, position, expected, observed, variable, operation, profile) and the union of locus fields (kind, definition, occurrence, declaration_position, rule, parameter_position, payload_depth), all text-bound S or Z. The program value is one quoted S field inside subject. This accounts for report[0] and report[1], whose bytes were preformed around that one quoted program name, not a second whole-program serialization. The actual static report JSON halves can also be computed from just the text. This is not a run of a malformed start.

Then `B_semantic=max(B_body,B_pre)`; when admitted, use B_body. Under ChildMain, if total across stdout/live/stderr wrapper is intended, add 4096 + B_child as separately identified channels; if that function bound is unknown, retain this as a conditional expression. The default launcher captures only up to its own stream bound and can report CAPPED; it neither proves B_body small enough nor permits claiming a complete result when bytes are missing. A complete byte stream and a valid mathematical answer remain distinct.

Every inequality follows by bounding a scalar substitution, a finite list length, a disjoint ancestor path, a chronological alternate branch, a paid-prefix count, or a proven single projection/pre-entry dispatch. The count proof is independent of fitted empirical ratios. This does **not** assert a uniform constant times paid-event count independent of syntax and allowance sizes.

## 5. Tightness: narrow, static refinement rather than a universal ratio claim

The broad bound deliberately overapproximates alternate fields and one final unpaid attempt, so it is not tight. For a smallest healthy acyclic program with a unary input and a body consisting of reading that parameter once, the entire shape can be determined statically: one entry and one local read, prices each (1,0), no pending lists other than the always empty pending_arguments, no structure/primitive logs, natural offered input returned, zero additional construction. Given grants at least (2,0) and the fixed context strings/input width, compute both records' lengths by O/A with exact counters 1,2, exact granted and remaining decimal lengths, fixed unary binding, and one final natural access. No private prefix needs to be read from an execution. This is the independent `local_fixture_cap` in bounds.py, not the byte length returned by the model.

For the first modeled ordinary case with W=128,C=64, offered natural 1, short labels from the fixed panel, the exact source-shaped length formula gives 1,870 + 1,688 + 272 = **3,830 bytes** (two events and one projection). The separately serialized model has precisely those line lengths. The linked-exact variant has two extra selected projection fields. This narrower formula reaches 100% in all 36 local cases, satisfying the requested “at least half” by a smaller bound for this known program, not by pretending that the broad bound is attained. No actual compiler execution is claimed. It is the kind of static route/shape specialization the planner can perform before a real run. The general bound's slack remains visible in section 6 and no universal factor-two claim is made.

## 6. Reproducible healthy desk panel

INFERENCE, executed in Python 3.12.16 with a 1 GiB virtual memory ceiling, serialized check only. model.py constructs a finite AST for each of 18 small expression families ×36 variations, budget (128,64), tiny nonnegative natural pool values, max four slots, no recursive calls, and at most one ordinary callee. Observer alternates ordinary/linked-exact. Independently calculate the expected tiny result from the elementary operation/selection, compare that value to the AST evaluator and verify each intended modeled JSON line, all three length envelopes and every line's selective cap. Both flags share healthy semantic schemas; the model assumes a declared build label rather than claiming actual build identity bytes. The model transcribes selected fields and semantic routes in a compact JSON object; it does not execute the C source, compiler, or reference evaluator. Ordering of object keys is immaterial to **length** here; the model is not a canonical byte-for-byte witness. Model metadata and identifiers are explicitly constructed, not obtained from installed artifacts.

Correction to first pass: the initial analysis examples omitted else/full coverage and were rejected as an admission premise of this author model, rather than misreported as actual admitted programs. FREEZE-R1.md specifies the ordinary correction: one explicit matching arm with else and alternating arm-local/else, and a complete three-arm analysis with a nonmatching natural subject. Rerun the same 648 cases with source-based shape/route refinements. The preliminary invalid-analysis counts are not final evidence. The original sampling plan and correction both remain. Source caveat: the compiled runtime increments its formed counter even on hit (a1_runtime.c:1109), whereas proposed E3-c:59 says only committed misses; model uses the source path for record-name sizing. That distinction is not claimed to resolve the language standing.

Final results: **648/648** expected result comparisons; **3,042/3,042** individual line envelope checks; 2,214 paid event lines; 5,066,191 aggregate model bytes. The raw record lengths and run summaries are in MODEL.json, along with each run's costs and all three bounds. No stress workloads, large-output trials, native build or fault induction.

### Per-family run ratios (actual modeled bytes / upper bound)

The first column uses the general caps/union envelope, the second uses static projection shape, the third also restricts to written finite sites/route and omits inapplicable digit terms. These are not ratios of runtime speed. Each maximum is over the indicated 36 model starts.

|family|count|min bytes|max bytes|max coarse|max shape|max selective|
|---|---:|---:|---:|---:|---:|---:|
|local|36|3830|3903|0.000901|0.011684|0.297553|
|literal|36|3812|3883|0.000896|0.011624|0.308886|
|call|36|7609|7701|0.001636|0.010870|0.094889|
|let|36|6685|6770|0.001509|0.013837|0.173848|
|add|36|8949|9600|0.002112|0.017503|0.086118|
|sub|36|8949|9658|0.002125|0.017609|0.086638|
|compare-same|36|9729|10965|0.002413|0.019994|0.098503|
|compare-different|36|9435|9526|0.002096|0.017370|0.085576|
|compare-wrong|36|8873|8963|0.001972|0.016343|0.080519|
|tuple|36|6419|15692|0.003240|0.018404|0.229562|
|case|36|6516|6605|0.001492|0.015313|0.233938|
|get-in|36|8939|9056|0.001993|0.016460|0.182136|
|get-out|36|9046|9129|0.002009|0.016592|0.183605|
|get-wrong|36|8829|8935|0.001966|0.016292|0.181536|
|length|36|6218|6324|0.001428|0.014660|0.220741|
|length-wrong|36|6502|6586|0.001488|0.015267|0.229886|
|analysis-branch|36|7702|8478|0.001830|0.013341|0.129865|
|analysis-none|36|6156|6245|0.001306|0.007956|0.067324|

### Per-record form bounds

Every modeled line independently satisfies its source-directed selective bound. These include the three Get routes and wrong-kind arithmetic.

|form|count|min bytes|max bytes|max ratio|
|---|---:|---:|---:|---:|
|entry|648|1870|1880|0.306226|
|local|126|1680|2002|0.268131|
|projection|648|272|1304|0.554795|
|literal|972|1651|2806|0.289988|
|call|36|2007|2016|0.098064|
|let-extension|36|984|990|0.294468|
|add|18|3250|3628|0.047812|
|add-wrong|18|2604|2608|0.034370|
|sub|18|3301|3671|0.048379|
|sub-wrong|18|2604|2608|0.034370|
|compare-same|36|3461|4610|0.060845|
|compare-different|36|3163|3171|0.041853|
|compare-wrong|36|2592|2600|0.034316|
|tuple|36|2187|3202|0.233266|
|case|36|2289|2298|0.239600|
|get-in-range|36|2888|2987|0.218524|
|get-out-of-range|36|2745|2750|0.201185|
|get-wrong-kind|36|2556|2575|0.188382|
|length|36|2260|2298|0.230862|
|length-wrong|36|2235|2242|0.225236|
|analysis-enter|72|858|875|0.260262|
|analysis-select|72|1187|1765|0.524985|

All general run ratios are far from 1; only the exact fixed local refinement is tight. Source-derived parameterized bounds are for safe planning, not a prediction that actual storage will be that large. The practical reduction is to use the actual static metadata, expanded occurrence counts for finite cases, path ancestry counts per site, and a projection shape summary. Missing precision cannot be recovered by guessing a smaller global constant. Live/pre-entry/controlled stop/transport failure records were not executed; their schema/count equations are source-only.

## 7. Two million paid steps: analytical capacity estimate, no run

The question gives 2,000,000 paid events, site names about 20 letters, and tuple arity ≤16. It does **not** give grant W,C, active-path depth F×H, count of structural visits, choice table sizes, name escaping/metadata or final expanded value shape. Consequently even with those three facts an exact numerical maximum is not established. The machine's existing per-record cap yields a conservative 8,000,004,000,000 bytes for private events only (`(2,000,000+1) × 4,000,000`), plus `4,000,000 T_s` for structural lines and up to one 4,000,000-byte projection. That is just a tool-output ceiling, not a realistic record-size prediction. A per-site maximum is more useful.

For an **illustrative conditional** estimate with ASCII 20-byte names, escaped metadata max 66 bytes, eight decimal grant digits, three built-ins only, W=40,000,000,C=2,000,000, F=1,H=1, zero additional structural lines and all ordinary route forms possible, the route envelope values (fixed part only; digit table and output payload counted separately) are:

|kind|bytes upper|
|---|---:|
|entry|21,776|
|literal|21,215|
|local|22,069|
|call/send up to 16 arguments|43,261|
|Add|24,523|
|Sub|24,523|
|Compare|24,790|
|tuple up to 16 fields|38,973|
|Case|22,715|
|Get|24,565|
|Length|23,158|

The digit-item bound is 164 bytes, hence with punctuation ≤165. Formula:
`min(8,000,004,000,000, 2,000,001*43,261 + 4*40,000,000*165 + 4*2,000,000) + 4,000,000 = 112,934,043,261` bytes, about **112.94 decimal GB**. Add 6,212 bytes (the illustrative conservative maximum structural line) per structural line if occurring under those same static parameter bounds, plus separately 4096+B_child for those additional channels. This is **conditional**, not a construction that attains the envelope. It was computed from the integer formula alone; no large program, output or memory trial.

The broad, more conservative union envelope with the six-times-raw-name escape fallback rather than the known ASCII lengths gives 211,220,087,924 bytes in the same numerical scenario (ESTIMATE.txt). Both are overestimates; the first is preferable when the metadata and finite ancestry are known. A different program may need materially different static parameters.

A plausible planning figure, explicitly an extrapolation and not a bound: the 648 bounded tiny programs used 4,553,628 private-event bytes for 2,214 events, about 2,056.74 bytes per event; including their small structural/projection overhead, about 2,288.25 bytes per paid event. The two million scale would therefore give roughly 4.11–4.58 decimal GB **if** its event mix, value widths and ancestry were comparable. At longer sites, larger contexts, tuple arity16 and many-digit evidence, allow a larger range rather than apply this average as a storage promise. Ordinary plaintext shapes alone vary: the model's private-event bytes run from about 1.65 KB literal/local to about 4.61 KB an equal-width Compare; the structural/projection counts are not paid. Use exact context/arity/path descriptors and actual reviewed measurements to narrow a budget for the intended demonstration. The existing launcher default 8 MB stream is a separate limit; this report does not claim a two-million-event run can complete through it or suggest changing settings.

## What still needs independent review

* Compare every skeleton and fixed substitution with an actual compiled complete record under production and development; source path and exact byte binding, compiler/descriptor qualification and example captures are NOT RUN here.
* Confirm ChildMain's emission closure, diagnostic and live-line assumptions from the missing single wrapper's source. If ruling/failed matching is later compiled, repeat the grammar inventory and enter/exit count proof for those new records.
* Check exact variable-origin and name choices of the model against real replay, including canonical/formed identities and the noted proposed/source difference; agreement in length is not equality of an entire record. The healthy small program model did not simulate pre-entry diagnostics, resource stops or interventions; source upper bounds for those lines are separate.
* The conditional size theorem is independent of this finite sample but remains author evidence, not independent validation of actual serializer, installed compiler, or a changed owner rule.

Independent desk verification: all 42 exact public hashes were rechecked against the source files, and all 93 skeleton fixed-key/punctuation totals were independently recomputed by replacing every member with JSON null and subtracting four bytes per member. Three supplemental zero-slot controls (empty tuple formation, Length of the empty tuple, Get on the empty tuple) each produced the expected mathematical value and passed its envelope; these are **in addition to** the 648 frozen starts and not silently folded into the reported counts. See SUPPLEMENT.md and VERIFY-LOG.txt.
