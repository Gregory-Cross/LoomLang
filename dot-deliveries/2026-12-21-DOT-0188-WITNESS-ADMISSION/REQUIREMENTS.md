# 0188 | Requirement inventory before model construction

**Status:** paper audit of the E3 admission boundary, not implementation evidence. **SOURCE:** E3 = `compiler/m2/editions/E3/EDITION.md`; PI = `reference/ocaml/PROGRAM-INPUT.md`; CH = `docs/spec/evaluator/CHOICE.md`; CA = `docs/spec/evaluator/CASE.md`; MA = `docs/spec/evaluator/MATCH.md`. Numbers below are pinned-file lines. E3:3 labels the edition a draft; E3:140 grants no execution or qualification. PI:147 describes standing for older trial batches, not a new adoption. "Draft" below means an explicit E3 recipe, not an implementation fact. "Import" means a specifically imported PI rule within its E3 scope. "Open" means the allowed pages do not settle it, or the supplied subset cannot establish it.

**Observable classes:** `D` = invalid document/transport, no canonical rows (exit 2 for invalid, exit 3 for the specified incomplete intake); `G` = independent semantic ground, contributes to exact count; `R` = single-ground located record (exit 0 and no execution); `S` = post-ground, live-site B14 screen (exit 2 and no canonical rows); `A` = admitted to entry only, not a returned result; `O` = order or stage observable. The model records its own diagnostics, not claimed image stderr bytes or probe traces. A row can carry a decisive counterexample locally even if several interacting failures are tested separately.

## Intake and catalogue

| Row | Independent requirement | Class | Source and standing |
|---|---|---|---|
| D01 | Use bare batch/start purchase key. Batch and start are strings. | D | E3:11; PI:9,21,111, draft/import |
| D02 | One nonempty UTF-8 document followed by final LF and EOF; no trailing data. | D | E3:11, draft, M2 file route |
| D03 | Each string is strict UTF-8 Unicode scalars; compare exact spelling, not normalized spelling. | D/O | E3:11; PI:15, import |
| D04 | Raw string controls forbidden. | D | PI:15 via E3:11, import |
| D05 | Input string escapes forbidden. Not the output string rule. | D | PI:15 via E3:11 vs E3:110, import/draft |
| D06 | Reader accepts objects, arrays, strings, canonical decimal naturals, null only; no booleans or negative/fraction/exponent numerals. | D | PI:15 via E3:11, import |
| D07 | Any object key present twice is a document error, including declarations in object form. Written duplicate declarations need ordered pair form. | D | PI:15,29; E3:11,13, import/draft |
| D08 | Context's base fields are required and shaped: admission, admission_map, build, descriptors (canonical/hash/profile), export, program, schedule, scope. Export b, serial-root. | D | PI:22; E3:11,120, import overridden for schedule |
| D09 | No fixture_key, statement, result_maps, admission_mode, rule_mode, guard_mode or reading. Guarded call shape, loop, divmod, answer adapters and nullary calls excluded. | D | E3:11,15; PI:111,115, draft |
| D10 | Exactly one offered handle (array of strings) and plain unary entry. | D | E3:11; PI:27,30,111, draft |
| D11 | Grant object required, subset of W and C, natural values. Absence of object is not a semantic ground. | D | E3:11; PI:28,111, draft |
| D12 | Selection has exactly two strings and a natural for either observer; zero/unknown are not document faults here. | D | E3:11,102; PI:111, draft |
| D13 | Admission map is handle-to-catalogue-reference; dangling mapping malformed, even when unoffered. | D | E3:11,102; PI:26, draft and inference from complete map |
| D14 | builtin_pool required; list may be empty; labels must all resolve. | D | E3:11; PI:111, draft |
| D15 | Catalogue entries have allowed forms only; pool keys unique. | D | E3:13; PI:15,25,113, draft/import |
| D16 | Binary naturals: width positive and exactly digit length; digits only 0/1; high digit one unless single zero; low bit first. | D/O | E3:13; PI:113, draft |
| D17 | Every pool reference exists, even off-root. | D | E3:13; PI:113, draft |
| D18 | Catalogue acyclic, including off-root. | D | E3:13; PI:25,113, draft |
| D19 | Unique content over the whole catalogue, including numeral vs binary spellings of the same natural; kinds distinct, tuples ordered, case includes stored descriptor, ordinal and payload. | D/O | E3:13,59; PI:25,113, draft/inference |
| D20 | Declarations are choice-to-natural object or ordered string/natural pairs; duplicates in ordered form decode before semantics. | D/O | E3:13; PI:29,113, import |
| D21 | Resolve descriptor strings / all document structure before checking operation rows. A malformed unused definition cannot turn into an operation report. | D/O | E3:11,15,75; PI:115–119, draft |
| D22 | Interruption schedule is sentinel or exactly selection/after/cause; separate from observer selection; exact phase alternatives. | D | E3:120–122; PI:125, draft |
| D23 | Interruption target must be known, priced and positive visit; nonentry entry, let and analysis are not priced; a valid target need never execute. | D | E3:102,120–122; PI:125, draft |
| D24 | Bare key is not the descriptor binding. Exact external descriptor/digest/row prerequisites are a separate check. Both E3 names only; legacy routes unchanged. | D/O | E3:7,9,11,100,116; PI:111, draft; no descriptor or harness allowed to test |
| D25 | E3 byte cap / independent transport and storage outcomes; PI open-container limit and diagnostic coordinate/pointer contract. | D/O | E3:11; PI:15,65,137; no resource-bound or production diagnostic claims |
| D26 | Three A04 walks: offered/literal all visits, reserved fresh labels, reserved ground additions separately. Within individual bounds exact total may be greater than any one cap. | D/G | E3:104; PI:65, adopted here by E3 import as trial tool limits; no near-cap execution |

