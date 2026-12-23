# Census from the named pages, not source-code layout

SOURCE abbreviations: E3 = compiler/m2/editions/E3/EDITION.md; R = same directory REFERENCE.md; D = descriptor.json (JSON pointer /contract/<decimal> reproduces selected S3 paragraphs, not a record schema); PI = reference/ocaml/PROGRAM-INPUT.md; ADD, SUB, COMPARE, GET, LENGTH, TUPLE, CASE, ANALYSIS, MATCH, UNMATCHED, CALL, LET, RESULT, OUTCOME, OBSERVATION = docs/spec/evaluator/<name>.md. All locators below use those exact bound bytes. Prior reports are author evidence, not rules.

## 1. Outer canonical line census

SOURCE PI 75: an admitted run emits one private-event per reached priced event, one private-structure per structural step, then public-projection. E3-c and descriptor contract 70 specify structural kinds; E3-d 79–111 single-ground pre-entry; E3-e 116–128 sets projections and stops. A pre-entry report has no event/projection. Several grounds or document error yield a diagnostic, no record. No reader line for E3 (D projection.reader=false); no counted loop, no unpriced-boundary line (E3-a 11; D contract 15). Probe stderr and independent physical cleanup are not ordinary canonical lines. PI 140–148 describes probe kinds separately. E3-e requires independent cleanup, not a new canonical reader; it points to absent A1 and REF for layouts.

| Outer kind | Branch/condition | Members in sorted UTF8 order where fixed; OPEN means not given |
|---|---|---|
| pre-entry | exactly one ground | batch, kind, observer, report, start. report object below. |
| private-event | successful Commit | batch, kind, observer, start, start_context (PI 24–25,75); OPEN remaining top-level fields/layout. Semantic field census below. |
| private-event | WorkCheck refusal | same common members, OPEN layout; no full hold/debit/Stage, work deficit; arithmetic width-only evidence differs |
| private-event | PairCheck work/joint or construction refusal | same common members, OPEN layout; known both check Booleans and positive part deficits |
| private-event | funded sizing construction refusal | same common members, OPEN layout; Quote, WorkCheck, WorkHold, SizePass, construction test, release; no Stage/Commit |
| private-event | scheduled before-quote | common fields; E3-e 124 explicitly names requested=null, attempted_debit=null, debit_attempted=false, request_prefix=[], fragments=[], hold lists empty (exact hold member names OPEN), event_debit=[0,0]. terminal.stop shape below. |
| private-event | scheduled hold | same, normal funded prefix through full hold, HostStop and Release fragments; no terminal.commit; outstanding-at-stop full pair; exact fragment members OPEN |
| private-event | scheduled commit | same normal paid record with terminal.stop sibling of terminal.commit. Prefix includes payment; no additional line. |
| private-structure | analysis-enter | batch, kind, observer, start; site, activation, visit, account (D contract 60); spelling of structure discriminator and other nesting OPEN |
| private-structure | analysis-select | logical member list below, layout OPEN |
| private-structure | analysis-subject-cut | pairing by site, activation, visit, cut origin and prefix; inner-first; layout OPEN |
| private-structure | let-extension | initializer supplied ref/origin, binding, activation, bound prefix; layout OPEN |
| private-structure | rule-selection | matched / unmatched / unreached, ordered full heads and binding evidence (below); layout OPEN |
| public-projection | returned / cut / interrupted / failed | batch, kind, observer, private_projection_accesses, projection, start where known; REF 5275–79 supplies complete envelope, not in inputs, therefore possible further members/order OPEN. Projection logical fields below. |

INFERENCE: four outer kinds, five structural subtypes, 18 paid pricing rows, and various terminal variants. These are not 270 exact serialized member paths. D's 25 rows and contract paragraphs are enough for this classification, not the full canonical record shape. No unlisted executable/source was read. A fully exact list of wire members cannot be obtained by adding speculative field names. Use the exact pre-entry key order and E3-e explicitly named keys; order of all objects is sorted decoded UTF8 bytes under E3-d 109; arrays preserve written/evaluation order. No extra whitespace, BOM, or missing LF on actual records. Candidate worksheet uses that same JSON discipline only for readability, not a wire claim.

