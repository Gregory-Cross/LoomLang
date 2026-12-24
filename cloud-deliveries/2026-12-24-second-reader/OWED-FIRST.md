# What edition 4 owes a call that no rule fits

Written 2026-12-24T11:25:08Z, before any file of no-rule-fits was opened. From EDITION.md (E3, E4), MEMBERS.md (E4), UNMATCHED.md. SOURCE unless marked.

**Start.** Such a program is admitted; no start is refused before entry for a possible failure. `meaning_manifest.head_coverage` says per ruled definition `all-variable-head` or `coverage-unestablished`; `possible_effects` is `["unmatched-call"]` if any is unestablished, else `[]`. This is said of the program, whether or not it fails.

**Lines, in order**
1. The call's own `private-event`, an ordinary paid event with Commit. No rule is tried before it.
2. One `rule-selection`: `phase` `RuleSelection`, `selection` `unmatched`, `definition` the caller, `target` the callee, `activation` the caller's, `callee_activation` the new one, `call_commit_ordinal`, `visit`, `ready_arguments` (all, in order, repeated ones too; a bare none has `paid_event` and `origin`), `rejected`: every rule, from 0, each with `accesses`, `discarded_bindings`, `failing_position`, `failure`. No `selected`. `failure` = `definition` (the callee), `argument_references` (all in order), `held` `[]`.
3. Nothing for open analyses (no `analysis-subject-cut`), lets, waiting calls or operands: later siblings and enclosing quotes aren't reached.
4. `public-projection`: `failure` = `held` `[]`, `payload` {`definition`, `arguments`}; a natural argument as a JSON number, all else as full text. Neither `result` nor `stop`. `private_projection_accesses`: each argument's in order with `failure_argument` from 1. Linked-exact also has `selected_debit` and `available`: the selected event may be the failing call itself or any earlier one, else `[0,0]` and the final balance.

Exit 0. It is an ending, not a stop.

**What is paid.** The committed events, the failing call included, once. Trying heads, failing, passing the failure up and reporting it cost nothing, construction neither. If the balance doesn't cover the call: a refusal for work, `rule-selection` `unreached`, no failure. If the schedule stops the call at any of the three places, also after its Commit: no `rule-selection`, no failure.

**Which failure.** The nearest: the callee whose heads failed. Callers it passes through don't change definition, arguments or payments. In a self tail call the arguments are those of the last jump, its activation the new one, not those the body was entered with.

**Who owns the arguments.** The failed call's activation holds them from its Commit; on failure they stay held, each position counted (a value passed twice is held twice), until the projection has read them. Tentative substitutions are discarded. Everything else live (callers' parameters, binders, obtained operands) is let go of in the ordinary clean-up; after it nothing but the pool has an owner. INFERENCE: whether the clean-up of the rest comes before or after the projection isn't fixed by the page, as long as the arguments outlive it and no line shows it.

**Storage.** INFERENCE: room for the argument vector is a limit of the build. A build that lacks it must be incomplete, with neither 0 nor 2 where it can choose, and what it wrote must be a beginning of the right record. The number of arguments of one call is fixed by the program (greatest number of parameters over the ruled definitions), so the room can be known before entry. The values themselves need no copy: only references are held. The length of the text of the projection has no such bound (shared values are written in full).