## Written definitions, identity and scope (document lane)

| Row | Independent requirement | Class | Source and standing |
|---|---|---|---|
| W01 | Resolve the declared entry and require a plain root; per definition exactly one root or rules alternative. | D | E3:11,15; PI:30,111,115, draft |
| W02 | Parameter, variable, definition and occurrence names contain no dot; parameter names cannot equal any site in that definition. | D | E3:15; PI:11,53, import |
| W03 | A local has exactly one in-scope identity (not display spelling alone). An out-of-scope name or ambiguous cross-kind display name is malformed. | D | PI:11,53,65 via E3:15, import |
| W04 | Let binder exists only in body, not its initializer; subject and else see no analysis arm binding. | D/O | PI:11,38,53; E3:15, draft/import |
| W05 | Analysis binder indexes **written branch position**, not branch number; scope only that body. | D/O | E3:15; PI:11,53, draft/import |
| W06 | In a ruled body visible binders come from that rule (not its parameters and not a different rule). Variable reference identity carries written rule position. | D/O | E3:15; PI:11,53; MA:13, draft/import |
| W07 | Every written call target exists and has positive matching arity; arguments are ordered child IDs. | D/O | E3:15; PI:53,115, draft |
| W08 | Every literal label and child occurrence must resolve in its own namespace; includes unused definitions. | D | E3:15; PI:53,115, draft/import |
| W09 | Tree (or disjoint family for rules): no cycles, disconnected sites or general sharing. | D | E3:15; PI:53,115, draft/import |
| W10 | Two positions within one prim may name the same child; check its subtree in its written scope and count its written sites once. This does not identify its two reached evaluations. | D/G/O | E3:15,25; PI:115, draft |
| W11 | Disallow written occurrence `entry`; it is the top-entry event's reserved occurrence. | D | E3:15,102, draft |
| W12 | Only enumerated form vectors and supported primitive names; explicit arity and child/reference fields for each form, including pattern 0/1 child form. | D | E3:15; PI:33–47,115–117, draft |
| W13 | Resolve every head, rule body, including beyond first all-variable head, and all named sites, regardless of reachability or grant. | D/G | E3:11,15,106 vs 112; PI:115–119, draft |
| W14 | Name maps have write-order preservation but map keys are not positional identities. Accept reorderings that change no structural premises; branch/rule/argument/tuple positions are written order. | O | E3:11,13,15,25,106,110; PI:11,15, draft/import |

## Grounds lane (only after D)

