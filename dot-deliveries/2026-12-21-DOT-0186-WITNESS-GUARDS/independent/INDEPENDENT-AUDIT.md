# 0186 independent guard audit

**INFERENCE · PASS for the narrow paper predictions; not a runner or compiler verdict.**
I derived 42 fixed starts in input order from the evaluator pages and
`reference/ocaml/b15-program-starts.json` at public LoomLang
`e16ecadc9603b60efedd6017fb4caf82bba72dd3`. I did not read
`CASES-GUARDS.md` or author predictions before deriving/sealing the hand table.
My separate finite model agreed with the hand table for both observer choices
on all 42 starts. This is 84 observer outcomes, including six pre-entry reports
that purchase no observation. No native evaluator, actual capture, tool exit,
fixture installation, or physical reclamation was tested.

**SOURCE.** Base rules: `docs/spec/evaluator/{GUARDS,MEMBERSHIP,RESULT,CALL,MATCH,UNMATCHED,LINKED-EXACT}.md`
and the B15 route in `reference/ocaml/PROGRAM-INPUT.md:153–163`; declarative
base sites, supplied map keys and grants from the original B15 JSON. Evidence
below preserves the difference between adopted premises and trial T1/GC1/RC0
rules. `DEMAND-CROSSWALK.tsv` points to individual clauses.

## Hand derivations before author comparison

**INFERENCE.** In the table, `E` is the charged invocation of d0; each written
event in these fixed rows has debit (1,0). Values v0, v1, v2, v3, v4, v5 and
v6 denote respectively the pooled empty tuple, natural 0, natural 1,
truth.0(empty), truth.1(empty), ch0.0(empty), and ch0.1(empty). Fixed selectors
all name final d0.n0@1. Write `d/a` for the linked sample’s selected work
debit and available work; its construction entries are both 0. A successful
reached selector uses the available pair right after its Commit. An entered
failure or cut without that Commit has zero selected debit and the final pair.
Pre-entry has **no sample**. Visits below are local to the written site or
qualified test site, not the activation number.

