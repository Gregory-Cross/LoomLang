"""The members of every line of a4-pair, as data. render.py makes MEMBERS.md and members.json from it, check_records.py judges records by it.

A table is (id, title, note, rows). A row is (member, when, form, value). `when` is empty if the member is always there. Members stand in
the order of the record. Forms: number, pair, reference, text, truth, null, [] and {} are themselves; ="x" is the text x; @id is an object
with the members of table id; "list of F"; "F or G"; "map" is an object with free member names.
"""
ALWAYS = ""
WIDTHS = "number or @power"
TABLES = [
 ("private-event", "Line `private-event`", "One line for each reached event. All members are there on every path unless the second column says otherwise. *Commits*, *refused*, *stopped* are the endings of E4-b and E4-e.", [
  ("activation", "", "number or null", "the number of the running activation. The entry has 1, each call takes the next number when it commits. `null` in the entry's own line"),
  ("attempted_debit", "", "pair or null", "the pair paid, if the event commits; else `null`"),
  ("balances_before", "", "pair", "what is left of the grant when the event is reached, after its operands"),
  ("batch", "", "text", "of the document"),
  ("committed_pair", "", "pair", "sum of all debits, with this one if the event commits"),
  ("committed_prefix_after", "", "number", "number of commits, with this one if the event commits"),
  ("committed_prefix_before", "", "number", "number of commits before the event"),
  ("debit_attempted", "", "truth", "true if the event commits"),
  ("deficits", "", "@deficits or null", "see E4-b. `[0,0]` if both checks passed, also at a stop under the full hold. `null` at a stop before the quote"),
  ("definition", "", "text", "of the site"),
  ("event", "", "text", "`entry`, `literal`, `local`, `call`, `tuple`, `case`, `length`, `get`, or the name of the binary operation"),
  ("event_debit", "", "pair", "the pair paid, `[0,0]` if the event does not commit"),
  ("fragments", "", "list of @fragment", "the phases reached, in order; `[]` at a stop before the quote. See the tables of the phases"),
  ("held_account", "", "[]", ""),
  ("holds_consumed", "", "list of pair", "the pair paid, as the only item; `[]` if the event does not commit"),
  ("holds_reached", "", "list of pair", "`[w,0]` if WorkHold was reached, then `[w,c]` if FullHold was reached"),
  ("holds_released", "", "list of pair", "the pair of the Release phase, if there is one"),
  ("initial", "", "pair", "the grant"),
  ("kind", "", "=private-event", ""),
  ("latest_debit", "", "pair", "the pair paid, if the event commits; else the debit of the last commit before; `[0,0]` if there is none"),
  ("observer", "", "text", "`ordinary` or `linked-exact`"),
  ("occurrence", "", "text", "of the site; `entry` for the entry"),
  ("outstanding", "", "pair", "`[0,0]`: at the end of the event nothing is held"),
  ("pending_arguments", "", "list of @pending-argument", "the calls whose arguments are being evaluated, the outermost first. The event itself is never among them. A call leaves the list when its own event is reached, so it is not there while its body runs. But what was pending around the call stays there. The same order and the same rules hold for `pending_construction` and `pending_primitives`. An open analysis or let has no item in any of the lists"),
  ("pending_construction", "there is at least one", "list of @pending-construction", "the tuples and cases whose children are being evaluated"),
  ("pending_loops", "the run stops before the quote", "[]", ""),
  ("pending_primitives", "there is at least one, or the run stops before the quote", "list of @pending-primitive", "the operations, `length` and `get` whose operands are being evaluated"),
  ("phase", "", "text", "the phase that ended the event: `Commit`, `WorkCheck`, `PairCheck`, `ConstructionCheck` or `HostStop`. An interruption after Commit keeps `Commit`"),
  ("primitive", "the event is a binary operation, and the run does not stop before the quote", "@primitive", "not for `length` and `get`"),
  ("request_prefix", "", "[]", ""),
  ("requested", "", "@requested or null", "`[w,c]`. On a refused WorkCheck of a sized row: `[w,s]` if S has the single number s, else `[w,null]`. `[null,null]` on a certified stop. `null` at a stop before the quote"),
  ("settled", "", "pair", "what is left after the event and after every release"),
  ("site", "", "text", "definition, a dot, occurrence"),
  ("source", "", "@source", "where the event takes its values from"),
  ("start", "", "text", "of the document"),
  ("start_context", "", "@start_context", "the same in every line that has it"),
  ("terminal", "", "@terminal", "how the event ended"),
  ("trail_prefix", "", "[]", ""),
  ("visit", "", "number", "how often this site has been reached in the run, this time included"),
 ]),
 ("start_context", "`start_context`", "The document's `context` with nine more members.", [
  ("admission", "", "text", "of the context"), ("admission_map", "", "text", "of the context"),
  ("admitted_input", "", "reference", "the name of the offered value"),
  ("build", "", "text", "of the context"),
  ("canonical_zero", "the pool has the number zero, anywhere", "zero", "`[\"canonical\",\"natural-zero\"]`"),
  ("choices", "", "map", "the count of every choice: those declared and `option` 2, `order` 3, `truth` 2"),
  ("descriptors", "", "map", "of the context: `canonical`, `hash`, `profile`"),
  ("entry", "", "text", "the entry definition"), ("export", "", "text", "of the context"),
  ("grant", "", "map", "the grant object of the document"),
  ("meaning_manifest", "", "@meaning_manifest", "always, since a4-pair is read as a3b-pair"),
  ("offered", "", "list of text", "of the document"), ("program", "", "text", "of the context, the program's name"),
  ("schedule", "", "map or text", "of the context"), ("scope", "", "text", "of the context"),
  ("selection", "", "list of any", "of the document, under both observers"),
 ]),
 ("meaning_manifest", "`meaning_manifest`", "", [
  ("head_coverage", "", "map", "for each definition with rules: `\"all-variable-head\"` if some head has only variables, else `\"coverage-unestablished\"`. `{}` if no definition has rules"),
  ("possible_effects", "", "list of text", "`[\"unmatched-call\"]` if any coverage is unestablished, else `[]`"),
 ]),
 ("source", "`source`, by the event", "", {
  "entry": [("binder", "", "text", "definition, a dot, the parameter"), ("handle", "", "text", "the offered handle"), ("reference", "", "reference", "the offered value")],
  "literal": [("literal", "", "text", "the pool label as written"), ("reference", "", "reference", "the value's name. They differ for the number zero")],
  "local, of a parameter": [("binder", "", "text", "definition, a dot, the parameter"), ("bound_by_commit", "", "number", "ordinal of the commit of the entry or of the call"), ("reference", "", "reference", "")],
  "local, of a let": [("activation", "", "number", "the running one"), ("binder", "", "text", "the site of the let"), ("bound_at_prefix", "", "number", "commits when the let was extended"),
                      ("initializer_origin", "the initializer is a bare none", "@origin", ""), ("initializer_paid_event", "the initializer is no bare none", "@paid_event", "the payment that supplied it"),
                      ("let_site", "", "@place", ""), ("reference", "", "reference", "")],
  "local, of a branch": [("activation", "", "number", "the running one"), ("analysis_site", "", "@place", ""), ("analysis_visit", "", "number", ""), ("binder", "", "text", "site of the analysis, `.b`, position of the branch from 0"),
                         ("bound_at_prefix", "", "number", "commits when the branch was chosen"), ("branch_position", "", "number", "from 0"), ("reference", "", "reference", "the payload"), ("subject_origin", "", "@supplier", ""), ("subject_reference", "", "reference", "")],
  "local, of a rule": [("activation", "", "number", "the callee's, also in `substitution` and `discarded_bindings`"), ("argument_origin", "the argument is a bare none", "@origin", ""), ("argument_paid_event", "", "@paid_event", ""), ("argument_reference", "", "reference", ""),
                       ("binder", "", "text", "definition, `.r`, rule from 0, a dot, the variable"), ("bound_at_prefix", "", "number", "commits when the rule was tried, the call's included"), ("parameter_position", "", "number", "from 1"), ("payload_depth", "", "number", "from 0"),
                       ("reference", "", "reference", ""), ("rule", "", "number", "from 0")],
  "call": [("child_sites", "", "list of text", "the occurrences of the written arguments, without the definition"), ("formals", "", "list of text", "the callee's parameters, each as a binder; also for a definition with rules"), ("target", "", "text", "the callee")],
  "case": [("alternative", "", "number", "the written number"), ("choice", "", "text", ""), ("count", "", "number", ""), ("operands", "", "list of @operand", "the payload")],
  "tuple, length, get and the binary operations": [("operands", "", "list of @operand", "the obtained children in written order; `[]` for an empty tuple. Also there if the event is refused or interrupted")],
 }),
 ("place", "A place: `site` inside an operand, `let_site`, `subject_site`, `analysis_site`, `body`", "", [("definition", "", "text", ""), ("occurrence", "", "text", ""), ("site", "", "text", "definition, a dot, occurrence")]),
 ("paid_event", "`paid_event`: a payment", "", [
  ("activation", "", "number", "the activation in which the event ran. For the entry 1"), ("commit_ordinal", "", "number", "from 1"), ("definition", "", "text", ""), ("occurrence", "", "text", ""), ("site", "", "text", ""), ("visit", "", "number", "")]),
 ("origin", "`origin`: the analysis that returned a bare none", "*Bare none*: the none that an analysis returns when its subject is no case of its choice. A let whose body is bare is bare. So is an analysis whose chosen body is bare, and its `origin` stays that of the inner analysis. A call pays, so its result never is, and neither is a value read through a local.", [
  ("activation", "", "number", ""), ("definition", "", "text", ""), ("occurrence", "", "text", ""), ("origin", "", "=Q-CaseNone", ""), ("site", "", "text", ""), ("visit", "", "number", "")]),
 ("supplier", "`subject_origin`", "The members of `origin` if the subject is a bare none, else those of `paid_event`.", None),
 ("operand", "An item of `operands`, of `completed` in `pending_construction` and `pending_primitives`", "Which payment supplied a value: its own event for a read or an operation; the call's own Commit for a call; the body's for a let; the chosen body's for an analysis.", [
  ("origin", "the value is a bare none", "@origin", ""), ("paid_event", "the value is no bare none", "@paid_event", "the payment that supplied the value"), ("position", "", "number", "from 1"), ("reference", "", "reference", ""), ("site", "", "@place", "the written child")]),
 ("argument", "An item of `prepayment`, `ready_arguments`, and of `completed` in `pending_arguments`", "`completed` of `pending_arguments` follows the rule of an operand: a bare none has `origin` alone there. In `prepayment` and `ready_arguments` it has both.", [
  ("origin", "the value is a bare none", "@origin", ""), ("paid_event", "always in `prepayment` and `ready_arguments`; in `completed` only if the value is no bare none", "@paid_event", "for a bare none the payment that supplied the subject of its analysis; if that subject is itself a bare none, the payment that goes with that one, and so on"),
  ("position", "", "number", "from 1"), ("reference", "", "reference", "")]),
 ("pending-argument", "An item of `pending_arguments`", "", [
  ("activation", "", "number", "in which the call is written"), ("child", "", "text", "the occurrence of the written child being evaluated, also while an event inside it runs"), ("completed", "", "list of @argument", "the children already obtained"), ("definition", "", "text", ""), ("occurrence", "", "text", ""),
  ("position", "", "number", "of the child, from 1"), ("site", "", "text", ""), ("target", "", "text", "the callee")]),
 ("pending-primitive", "An item of `pending_primitives`", "", [
  ("activation", "", "number", ""), ("child", "", "text", "the occurrence of the written child being evaluated, also while an event inside it runs"), ("completed", "", "list of @operand", ""), ("definition", "", "text", ""), ("event", "", "text", "name of the operation, `length` or `get`"), ("occurrence", "", "text", ""),
  ("position", "", "number", "of the child, from 1"), ("site", "", "text", "")]),
 ("pending-construction", "An item of `pending_construction`", "", [
  ("activation", "", "number", ""), ("child", "", "text", "the occurrence of the written child being evaluated, also while an event inside it runs"), ("completed", "", "list of @operand", ""), ("contribution_reads", "", "list of @contribution", "one for each completed child"), ("definition", "", "text", ""), ("event", "", "text", "`tuple` or `case`"),
  ("occurrence", "", "text", ""), ("position", "", "number", ""), ("site", "", "text", "")]),
 ("contribution", "An item of `contribution_reads`", "", [
  ("access", "", "=argument-contribution", ""), ("contribution", "", "number", "h of the value"), ("phase", "", "=OperandObtained", ""), ("position", "", "number", "from 1"), ("reference", "", "reference", "")]),
 ("fragment-quote", "Phase `Quote`, by the row", "", {
  "top.entry, literal.read, local.read": [("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[1,0]`")],
  "call.ordinary": [("phase", "", "=Quote", ""), ("prepayment", "", "list of @argument", "the arguments"), ("requested", "", "@requested", "`[1,0]`")],
  "tuple.form, case.form": [("arity", "", "number", "number of children, 1 for a case"), ("contribution_reads", "", "list of @contribution", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,c]`")],
  "length, get, all rows": [("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,c]`")],
  "add.natural": [("natural_add_price", "", "@old_price", ""), ("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,null]`")],
  "sub.natural": [("natural_sub_price", "", "@old_price", ""), ("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,null]`")],
  "add.wrong-kind": [("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,0]`"), ("wrong_kind_add_price", "", "@wrong_price", "route `wrong-kind`")],
  "sub.wrong-kind": [("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,0]`"), ("wrong_kind_sub_price", "", "@wrong_price", "route `wrong-kind`")],
  "compare, all rows": [("b8_price", "", "@compare_price or @wrong_price", "the latter with route `wrong-kind`"), ("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""), ("requested", "", "@requested", "`[w,2]`, or `[w,0]` for a wrong kind")],
  "the sixteen new rows": [("e4_price", "", "@e4_price or @wrong_price", "the latter for the `.wrong-kind` rows, with route the row's name"),
    ("header_size", "the row is `shr.natural` with b > bits(a)", "@header_size", ""), ("operand_headers", "", "list of @operand_header", ""), ("phase", "", "=Quote", ""),
    ("requested", "", "@requested", "`[w,null]` for a sized row, also if S has one number and also for `shr.natural` with b > bits(a). `[w,c]` for `divmod.zero` and `divmod.short`, `[w,0]` for a wrong kind, `[null,null]` for a certified stop")],
 }),
 ("operand_header", "An item of `operand_headers`", "One for each operand, in order.", [
  ("access", "", "=operand-header", ""), ("arity", "the event is `length` and the operand a tuple", "number", ""), ("contribution", "", "number", "h: the width of a number, else 1"), ("kind", "", "text", "`natural`, `tuple` or `case`"),
  ("phase", "", "=Quote", ""), ("position", "", "number", "from 1"), ("reference", "", "reference", ""), ("width", "the operand is a number", "number", "")]),
 ("e4_price", "`e4_price` of a natural row", "Capital letters come before small ones. The letters are those of table E4-b.", [
  ("K", "`divmod.short`, `divmod.funded`", "number", "max(1, a−b+1)"), ("L", "`divmod.short`, `divmod.funded`", "number", "min(a,b)"), ("R", "all but a certified stop", "number", ""), ("T", "all but a certified stop", "number", ""),
  ("a", "", "number", "width of the left operand"), ("alpha", "", "number", "a+b"), ("b", "", "number", "width of the right operand"), ("divisor_classification", "the operation is `divmod`", "@divisor_classification", ""),
  ("gamma", "all but a certified stop", "number", ""), ("p", "all but a certified stop, also `divmod.zero`", "number", "of the row; the shifts have their own"), ("route", "", "text", "the row's name")]),
 ("divisor_classification", "`divisor_classification`", "", [
  ("classification", "", "text", "`zero` or `positive`"), ("method", "", "text", "`validated-width` if b ≥ 2, `zero-mark` if b = 1"), ("reference", "", "reference", "the divisor")]),
 ("header_size", "`header_size`", "", [("basis", "", "=headers", ""), ("construction", "", "number", "1"), ("size_pass", "", "=unreached", "")]),
 ("wrong_price", "The price of a wrong kind", "", [
  ("R", "", "number", "0"), ("T", "", "number", "0"), ("alpha", "", "number", "sum of the contributions"), ("contributions", "", "list of number", "in order"), ("gamma", "", "number", "1"), ("route", "", "text", "")]),
 ("old_price", "`natural_add_price`, `natural_sub_price`", "", [
  ("R", "", "number", "add: m+1; sub: a"), ("T", "", "number", "4p"), ("left_width", "", "number", ""), ("m", "", "number", ""), ("p", "", "number", ""), ("right_width", "", "number", ""), ("work", "", "number", "w")]),
 ("compare_price", "`b8_price` of two numbers", "", [
  ("R", "", "number", "3"), ("T", "", "number", "4p"), ("a", "", "number", ""), ("alpha", "", "number", "a+b"), ("b", "", "number", ""), ("gamma", "", "number", "1, and 1+2m if a = b"), ("m", "", "number", ""), ("p", "", "number", ""), ("route", "", "=natural-compare", "")]),
 ("fragment-check", "The checks and holds", "", {
  "PairCheck": [("construction_affordable", "", "truth", "c ≤ C, also if the work fails"), ("phase", "", "=PairCheck", ""), ("work_affordable", "", "truth", "w ≤ W")],
  "WorkCheck, passed, and refused for a row that is not sized": [("affordable", "", "truth", ""), ("phase", "", "=WorkCheck", "")],
  "WorkCheck, refused, for a sized row (E4-b), the far row of `shr.natural` included": [("affordable", "", "truth", "false"), ("phase", "", "=WorkCheck", ""), ("size_pass", "", "=unreached", ""), ("width_evidence", "", "@width_evidence", ""),
                                                 ("work_certificate", "the stop is certified", "@work_certificate", "")],
  "WorkHold": [("pair", "", "pair", "`[w,0]`"), ("phase", "", "=WorkHold", ""), ("unreserved", "", "pair", "`[W−w,C]`")],
  "ConstructionCheck, only if it refuses": [("affordable", "", "truth", "false"), ("deficit", "", "number", "c−C"), ("phase", "", "=ConstructionCheck", "")],
  "FullHold": [("pair", "", "pair", "`[w,c]`"), ("phase", "", "=FullHold", ""), ("replaces", "there was a WorkHold", "pair", "`[w,0]`"), ("unreserved", "", "pair", "`[W−w,C−c]`")],
  "PositionCheck, only `get.inside` and `get.outside`": [("accesses", "", "list of @index_access", "one item if j ≥ 1 and bits(i) ≤ bits(j), else `[]`"), ("arity", "", "number", "j"), ("in_range", "", "truth", "i < j"), ("index", "", "reference", ""), ("phase", "", "=PositionCheck", ""), ("tuple", "", "reference", "")],
  "HostStop, at the stop `hold`": [("after", "", "=hold", ""), ("cause", "", "text", "of the schedule"), ("outstanding", "", "pair", "`[w,c]`"), ("phase", "", "=HostStop", "")],
  "Release": [("pair", "", "pair", "the hold that is given back: `[w,0]` after ConstructionCheck, `[w,c]` after HostStop"), ("phase", "", "=Release", "")],
 }),
 ("index_access", "The access of PositionCheck", "", [
  ("access", "", "=index-value", ""), ("phase", "", "=PositionCheck", ""), ("position", "", "number", "2"), ("reference", "", "reference", ""), ("value", "", "number", "i")]),
 ("width_evidence", "`width_evidence`", "S and D of E4-b.", [
  ("classification", "", "text", "`sufficient`, `short` or `undetermined`"), ("deficit_image", "", "@numbers", "D"), ("exact_deficit", "", "number or null", "the number of D if it has only one, else `null`"),
  ("exact_width", "", "number or null", "the number of S if it has only one, else `null`"), ("minimum", "", WIDTHS, "the least number of D"), ("possible_widths", "", "@numbers", "S"), ("symbolic_deficit", "", "@symbolic_deficit", "")]),
 ("numbers", "S and D as written", "", {
  "set": [("kind", "", "=set", ""), ("members", "", "list of number", "increasing, each once")],
  "interval": [("kind", "", "=interval", ""), ("lower", "", WIDTHS, ""), ("upper", "", WIDTHS, "included")],
  "point and interval": [("kind", "", "=point-interval", ""), ("lower", "", WIDTHS, ""), ("point", "", "number", "less than `lower`"), ("upper", "", WIDTHS, "")],
 }),
 ("power", "A number that is not written out", "It means 2^power + plus − minus. Only in a certified stop.", [("minus", "", "number", ""), ("plus", "", "number", ""), ("power", "", "number", "")]),
 ("symbolic_deficit", "`symbolic_deficit` in `width_evidence`", "", [
  ("C", "", "number", "what is left of the construction"), ("definition", "", "text", ""), ("expression", "", "text", "the text `max(0,E-C)` with E of the operation, below. The letter C stays; its number is the member `C`"), ("occurrence", "", "text", ""), ("operands", "", "list of reference", "both, in order"),
  ("price_row", "", "text", "the row's name; for the two old operations `add` and `sub`"), ("profile", "", "text", "`a4-pair`"), ("site", "", "text", ""), ("visit", "", "number", "")]),
 ("work_certificate", "`work_certificate`", "", [
  ("available", "", "number", "W"), ("power", "", "number", "b−1: the price is above 2^(b−1), and that is above W"), ("row", "", "=shl.natural", ""), ("symbolic_deficit", "", "@symbolic_work", ""), ("width", "", "number", "b")]),
 ("symbolic_work", "`symbolic_deficit` in `work_certificate`", "", [
  ("W", "", "number", "what is left of the work"), ("definition", "", "text", ""), ("expression", "", "=a+b+R+T+gamma-W", ""), ("occurrence", "", "text", ""), ("operands", "", "list of reference", ""),
  ("price_row", "", "=shl.natural", ""), ("profile", "", "text", "`a4-pair`"), ("site", "", "text", ""), ("visit", "", "number", "")]),
 ("fragment-size", "Phase `SizePass`", "Not for `shr.natural` with b > bits(a).", [
  ("construction", "", "number", "c"), ("digit_ranges", "", "list of @digit_range", "table E4-b, size pass"), ("phase", "", "=SizePass", ""), ("widths", "the row is `divmod.funded`", "@division_widths", "")]),
 ("division_widths", "`widths` of a division", "", [("quotient", "", "number", ""), ("remainder", "", "number", "")]),
 ("digit_range", "An item of `digit_ranges`", "", [
  ("first", "", "number", "the digit read first; digit 0 has the value 1"), ("last", "", "number", "the digit read last"), ("position", "", "number", "1 or 2, the operand"), ("reference", "", "reference", "the operand's name"), ("sweep", "", "text", "table E4-b")]),
 ("stage", "Phase `Stage`, and `publication` in `Commit`, by the row", "`Stage` has the member `phase` besides, with the value `\"Stage\"`, at its place in the order. `publication` has the same members and values without this `phase`. A `phase` inside another member, as in `accesses`, stays.", {
  "top.entry, call.ordinary": [("activation", "", "number", "the new activation"), ("bindings", "", "list of @binding", "one for each parameter"), ("definition", "", "text", "the entry or the callee")],
  "literal.read, local.read": [("reference", "", "reference", "")],
  "tuple.form, case.form": [("header", "", "@header", ""), ("reference", "", "reference", "the new name"), ("slots", "", "list of reference", "the children")],
  "length.tuple": [("accesses", "", "[]", ""), ("arity", "", "number", "j"), ("reference", "", "reference", "the new name"), ("result_source", "", "@result_source", "kind `arity`"), ("route", "", "=tuple", ""), ("width", "", "number", "bits(j)")],
  "length.wrong-kind, get, all rows": [("accesses", "", "list of @slot_access", "one item for `get.inside`, else `[]`"), ("reference", "", "reference", "the field, or none"), ("result_source", "", "@result_source", "kind `field-slot` for `get.inside`, else `admitted-none`"),
                                      ("route", "", "text", "`in-range`, `out-of-range` or `wrong-kind`")],
  "add, sub and the seven, natural rows other than divmod": [("binary_digits", "", "text", "the result, highest digit first"), ("digit_ranges", "", "list of @digit_range", "table E4-b, emission"), ("natural", "", "number", "the result"), ("reference", "", "reference", "the new name"), ("width", "", "number", "")],
  "compare of two numbers": [("construction", "", "number", "2"), ("header", "", "@header", "choice `order`, count 3, alternative 0, 1, 2 for less, equal, greater"), ("order_witness", "", "@order_witness", ""), ("payload_source", "", "@payload_source", ""),
                             ("reference", "", "reference", "the new name"), ("slots", "", "list of reference", "the empty tuple")],
  "every wrong kind of a binary operation": [("construction", "", "number", "0"), ("reference", "", "reference", "none")],
  "divmod.zero": [("construction", "", "number", "3"), ("header", "", "@header", "tuple of arity 2"), ("reference", "", "reference", "the new name"), ("slot_origins", "", "list of @slot_origin", "two"), ("slots", "", "list of reference", "`[\"canonical\",\"natural-zero\"]` and the dividend's name")],
  "divmod.short, divmod.funded": [("construction", "", "number", "c"), ("digit_ranges", "", "list of @digit_range", "table E4-b, emission"), ("header", "", "@header", "tuple of arity 2"), ("natural_stages", "", "list of @natural_stage", "quotient, then remainder"),
                                 ("reference", "", "reference", "the new name of the tuple"), ("slots", "", "list of reference", "the new names of quotient and remainder"), ("widths", "", "@division_widths", "")],
 }),
 ("header", "`header` of a formed value", "", {
  "tuple": [("arity", "", "number", ""), ("kind", "", "=tuple", "")],
  "case": [("alternative", "", "number", ""), ("choice", "", "text", ""), ("count", "", "number", ""), ("kind", "", "=case", "")],
 }),
 ("natural_stage", "An item of `natural_stages`", "", [
  ("binary_digits", "", "text", "highest digit first"), ("natural", "", "number", ""), ("reference", "", "reference", "the new name"), ("role", "", "text", "`quotient` or `remainder`"), ("width", "", "number", "")]),
 ("slot_origin", "An item of `slot_origins`", "", [("reference", "", "reference", ""), ("source", "", "text", "`descriptor-canonical-zero` first, `obtained-dividend` second")]),
 ("binding", "An item of `bindings`", "", [("binder", "", "text", "definition, a dot, the parameter"), ("bound_by_commit", "", "number", "ordinal of this commit"), ("reference", "", "reference", "")]),
 ("order_witness", "`order_witness`", "", {
  "a ≠ b": [("digit_ranges", "", "[]", ""), ("method", "", "=width", ""), ("widths", "", "list of number", "`[a,b]`")],
  "a = b": [("digit_ranges", "", "list of @digit_range", "from a−1 down to the first difference, or to 0"), ("first_difference", "", "number or null", "the highest place at which the digits differ, `null` if the numbers are equal"), ("method", "", "=digits", "")],
 }),
 ("payload_source", "`payload_source`", "", [("kind", "", "=admitted-empty-tuple", ""), ("reference", "", "reference", "the empty tuple")]),
 ("result_source", "`result_source`", "In `primitive` the kind is `constructed-sum`, `constructed-difference`, `order-case`, `constructed-product` (`mul`), `formed-tuple` (`divmod`), `constructed-shift` (`shl`, `shr`), `constructed-bits` (`and`, `or`, `xor`) or, for a wrong kind, `admitted-none`.", [
  ("kind", "", "text", ""), ("reference", "", "reference", "the result")]),
 ("slot_access", "The access of `get.inside`", "", [
  ("access", "", "=field-slot", ""), ("index", "", "number", "i"), ("obtained_reference", "", "reference", "the field"), ("phase", "", "=Stage", ""), ("position", "", "number", "1"), ("reference", "", "reference", "the tuple")]),
 ("fragment-commit", "Phase `Commit`", "", [
  ("debit", "", "pair", "`[w,c]`"), ("paid_event", "", "@paid_event", "this event"), ("phase", "", "=Commit", ""), ("publication", "", "@publication", "the members of Stage without `phase`")]),
 ("primitive", "`primitive`", "All three are `\"unreached\"` if the event does not commit, with one exception taken over from E3: `add.natural` and `sub.natural` keep their route at a stop under the full hold.", [
  ("position_check", "the event is not a committed comparison of two numbers", "=unreached", ""), ("result_source", "", "@result_source or =unreached", ""),
  ("route", "", "text", "if the event commits: for the seven the row's name; for the old operations `natural-add`, `natural-sub`, `natural-compare`, `wrong-kind`. Else `unreached`, with the exception above")]),
 ("terminal", "`terminal`", "", [("commit", "the event commits", "@paid_event", "this event"), ("stop", "the event is refused or interrupted", "@stop", "")]),
 ("stop", "`stop` in `terminal`", "", {
  "refused": [("axis", "", "text", "`work` or `construction`"), ("definition", "", "text", ""), ("limiting_scope", "", "=serial-root", ""), ("occurrence", "", "text", ""), ("phase", "", "text", "`WorkCheck`, `PairCheck` or `ConstructionCheck`"), ("site", "", "text", ""), ("visit", "", "number", "")],
  "interrupted": [("after", "", "text", "of the schedule: `before-quote`, `hold` or `commit`"), ("cause", "", "text", "of the schedule"), ("committed_pair", "", "pair", "sum of the debits, with this event's after `commit`"), ("committed_prefix", "", "number", "commits, with this one after `commit`"),
                  ("definition", "", "text", ""), ("occurrence", "", "text", ""), ("outstanding_at_stop", "", "pair", "`[w,c]` at `hold`, else `[0,0]`"), ("phase", "", "=HostStop", ""),
                  ("scheduled_stage", "at `hold` and `commit`", "text", "`after_full_hold`, `after_commit`"), ("site", "", "text", ""), ("visit", "", "number", "")],
 }),
 ("private-structure", "Line `private-structure`, by its `transition`", "Common to all: `activation` (the one in which the analysis, the let or the call is written; so in `rule-selection` it is the caller's, and the callee's stands in `callee_activation`), `available` (what is left), `batch`, `committed_prefix` (commits so far), `definition`, `kind` (`\"private-structure\"`), `observer`, `occurrence`, `site`, `start`, `start_context`, `transition`. The place given by `definition`, `occurrence` and `site` is that of the analysis, the let or the call. The tables show the other members; the record has all of them in one order.", {
  "analysis-enter": [("choice", "", "list of any", "name and count"), ("subject_prefix_before", "", "number", "commits when the analysis was entered"), ("subject_site", "", "@place", "the written subject"), ("visit", "", "number", "of the analysis")],
  "analysis-select": [("accesses", "", "list of @analysis_access", ""), ("choice", "", "list of any", ""), ("selection", "", "@selection", ""), ("subject_header", "", "@header or @natural_header", ""), ("subject_origin", "", "@supplier", ""), ("subject_prefix_before", "", "number", ""),
                      ("subject_reference", "", "reference", ""), ("subject_site", "", "@place", ""), ("visit", "", "number", "")],
  "analysis-subject-cut": [("choice", "", "list of any", ""), ("stop", "", "@stop", "the `stop` of the event that ended the run"), ("subject_prefix_before", "", "number", "as in its `analysis-enter`"), ("subject_site", "", "@place", ""), ("visit", "", "number", "of the analysis, as in its `analysis-enter`")],
  "let-extension": [("binder", "", "text", "the site of the let"), ("bound_at_prefix", "", "number", ""), ("initializer_origin", "the initializer is a bare none", "@origin", ""), ("initializer_paid_event", "the initializer is no bare none", "@paid_event", ""),
                    ("let_site", "", "@place", ""), ("reference", "", "reference", "")],
  "rule-selection": [("call_commit_ordinal", "the call was paid", "number", ""), ("callee_activation", "the call was paid", "number", ""), ("failure", "no rule matched", "@rule_failure", ""), ("phase", "", "text", "`RuleSelection`, or `WorkCheck` if the call was refused"),
                     ("ready_arguments", "", "list of @argument", ""), ("rejected", "the call was paid", "list of @rejected", "the rules tried before, in order"), ("selected", "a rule matched", "@selected", ""), ("selection", "", "text", "`matched`, `unmatched` or `unreached`"),
                     ("target", "", "text", "the callee"), ("visit", "", "number", "of the call")],
 }),
 ("natural_header", "The header of a number, in an analysis or a match", "", [("kind", "", "=natural", "")]),
 ("analysis_access", "An access of `analysis-select`", "The second one only if a branch is chosen.", {
  "first": [("access", "", "=subject-header", ""), ("phase", "", "=AnalysisSelection", ""), ("reference", "", "reference", "the subject")],
  "second": [("access", "", "=payload-reference", ""), ("obtained_reference", "", "reference", "the payload"), ("phase", "", "=AnalysisSelection", ""), ("reference", "", "reference", "the subject")],
 }),
 ("selection", "`selection` of `analysis-select`", "", {
  "a branch": [("binding", "", "@branch_binding", ""), ("body", "", "@place", ""), ("kind", "", "=branch", ""), ("position", "", "number", "from 0")],
  "the else": [("body", "", "@place", ""), ("kind", "", "=else", "")],
  "the subject is no case of the choice": [("kind", "", "=Q-CaseNone", ""), ("reference", "", "reference", "none")],
 }),
 ("branch_binding", "`binding`", "The members of `source` for a local of a branch.", None),
 ("selected", "`selected`", "", [("accesses", "", "list of @match_access", ""), ("body", "", "@place", ""), ("rule", "", "number", "from 0"), ("substitution", "", "list of @rule_binding", "in the order of the heads")]),
 ("rejected", "An item of `rejected`", "", [("accesses", "", "list of @match_access", ""), ("discarded_bindings", "", "list of @rule_binding", "those found before the mismatch"), ("failing_position", "", "number", "parameter from 1"), ("failure", "", "@mismatch", ""), ("rule", "", "number", "from 0")]),
 ("rule_binding", "An item of `substitution` or `discarded_bindings`", "The members of `source` for a local of a rule.", None),
 ("mismatch", "`failure` of a rejected rule", "", [
  ("expected", "the reason is `different-tag`", "list of any", "choice, count, number"), ("observed", "the reason is `different-tag`", "list of any", "in the same order"), ("payload_depth", "", "number", "that of the last item of `accesses`; so for `non-empty-payload` it is one more than the depth of the constructor pattern"), ("reason", "", "text", "`non-case`, `different-tag` or `non-empty-payload`")]),
 ("match_access", "An access of a match", "A variable makes no access. A constructor pattern at depth k reads the header of its value (`pattern-header`, depth k). If kind, choice, count or number differ, the rule is rejected and nothing more is read. Else it reads the payload's reference (`pattern-payload-reference`, also depth k, with the case as `reference` and the payload as `obtained_reference`). A child pattern goes on with the payload at depth k+1. Without a child pattern the payload's header is read (`empty-payload-header`, depth k+1, with the payload as `reference`), and it must be the empty tuple's.", [
  ("access", "", "text", "`pattern-header`, `pattern-payload-reference` or `empty-payload-header`"), ("header", "not for `pattern-payload-reference`", "@header or @natural_header", ""), ("obtained_reference", "only for `pattern-payload-reference`", "reference", ""),
  ("parameter_position", "", "number", "from 1"), ("payload_depth", "", "number", "from 0"), ("phase", "", "=RuleSelection", ""), ("reference", "", "reference", "the value whose header or slot is read")]),
 ("rule_failure", "`failure` of an unmatched call", "", [("argument_references", "", "list of reference", "in order"), ("definition", "", "text", "the callee, whose rules did not match"), ("held", "", "[]", "")]),
 ("public-projection", "Line `public-projection`", "The last line of every run that entered.", [
  ("batch", "", "text", ""), ("kind", "", "=public-projection", ""), ("observer", "", "text", ""), ("private_projection_accesses", "", "list of @projection_access", "for a result all its accesses, for a failure those of all arguments in order, for a stop `[]`"), ("projection", "", "@projection", ""), ("start", "", "text", "")]),
 ("projection", "`projection`", "*The text of a value*: a number is its decimal digits; a tuple is `⟨`, the texts of its fields separated by commas, `⟩`; a case is its choice, a dot, its number, `(`, the text of its payload, `)`. There are no spaces. So `⟨2,1⟩`, `⟨⟩`, `option.0(⟨⟩)`, `a.1(⟨7,order.2(⟨⟩)⟩)`. A number is a JSON number only if it is the whole result or a whole argument of a failure.", [
  ("available", "the observer is `linked-exact`", "pair", "what was left right after the selected event's Commit; if it never committed, what is left at the end"), ("failure", "a call was unmatched", "@projected_failure", ""), ("later_readable_state", "", "{}", ""), ("public_actions", "", "[]", ""),
  ("result", "the run returned", "number or text", "a number as a number, anything else as its text, see below"), ("selected_debit", "the observer is `linked-exact`", "pair", "the debit of the selected event, `[0,0]` if it never committed"), ("stop", "the run stopped", "@public_stop", "")]),
 ("public_stop", "`stop` in `projection`", "", {"refused": [("axis", "", "text", "`work` or `construction`")], "interrupted": [("cause", "", "text", "of the schedule")]}),
 ("projected_failure", "`failure` in `projection`", "", [("held", "", "[]", ""), ("payload", "", "@failure_payload", "")]),
 ("failure_payload", "`payload` in `failure`", "", [("arguments", "", "list of any", "each as a result is shown"), ("definition", "", "text", "the callee")]),
 ("projection_access", "An item of `private_projection_accesses`", "Read the shown value from the top. A number is one `natural-payload`. A tuple or case is one `construction-header`, then for each slot in order one `construction-slot` followed by everything of that child. Values met twice are read twice.", [
  ("access", "", "text", "`natural-payload`, `construction-header` or `construction-slot`"), ("failure_argument", "the projection is a failure", "number", "which argument, from 1"), ("observer", "", "text", ""), ("obtained_reference", "only `construction-slot`", "reference", "the child"),
  ("phase", "", "=Projection", ""), ("position", "only `construction-slot`", "number", "from 1"), ("reference", "", "reference", "the value read; for a slot its parent")]),
 ("pre-entry", "Line `pre-entry`", "The only line of a purchase with exactly one ground. The grounds, causes and loci are those of E3-d.", [
  ("batch", "", "text", ""), ("kind", "", "=pre-entry", ""), ("observer", "", "text", ""), ("report", "", "@report", ""), ("start", "", "text", "")]),
 ("report", "`report`", "`category`, `cause`, `detail`, `locus`, `phase` and `subject` always; the extras of table E3-d by the cause.", [
  ("category", "", "text", ""), ("cause", "", "text", ""), ("detail", "", "text", "equal to `cause`"), ("locus", "", "map", "its `kind` and the names of table E3-d"), ("phase", "", "=pre-entry", ""), ("subject", "", "map", "`{\"kind\":\"program\",\"program\":P}` with P the program's name")]),
]