| Row | Independent requirement | Class | Source and standing |
|---|---|---|---|
| G01 | Missing W, C or both creates one grant ground; present zero is not absent. | G | E3:81,102; PI:57, draft; CH:38 proposed |
| G02 | Missing offered mapping creates one handle ground, not dangling shape error; use entire offered vector. | G | E3:85,102; PI:58, draft; CH:38 proposed |
| G03 | Linked visit zero counts independently of target, including unknown target. Ordinary ignores semantic selection faults, not syntax. | G | E3:82,102; PI:57, draft |
| G04 | Linked unknown definition or occurrence creates one unknown ground. | G | E3:83,102; PI:57, draft |
| G05 | Linked known let/analysis or virtual entry of nonentry definition creates one structural ground; actual top entry is priced. | G | E3:84,102; PI:58, draft |
| G06 | Count built-in redeclaration once per offending row; also a duplicate ground on every subsequent declaration of same name. First occurrence alone is not duplicate. | G | E3:86,104; CH:9,25–26,56, decided uniqueness; count is draft |
| G07 | Distinguish missing from ambiguous. Ambiguous count unavailable: no missing-name or resolved-count grounds. Still check each independent ordinal against its own stored count. | G | E3:104–106; PI:59; CH:40,84, draft |
| G08 | Rooted descriptor outside program for missing name or mismatched resolved count; use stored count in report. | G | E3:87,104; CH:42–46, draft E3; B6 general policy open |
| G09 | Rooted ordinal compared to stored count independently of descriptor; check children below erroneous parent. | G | E3:13,87,104; CH:12,19,32, draft |
| G10 | Walk admitted-input, every written literal and every reserved root; unrooted descriptor/ordinal creates no ground. Count repeated paths and identical label paths reached through repeated slots, not unique content nodes. | G/O | E3:13,104; PI:65,113; CH:34,80, draft E3 vs different rooted-content purchase |
| G11 | Undeclared written constructor vs out-of-range alternative; constructor locus and count only where resolved. | G/R | E3:88–89,106; CA:9–11; MA:50, draft/trial |
| G12 | Undeclared analysis choice is one occurrence ground, not one per branch. | G/R | E3:90–91,104–106; CH:27, draft |
| G13 | Each branch number after first counts duplicate independently of valid range/resolution. Each resolved branch ordinal outside count also counts; include count in duplicate only when resolved. | G/R/O | E3:91,104–106; PI:59; CH:29–30, draft |
| G14 | Without else, if resolved count not fully covered by distinct valid ordinals, one incomplete-coverage ground. Else suppresses only that ground. | G/R | E3:92,106; CH:19,31,59, draft count; decided omission premise |
| G15 | Empty rule list one ground per written definition. | G/R | E3:93,106; MA:42, decided refusal, draft E3 locus/count |
| G16 | One arity ground per head mismatch, still check every written pattern. | G/R | E3:94,106; MA:44, draft/trial |
| G17 | Count duplicate variables across parameters and nested payload patterns, later mentions only; reset per head. | G/R/O | E3:95,106; MA:3,44, E3 draft count/locus |
| G18 | Undeclared constructor-pattern choice vs out-of-range resolved ordinal, including nested positions. | G/R | E3:96–97,104–106; MA:44, draft |
| G19 | In a3a-pair, each written analysis lacks analysis row and each ruled definition lacks rule-selection row, even unreachable/dead/empty. Not an a3b-pair ground. | G/R | E3:9,98,106; PI:117–121, draft |
| G20 | No E3 legacy formation/prediction, G28, recursion, unmatched-call or unknown-profile ground; unknown profile dispatched elsewhere, not silently admitted. | G/D | E3:7,75,100; PI:65,69–70,119–121; CA:77–88, draft boundary |

## Decision, ordering and liveness

