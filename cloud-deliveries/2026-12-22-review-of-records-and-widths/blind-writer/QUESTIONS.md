# Places where the pages leave a guess

Documents are numbered from 0 (0 A01, 1 A02, 2 A03, 3 A04, 4 A05, 5 A06, 6 A07, 7 A08, 8 A09, 9 A10, 10 A11, 11 MixB, 12 ThroughLet, 13 ZeroNew, 14 sub74-WC, 15 addEdge3-F, 16 N8-tuple-short, 17 Gap46, 18 before-quote, 19 hold d.b, 20 hold d.w, 21 commit). In order of doubt. "S-n" is E3-h.

## Touch bytes of the 22 documents

1. **Quote of entry, literal, local: `operand_headers`.** S-7: "For all others `operand_headers`, one per operand". (a) All others includes entry and reads: `[]`. (b) Only events with operands; absent on entry and reads. Chosen (a). All documents but 12, nearly every line.
2. **`choice` on the analysis lines.** S-9: "`choice` (name and count)". (a) `{"count":2,"name":"c"}`. (b) `["c",2]`. (c) `{"choice":…,"count":…}` as in a header. Chosen (a). 2, 3, 5, 11.
3. **`binary_digits`.** S-12: "(high digit first)". A string `"11"` (like the pool's binary spelling, which is low digit first) or an array `[1,1]`. Chosen the string. 0, 11, 13, 19, 20, 21 (each paid Add/Sub on naturals).
4. **`subject_site`, `let_site`, `analysis_site`.** S-9, S-11, S-16 name them with no form. S-5 uses the word `site` for a site object in one place and S-4 for a string in another. String `"d.al"` (E3-e: "A site joins definition and occurrence with a dot") or site object. Chosen the string. 2, 3, 5, 11, 13 (let_site: 2, 13).
5. **`operands` in `symbolic_deficit`.** S-10 only names it. References in order; or completed operands with `site`, as in `source`; or operand headers. Chosen the two references. 6, 14.
6. **`slots` in Stage.** S-12 only names it. List of references; or rows with position and reference. Chosen references. 0, 1, 2, 11, 13, 17, 20, 21.
7. **`digit`.** S-10: number 0/1 or string "0"/"1". Chosen number. 0, 7, 11, 13, 19, 20, 21.
8. **`profile` in `symbolic_deficit`.** The profile name, or the whole `descriptors`. Chosen the name (E3-b says "Bind … to descriptor, row"). 6, 14.
9. **Unnamed companion members.** S-12 gives a digits witness no `widths`, and S-10's and S-12's digit reads no `access`/`phase`, although other access rows have both. S-12's "each with `"sweep":"compare"`" is read as position, index, digit, reference and sweep. I put in exactly the named members. 0, 7, 11, 13, 19, 20, 21.
10. **`primitive.result_source` at a hold stop of natural Add/Sub.** S-8: the exception names only `route`; `result_source` and `position_check` stay `"unreached"`. 19. (20 has all three unreached: read off "one exception".)
11. **`reference` in a get/length `result_source`.** S-12 gives only "Routes and kinds are …"; the shape `{"kind","reference":result}` is carried over from S-8. 1.
12. **`fragment.requested` against the event's.** S-10: Quote keeps `[w,null]` even when the event has `[w,c]` or `[w,exact_width]`. Read literally, also at a hold stop. 0, 6, 7, 11, 13, 14, 18–21.
13. **`natural` and `value`.** JSON numbers assumed, not decimal strings (S-12 does not say). 0, 1, 11, 13, 19–21.
14. **The event's own frame.** Neither S-5 nor S-1 says that at an event's own line its operand frame is closed. Taken from E2-e ("Restore the enclosing frames before the operation's own Quote") and contract line 92. S-5 "open frames" could be read as including it. A call likewise. All with operands.
15. **A frame's `child` when the child is a let or analysis.** The written child (`"l"`, `"a"`), not the site now running inside. Same for `site` of a completed operand, while its `paid_event` names the last producer. 2, 13, 16.
16. **When `pending_primitives` / `pending_construction` are left out before-quote.** S-6 says `pending_primitives` is present also when empty and says nothing of `pending_construction`: left out when empty. 18 has it nonempty, so no byte depends on it.
17. **PairCheck/WorkCheck at a refusal** carry no deficit member (S-7 names none; S-10 does name `deficit` for ConstructionCheck). 4, 5, 8, 9, 10, 16.
18. **`latest_debit` on a paid event** is this event's pair (S-3 "`latest_debit` the pair"), on the others the last paid one. Clear, noted because the two differ. All.
19. **`outstanding`** in the event is `[0,0]` while the HostStop fragment and `outstanding_at_stop` have `[w,c]`. S-1 and S-18 agree; checked. 19, 20.
20. **`phase` after a stop at commit** is `"Commit"` (S-3, a paid event), though the stop beside it has phase `"HostStop"`. 21.
21. **`primitive` for get and length**: absent (S-8 "stands on Add, Sub and Compare alone"), though S-12's `route`/`result_source` are the same data. 1.
22. **Which `activation` on a call's `rule-selection` line**: the caller's (S-14); S-9 alone could be read as the current (callee's). 2, 3, 11, 16.
23. **`available`, `committed_prefix` on rule-selection**: after the call's Commit; for `unreached` the unchanged ones. S-9 does not say. 2, 3, 11, 16.
24. **`bound_at_prefix` of a branch binder and of a let**: the number of commits when the line is written; for a rule variable the call's ordinal (same number). S-15 defines it for the last only. 2, 11, 13.
25. **`subject_prefix_before`** as a number (count of commits), not a pair. 2, 3, 5, 11.
26. **`start_context`.** S-1 only names it. Taken from E3-e: the input context with `offered`, `selection`, `choices`, `entry`, `grant`, `admitted_input`, `canonical_zero` (only with a catalogue zero), `meaning_manifest` (only a3b-pair, `{"head_coverage":{},"possible_effects":[]}` when no rules, as in 5). `grant` as given, though `initial` is a pair. All.
27. **`failure` on two levels**: the projection has `{"held":[],"payload":{"arguments","definition"}}` (E3-e), the rule-selection line `{"argument_references","definition","held":[]}` (S-14). Different shapes on purpose, I assume. 3.
28. **`failure_argument`** stands beside the members of S-17; S-17 itself does not mention it, E3-e does. 3.
29. **`literal`, `binder` with a zero**: `literal` is the label ("z"), `reference` `["canonical","natural-zero"]`. 1.
30. **ThroughLet**: no records, exit 2 (B14). Empty files written; the diagnostic's text on stderr is not fixed by the pages. 12.

## Not touched by the 22 documents, still open

31. **A call whose body returns a bare none.** S-5/S-14: does the caller's completed operand have `origin` (contract 68 "Retain the body's actual origin") or `paid_event` (contract 52 "A call counts with its caller-site Commit, also when its body ends in a bare none")? Chosen: origin kept, paid event the call's.
32. **`exact_width` / `exact_deficit`** (S-10: "null when S or D has more than one member"): respectively (chosen, agrees with E3-b "A singleton gives an exact deficit") or both null if either has more. In 6 and 14 both sets have two members.
33. **Visit number of an event** when the same site is entered again while its operands run: counted at the quote, not at the start of its operands.
34. **`expected`/`observed` for a non-case**, and `payload_depth` of a `non-empty-payload` failure: no members, and the payload's depth (one deeper).
35. **A `phase` on `ready_arguments` or a `deficits` on a refused `WorkCheck`**: none.
36. **An empty tuple's Quote**: `contribution_reads` `[]`, `operands` `[]`, no frame ever opened.
37. **More than one ground / document error**: count diagnostic on stderr, no bytes. writer.py does not check every document error of PI (tree shape, scope, name rules, walk bounds, schedule target); all 22 documents looked well formed.
38. **`position` for `duplicate-branch-number` extras** and `count when resolved` taken from E3-d; byte-cases.json's 26 reports and 12 interruptions agree with writer.py.

## Contradictions or stale words

39. E3-e "Append exactly the HostStop and Release fragments" gives no members; S-18 does. No conflict.
40. PROGRAM-INPUT's contribution of "the built-in none one" and the B4 wording "ordinary case, uncovered" differ from E3-b's "every case one": E3-b followed.
41. E2-e and S-5 both speak of frames; E2's completed operands of calls are not said to lack `site`, S-5 says they do: S-5 followed.
42. EDITION E3-b "Never reconstruct absent reads"; S-12 "The digits read a second time are not listed": so SizePass is the only digit evidence of a paid Add/Sub. Followed.
