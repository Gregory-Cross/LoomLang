# 0292 · Stops at chosen points in programs with rules

**PARTIAL — bounded author evidence.** All 100 frozen candidate scheduled starts have matching normalized answers from two separately implemented desk models; 100 schedule-removed controls also agree. The panel has 84 scheduled interruptions, eight work refusals and eight construction refusals. Missing: installed E3 admission and execution, exact wire/private ticket and physical O9 cleanup evidence, and independent reviewer replay. In particular, the stated order of ordinary open frames is logical nesting, not a verified order of physical releases. NOT RUN: reference evaluator, compiler, native code, or any actual host-fault injection.

## Source scope and custody

SOURCE: the twenty public blobs named in the card were obtained at the specified base `7bae139e15a710fc57c1136afbb8a795c8b267cc` of [LoomLang](https://github.com/Gregory-Cross/LoomLang/tree/7bae139e15a710fc57c1136afbb8a795c8b267cc), and 0282's REPORT.md at `b0c7f30fd5433e1006d250c9bb8a565326c93f1e`. The coordinator materialized those exact public files in scratch; this work rechecked all twenty bytestring SHA-256 values before use and again in the runner. INPUT_BINDINGS.json gives every full commit, path and digest. No other source, unlisted earlier start, installed capture, or private input was used. The prior report illustrates the normalized rules model and limitations, not actual execution of any prior starts.

## 1. Boundaries and the rule choice

SOURCE: `compiler/m2/editions/E3/EDITION.md`, E3-b line 26: “One committed written call after obtaining all k arguments, k ≥ 1. Includes callee entry.” Lines 41–42 distinguish structural selection/unmatched from the priced call. E3-c line 69 instructs “Charge the call once before transfer.” `reference/ocaml/PROGRAM-INPUT.md` line 132: “Neither has an event or a price; each leaves `private-structure` records.” Line 138 makes the call's quote (1,0), selection structural, and the match the first complete whole-vector head, in written order. `docs/spec/evaluator/MATCH.md` lines 17–19 state that argument failure prevents the enclosing quote, and a ready unmatched call is paid before trying heads. No extra fee for trying/matching heads, the callee entry, or failure itself.

SOURCE: E3-e lines 120–122: “Reject an unknown or structural target, zero visit, unsupported phase or unavailable hook as a document error before entry.” “The exact after strings are "before-quote", "hold" and "commit".” Thus asking a document to interrupt structural rule selection itself is a document error, not a fourth interrupt phase. After quote means after full hold here, not a free intervening stage. At before-quote there is no quote, assignment or reservation; at hold the full outstanding pair is released once, without Stage or Commit; at commit the event is paid and sample, if selected, kept, with zero outstanding hold. Line 122: “A ruled call interrupted at any of these boundaries gives no matcher line.” In all three cases interrupt before ordinary transfer; previous match attempts remain. A legal but unreached target does not fire.

SOURCE: E3-b line 51: “For a known request (w,c) preserve both positive parts of (w−W,c−C), work first.” That line puts checks before hold and specifies no debit on failure. Before-quote stops before these checks, after-hold and after-commit cannot override a preceding WorkCheck/ConstructionCheck refusal. E3-e 122 expressly preserves the unreached matcher under WorkCheck. An earlier stopping argument prevents every subsequent enclosing quote (E3-b 25), also defeating a later scheduled marker. This does not settle post-work measurement in natural arithmetic; no such starts are included.

SOURCE: E3-c 69 stipulates “No subject-cut on failure. Real cuts close pending subjects inside out.” E3-e B08, line 128: “Accept exactly their n cuts in reverse nesting order” for the remaining subjects. E3-c 71 allows a whole-result self jump, with fresh activation and same depth, ordinary calls increasing depth. E3-e 122 specifies unwinding only live holders at the boundary, under O9. The complete source-required physical cleanup transcript is not determined by a mathematical nesting stack alone.

## 2. Frozen corpus and outcomes

PROPOSED: FREEZE.md, STARTS.jsonl, INDEX.json and both models were sealed before the comparative run (FREEZE-SEAL.txt). This is an exact, small semantic test panel under the cited draft's assumptions, not an oracle certified for a currently installed edition. There are 100 distinct candidate documents even ignoring the start field. Each line is a whole M2-offer-1 candidate document suitable for individual LF/EOF framing; do not feed an entire JSONL file to a single-document intake. K0/H0 are illustrative labels; actual digest and runner-binding evidence remain separate. No forbidden unknown structural target is included in the hundred.

INFERENCE (executed desk evidence):

| Cohort | Starts | Scheduled stops | Work stops | Construction stops | Paid events | Heads actually attempted | B08 subject cuts |
|---|---:|---:|---:|---:|---:|---:|---:|
| S: successful unscheduled | 60 | 60 | 0 | 0 | 254 | 42 | 6 |
| U: unmatched unscheduled | 20 | 20 | 0 | 0 | 80 | 8 | 4 |
| C: allowance precedence | 20 | 4 | 8 | 8 | 48 | 4 | 0 |
| Total | 100 | 84 | 8 | 8 | 382 | 54 | 10 |

INFERENCE: 24 before-quote, 20 after-full-hold, 40 after-commit interruptions. All 20 held pairs are released once; no scheduled matcher at any interrupted call (72 call boundaries; the other 12 targets are priced local/case nodes inside a selected body). The 62 primary matcher lines comprise 54 inspected heads (one each for these actual reached, inspected selections) and eight unreached ready ruled calls. No terminal unmatched failure survives in U: removing the schedule produces 20 failures at the same paid call that the schedule interrupts just before matching. Removing the schedules in S gives all 60 returns. Removing them in C gives 12 work and eight construction refusals. Ten subject-enter lines are closed by ten cuts on the primary panel; no primary select of an interrupted subject. The unscheduled successful subject controls do take the chosen ruled arm. Directly stopping the subject and stopping a reached event in its selected arm are distinct obligations; the latter is not claimed covered here. S007 before actual matching still follows the overlap program, with the mismatch and next winning head verified in the unscheduled controls.

INFERENCE: 478 written sites excluding the implicit top-entry events, 158 written calls, 168 written argument positions. 524 primary normalized rows (442 priced-boundary rows, 62 match lines, ten analysis-enter and ten cuts). All 100 schedule-removed paths independently agree too. No cap, timeout, abort or normalized disagreement. Bounds are 500 reached sites (model A), 5000 explicit tasks (model B), serial 1024 MiB virtual address limit. All 100 primary outcomes preserve exact nonnegative balances, sum of debit pairs, paid event counts, distinct earlier producers at reached call quotes, selected top-entry sample, and B08 subject cut order. Model output is deterministic exact integers.

### Illustrative controls

INFERENCE: grants are (128,32) except the C cohort; table gives settled (W,C) and paid count. See ANSWERS.jsonl for every full row, terminal, attempts and closure.

| Start(s) | Ending | Settled pair(s) | Paid count(s) | Already tried heads |
|---|---|---|---|---|
| S001/S002/S003, direct before-quote/hold/commit | interrupt each | (126,32)/(126,32)/(125,32) | 2/2/3 | 0 |
| S013/S014/S015, inner call while left waits | interrupt each | (125,32)/(125,32)/(124,32) | 3/3/4 | 0 |
| S019/S020/S021, subject call | interrupt each | (126,32)/(126,32)/(125,32) | 2/2/3 | 0 |
| S043/S044/S045, site f.again visit 2 | interrupt each | (122,32)/(122,32)/(121,32) | 6/6/7 | 2 |
| S049/S050/S051, second invocation of wrapper | interrupt each | (119,32)/(119,32)/(118,32) | 9/9/10 | 1 |
| S055/S056/S057, case construction (value 1) | interrupt each | (124,32)/(124,32)/(121,30) | 4/4/5 | 1 |
| U001, before would-be unmatched selection | interrupt at Commit | (125,32) | 3 | 0 |
| U017, self-jump site paid, before transfer and unmatched | interrupt at Commit | (123,32) | 5 | 1 |
| C001, W=2, before-quote | interrupt | (0,32) | 2 | 0 |
| C005/C009, W=2, hold/commit schedule | work refusal | (0,32) | 2 | 0 |
| C013, C=1, held case schedule | construction refusal | (124,1) | 4 | 1 |
| C017, C=1, enclosing call schedule | construction refusal at argument formation | (126,1) | 2 | 0 |

INFERENCE: In S013, the inner argument context closes before the outer pending call context before the caller activation. In S019 the stopped call closes its abstract operands before the outer subject before the activation; the only specified structural cut is the subject's cut. In S045 the replacement has activation ordinal 3, visit 2, the same active depth as its immediate preceding self activation; the older self activation is not a retained caller. In C017 the uncompleted call has zero obtained arguments; the inner case has one obtained child and its own debit remains zero. The outer call does not reach Quote.

## 3. Replay artifacts and interpretation

INFERENCE: model A recursively evaluates an expression tree and traverses each constructor pattern recursively. Model B works by explicit continuation tasks, separately decoding the pool, computing tariffs, advancing sites, flattening each head into tag/empty/bind predicates and maintaining its own stack. Neither imports the other. Both were authored here from the same source premises, not reviewed by an independent external reader. The frozen corpus and predictions precede their comparison; run.py compares every normalized row and terminal, independently audits tree/scope, catalogue, head shape and call arities, verifies logical debits and B08 order. Actual equality of the executed normalization, not a proof that the models have no common errors.

- STARTS.jsonl: complete candidate documents. INDEX.json maps id to group, family, variant, phase, target and allowance. ANSWERS.jsonl: complete normalized predictions, one per input. CONTROLS.jsonl: terminals/row counts of the schedule-removed controls; complete controls regenerated by the models.
- A normalized event row is [event, definition, site, visit, activation, logical-live-depth, price-row, requested pair or null, committed debit pair, settled pair, preceding paid prefix, assigned paid-producer ordinals, obtained logical values, terminal phase or paid, deficit pair or null, released pair list]. A before-quote row classifies an expected site but carries no request or assignment; its supplied logical values do not claim a runtime header inspection. The Python model's mathematical tariff computation is not a claim about when an actual implementation reads storage.
- Each logical-live-depth is one-based (number of live activations, starting with entry); the source zero-based activation depth is this field minus one. The same convention applies in matcher and closure rows. Activation IDs are fresh logical ordinals; they do not stand for exact private IDs.
- Matcher line is [match, caller definition, call site, visit, caller activation, caller logical-live-depth, target, unreached OR [new activation, logical-live-depth, call/jump], obtained argument values, ordered attempts, chosen rule or null, paid prefix]. Each attempt stores zero-based head index, failing one-based parameter position/depth/reason or null, and tentatively bound values. No final match row at interrupted call; a work refusal has unreached with no attempts. The normalized reason strings are not claimed official wire spellings.
- Terminal paid count and committed pair cover the entire prefix; available is the released balance, not the effective allowance while a hold remains outstanding. Terminal `outstanding` refers to the instant of interruption. `linked` is selected debit and immediate post-commit allowance; all starts purchase the top entry, distinct from the schedule target. Ordinary view is the ending and applicable public cause/failure/result, not this private ledger.
- `abstract_close` is the logical reverse-frame closure list: operands with number obtained, live activation, pending subject, selected branch if applicable. It is not a physical owner-ticket release script. B08 subject-cut order is specifically source-required. Unmatched control failure keeps paid arguments and has held=[]; no B08 cut on semantic failure.

PROPOSED: The next reviewer should first replay one matched direct triple, a later self-jump visit and the C001/C005/C009 priority contrast, then all 100 exact documents with an actual public descriptor and separately derived expected private records. See OPEN.md for every material omission. No claim of launch, correctness of an installed compiler, or final independent approval is made.