| Row | Independent requirement | Class | Source and standing |
|---|---|---|---|
| R01 | Every document failure precedes grounds. Cap crossing is a document/walk failure, not a ground. | D/O | E3:75,104; PI:65, draft/import |
| R02 | 0 grounds proceeds to B14; exactly 1 emits one located report at exit 0, no debit, event, sample or projection; ≥2 exit 2 with exact count and void prefix, no chosen first report. | G/R/S/O | E3:75,77,108; PI:55,65,119, E3 draft; CH:40,62,84 no priority globally |
| R03 | Exact report envelope and every locus/extra in E3 table. Cause equals detail; subject uses context.program; phase pre-entry. No extra members. | R | E3:77–98,102–106,110, draft |
| R04 | Root origin is input(handle,reference), literal(definition,occurrence,reference,site), or builtin(reference). Give root reference, offending label, inclusive path, stored count and related tag fields. | R/O | E3:87,104, draft |
| R05 | Positions: declaration, branch, rule, payload depth zero based; parameter one based; duplicate locus later occurrence. Preserve written indices, do not use sorted descriptor order. | R/O | E3:104–106,110; PI:113; MA:13, draft |
| R06 | Canonical output object keys UTF-8-byte sorted at all depths; preserve arrays and normalization; compact UTF-8 with LF exactly once; emit decimal naturals and escape allowed double quotes/backslash only. | R/O | E3:110; PI:72, E3 draft. E3 has no input escape, so output escapes have no independent reachable case from these inputs. |
| R07 | All semantic grounds evaluated before B14; if a3a analyses exist they already contribute missing rows. | G/S/O | E3:75,108,112; PI:121, draft |
| S01 | Start liveness from entry; fixed point over calls in live sites. Uncalled definitions can be fully validated yet B14-inactive. | S/O | E3:112; PI:67, draft |
| S02 | Ruled bodies through first all-variable head inclusive; later bodies not screened, earlier patterns not value-predicted. Plain entry and live alternatives included irrespective of grants or subject. | S/O | E3:112; PI:67, draft; MA:54 evidence for first-match premise |
| S03 | Inspect both ordered operands of Add/Sub/Compare/get and sole length operand; peel let bodies only; direct or peeled case analysis rejects. Do not peel initializer, calls or local binding. | S/O | E3:112; PI:121, draft |
| S04 | Exclude analysis-as-direct/peeled operand on the named B14 operations only. No blanket exclusion on tuple fields, case payloads, call arguments or analysis subjects; no value computation to decide. | S | E3:65,112; PI:119–121, draft |

## Non-executable or externally dependent items to keep visible

| Row | Premise and smallest missing evidence | Reference |
|---|---|---|
| O01 | External actual descriptor, S3 A04 site detail, byte-case fixture and production diagnostic text are not in the allowlist. Can classify an exact count locally; cannot certify real stderr string, support routes or actual row binding. A valid payload with changed descriptor-byte digest needs the separately pinned binding mount to decide. | E3:7,9,104,108,110,116 |
| O02 | Exact ordering among independent grounds is not a purchased E3 observable: count or sole ground only. PI:137–145 says what a particular probe exposes, but supplies no E3 traversal order aggregate beyond written positions and lexical completion. Multiple concurrent document-shape failures have no general priority rule in E3. | E3:75,104–110; PI:65,137–147; CH:62,84 |
| O03 | Zero choice count and empty names/strings: natural includes zero, only explicit name restriction is no dot for listed identities. Try a shape-valid zero-count/no-branch analysis and empty entry ID/name components. Accept under literal rules; ask for explicit exclusion if intended. An extra ordinary document/context key outside named exclusions is not settled from the allowlisted examples/text. | E3:11,13,15,106; PI:11,15,29,53; CH:12 |
| O04 | Content-path multiplicity in E3, unique-node defect identity in the separately purchased rooted-content lane, and B16 first situated refusal are not interchangeable. Do not port one count or precedence to another; need the other route's spec and expected records. | E3:104; CH:78–84 |
| O05 | Document acceptance ends at permission to attempt entry. Installation content, actual run, branch/match behavior, payments, selected event sample, interruption, holder/cleanup, probe stream and later projection are different obligations with no coverage here. | E3:17–71,114–128; PI:72–84,129–145,210–222; CA:21–49; MA:11–38 |
| O06 | Walk/UTF-8/resource boundaries are documentary unless expressly covered by a small model control. No near-cap transport, large-number, size exhaustion or production reproduction. | E3:11,104; PI:15,65,84 |
