# What the pages leave open

This checker was written from the pages of edition 3 at commit `feefe95b`. This list names every place where they don't say what a record must hold, and the sentence that is missing.

**How it was made.** Two readers (Claude agents) read the pages separately. They had no evaluator, no source and no record. Each wrote every rule down with its page, and what no page settles. Both lists were merged into the one below, and this file was committed **before** anyone compared it with a record. (The agent that merged them, and that wrote the tests, had seen records in earlier work. It took over what the readers wrote and added no gap of its own.) After that, and only for the places listed here, the checker's author looked at what the reference prints and added the lines "The reference prints". Entries that were found later stand in part E, and the places where a page and the reference really differ in part F. A review of the finished checker corrected A2, A8, B1, B2 and F2, added F3 and moved B6 to F4.

**Words.** ED is `compiler/m2/editions/E3/EDITION.md`, E2 is `compiler/m2/editions/E2/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, all with line numbers. C with a number is that entry of `contract` in `compiler/m2/editions/E3/descriptor.json`. EV is `docs/spec/evaluator`. NN is the owner's text on the new names of 2026-12-22, which is not in main yet. "Both" and "one" say how many of the two readers named the gap on their own.

**The examples** change one start: profile a3b-pair, pool `{"e":["tuple",[]],"none":["case","option",2,0,"e"],"v0":0,"v3":3,"v5":5}`, one handle, no declarations, W=100, C=100, no interruption, entry `d(p)`. Only the body, and what else differs, is given.

## The root of most gaps

ED 150 ends: "What is not named here keeps the members that REF gives it, with the changes that E3-e names." REF is the source of the evaluator. So the meaning of a run is settled by the pages, and the form of a `private-event` line is not: no page lists its members, and none shows a single one of these lines. ED 142–148 does it well for the lines between the events. One more table of that kind, or one worked record, would close part A.

## A. The form of a line

**A1. The members of a `private-event` line.** Both. ED 130, 140–150, C92, E2 118–120.
Named somewhere: activation, requested, attempted_debit, debit_attempted, request_prefix, fragments, event_debit, deficits, terminal, and the pending lists. Not named: the member that says which operation it is, and its values. The operands, the balances before and after, the holds, the value a read or an operation gives, the binder of a read, the new activation of a call.
Shows in: `p`, already in the first line.
Missing in ED, E3-e: "Members of a private-event line. Each has … The table gives what each operation has beside these", with a row for each operation and each way to end.
The reference prints: on every event line batch, start, observer, kind, start_context, `event` (`entry`, `local`, `literal`, `call`, `tuple`, `case`, `add`, `sub`, `compare`, `length`, `get`), definition, occurrence, site, visit, activation, `source` (A11, E1), `initial` (the grant), `balances_before`, `settled`, committed_prefix_before, committed_prefix_after, committed_pair, requested, deficits, attempted_debit, debit_attempted, event_debit, `latest_debit`, `holds_reached`, `holds_consumed`, `holds_released`, `outstanding`, fragments, `phase`, terminal, pending_arguments, request_prefix, `held_account` and `trail_prefix`. The last three are always `[]`, and `outstanding` is always [0,0]. `phase` is the last step: `Commit`, `HostStop`, or the check that failed. Some lines also have pending_construction, pending_primitives, `pending_loops` (E3) and `primitive` (E2). The value and the new activation stand in the fragments Stage and Commit only.

**A2. Fragments.** Both. ED 57, 59, 124, 130, EV/GET 99–105.
Their names and order are settled. Not settled: the member that holds the name, the members of each, the value of `replaces` (the pair or the name of the work hold), what the position check of `get` is called (that it is a fragment, EV/GET 99–105 says), whether the comparison's evidence is a fragment of its own, whether a Commit is both a fragment and `terminal.commit`.
Shows in: `add(p,p)`; `get(tuple(p),p)`; `compare(p,p)`.
Missing in ED, E3-e: a table "Fragments" with a row for each name.
The reference prints: the name stands in `phase`. Quote has `requested` and the reads and terms of A12 and A14. WorkCheck has `affordable`, PairCheck `work_affordable` and `construction_affordable`. WorkHold and FullHold have `pair` and `unreserved` (what is left beside the hold), and a FullHold after a WorkHold has `replaces`: its pair [w,0]. SizePass has `construction` and `digit_reads`, ConstructionCheck `affordable` false and `deficit`, HostStop `after`, `cause` and `outstanding`, Release `pair`. The position check of `get` is a fragment `PositionCheck` between FullHold and Stage, with `tuple`, `index`, `arity`, `in_range` and `accesses`. The comparison's evidence stands in Stage. Stage has the result (A13). Commit has `debit`, `paid_event` and `publication`, which repeats Stage without its `phase`. The Commit is both a fragment and `terminal.commit`.

**A3. `terminal.stop` of a refused event.** Both. ED 128, 150.
ED 128 lists the members for an interruption only. ED 150 copies this object "member for member" into every `analysis-subject-cut`, so two kinds of line hang on it. Open: whether it has phase, committed_prefix, committed_pair, requested and deficits beside axis and the site.
Shows in: `p` with W=1. With an analysis around it the object stands twice.
Missing after ED 130: "The `terminal.stop` of a refused event has exactly the members …".
The reference prints: definition, occurrence, site, visit, `phase` (the check that failed), `axis` and `limiting_scope` (always `serial-root`). No prefix, no pair, no request and no deficits.

**A4. `terminal.commit`, the balances and the prefix.** Both. C92 ("preceding committed prefix"), ED 130 ("through the boundary").
No page gives the members of the commit object, the names of the balances, or says whether an event line counts its own Commit.
Shows in: the first line of any run: 0 or 1.
Missing in ED, E3-e: "The prefix on an event line counts the Commits before the event. `terminal.commit` has …".
The reference prints: `terminal.commit` is the paid event of A7 itself. The event line has both prefixes, committed_prefix_before and committed_prefix_after, so the first line has 0 and 1. committed_pair is the sum after the event. The balances are `initial`, `balances_before` and `settled`. `latest_debit` is the debit of the last Commit, this one included, and [0,0] if there is none.

**A5. `attempted_debit`, `debit_attempted`, `event_debit`, `deficits`, `request_prefix`.** Both. ED 130.
Their values are given only for a stop before the quote, and `deficits` not even there.
Shows in: `p` with W=2, with W=1, and with an interruption under the hold.
Missing in ED 130: a table of these five for the five ways to end.
The reference prints: paid: attempted_debit [w,c], debit_attempted true, event_debit [w,c], deficits [0,0]. Refused: null, false, [0,0] and the deficits. Interrupted under the hold: null, false, [0,0], [0,0]. Before the quote: null, false, [0,0] and deficits null. After the Commit: as paid. request_prefix is `[]` on every line.

**A6. The hold lists.** Both. ED 130 speaks of "empty … hold lists".
Open: their names, the form of an entry, and whether a hold that a Commit uses up is listed.
Shows in: every paid line.
Missing in ED, E3-e: names and entries.
The reference prints: `holds_reached`, `holds_consumed` and `holds_released`, lists of pairs. A paid event has [w,c] in the first two. Addition and subtraction of naturals also have [w,0] in `holds_reached`, before [w,c]. It is in `holds_released` only if the construction is refused. A stop under the hold has [w,c] in the first and the third.

**A7. A paid event and a structural origin.** Both. ED 132 names one member (`activation`), C66 lists (Q-CaseNone, site, visit, activation) without names.
They stand in paid_event, initializer_paid_event, argument_paid_event, subject_origin and in the origins. Also open: whether `subject_origin` is the bare object or wraps it.
Shows in: `let x = p in x`; `tuple(case p of option {else v0})` with input 0.
Missing after ED 132: "A paid event is {…}. A structural origin is {…}."
The reference prints: a paid event is {activation, commit_ordinal, definition, occurrence, site, visit}. A structural origin is {activation, definition, occurrence, `origin`: "Q-CaseNone", site, visit}. `subject_origin` is one of the two as it is, without a wrapper.

**A8. The evidence of an addition or subtraction refused for work.** Both. ED 57, line 68 of the page of edition 1, descriptor `work_short`.
What is kept is settled: the possible widths S, the deficits D, min D, the status, the bound on the deficit. Which S are intervals and which are sets is settled too (ED 57, EV/SUB 28–35), and that D has the form of S (EV/SUB 37: "Map interval endpoints to the interval … map a two-point set memberwise and remove duplicates"). Open: the member names, how a set and an interval are written, the words for the status, the form of max(0,bits(result)−C).
Shows in: `add(v5,v3)` with too little work, for C=3 and C=4.
Missing in ED 57: the object with its members and one example.
The reference prints: in the WorkCheck fragment `size_pass`: "unreached" and `width_evidence` {`possible_widths`, `deficit_image`, `exact_width`, `exact_deficit`, `minimum`, `classification`: "sufficient", "short" or "undetermined", `symbolic_deficit`}. S and D are {`kind`: "set", `members`} or {`kind`: "interval", `lower`, `upper`}. Addition always has sets, one member if there is one. Subtraction has a set if a≥b+2 and an interval otherwise, also for a<b, where the page has a set (F2). `symbolic_deficit` is {`C`, `price_row`: "add" or "sub", `expression`: "max(0,bits(left+right)-C)" or "max(0,bits(max(left-right,0))-C)", `operands`, `profile`, definition, occurrence, site, visit}.

**A9. Accesses and digit reads.** Both. PI 204, C54, EV/ADD, EV/SUB.
What is read is settled for compare, get, length, matching and analysis. Open: the member names everywhere. For addition and subtraction also the order of the digits (PI 204 speaks of another profile), whether a subtraction reads all digits when the widths already decide, and whether the second pass, which writes the result, is listed. For `get`, whether the index is one read or one per digit.
Shows in: `add(v5,v3)`; `sub(v3,v5)`; `compare(v3,v3)`.
Missing in ED 57: "The size pass lists … in the order …", and the form of an access.
The reference prints: an access has `access` (its kind), `phase`, `reference` and mostly `position`. A digit read has `position`, `reference`, `index` and `digit`, and in a comparison also `sweep`: "compare". The size pass goes from digit 0 up, left before right, each operand as far as it has digits, and a subtraction reads all of them also if a<b. The pass that writes the result is two accesses `natural-payload` in Stage, one for each operand, without digits. A comparison lists its digits from the highest down, left before right, in `order_witness` {`method`: "digits", `digit_reads`, `first_difference` (an index or null)}, or for different widths {`method`: "width", `widths`, `digit_reads`: []}. The index of `get` is one access `index-value` with its `value`, and the slot it takes is one access `field-slot` in Stage with `position` 1, `index` and `obtained_reference`.

**A10. The waiting frames.** Both. E2 120, ED 130, C92.
E2 describes them in words for another profile. Open: the member names of a frame, of a finished operand and of a contribution read. Whether positions count from 0 or 1. Whether length, get and case open frames. Whether an empty list is written or left out.
Shows in: `length(p)`; `tuple(p,p)`.
Missing in ED, E3-e: E2 120 repeated for this edition, with the members.
The reference prints: a frame has activation, definition, occurrence, site, `child` (an occurrence), `position` (from 1) and `completed`, a call also `target`, all others `event`, a formation also `contribution_reads`. An entry of `completed` has `position`, `reference`, `paid_event` or `origin`, and `site` except in a call. A contribution read is {`access`: "argument-contribution", `phase`: "OperandObtained", `position`, `reference`, `contribution`}. Tuple and case stand in pending_construction, add, sub, compare, length and get in pending_primitives. pending_arguments is always written, the other two only if they are not empty (but see E3).

**A11. The source of a read.** Both. ED 71, EV/LOCAL, EV/ANALYSIS.
Open: the members of a local read that say where the binding came from (parameter, let, branch, rule), whether a refused read has `bound_at_prefix` too, and what a literal read shows.
Shows in: `d(p)=f(p)`, `f(q)=q`; `p` with W=1.
Missing after ED 71: "The event of a read has the member …, on every ending."
The reference prints: a member `source`, the same on every ending. Read of a parameter: `binder` ("d.p"), `reference`, `bound_by_commit`. Of a let: `binder`, `reference`, `activation`, `let_site`, `bound_at_prefix` and `initializer_paid_event` or `initializer_origin`. Of a branch and of a pattern variable: the object `binding` and the entry of `substitution` of A16. Literal: `literal` (the label) and `reference`. Entry: `handle`, `binder`, `reference`.

**A12. The price in the Quote.** Both. E2 114–118, C52, C54.
`operand_headers`, `wrong_kind_add_price` and `wrong_kind_sub_price` are named for another profile. Nothing is named for the natural rows, for compare, get and length, or for the header of a case.
Shows in: `compare(p,p)`, once with a number and once with a tuple.
Missing in ED, E3-e: a row for each of them.
The reference prints: `operand_headers` for add, sub, compare, length and get, each {`access`: "operand-header", `phase`: "Quote", `position`, `reference`, `kind`, `contribution`}, with `width` for a natural and `arity` for a tuple under length. Tuple and case have `arity` (1 for a case) and `contribution_reads` instead. The terms are `natural_add_price` or `natural_sub_price` {`left_width`, `right_width`, `m`, `p`, `R`, `T`, `work`}, and for compare `b8_price` {`route`: "natural-compare", `a`, `b`, `alpha`, `m`, `p`, `R`, `T`, `gamma`}. Wrong kinds have {`route`: "wrong-kind", `alpha`, `contributions`, `R`, `T`, `gamma`} under `wrong_kind_add_price`, `wrong_kind_sub_price` or `b8_price`. length and get have no terms.

**A13. The result of a selection: route, `result_source`, publication.** Both. E2 63, 118.
"A paid selection records route and result source" names no values. Open: what stands in `publication` for a read, a call, a get and a wrong kind.
Shows in: `get(tuple(p),v0)`; `get(p,v0)`; `length(p)`.
Missing in ED, E3-e: names and values.
The reference prints: in Stage and publication: a read has `reference` only. The entry and a call have `activation`, `definition` and `bindings` (`binder`, `reference`, `bound_by_commit`). Tuple and case have `reference`, `header`, `slots`. add and sub have `reference`, `accesses`, `natural`, `binary_digits` (highest first), `width`. compare has `reference`, `header`, `slots`, `construction` 2, `order_witness` and `payload_source` {`kind`: "admitted-empty-tuple", `reference`}. Their wrong kinds have `reference` and `construction` 0. length and get have `reference`, `accesses`, `route` ("tuple", "in-range", "out-of-range", "wrong-kind") and `result_source` {`kind`: "arity", "field-slot" or "admitted-none", `reference`}, and length of a tuple also `arity` and `width`. A formation has `interned` beside these.

**A14. `ready_arguments` and `prepayment`.** Both. PI 132, EV/CALL 39.
Both are named, but not where they stand, what an entry holds, or what they are at a stop before the quote.
Shows in: any call.
Missing in ED, E3-e: the members of an entry and their place.
The reference prints: `prepayment` stands in the Quote of a call, `ready_arguments` in its rule-selection line. Both hold {`position`, `reference`, `paid_event`} for each argument, and `origin` for a bare none. Before the quote neither is there.

**A15. The sample.** Both. ED 122, C92.
Does the line of the selected event carry the sample for linked-exact, or does it stand in the projection only? If it does, the event lines of the two observers differ in more than `observer`.
Shows in: any start for both observers.
Missing in ED 122: "The event lines of both observers are equal except for …".
The reference prints: no sample on any event line. The private lines for the two observers are equal except for `observer`.

**A16. The parts of `analysis-select` and `rule-selection`.** Both. ED 146–150.
Open: `choice` (the name, or name and count), `binding`, `body` (the occurrence or the full site), `subject_header`, an entry of substitution, discarded_bindings and ready_arguments, and the form of a tag in `expected` and `observed`.
Shows in: `d(p)=f(p)`, where f has the rules `option.1(x) => x` and `y => y`, with input `none`.
Missing after ED 150: a row for each nested object.
The reference prints: `choice` is [name, count]. `body`, `subject_site`, `let_site` and `analysis_site` are {definition, occurrence, site}. A header is {`kind`: "natural"}, {`kind`: "tuple", `arity`} or {`kind`: "case", `choice`, `count`, `alternative`}. `binding` is {activation, analysis_site, `analysis_visit`, `binder` ("d.c.b0"), bound_at_prefix, `branch_position`, `reference`, subject_origin, subject_reference}. An entry of `substitution` or `discarded_bindings` is {activation, `argument_paid_event`, `argument_origin` (bare none only), `argument_reference`, `binder` ("f.r1.y"), bound_at_prefix, `parameter_position`, `payload_depth`, `reference`, `rule`}. A tag is [name, count, number]. The accesses are `subject-header` and `payload-reference` in an analysis, `pattern-header`, `pattern-payload-reference` and `empty-payload-header` in a head. Those of an analysis have `phase`: "AnalysisSelection" and `reference`, those of a head `phase`: "RuleSelection", `parameter_position`, `payload_depth` and `reference`. A read of a header in a head also has the `header`, and a read of a payload has `obtained_reference`.

**A17. An access of the projection.** Both. ED 122, C46, E2 63.
The kinds and their order are settled. Open: the member that holds the kind, the name of the slot's number, and whether the access to a slot names the holder, the child or both.
Shows in: `tuple(p)`: three accesses.
Missing in ED 122: "An access is {…}", with the three lines of this example.
The reference prints: {`access`, `phase`: "Projection", `observer`, `reference`}, for a slot also `position` (from 1) and `obtained_reference`: `reference` is the holder, `obtained_reference` the child. In a failure each has `failure_argument`. For `tuple(p)`: `construction-header`, `construction-slot`, `natural-payload`.

**A18. Small forms in ED 134.** Both. `start_context.entry`: the definition or the entry event's site. `meaning_manifest`: whether head_coverage and possible_effects are all of it.
Missing in ED 134: one sentence each.
The reference prints: `entry` is the name of the definition. `meaning_manifest` is exactly head_coverage and possible_effects.

## B. Values that the pages leave open

**B1. A call whose body ends in a bare none.** Both, with **different** guesses. ED 9 ("The record of a bare none names its structural origin alone") and C68 ("Its origin stays structural in every record") against ED 69 ("A nested call supplies its caller-site Commit, even through jumps").
C52 settles it for the operands of a primitive and ED 69 for call arguments. It stays open for a field, a payload, a subject and an initializer: the Commit of the call, the origin inside the called body, or both. C68 speaks for both. It gives the result the Commit of the call as its witness "even for a structurally obtained body result" and goes on: "Retain the body's actual origin in its evidence." It doesn't say on which line.
Shows in: `d(p)=let x = g(p) in x`, `g(q)=case q of option {else v0}`, input 0: `initializer_paid_event` or `initializer_origin`.
One reader would take the Commit, the other the origin.
Missing after ED 69: "The value of a call whose body ended in a bare none is (not) a bare none for the record."
The reference prints: the Commit of the call, alone and everywhere: `initializer_paid_event`, and `paid_event` for a field, a payload, a subject and an operand. Of the origin only the `analysis-select` line in the body tells. If C68 asks for more than that, this belongs in part F.

**B2. The operation's own frame at a stop before the quote.** Both. C92, ED 130 ("Keep the applicable pending stacks").
The operands have returned, but no quote follows. Is the operation's own frame still in its list, or are its operands shown elsewhere, or nowhere?
Shows in: `tuple(v5)` interrupted before the quote.
Missing in ED 130: one sentence.
The reference prints: the operation's own frame is gone. The operands stand in `source.operands` (E1), but those of a call stand nowhere (F3).

**B3. `available` on a cut line after a stop under the hold.** One. ED 140.
Shows in: `case p of option {else v0}` with W=3 and an interruption under the hold of `p`: [2,0] after the release or [1,0] at the boundary.
Missing in ED 140: "`available` is the pair after the line before it."
The reference prints: the pair after the release: [2,0].

**B4. A constructor pattern without a child.** One. C80 needs the payload's header, PI 147 reads "a header only at a constructor pattern".
Shows in: `f` with the rule `option.0 => v0`, input `none`: one access, two or three.
Missing in ED 150: "A constructor pattern without a child reads its slot and the header of the payload."
The reference prints: three: `pattern-header` at depth 0, `pattern-payload-reference` at depth 0, `empty-payload-header` at depth 1.

**B5. `get` under the hold.** One. ED 130, EV/GET 104.
The position check comes after the hold. Does a stop under the hold show it?
Shows in: `get(tuple(p),p)` with an interruption under the hold.
Missing in ED 130: one sentence.
The reference prints: no: Quote, WorkCheck, FullHold, HostStop, Release.

**B6. A refused `get`.** Moved to F4: the page does have the sentence.

**B7. Which naming a record follows.** Both. NN against ED 63, C42, C44, PI 116 and 143, and `names` in the descriptor.
No profile name, edition or digest tells a record with today's names from one with the new names. This checker is told by a switch.
Shows in: `tuple()`: today `"e"` with `interned` true, by the new rule `["formed",1]`.
Missing with the new rule: "From … on, names follow the new rule."

**B8. A start for which nothing is printed, and the observer.** Both. ED 114, 118, PI 54.
The observer is an argument of the evaluator and stands in no start document, and it can decide between a report and a run. After exit 2 there is no line at all. The pages don't say what a reader of records is given then.
Shows in: a selection of visit 0 and a grant without W.
Missing in PI, The document: "The record of a start with exit 2 is empty", and where the observer is read from.
The reference prints: nothing on standard output, and a message on standard error. The checker accepts an empty record if it is right for one of the two observers, and says for which.

## C. Pages that contradict each other

ED 9 asks to report a page that differs from the edition's. Edition 3 states its own rule for each of these, and the checker follows it.

| Subject | Pages | Followed |
|---|---|---|
| Names of formed values | ED 63, C42, C44, PI 116, 143 against NN | the switch, see B7 |
| A bare none out of a call | ED 9, C68 against ED 69 | open, see B1 |
| The first activation | EV/OWNERSHIP 11 and EV/FUNCTION-HOLDINGS 43 count from 0, ED 3 and 132 from 1 | ED |
| The index read of `get` when the headers decide | EV/GET 44, 89 permits it, ED 55 and E2 108 skip it | ED |
| Equal widths compared by identity | EV/COMPARE 19 permits a proof, ED 53 and C54 scan | ED |
| The amount of an ordinary case | EV/CASE 15, 36, 69 has none, ED 23 and C48 say one | ED |
| A bare none as field, payload or call argument | EV/ANALYSIS 107 excludes it, ED 69 accepts it | ED |
| The witness of an argument | EV/ANALYSIS 107 any valid assignment, ED 69 and C76 one fixed producer | ED |
| The hook under the hold | EV/ADD 11 after staging, ED 128 before | ED |
| The locus of branch and pattern faults | descriptor `preentry.loci` "occurrence + branch", ED 97 puts the position beside the locus | ED, as in byte-cases.json |
| A stop before the quote | ED 128 "use … no request", ED 130 "null requested" | the member stands, with null (BYTE-CASES.md 11) |

## D. Where the pages send the reader away

- To the evaluator's source, for the form of a record: ED 116, 122, 130, 134, 150, C38, C46, C54, C60, C82, C92, C112, BYTE-CASES.md 9–15.
- To unpublished papers: "the full A1 record" in C92, C94 and C96. ED 13 says that what these papers decide for the meaning of a start is written out. For the form of the record this is not so.

## E. Found while comparing with records

**E1. The source of an operation.** ED 71, C92 ("ordered child origins").
A11 asks for the source of a read. The pages don't say either how the line of an operation names its operands, or what a call or a case shows beside them.
Shows in: `tuple(p)`; `case option.1(p)`; any call.
Missing after ED 71: "The event of an operation has the member `source` with …".
The reference prints: `source.operands`, for each operand {`position`, `reference`, `paid_event` or `origin`, `site`}, and `[]` for `tuple()`. A case has `choice`, `count` and `alternative` beside it. A call has {`target`, `child_sites` (occurrences), `formals` ("f.q")} and no operands: they stand in `prepayment`.

**E2. The member `primitive`.** E2 118 ("A paid selection records route and result source").
No page names this member, says which events have it, or gives its values when nothing was selected.
Shows in: `add(p,p)` paid, with too little work, and interrupted under the hold; `compare(p,p)`.
Missing in ED, E3-e: "`primitive` stands on the lines of add, sub and compare, with …".
The reference prints: {`route`, `result_source`, `position_check`} on every line of add, sub and compare that has a quote. Refused: all three "unreached". Paid: `route` "natural-add", "natural-sub", "natural-compare" or "wrong-kind", and `result_source` {`kind`: "constructed-sum", "constructed-difference", "order-case" or "admitted-none", `reference`}. `position_check` stays "unreached", and a paid comparison of naturals does not have it. Interrupted under the hold: add and sub of naturals already have their `route`, all others "unreached".

**E3. Empty lists at a stop before the quote.** E2 120 ("the nonempty pending_construction and pending_primitives lists"), ED 130.
By E2 120 an empty list of waiting primitives is left out. No page of this edition mentions waiting loops.
Shows in: `p` interrupted before the quote.
Missing in ED 130: "The line has pending_primitives and pending_loops also when they are empty."
The reference prints: `pending_primitives` and `pending_loops` on this line even if they are empty, `pending_construction` only if it is not.

## F. Where a page and the reference really differ

The checker follows the reference in all of these, so that its true records are accepted. The owner decides which side is right.

**F1. The contribution reads of a formation that is interrupted before its quote.** C92: "A stop before their operation's Quote still has no amount. A formation instead retains the completed contribution reads even when no quote follows." The reads were made when the operands returned (ED 53). The reference's line has the operands in `source.operands`, but no contribution read in any member.
Smallest start: `tuple(p)`, interrupted before the quote of the tuple. Its line is the third.
Places in the checker: `Event.interrupt` in `events.py`, which adds nothing for a formation.

**F2. The possible widths of a subtraction with a<b.** ED 57: "For Sub use {1} if a<b, [1,max(1,a−1)] if equal". The page writes a set here and an interval there, and so does EV/SUB 28–35. The reference prints {"kind":"interval","lower":1,"upper":1} for both, and the deficits D in the same form. The numbers agree, only the form differs. The table `S` in descriptor.json gives every row, also this one, by its first and last number ("first matching inclusive interval"). So it fits the reference here, but it can't tell which rows are printed as sets.
Smallest start: `sub(v0,v3)` with W=3.
Place in the checker: `widths_of_a_difference` in `prices.py`.

**F3. The operands of a call that is interrupted before its quote.** C92: "At each paid, refused or interrupted event preserve … ordered child origins". The line of the call has `source` {`child_sites`, `formals`, `target`}, no `prepayment` because there is no quote, and no waiting frame, because all arguments have returned. So neither the values of the arguments nor their payments stand anywhere on it. For all other operations they are in `source.operands`.
Smallest start: `f(p,v5)`, interrupted before the quote of the call.
Place in the checker: `Machine.call` in `machine.py`.

**F4. What a refused `get` did not reach.** EV/GET 35, for W too small: the record "marks the position check and the result source unreached". EV/GET 74 and 111 say the same, and descriptor.json cites 29–38 for all three rows of `get`, so by ED 9 it counts as this edition's own rule. The reference's line has no such mark: only add, sub and compare have the member `primitive` (E2).
Smallest start: `get(p,v0)` with one unit of work too little.
Place in the checker: `Machine.operate` in `machine.py`, which adds `primitive` for the three only.
