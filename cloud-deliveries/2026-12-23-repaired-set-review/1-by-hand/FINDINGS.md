# Part 1, by hand: ten new documents worked out from the page

**Verdict: the record is right in all ten documents.** I compared 1,150 facts per observer, 2,300 in all, and 2,294 were equal at the freeze. The other 6 are 3 places seen by both observers. In all 3 the mistake was mine. All 3 concern one rule, which the page states in an easy place to miss.

## Facts

- SOURCE. The ten were chosen by a rule written before the work (`by-hand.md`, first section): the order of SHA-256 of "second-review|" and the name, at most two of a kind, and the last places kept for kinds still missing. They hold 2 stops before the quote, 1 under the hold, 2 after the Commit, 1 cut of work, 1 cut of construction, 1 failure and 2 returns with calls. No jump, analysis or matched rule is among them, so this part says nothing about those. A small slip in the rule's text: place 44 is a refusal for linked-exact alone, ordinary returns. The ten don't change, because by then only the place for a failure was open.
- SOURCE. I read only the blind folder until the freeze: the page, the contract, the reader rules, the byte cases, the operation pages and the documents. No evaluator or simulator was used. `by-hand.jsonl` was typed, and a small script only laid it out. `FREEZE.txt` has the two digests and the time, written by command. Both files are unchanged since.
- SOURCE. The ten documents have 68 lines: 56 events, 1 let line, 1 rule line and 10 projections. For each event I gave site, visit, activation, row, sizes, balance before and after, request, deficits, outcome, prefix, Commit number, value with name and content, operand sources and binding.
- SOURCE. Of the 1,150 facts, 913 have content. The other 237 say that something is absent, such as no deficit. Of the 913, 910 were equal.
- SOURCE. All prices, balances, deficits, names of formed values, visits, activations, stops with their waiting frames, the rejected heads, the projections with their accesses, and the linked samples were equal at the freeze.
- SOURCE. After the freeze I also wrote the whole projection line of the seven stopped or cut documents from the page's byte rule. 14 of 14 lines have the bytes of the record.
- SOURCE. The record has one `FullHold` for each of the 51 paid events and one for the event stopped under its hold, 52 in all, and no `Hold`. It has no `interned`. The page asks for the first two, the owner's decision for the third.

## The three differences

| Document | Event | By hand | Record | Right |
|---|---|---|---|---|
| one-formed-value-twice-in-a-tuple-a-case-and-a-call | tuple d.t, field 3, a call of f | Commit 14, the case formed inside f | Commit 9, the call d.c | record |
| stop-commit-at-literal | case d.c, payload, a call of f | Commit 4, the read inside f | Commit 3, the call d.a | record |
| stop-hold-at-sub | the same case d.c | Commit 4 | Commit 3 | record |

SOURCE. The page, E3-c: "Accept bare none in fields, payloads, subjects and written call arguments. [...] A nested call supplies its caller-site Commit, even through jumps. No initializer or callee-body payment substitutes." This names fields and payloads, and it excludes my answer.

INFERENCE. Three sentences led me the other way. E3-b says that each field or payload saves its "actual origin". The same paragraph of E3-c introduces the rule with "Replace the call sentence", as if it held for call arguments only. Contract 68 says of a returned result: "Retain the body's actual origin in its evidence." No record of these ten keeps the origin inside the callee anywhere at the caller's event. I read contract 68 as speaking of a structural origin there. The page doesn't say so.

PROPOSED. Add to E3-b, after "saves its reference, actual origin and one contribution read": "For a call that origin is the Commit at the caller's site." The record and the set need no change.

## Where the page alone is not enough

These parts of the record I couldn't derive from the text I was allowed to read. The page sends the reader to the bound evaluator source for them. I did not compare them, apart from what is said above.

- The member names and the layout of an event line, such as `balances_before`, `settled`, `holds_consumed`, `trail_prefix`, `latest_debit`, `primitive` with its `route` and `result_source`, and the names inside the price objects (`alpha`, `gamma`).
- When an empty stack is written and when it is left out. `pending_arguments` stands in every event, `pending_primitives` and `pending_loops` as empty lists only at a stop before the quote.
- The waiting frames I compared only at the five stops, not at the other 51 events.
- That a paid event writes `deficits` [0,0] and a stop before the quote null. The page says only "no request" there. My comparison treats [0,0] and null as "no deficit", so it would not see one written for the other.
- `route` "unreached" at an Add of a wrong kind that is refused for work, although its price object already says "wrong-kind".

## Does the comparison see a fault

SOURCE, `PLANTS.txt`. With the 3 corrections the comparison is clean, 2,300 of 2,300. Then I planted 16 faults in my facts, one at a time, and 3 in the records, each with the old and with a matching new digest. All 22 runs reported a difference or a wrong digest. None passed.

## Files

`by-hand.md` and `by-hand.jsonl` (frozen), `FREEZE.txt`, `compare.py`, `COMPARISON.txt` (the 6 differences and the totals), `plants.py`, `PLANTS.txt`.

## Open

- NOT RUN: any evaluator, the other 115 new documents, and the 163 older ones.
- The wording of E3-b on the origin of a call's result, as proposed above.
