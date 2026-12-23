"""Render report from an ordinary-log snapshot; no native actions."""
import json, pathlib,datetime,hashlib
P=pathlib.Path('.')
r=json.loads((P/'SUMMARY.json').read_text());n=r['normal_32MiB'];l=r['large_128MiB_separate']
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
positive=sum(n['exact_positive_by_class'].values())
large_positive=sum(l['exact_positive_by_class'].values())
idx=json.loads((P/'normal-log-archive/INDEX.json').read_text())
withheld=[x['path'] for x in idx if not x.get('parts')]
def table(d):return '\n'.join(f'| {k} | {v:,} |' for k,v in d.items())
def write(name,s):(P/name).write_text(s)
write('REPORT.md',f'''# Card 0305 — Compiler against evaluator on routine E3 candidate programs

**PARTIAL — {positive:,} meaningful exact-byte paired normal observations under the original 32 MiB stream budget; {large_positive} more in a separately frozen larger-budget follow-up.** Both exit zero, report a meaningful matching terminal and have the same recorded whole-stream bytes (equal length, SHA-256 and byte-comparison flag), with no paper-model discrepancy among those counted. The ordinary run is author evidence only. At snapshot {stamp} UTC, {n["ordinary_panel_numbers_seen"]:,}/6,000 pair-number candidates have a build attempt; {n["unresolved_count"]} unresolved observations and {n["duplicate_signature_conflicts"]!r} duplicate-signature conflicts in the original-budget evidence. Known B14 rejection controls and limit stops are not counted as agreement. Missing: the ordinary pair numbers not observed before the log ceased (cause unknown); all detailed stopped-arm work; complete 10-control and 2,000 combined-sanitizer requirements; portable executable number-by-number replay; comprehensive actual *reached* adjacent-form coverage and independent review. No further execution after the separate automated worker safety stop except the already-running unaffected ordinary comparison. The ordinary log stopped updating before the frozen deadline with no final end marker; see RUN-FINAL-STATUS.md. No natural completion or resource-limit termination was established for that process. No native rerun, mutation, sanitizer, or reduction was initiated by the read-only supervisor.

## 1. Scope, source standing and run environment

SOURCE: Card 0305 pins public LoomLang 724fd4f12a90571677c37e7b324894c4d02a4260; the 0308 amendment explicitly binds payloads of prior manifests including 0299's candidate generator and 0302 workshop. All 150 staged input SHA-256 values matched before use, confirmed by the supervisor; INPUT_BINDINGS.json records exact public paths/commits/hashes. The parent acquired the blobs from the named public Git objects. SOURCE-SHA256.txt gives all 28 public compile dependency hashes; the supervisor's read-only rehash of all 28 staged originals matched. No additional source files used in the supervisor's analysis.

SOURCE: original worker's checkpoint binds the Linux-built OCaml evaluator SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad; this matched the earlier workshop Linux build. The bound 0302 workshop report gives OCaml 4.14.1, GMP 6.3.0 and Zarith 1.13, with two library compatibility functions in the staged evaluator (List.find_index and List.filter_mapi), not a public-repository edit. The original worker used GCC Debian 14.2.0-19, Python 3.12.16, ordinary flags -std=gnu11 -O2 -DA1_DEVELOPMENT=0, two thin workshop Linux POSIX compatibility headers in its isolated build area, and no changes to pinned LoomLang sources. The original runtime-object cache was keyed by common translation-unit/header bytes, compiler version, flags and compatibility headers; each program-specific generated C translation unit compiled and linked separately. The recorded cache/image/program hashes are in builds.jsonl, preserving normal lane evidence. This is the **run on Linux by Dot**, not an installed or accepted run, Windows qualification, or independent evaluator implementation proof.

SOURCE: Original freeze (normal excerpt and exact full freeze hash retained) prepared 6,000 numbered pair controls (120 directed parent-child type targets, 50 rounds); 6000–6008 were bounded ordinary self-tail analysis loops of 32,63,64,65,128,257,1024,2048,4096 turns; 6009–6011 were finite non-tail depth controls, 63,64,65 chained callees. E3-a excludes syntactic loop and ruled lane here; these are ordinary self-tail constructions, not an admitted loop syntax claim. Both observers, funded and one predetermined schedule/grant variation per pair candidate. Grant variants sought one below, at and one above on W/C; before-quote, hold, commit phases. Original full limit 1 GiB virtual address space per process, 30s compile timeout, 15s per child/evaluator and 32 MiB stream budget. One common shared build lock, not parallel native builds. Resumed ordinary runs used sequential batches under the same lock without changing cases or caps. Original 32 MiB capped large loops were not retroactively passed; a separately frozen 128 MiB stream budget used the same 1 GiB limit.

SOURCE: E3-d excludes direct or let-body analysis at live primitive operands, including add/sub/compare/get/length. Such cases are expected rejection controls, not admitted comparison successes. Explicit depth limit likewise separate. A build or run with cap, timeout, crash, mismatch, nonzero exit, or wrong paper result is never a positive. Equal stream hashes plus the original harness's recorded exact-byte flag and valid statuses are checked again by the read-only supervisor; actual bytes were not recaptured.

## 2. Frozen counts (ordinary, original 32 MiB budget)

| Quantity | Count |
|---|---:|
| Raw build rows, including resume | {n["raw_build_rows"]:,} |
| Distinct build numbers | {n["distinct_build_numbers"]:,} |
| Raw observer observations | {n["raw_run_rows"]:,} |
| Unique (number, variant, observer) observations | {n["unique_observations"]:,} |
| Duplicate resumed rows | {n["duplicate_observations"]:,} |
| Programs with any observation | {n["programs_with_any_run"]:,} |
| Programs with all expected observations recorded | {n["programs_full_expected_observations"]:,} |
| Programs whose all expected observations are exact meaningful | {n["programs_all_expected_observations_exact"]:,} |
| Programs for which both funded observers exact meaningful | {n["funded_both_observers_exact_programs"]:,} |
| Paper discrepancies | {n["paper_discrepancies"]:,} |
| Positive classification failing cross-check | {len(n["positive_byte_check_not_satisfied"]):,} |
| Expected B14 observations | {n["expected_B14_observations"]:,} |
| Expected B14 programs | {n["expected_B14_programs"]:,} |
| Other tool failures | {n["unexpected_tool_failure_count"]:,} |

| Run class recorded | Observations |
|---|---:|
{table(n["run_classes"])}

INFERENCE: Count only {positive:,} observations from exact-positive classes. Return and stop are separate; no alike tool failure counted as success. In particular B14 controls: both exit 2, with a live-primitive-analysis diagnostic at the same named site (reference pointer formatting differs from child formatting). No record-byte successful comparison is claimed. The per-key duplicate is deduplicated, retaining both original raw row logs. If duplicate signatures conflict, all affected claims must remain open (see SUMMARY.json).

| Exact positive by observer | Count |
|---|---:|
{table(n["exact_by_observer"])}

| Exact positive by grant/schedule variation | Count |
|---|---:|
{table(n["exact_by_variant"])}

Full raw ending pairs and exit-code pairs are in SUMMARY.json. Tool/transport outcomes do not become logical failures. Combined sanitizer or UBSan-only outcomes are reported separately, never merged into normal counts.

## 3. Spread and rare written forms

| Written form | Distinct built programs containing it |
|---|---:|
{table(n["forms_distinct_built_programs"])}

INFERENCE: these are written-form counts from generated program build rows, not proof every written branch executed. {len(n["pairs_written_unique_programs"])} distinct written adjacent pairs, {n["written_pairs_at_least_50"]} with at least 50 distinct built programs. Among programs with both meaningful funded observers, {len(n["pairs_funded_comparable_unique_programs"])} written pairs represented, {n["funded_comparable_pairs_at_least_50"]} at least 50. Neither number alone establishes actual dynamic neighbor coverage; branches may not be selected. The 120 target counts, all observed written edges, and the funded-comparable counts are separately recorded in SUMMARY.json: {n["target_types_at_least_50"]} targeted types have at least 50 distinct built programs; {n["target_funded_types_at_least_50"]} have at least 50 distinct programs with both exact funded observers. The five B14 direct-analysis target classes cannot be admitted E3 primitive operand edges; count rejection controls separately rather than demanding impossible successful reach. No global 50-per-pair execution claim. At the earlier 196-build checkpoint, width boundaries 31/32/33,63/64/65,127/128/129 all had examples (3/4/4,4/4/4,4/4/3 distinct built programs respectively), and written depths 2–13 were observed across that subset. These are checkpoint measurements, not final whole-panel width/depth counts; the final summary records the exact observed written-site distribution.

## 4. Limits and differences

SOURCE: the original budget's four stream cap observations on loop candidates 6007/6008 (both observers) remain explicitly capped. Separately frozen larger-stream arm: {large_positive} meaningful exact returns on those same two multi-thousand-turn starts, both observers, maximum stream {l["max_stream_bytes"]:,} bytes under 128 MiB. This is not success under the original stream limit. The normal maximum recorded stream size is {n["max_stream_bytes"]:,} bytes. The 63-callee chain (6009) returned exact bytes for both observers; the 64/65-callee chains (6010/6011) account for four stated-depth-limit observations, separate from mismatches. The exact special-loop/depth rows and both hashes are in SUMMARY.json. Neither a cap nor the accepted documented compiler depth-stop policy establishes equal complete records for that observation.

INFERENCE: {n["unresolved_count"]} unresolved original-budget observations. Any unresolved observation is listed individually in SUMMARY.json with the original start binding, output hashes/lengths, classification and statuses. No new shrinking was performed by this supervisor. If none are unresolved there is no observed ordinary unexpected difference to shrink; intentional B14 refusals and depth/cap results remain separately documented. The paper model's exact agreement on counted observations does not rule out shared errors in compiler/evaluator or the bounded expected model.

## 5. Stopped controls and checkers

SOURCE: pre-stop aggregate reported by the original worker/coordinator: 8/10 comparison controls completed, all eight reported a detectable different output; remaining two NOT RUN after the automated worker safety stop. No technical mutation code or controls were repackaged or repeated. Required combined address+undefined-behaviour arm: four attempted startup refusals after successful build, before readiness, ENOMEM reserving shadow memory under the mandatory 1 GiB ceiling. No successful combined-sanitizer comparisons; 2,000 requested arm NOT RUN. Separate exploratory UBSan-only completed 26 observer comparisons (14 exact returns, 12 exact stops), no diagnostic reported by original worker; this is not a substitute for the combined arm. These aggregate figures were not independently replayed by this supervisor. See CHECK-BOUNDARY.md.

## 6. Timing, memory, archive and replay

SOURCE: Start time 2026-12-23T03:55:46Z; fixed two-hour deadline 2026-12-23T05:55:46Z. Snapshot time above. Final known status: ceased/unknown at the read-only checkpoint, before the deadline; {6000-n["ordinary_panel_numbers_seen"]:,} pair-number candidates missing. Only completed rows are counted. Raw observed normal build durations sum {n["reported_total_build_row_seconds"]:.3f}s (includes row-reported waits), paired tool execution durations sum {n["reported_total_ref_native_seconds"]:.3f}s, row-level shared waits sum {n["reported_total_wait_seconds"]:.3f}s. These are logged aggregates, not wall time or scalability forecasts. Resumed acquisition logs additionally give batches' active and waiting times, avoiding claims of nine simultaneous native runs. Max reported cumulative child high-water RSS {n["max_reported_child_RSS_KiB_cumulative"]:,} KiB normal and {l["max_reported_child_RSS_KiB_cumulative"]:,} KiB larger arm, distinct from the mandatory virtual limit. The stream cap was reached and classified accordingly. Never infer a memory-limit pass for startup refusal.

SOURCE: normal log archive contains only completed LF-delimited ordinary prefixes from the original budget and separate larger-stream budget; exact SHA-256 and byte lengths of each decoded stream and each text piece in normal-log-archive/INDEX.json. Private-path-bearing logs withheld: {withheld}. Compression is deterministic gzip then base64, not a new test. ARCHIVE-REPLAY.py recovers the log bytes, and analyze_normal.py recomputes the summary without invoking Loom or compiling. Final read-only report/recovery checks are also under a 1 GiB virtual limit. COMMANDS.md gives the read-only replay. Exact one-command *program execution* by number remains missing from the final packet after stopped-arm tooling was withheld; each observed result preserves deterministic number, variant, observer, document hash and both output hashes. Independent reviewer can use the separately bound normal runner once it is available and approved, then compare actual complete captures. No production, installed or external review claim.

''')
write('HANDOFF.md',f'''PARTIAL — Card 0305. At {stamp}, {positive:,} normal meaningful exact-byte observations plus {large_positive} in larger-budget loop controls; {n["ordinary_panel_numbers_seen"]:,}/6,000 pair numbers observed by build. B14 refusal, depth limit and stream limit kept distinct. Ordinary log ceased before the deadline with unknown cause; {6000-n["ordinary_panel_numbers_seen"]:,} pair-number candidates unobserved. Required complete normal breadth, 10/10 comparison controls, 2,000 combined-sanitizer comparisons, portable program replay and independent review not established. Original safety stop honored; this supervisor did no new native execution or stopped-arm work.
Lessons: classify actual complete meaningful outcomes before counting agreement; faithfully preserve capped/unsupported cases instead of broadening an old result. The original 32 MiB and separately frozen 128 MiB loop runs answer different questions. Track actual dynamic coverage separately from written neighbor counts.
New ideas: keep a lightweight, separately reviewed ordinary-only replay path; export authoritative complete record/selected-site summaries so future independent comparisons can derive true reached neighbor coverage without relying on written edges; use per-family bounded useful controls when a combined checker cannot start under the prescribed virtual-memory limit.
Worker division: original author worker performed frozen ordinary run; parent provided completed stopped-arm aggregate status. Separate author-side supervisor read only unaffected ordinary logs, recomputed classifications and source hashes, and packaged evidence. This is not external review. Start time 2026-12-23T03:55:46Z, snapshot time {stamp}; two-hour deadline 2026-12-23T05:55:46Z.
''')
