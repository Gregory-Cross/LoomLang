# SOURCE helper boundary (not a claim of full mutation coverage)
The generated image calls the public entry points in runtime/a1.h lines 290–328. Source roles:
- a1_image/a1_root: image and root; wrong root, wrong admission result.
- a1_bind/a1_open/a1_receive/a1_close/a1_abandon/a1_return: activation, argument set and continuation; wrong argument order, activation name, or missed terminal report. Do not plant memory faults.
- a1_step/a1_tail/a1_jump: event, tail replacement, visit and paid order; wrong event price, recurrence path, omitted event.
- a1_enter/a1_select/a1_entered/a1_selected/a1_match/a1_fits/a1_matched/a1_unreached: structural analysis and rule selection; swapped valid arms, wrong tag, wrong structural event and missed nonmatch.
- a1_move/a1_release/a1_live/a1_live_slot: physical liveness and ownership; excluded memory faults, but duplicate/missing logical trace fields distinct from such faults.
- a1_report/a1_record/a1_project/a1_extension/a1_cut/a1_transport: record/projection producers; wrong debit, source location, evidence digit, order, tag, visit, phase, stop.
- a1_at_least/a1_short: allowance compare and deficit; false affordability, wrong deficit.
- a1_nat.h arithmetic helpers: wrong quote, result, width, comparison; not all implemented as plants in this card.
- a1_cell_name/a1_cell_full/a1_full/a1_empty: diagnostic identity helpers; wrong label may be visible only on diagnostics/stop.
INFERENCE: image text correct does not imply runtime records correct. The 81 frozen plants attack numerical or phase evidence at exactly one printer site each, not behavioral memory or control. This is a stratified record-runtime subproblem; full helper mutation coverage NOT RUN.

## Observability limits
A successful complete stream includes private-event records even in ordinary observation, so an ordinary vs linked-exact difference is not automatically a semantic public visibility difference. The public projection alone does not expose every digit read, numeric header or phase. In E3 edition reading/check-reader path is inadmissible (EDITION.md line 15), so a mutation solely of that printer would not be exercised by any admitted E3 start; this is a static reachability argument, not a measured mutant. For example a changed check-reader answer label inside a1_project after if (!o->reading) return true (a1_records.c lines 947ff) does not affect an admitted E3 run, but could misidentify a claim in a profile allowing reading. That cross-edition danger is outside E3 scope. Conversely, a numeric printer field only reached on a specific stopped branch can be a genuine discrepancy yet escape a finite success-only corpus. The data do not prove any of the actually planted unobserved mutations universally invisible.