| Start | First dispositive transition and charged prefix | Ordinary result | Linked d/a |
|---|---|---|---|
| G10 / G11 | E, first argument read, inner argument read, inner d2 written call. G10 then pays eight d2 literal/self-call pairs. G11 pays none of these. Next d2.n1 work quote refuses (#9 in act10 / #1 in act2). | Work stop in argument 2 after 20 / 4. The outer vector and guards never become ready. | 0/0 both |
| G01 | E, two original reads of one reference, T1(1)+true, T1(2)+true, written d1 call, d1 body read, returned let read. | Returns v5 after 10; alias does not merge the two original read witnesses. | 1/10 |
| G02 / G03 | After E+two reads, G02 first T1+true then second T1+false; G03 first T1+false (JSON key insertion order does not choose the first). | d1 membership(2)[v6,v6] after 7 / membership(1)[v5,v5] after 5. | 0/13; 0/15 |
| G04 / G05 | E+one read; G04 membership test accepts and condition test returns false. G05 membership test returns false so no condition invocation. | d1 condition(1)[v5] after 6 / membership(1)[v5] after 4. | 0/14; 0/16 |
| G09 | E+two reads; condition passes the ready positions v6,v5 in that order. Its first pattern misses and fallback returns false. | d1 condition(1)[v6,v5] after 5. | 0/15 |
| G12 / G13 | Both pay E, first argument, inner argument and written inner call. G12 has no matching inner rule. G13 adds inner literal 0, outer T1 invocation and false fallback. | Unmatched d2[v5] after 4 / outer d1 membership(1)[v6,v1] after 7. Inner written call, not its terminal leaf, furnished position 2. | 0/16; 0/13 |
| G19 | E, ready read, T1 Commit, then no matching rule in d2. | Unmatched d2[v6] after 3; **not** a d1 guard false report. | 0/17 |
| G25 / G28 / G29 | G25 stops at the selected final read after six paid. G28 stops at inner d2.n1 after paying T1 (third). G29 refuses the T1 quote after two, without an opened test activation. | Work stop in each; distinguish the private event, visit, activation and what held/committed. | 0/0 each |
| G30 / G32 | G30 membership succeeds before condition T1 becomes unaffordable after four. G32 the first condition returns false with exactly zero after four, so no new unaffordable quote. | Work stop / d1 condition(1)[v6] respectively, not interchangeable with W=0. | 0/0 both |
| G34 / G35 | E+argument read+written call+body literal, followed by zero-execution-debit RC0. | Result failure d1/result/[v2] / result-allowance stop. In both, no result is forwarded and the four earlier commits remain. | 0/16 both |
| G36 / G37 | Same R4 names an accepted pooled v5 and rejected pooled v6. G36 takes the final let read after forwarding; G37 does not forward. | Returns v5 after 5 / d1 result failure[v6] after 4. | 1/15; 0/16 |
| G39 / G40 / G41 | Missing-test membership / absent admitted h0 / missing C (not C=0). These are separate pre-entry reasons, not events. | No run, charge, or actual observer projection for any. | — |

Totals, independently conserved for each observer: 11 returns, 16 guard
rejections, two unmatched failures, two result-check failures, seven work
stops, one separate result-allowance stop and three pre-entry reports; 220 paid
events. See `HAND-TABLE.tsv` for all exact source references, first work
stops and final/selected amounts.

## What the fixed panel cannot separate

**PROPOSED.** These independent tiny designs, not installed tests, address
specific gaps in the fixed panel. They are serialized in `PROPOSED-STARTS/`
(packed as `PROPOSED-STARTS.jsonl` in this delivery; regenerate the directory with `make_controls.py`)
and predictions were checked only against the separate desk model. The X IDs
are private support IDs, not author control IDs.

- **Ordering versus cost:** X01/X02 buy the T1 stop frontier directly: G29's
  unpaid T1 and G28's paid T1 both stop, but their samples are ((0,0),(0,0))
  vs ((1,0),(0,0)). X03/X04 run the same named accepting tester on two aliased
  positions with W9 vs W8. The W8 boundary exposes either skipping the second
  test or memoizing its body without a second charge. X05/X05-SORTED make
  `on:[1,0]` (not the fixed G09's ascending construction) produce different
  truth than `[0,1]`; sorting the supplied vector would turn a return into a
  condition failure. X19 makes the **same** qualified T1 site reach visit 2 in
  a recursive activation: caller acts 2,4 and T1 visits 1,2, second sample
  ((1,0),(4,0)).
- **Dispatch and first failure:** X06 rejects a definition-level condition
  before the written quote and before either matching head can be tried.
  This does not test per-head guarded rules, which are outside the B15 route.
  X07/08/09 return wrong truth kind, wrong descriptor, or nonempty payload;
  the model records the logical prefix but predicts a document/tool error
  voiding the entire purchased projection, including a selected earlier T1.
  X10 lets a condition's tester itself be unmatched; its own unmatched
  record survives, not condition(false). X21 runs a successful T1, then W4
  exactly refuses the *written call* leaving no target dispatch; that earlier
  T1 buys ((1,0),(1,0)).
- **Result check and transfer:** X11/X12 distinguish own result-check
  exhaustion of a T1 invocation from its body cut on a nested call's result
  exhaustion. Both use the result-allowance stop; the private T1 settlement
  differs. X13 has the result record reject an obtained truth.0 reference
  before guard truth interpretation; keep d2/result/[truth.0] rather than
  synthesize d1/guard(false). X14 has an inner written checked call forward
  nat.1, then rejects the outer guard; preserve the inner call's origin and
  selected sample ((1,0),(3,0)), not the final balance (0,0). X22 gives the
  checked call W3 so its body refuses before any result-map lookup, despite a
  supplied rejecting row.
- **Admission and paired resources:** X15 places conditions on a definition
  used as an implicit T1. It is out of the B15 document domain, not a live
  test with extra T1 events. X16–18 form truth.1(empty) with matching pooled
  content after Commit at (3,2), or refuse before hold/stage under W4/C0
  (deficits (3,2), work primary) or W7/C1 (deficits (0,1), construction
  primary). The positive event charges even when equal content exists. This
  tests logical accounting only, not actual allocator behaviour.
- **Model boundary:** X20 obtains a new tuple with no supplied result-map
  row by pooled reference. Report **NOT RUN** at that bound premise, not
  guessed reject/exhausted/default/exit. Separately, the top entry with a
  result map is not in the fixed panel; RC0 says "called body" and a future
  fixture must establish entry coverage before reporting its disposition.

**INFERENCE.** Original B15 lacks malformed truth, nonascending condition
positions, paired nonzero quotes, a direct paid/unpaid T1 selection, combined
guard/checked-result cases, a uniform repeated T1 at one site, and a written
quote cut *after* guards (G25 cuts the tail read instead). All existing
selected events are the same final-read occurrence; a checker replacing
historical sample balances by terminal balances on those rows might agree
by accident. Subtle typed evidence cannot be inferred from observer equality.

## What is not proved

**SOURCE / INFERENCE.** `MEMBERSHIP.md:3,5,7` uses supplied admitted premises:
an omitted member guard says sufficient evidence *in this candidate*, not
an implemented post-substitution identity proof. Actual admission of
unrecognised sorts, production guard placement, manifest completeness,
and argument ownership are independent obligations.
`RESULT.md:3,5,9,15,17` separates installed definition build, execution,
result checking, and an independently bounded literal check if invoked; a
prepared RC0 row proves neither real checking nor totality. No fixture here
sets a literal-check tariff, exercises a use-once held account, establishes
physical deallocation, proves exact payload bytes, or installs a result
checker. Private trace obligations (visited site/visit, rule index,
substitutions, ordered references, prior Commit binding, zero stage on
unpaid T1, result phase) and purchaser-visible outcomes must be checked
separately.

## Subsequent read-only check of the author's frozen artifacts

**INFERENCE.** Author prediction data SHA-256
`dc1a59dfd0370ff1d8ebd13d48b9f9756c5c82a7c245299156ef08c03dc08d89`
matched its freeze. After finishing the blind hand/model work, I compared
semantically corresponding fields without opening the baseline answer sheet.
All 84 fixed observer outcomes matched, including 39 linked samples and six
pre-entry reports (both observers). The shared private projections matched on
all 454 attempts (440 paid, 14 work refusals), including site/visit/activation,
phase, balances, holds/debits, 102 ready vectors/origin assignments, 72 test
settlements, 60 written witness lists, 74 matcher decisions including 70
successful substitutions, and 12 reached result-map records. This does not
cover every probe byte or certify every unobserved private field.

For the author's prospective JSON projection panel, my model agreed on all
940 supported samples out of 956 in normalized disposition, delivered
values, fail roles and linked pairs. The supported subset includes eight
agreed NOT RUN dispositions and 50 document errors; it was not 940 accepted
purchases. Sixteen observer outcomes in the proposed nullary-test family
are outside my validator and not compared. These comparisons are to the
author's paper model, not compiled output or original fixture answers.
`AUTHOR-CROSSCHECK.txt` and `AUTHOR-PROPOSALS-CROSSCHECK.txt` preserve the
counts. The mutation ledger balances at 144,560 model evaluations, with
113/138 isolated variants showing an O/X/D/P/M difference on the fixed
panel and 138/138 on the proposal panel. Only 66/138 and 82/138 respectively
show a terminal/configuration/document or linked observer distinction
(O/X/D), so the higher counts may not be presented as observer-only
detection. The smallest witness is relative to the declared finite
enumeration and ordering, not to all Loom programs.
