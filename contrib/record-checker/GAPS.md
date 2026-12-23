# What the pages leave open

This checker was written from the pages of edition 3 at commit `feefe95b`. This list names every place where they don't say what a record must hold, and the sentence that is missing.

**How it was made.** Two readers (Claude agents) read the pages separately. They had no evaluator, no source and no record. Each wrote every rule down with its page, and what no page settles. Both lists were merged into the one below, and this file was committed **before** anyone compared it with a record. (The agent that merged them, and that wrote the tests, had seen records in earlier work. It took over what the readers wrote and added no gap of its own.) After that, and only for the places listed here, the checker's author looked at what the reference prints and added the lines "The reference prints". Entries that were found later stand in part E.

**Words.** ED is `compiler/m2/editions/E3/EDITION.md`, E2 is `compiler/m2/editions/E2/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, all with line numbers. C with a number is that entry of `contract` in `compiler/m2/editions/E3/descriptor.json`. EV is `docs/spec/evaluator`. NN is the owner's text on the new names of 2026-12-22, which is not in main yet. "Both" and "one" say how many of the two readers named the gap on their own.

**The examples** change one start: profile a3b-pair, pool `{"e":["tuple",[]],"none":["case","option",2,0,"e"],"v0":0,"v3":3,"v5":5}`, one handle, no declarations, W=100, C=100, no interruption, entry `d(p)`. Only the body, and what else differs, is given.

## The root of most gaps

ED 150 ends: "What is not named here keeps the members that REF gives it, with the changes that E3-e names." REF is the source of the evaluator. So the meaning of a run is settled by the pages, and the form of a `private-event` line is not: no page lists its members, and none shows a single one of these lines. ED 142–148 does it well for the lines between the events. One more table of that kind, or one worked record, would close part A.

## A. The form of a line

**A1. The members of a `private-event` line.** Both. ED 130, 140–150, C92, E2 118–120.
Named somewhere: activation, requested, attempted_debit, debit_attempted, request_prefix, fragments, event_debit, deficits, terminal, and the pending lists. Not named: the member that says which operation it is, and its values. The operands, the balances before and after, the holds, the value a read or an operation gives, the binder of a read, the new activation of a call.
Shows in: `p`, already in the first line.
Missing in ED, E3-e: "Members of a private-event line. Each has … The table gives what each operation has beside these", with a row for each operation and each way to end.

**A2. Fragments.** Both. ED 57, 59, 124, 130, EV/GET 99–105.
Their names and order are settled. Not settled: the member that holds the name, the members of each, the value of `replaces` (the pair or the name of the work hold), whether the position check of `get` is a fragment and what it is called, whether the comparison's evidence is a fragment of its own, whether a Commit is both a fragment and `terminal.commit`.
Shows in: `add(p,p)`; `get(tuple(p),p)`; `compare(p,p)`.
Missing in ED, E3-e: a table "Fragments" with a row for each name.

**A3. `terminal.stop` of a refused event.** Both. ED 128, 150.
ED 128 lists the members for an interruption only. ED 150 copies this object "member for member" into every `analysis-subject-cut`, so two kinds of line hang on it. Open: whether it has phase, committed_prefix, committed_pair, requested and deficits beside axis and the site.
Shows in: `p` with W=1. With an analysis around it the object stands twice.
Missing after ED 130: "The `terminal.stop` of a refused event has exactly the members …".

**A4. `terminal.commit`, the balances and the prefix.** Both. C92 ("preceding committed prefix"), ED 130 ("through the boundary").
No page gives the members of the commit object, the names of the balances, or says whether an event line counts its own Commit.
Shows in: the first line of any run: 0 or 1.
Missing in ED, E3-e: "The prefix on an event line counts the Commits before the event. `terminal.commit` has …".

**A5. `attempted_debit`, `debit_attempted`, `event_debit`, `deficits`, `request_prefix`.** Both. ED 130.
Their values are given only for a stop before the quote, and `deficits` not even there.
Shows in: `p` with W=2, with W=1, and with an interruption under the hold.
Missing in ED 130: a table of these five for the five ways to end.

**A6. The hold lists.** Both. ED 130 speaks of "empty … hold lists".
Open: their names, the form of an entry, and whether a hold that a Commit uses up is listed.
Shows in: every paid line.
Missing in ED, E3-e: names and entries.

**A7. A paid event and a structural origin.** Both. ED 132 names one member (`activation`), C66 lists (Q-CaseNone, site, visit, activation) without names.
They stand in paid_event, initializer_paid_event, argument_paid_event, subject_origin and in the origins. Also open: whether `subject_origin` is the bare object or wraps it.
Shows in: `let x = p in x`; `tuple(case p of option {else v0})` with input 0.
Missing after ED 132: "A paid event is {…}. A structural origin is {…}."

**A8. The evidence of an addition or subtraction refused for work.** Both. ED 57, line 68 of the page of edition 1, descriptor `work_short`.
What is kept is settled: the possible widths S, the deficits D, min D, the status, the bound on the deficit. How it is written is not: S as a list or as first and last, the words for the status, the form of max(0,bits(result)−C).
Shows in: `add(v5,v3)` with too little work, for C=3 and C=4.
Missing in ED 57: the object with its members and one example.

**A9. Accesses and digit reads.** Both. PI 204, C54, EV/ADD, EV/SUB.
What is read is settled for compare, get, length, matching and analysis. Open: the member names everywhere. For addition and subtraction also the order of the digits (PI 204 speaks of another profile), whether a subtraction reads all digits when the widths already decide, and whether the second pass, which writes the result, is listed. For `get`, whether the index is one read or one per digit.
Shows in: `add(v5,v3)`; `sub(v3,v5)`; `compare(v3,v3)`.
Missing in ED 57: "The size pass lists … in the order …", and the form of an access.

**A10. The waiting frames.** Both. E2 120, ED 130, C92.
E2 describes them in words for another profile. Open: the member names of a frame, of a finished operand and of a contribution read. Whether positions count from 0 or 1. Whether length, get and case open frames. Whether an empty list is written or left out.
Shows in: `length(p)`; `tuple(p,p)`.
Missing in ED, E3-e: E2 120 repeated for this edition, with the members.

**A11. The source of a read.** Both. ED 71, EV/LOCAL, EV/ANALYSIS.
Open: the members of a local read that say where the binding came from (parameter, let, branch, rule), whether a refused read has `bound_at_prefix` too, and what a literal read shows.
Shows in: `d(p)=f(p)`, `f(q)=q`; `p` with W=1.
Missing after ED 71: "The event of a read has the member …, on every ending."

**A12. The price in the Quote.** Both. E2 114–118, C52, C54.
`operand_headers`, `wrong_kind_add_price` and `wrong_kind_sub_price` are named for another profile. Nothing is named for the natural rows, for compare, get and length, or for the header of a case.
Shows in: `compare(p,p)`, once with a number and once with a tuple.
Missing in ED, E3-e: a row for each of them.

**A13. The result of a selection: route, `result_source`, publication.** Both. E2 63, 118.
"A paid selection records route and result source" names no values. Open: what stands in `publication` for a read, a call, a get and a wrong kind.
Shows in: `get(tuple(p),v0)`; `get(p,v0)`; `length(p)`.
Missing in ED, E3-e: names and values.

**A14. `ready_arguments` and `prepayment`.** Both. PI 132, EV/CALL 39.
Both are named, but not where they stand, what an entry holds, or what they are at a stop before the quote.
Shows in: any call.
Missing in ED, E3-e: the members of an entry and their place.

**A15. The sample.** Both. ED 122, C92.
Does the line of the selected event carry the sample for linked-exact, or does it stand in the projection only? If it does, the event lines of the two observers differ in more than `observer`.
Shows in: any start for both observers.
Missing in ED 122: "The event lines of both observers are equal except for …".

**A16. The parts of `analysis-select` and `rule-selection`.** Both. ED 146–150.
Open: `choice` (the name, or name and count), `binding`, `body` (the occurrence or the full site), `subject_header`, an entry of substitution, discarded_bindings and ready_arguments, and the form of a tag in `expected` and `observed`.
Shows in: `d(p)=f(p)`, where f has the rules `option.1(x) => x` and `y => y`, with input `none`.
Missing after ED 150: a row for each nested object.

**A17. An access of the projection.** Both. ED 122, C46, E2 63.
The kinds and their order are settled. Open: the member that holds the kind, the name of the slot's number, and whether the access to a slot names the holder, the child or both.
Shows in: `tuple(p)`: three accesses.
Missing in ED 122: "An access is {…}", with the three lines of this example.

**A18. Small forms in ED 134.** Both. `start_context.entry`: the definition or the entry event's site. `meaning_manifest`: whether head_coverage and possible_effects are all of it.
Missing in ED 134: one sentence each.

## B. Values that the pages leave open

**B1. A call whose body ends in a bare none.** Both, with **different** guesses. ED 9 ("The record of a bare none names its structural origin alone") and C68 ("Its origin stays structural in every record") against ED 69 ("A nested call supplies its caller-site Commit, even through jumps").
C52 settles it for the operands of a primitive and ED 69 for call arguments. It stays open for a field, a payload, a subject and an initializer: the Commit of the call, the origin inside the called body, or both.
Shows in: `d(p)=let x = g(p) in x`, `g(q)=case q of option {else v0}`, input 0: `initializer_paid_event` or `initializer_origin`.
One reader would take the Commit, the other the origin.
Missing after ED 69: "The value of a call whose body ended in a bare none is (not) a bare none for the record."

**B2. The operation's own frame at a stop before the quote.** Both. C92, ED 130 ("Keep the applicable pending stacks").
The operands have returned, but no quote follows. Is the operation's own frame still in its list, or are its operands shown elsewhere, or nowhere?
Shows in: `tuple(v5)` interrupted before the quote.
Missing in ED 130: one sentence.

**B3. `available` on a cut line after a stop under the hold.** One. ED 140.
Shows in: `case p of option {else v0}` with W=3 and an interruption under the hold of `p`: [2,0] after the release or [1,0] at the boundary.
Missing in ED 140: "`available` is the pair after the line before it."

**B4. A constructor pattern without a child.** One. C80 needs the payload's header, PI 147 reads "a header only at a constructor pattern".
Shows in: `f` with the rule `option.0 => v0`, input `none`: one access, two or three.
Missing in ED 150: "A constructor pattern without a child reads its slot and the header of the payload."

**B5. `get` under the hold.** One. ED 130, EV/GET 104.
The position check comes after the hold. Does a stop under the hold show it?
Shows in: `get(tuple(p),p)` with an interruption under the hold.
Missing in ED 130: one sentence.

**B6. A refused `get`.** One. EV/GET 111.
"Position check unreached": has the refused line a member that says so?
Shows in: `get(p,v0)` with one unit of work too little.
Missing in ED, E3-e: one sentence.

**B7. Which naming a record follows.** Both. NN against ED 63, C42, C44, PI 116 and 143, and `names` in the descriptor.
No profile name, edition or digest tells a record with today's names from one with the new names. This checker is told by a switch.
Shows in: `tuple()`: today `"e"` with `interned` true, by the new rule `["formed",1]`.
Missing with the new rule: "From … on, names follow the new rule."

**B8. A start for which nothing is printed, and the observer.** Both. ED 114, 118, PI 54.
The observer is an argument of the evaluator and stands in no start document, and it can decide between a report and a run. After exit 2 there is no line at all. The pages don't say what a reader of records is given then.
Shows in: a selection of visit 0 and a grant without W.
Missing in PI, The document: "The record of a start with exit 2 is empty", and where the observer is read from.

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

*Nothing yet: this version was committed before any comparison.*