### pre-entry exact enumerable members (E3-d)
SOURCE E3-d 77–111: Outer keys sorted as above. report keys sorted: base category,cause,detail,locus,phase,subject plus listed extras below in alphabetical position. category and cause precisely mapped; detail=cause; phase="pre-entry"; subject {kind:"program",program:context.program}; locus has kind + stated fields sorted. No other extras. All one-ground classes:
|category|cause|locus keys (in sorted order, including kind)|additional report keys (sorted)|
|---|---|---|---|
|configuration|missing-required-grant|export,kind|none|
|configuration|visit-zero; unknown-occurrence|kind,selection|none|
|admission|structural-selection|kind,selection|none|
|admission|unadmitted-handle|admission_map,kind,offered|none|
|admission|built-in-choice-redeclared; duplicate-choice-declaration|declaration_position,kind|choice|
|admission|choice-descriptor-outside-program; root-case-number-out-of-range|handle,kind,reference (input); definition,kind,occurrence,reference,site (literal); kind,reference (builtin)|alternative,catalogue_reference,choice,count,path|
|admission|undeclared-choice|definition,kind,occurrence|alternative,choice|
|admission|case-number-out-of-range|definition,kind,occurrence|alternative,choice,count|
|admission|undeclared-analysis-choice|definition,kind,occurrence|choice|
|admission|duplicate-branch-number; branch-number-out-of-range|definition,kind,occurrence|alternative,choice,count if resolved,position|
|admission|incomplete-case-coverage|definition,kind,occurrence|none|
|admission|empty-rule-definition|definition,kind|none|
|admission|rule-head-arity|definition,kind,rule|expected,observed|
|admission|duplicate-pattern-variable|definition,kind,parameter_position,payload_depth,rule|variable|
|admission|undeclared-pattern-choice|same|choice|
|admission|pattern-alternative-out-of-range|same|alternative,choice,count|
|profile|missing-operation-row|definition,kind,occurrence (analysis); definition,kind (rule selection)|operation,profile|

A12 is a single exact logical pre-entry record, missing C, not a runtime construction shortage. Ordinary ignores selected-event grounds. Absent count when unresolved is omitted; don't insert null.

### Common start context
SOURCE E3-a 11–15; E3-e 116,126; PI 18,24–34. In sorted order:
admission, admission_map, admitted_input (translated logical name), build, canonical_zero (only catalogue seeded), choices (name/count incl option 2 order 3 truth 2), descriptors (canonical, hash, profile), entry, export, grant (C,W when both supplied), meaning_manifest (a3b only: head_coverage, possible_effects; no guard members), offered, program, schedule, scope, selection. The pages explicitly name these; layout elsewhere depending on REF is OPEN. Input labels K0,H0 are not installed digest claims; each E3 candidate is conditional on its independent binding.

### Event logical members (not a substituted actual schema)
SOURCE D contract 92 / A12: “actual site, visit, activation, ordered child origins, balances, preceding committed prefix, last debit, requested pair or applicable partial quote, limiting axis, deficits, accesses by phase, hold, release, terminal and sample.” E3-e 118 has FullHold without replaces in generic events and construction_affordable on PairCheck even if work fails. Other missing REF fragments and exact member names remain OPEN.

