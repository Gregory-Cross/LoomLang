# 0565 independent reader 1 — RETURN

SOURCE checker.py SHA256 3308b3e85c31718db33f082d4b3433142029e5c1e79e359ada0e74e2548057fb (799-line candidate). Read this one file only. No author tests, other source or other reader conclusions. Did not modify candidate. I independently constructed a small E3 plain analysis image, an admitted-shape source start and subject digest, then changed one arm's semantic binder text; both observers accepted wrong text as YES and predicted wrong private evidence. No C execution and no evaluator comparison; the result is a source-correspondence/record prediction counterexample within checker's own declared functional domain, not a native crash claim.

## What yes means (and doesn't)

examine first cuts supported ASCII C tokens, checks closed metadata/array/node shapes, parent/column conventions, reconstructs written-source subject hash and maps source nodes to physical rows, expects exact token patterns for body instructions and limited diagnostic functions, checks canonical first-site/literal-root maps and capacity formulas, then runs a bounded abstract machine with ownership tickets, event costs, visit and activation bookkeeping, transfers, planned cuts and record printer. If no rejection/exception, returns True and a canonical predicted record for the requested observer. CLI says “yes (assuming admitted start)”. The start must already pass authoritative admission/observer review; source digest is not proof of admission. No authentic source binding beyond checked fields; no compiler/platform/physical runtime-helper correctness, transport/storage or actual compiled result established. No supplied record is compared by examine, only prediction returned. Unknown/resource failures, unsupported grammar and genuine rejection all map to False with phase/diagnostic; that is not necessarily wrong computation. Bounded abstract execution is not universal correctness over all starts.

Hardest locus: mapping each written declaration/binder/child to physical rows and cell ownership/producer history, particularly across branching and calls. A digest of source text independent of generated row data does not establish that the decoded rows convey that source. The counterexample below targets exactly one unchecked semantic field: bind_source checks analysis tags/choice, and a local of an arm checks binder-site row and physical slot, but never checks arm row's label against its resolved written name. body_check expects physical control sequence and release slot, not the label. Machine Printer.analysis_line takes the string directly from row arms and copies binding into later local.source. Source correspondence bypassed even though values, physical cells and public result agree.

## Reproduction

Start entry d(p), root analysis r with subject local d.p, choice option, alternative1 branch a reading d.r.b0, else b literal z=0. Offered x = option.1(7) with admitted payload v=7, grant[100,100], both observers (selected a visit1), no external stop. Source shape belongs to plain a3b, one branch with else, no ruled definitions or screened primitive operand. Program table includes ENTRY, subject LOCAL, branch LOCAL, else LITERAL, ANALYSIS root. Source digest independently constructed from explicit written P2-2 ordered record in probe.py. Complete hand image closed instruction/body templates, diagnostic helpers' legal fixed patterns. Correct arm initializer is:

    static const arm arms_4[]={{1,1,"d.r.b0"}};

Change that exact one string only to:

    static const arm arms_4[]={{1,1,"d.other.b0"}};

The source, root, subject digest, choice tag, branch position, binding/dest cells, body and all other text unchanged. d.other.b0 is not the resolved written branch binder; no other declaration by that name exists. Canonical string syntax is valid. This does not rely on malformed input, giant limits, unknown runtime helper, nonstandard C lexing, or assuming that arbitrary strings equal source identifiers.

|Text / observer|YES?|analysis-select and subsequent branch local binder|Public result / selected exact|Predicted record SHA|
|---|---|---|---|---|
|Control ordinary|yes|d.r.b0 both|7|96cf206fd2945bda44bb8ac93551b2164ffdd1a9232b6298fa67c8ab1a48dfa8|
|Control linked|yes|d.r.b0 both|7; [1,0] / [97,100]|62143942d8bab043af4d5d9c72137c0df248dcb429f32ed47de4c67d3c244267|
|Altered ordinary|yes|d.other.b0 both (wrong)|7|f86ef014a76e5e0083471503feb45eb1f0545d44e7e9d1528b35b40fc18c8a59|
|Altered linked|yes|d.other.b0 both (wrong)|7; [1,0] / [97,100]|6df8ef1eaae3a00eb876b7c5d57f8697bf7bcc02f770a1a4075c50cb2e06cdb9|

All four predicted six-line records. Only safe binder names, projections and digests emitted in reader1/probe.log. Actual script output proves checker accepted wrong source label and printed that label; no assertion that actual compiled C was executed. This is not the out-of-domain “authoritative admission missing” case: written-source declaration and scope are valid; changed label is solely generated text.

Fix at bind_source: for each physical copy of each written analysis s, compare its ordered arm label vector to [definition+'.'+s+'.b'+str(j) for j in range(number of written arms)], in addition to tags and physical scope binding. Then source digest plus this check rules out this particular substitution. Preserve control, altered both observers as regression. More broadly every semantic source label, not merely physical slot index or live value, must be checked. Independently prove source mapping completeness rather than infer from a small test.

## Other bounded observations (inspection only)

The parser checks that allowed build-prefix defines are distinct and that the following token moves to another line; not that the expected full defined set is present (image-only product may legitimately have no prefix). A source/ABI certificate must explicitly identify image text versus production prefix mode and bind actual compiler recipe; this is a boundary question, not a separately executed counterexample. The abstract heap keeps blocks and checks tickets but does not model actual recursive refcount/allocator failure, so yes must not imply native memory safety. On Cut it clears abstract ownership lists, not actual physical cleanup; no proof of runtime release sequence. These are limitations consistent with the stated runtime-helper assumption.

Probe q0565/reader1/probe.py, frozen hash in plan.sha256, actual log probe.log, input/control/changed C in scratch. Execution under Python took ~0.056s shell wall; no heavy run. No raw private records kept. NOT RUN: actual evaluator admission, native compilation/execution, broad fuzz/other attack families, full proof, or author repair retry. Verdict RETURN specifically for affirmative source/record mismatch under the checker itself.
