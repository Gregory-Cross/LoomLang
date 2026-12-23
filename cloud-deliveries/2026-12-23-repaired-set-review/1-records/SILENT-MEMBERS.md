# Members that the page doesn't give

Column "page" says what EDITION.md, the contract in descriptor.json or PROGRAM-INPUT.md support. "Record" names one old document (of the 163) that taught the shape. All 196 old records then came out byte for byte from the program.

| Member of a line | What I learned | Old record | Page |
|---|---|---|---|
| private-event: the list of members | activation, attempted_debit, balances_before, committed_pair, committed_prefix_before and _after, debit_attempted, deficits, definition, event, event_debit, fragments, held_account, holds_consumed, holds_reached, holds_released, initial, latest_debit, occurrence, outstanding, pending_arguments, phase, request_prefix, requested, settled, site, source, start_context, terminal, trail_prefix, visit | a3a-runs-its-twelve-forms | contract 92 asks for the content ("full A1 record"). Names: only requested, attempted_debit, debit_attempted, request_prefix, fragments, event_debit, terminal |
| pending_construction | there only when it isn't empty | same | silent |
| pending_primitives | there when it isn't empty, and always before a quote | stop-before-quote-at-an-add | silent |
| pending_loops | always [] and only before a quote | stop-before-quote-at-an-add | silent. No loop exists in this edition |
| committed_pair, committed_prefix_after | after the event's own Commit, while balances_before is before it | a3a-runs-its-twelve-forms | silent (in terminal.stop the page fixes it) |
| pending frame | site, activation, child (occurrence name), position from 1, completed. Arguments: target. Formations: event, contribution_reads. Primitives: event | a3a-runs-its-twelve-forms | contract 92 fixes the content. Names silent. position from 1: contract 58 |
| completed operand of a frame, source.operands | position, reference, paid_event or origin alone, and site of the written child. In pending_arguments no site | a-none-from-a-bare-none-names-its-own-analysis | E3-a fixes "structural origin alone" |
| paid_event | activation, commit_ordinal, definition, occurrence, site, visit | all | silent |
| origin of a bare none | activation, definition, occurrence, origin "Q-CaseNone", site, visit | same as above | contract 66 fixes the content |
| source of each event | entry: binder, handle, reference. literal: literal, reference. local: the whole binding. call: child_sites, formals, target. case: also choice, count, alternative | a-loop-that-ends | E3-c fixes bound_at_prefix and bound_by_commit |
| fragments of Quote | operand_headers with contribution, kind, width, and arity for length only. contribution_reads and arity for formations. prepayment for calls. natural_add_price, natural_sub_price, wrong_kind_add_price, wrong_kind_sub_price, b8_price | prices-of-compare, wrong-kinds-in-sub | the numbers follow the rows. Names silent. wrong_kind_*_price is named in PROGRAM-INPUT.md |
| WorkCheck, PairCheck, holds | affordable. work_affordable, construction_affordable. pair, unreserved, replaces | cut-of-construction-in-a-case | construction_affordable and replaces are in E3-e |
| size_pass, width_evidence | classification, deficit_image, exact_deficit, exact_width, minimum, possible_widths, symbolic_deficit. Kind "set" for add and for sub with a gap of two or more, else "interval" | cut-of-work-in-sub-much-wider | E3-b fixes S, D, the three classes and the binding. Names silent |
| SizePass | the name, construction, digit_reads from digit 0 upward, left before right | a3a-runs-its-twelve-forms | "measure exact c read-only". Order silent |
| ConstructionCheck | affordable false, deficit | cut-of-construction-after-sizing | name fixed |
| PositionCheck | its place after FullHold, arity, in_range, index, tuple, accesses (index-value, empty when skipped) | get-inside-and-outside | when the index is read is fixed in E3-b. Names silent |
| Stage, Commit.publication | reference with bindings, slots and header, or route, result_source, accesses, width, binary_digits (high digit first), natural, order_witness, payload_source | a3a-runs-its-twelve-forms | silent. order_witness: scan fixed in E3-b |
| primitive | route, result_source, position_check, only for add, sub, compare and not before a quote | stop-hold-at-an-add | silent |
| terminal.stop of a cut | axis, limiting_scope "serial-root", phase, site, definition, occurrence, visit | cut-of-construction-in-a-case | silent (E3-e lists the members of an interruption only) |
| access in an analysis or a head | subject-header, payload-reference. pattern-header, pattern-payload-reference, empty-payload-header | a-head-without-child-asks-for-the-empty-tuple | order fixed in contract 80. Words silent |
| access in the projection | access, phase, observer, reference, position from 1, obtained_reference, failure_argument | same | words, order and failure_argument fixed |
| subject_header, choice, expected, observed | an object with kind. [name, count]. [name, count, number] | a-head-tests-every-tag-below-the-first | silent |
| binding, substitution, discarded_bindings | activation, rule, parameter_position, payload_depth, argument_reference, argument_paid_event, argument_origin, bound_at_prefix, reference. For an arm also analysis_site, analysis_visit, branch_position, subject_origin, subject_reference | a-rejected-head-leaves-no-binding | argument_origin beside argument_paid_event is fixed |
| meaning_manifest | the two members and no more | all | fixed |

Never seen in an old record and guessed at freeze B, then right in the set: the width evidence of an add with one possible width, the fragments of a stop at the hold of get, length, literal, local, sub and tuple and case (no PositionCheck), the stops before a quote and at a commit of the other kinds.
Guessed wrong: `primitive.route` at the hold of a sub in a wrong kind. I wrote "wrong-kind", the set has "unreached".