| semantic group | members or obligations | wire status |
|---|---|---|
| identity | site joined d.o, definition, occurrence, visit across run, activation, edition/row, program/catalogue/grant scope | site and event identities known, actual top-level naming and nesting OPEN |
| quote | ordered operand refs & origins, exact headers, row, prior available W,C, requested pair or partial; price breakdown a,b,m,p,R,T,gamma, h list,j,s for formation, selected row | numerical parts calculable; actual object structure and names beyond named E3 keys OPEN |
| checks | WorkCheck or PairCheck, work result, construction_affordable on PairCheck; exact deficits or arithmetic S,D,status,min,D singleton, symbolic binding; limiting scope/axis, sizing stage | phase semantics known; actual fragment objects, encoding S intervals, image, expression keys OPEN |
| accesses | ordered header reads with phase, contribution reads on receipt for tuple/case; both arithmetic headers at Quote, no contribution amount for unfinished binary; digit positions before first compare difference; arithmetic sizing/emission, no digits before funding; position test & selected field only on hit | exact applicable sets/positions; names of access objects and granularity OPEN |
| pending | argument, primitive and formation stacks outside-in separately, current child & position, earlier completed positions (site, ref, origin; formation amount only), site, activation, event | contract 92 and 76; pending_construction name R 20, rest exact schema OPEN; worksheet has combined logical stack plus form tags |
| producer | designated earlier Commit and independent actual position producer, distinct and unassigned, separate source and origin, called body result not substitute; paid_event, argument_origin, argument_paid_event, subject_origin named R 19 | producer relation determined; numeric wire paid identity, ticket id/generation/holder cells and exact arrays OPEN |
| stage | staged logical input binding; literal pooled or local binding and origin/bound_at_prefix; call ordered staged parameters, fresh activation; value header/slots/natural digits and intern hit flag; no staging before check success | semantic stage content known; exact wire fields and physical allocation authority OPEN |
| settlement | cumulative prefix and paid pair, event debit, remaining pair, full hold replacement of work hold when arith, released hold on funded shortfall, settled outstanding zero, no debit on refusal, terminal.commit or stop | event_debit and terminal.stop/commit named E3-e; actual fields and nested fragments for ordinary semantic cuts OPEN |
| observer | ordinary no selected sample; linked-exact sample from selected commit, else zero/final available | selected_debit/available named PI 87; no linked arm run; null in worksheet is semantic absence, not claimed actual field |

SOURCE D contract 92 preserves actual child origins and preceding prefix, not a free reconstruction. Formation frame must keep its contribution even after child-two cuts; binary frame must not invent amount on cut before Quote. E3-b 49 states the distinction. R refers to REF 5091–5103 and 3871–83: input pages do not reproduce those full definitions. For physical handles, body staging writes, allocation capacity and cleanup exact wire evidence remain OPEN. This is not an omission repaired by assuming an implementation.

### Structural evidence groups
- analysis-enter: site, activation, visit, account; pending subject starts once.
- analysis-select: subject (actual reference), subject_origin and supplying payment, header, resolved choice, exactly one outcome (mapped written position incl binder reference/activation/bound prefix and one payload read, same-choice else no payload read, other/no-case structural none with no else or payload read). D contract 60–68; E3-c 67; PI 134. Origin Q-CaseNone uses site, visit, activation with subject evidence, not a paid analysis event. Exact discriminator strings beyond trial names/field keys OPEN.
- analysis-subject-cut: matching open enter site/activation/visit, originating cut/prefix; inner-first; none after committed unmatched failure. D contract 90,92; PI 134.
- let-extension: site/activation, initializer reference/origin and prefix, one binder, body forwards; binder read carries bound_at_prefix. PI 120,136; LET 5–13; D contract 70. Full member set/nesting OPEN.
- rule-selection: paid caller site/visit, incoming activation, ordered argument references/paid witnesses and structural origins, attempted rule indices in order, parameter positions from one and payload depth from zero, exact header/slot reads, tentative bindings, mismatching position/reason, chosen first complete head or unreached/unmatched, binding prefix. D contract 74–88; MATCH lines 11–38; R 19. No guessed ticket identity, record discriminator or exact nesting. On refusal report unreached after failed quote (D 78). On scheduled interruption report no matcher line (D 94).
- Scheduled terminal.stop explicitly names fields **after**, **cause**, **committed_pair**, **committed_prefix**, **definition**, **occurrence**, **outstanding_at_stop**, **phase**, **scheduled_stage** (hold/commit only), **site**, **visit** in sorted order (E3-e 122–124); actual other REF-defined fields OPEN. before-quote no scheduled_stage, no quote/request/assignment/hold, hold stop HostStop plus Release then no Stage/Commit, commit stop sibling to unchanged terminal.commit. B08 exact suffix inside-out cuts then interrupted projection, no reader. Not run in this panel.
- Public projection: result OR stop OR failure, never multiple. public_actions=[]; later_readable_state={}. result natural JSON number or full compound text. stop axis work/construction or scheduled cause. failure held=[] and payload {arguments (in order, natural numbers or expanded compound text),definition}. Actual REF envelope beyond named members OPEN; private_projection_accesses beside projection, every path including repeated aliases, failure_argument one-based (E3-e 116, D 46). Tuple string punctuation/spacing exact general REF grammar unavailable; worksheet uses proposed ⟨a,b⟩ notation. No linked meter member in ordinary.
  
## 2. All row classes, source and test reach

SOURCE E3-b table 21–47, D rows, profiles. INFERENCE confirmed by the model comparison's coverage list:
| Row | Case and price or condition | Worksheet coverage |
|---|---|---|
| add.natural | a+b+(m+1)+4p+2(m+1), bits(x+y) | A01 paid; A07 width-only work cut |
| add.wrong-kind | h(x)+h(y)+1,0 | A02 |
| arguments.order | structural left-to-right | all nontrivial |
| call.ordinary | 1,0 | A03,04 paid; A05 work |
| case.form | h(v)+2,2 | A03 hit, A10 construction |
| choice.admission | pre-entry | A12 configuration only; all valid declarations presumed checked by paper shape audit |
| choice.analysis | structural | A03 mapped, else, outside; A04 failure subject; A06 subject cut |
| compare.different-width | a+b+3+4p+1,2 | A01 |
| compare.same-width | above +2m,2 | A01 equal and unequal values; A11 construction |
| compare.wrong-kind | h(x)+h(y)+1,0 | A02 |
| get.inside | 2+bits(i),0 | A02 |
| get.outside | h(t)+h(i)+1,0 | A02 |
| get.wrong-kind | h(t)+h(i)+1,0 | A02 |
| length.tuple | 1+bits(j),bits(j) | A02 |
| length.wrong-kind | h(t)+1,0 | A02 |
| let | structural | A03 |
| literal.read | 1,0 | A01,02,03,05,07,08,09,11 |
| local.read | 1,0 | A03–06,10 (A06 refused) |
| match.heads | structural | A03 matched/failed preceding head |
| match.unmatched | structural | A04 |
| return.transfer.propagate | structural | A03 return, A04–11 original terminal |
| sub.natural | a+b+a+4p+2(m+1), bits(max(0,x−y)) | A01 truncated underflow; A08 funded sizing C short |
| sub.wrong-kind | h(x)+h(y)+1,0 | A02 |
| top.entry | 1,0 | A01–11 |
| tuple.form | s+j+1,j+1 | A01,02,03; A09 joint shortage |

INFERENCE: all 18 priced rows have a paid example. All five structural record subtypes occur. A12 establishes only one report kind. This is not full coverage of every optional member or values; pre-entry classes other than missing grant, fresh constructor tag vs hit, absent-seeded zero, zero-arity empty tuple creation (hit), Compare greater/early difference, repeated visit at same written site, nested mid-primitive pending stop etc. are unrepresented. A counted loop cannot occur in this edition and is explicitly refused, so “every line” cannot mean a loop line. A successful self-tail replacement is A03's finite stand-in. Work-only rows with C=0 cannot have a construction refusal. A construction deficit is not measured at an unfunded natural arithmetic WorkCheck. HostStop/cache/cleanup/transport are not ordinary semantic cuts and have no run in the twelve. No assertion of minimal total panel cardinality; starts are small comprehensible examples, multiplexed positive cases to cover every price row.
