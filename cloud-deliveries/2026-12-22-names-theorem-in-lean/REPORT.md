# Two ways of naming values give the same run

**Verdict.** Proved in Lean 4.33.0, with no unproved step and no added axiom. For every document and every allowance, the run of today and the run of the decided rule have the same events in the same order, the same prices, the same balances after each event, the same end, and the same result up to names. The translation of the new record is proved to give the old record exactly. No clause that I found in the pages of edition 3 makes an event, a price, a balance or an end depend on a name. In Lean the rule of today agrees with the reference evaluator byte for byte, names included, on 10,690 starts, of which 27 are refused before entry by both.

**Still open.**
1. For the owner: does a formed value get the next number also if it equals a value *of the document*, or is the empty tuple, none or zero? I took the decision literally: yes, always (PROPOSED). `THEOREMS.md` has the table. An exception would bring back a comparison of contents at each formation.
2. For the owner: what happens to the member `interned` of a record? The decided rule can't fill it without the table that it abolishes. The Lean text leaves it out, and the translation restores it.
3. That the Lean text says what the pages say is an INFERENCE, from quotations and comparison. The reference evaluator has the old rule only, so the new rule has been compared with it only through the translation.
4. The memory theorem says that a value *may* be given back when its last holder goes. Stores, counts of holders and the act of release are not in the model.
5. This work has had no independent review.

Labels: the theorems are about the definitions in `LoomE3/Names`. What I say about pages is SOURCE where quoted and INFERENCE otherwise. Readings of the decision are PROPOSED.

## 1. Does a rule of the pages depend on a name?

INFERENCE, from reading `EDITION.md`, `descriptor.json`, `PROGRAM-INPUT.md` and a search of `docs/spec/evaluator`, and from the E3 routes of `reference/ocaml/src/program.ml`. The compiled runtime was not read.

**In edition 3: nothing that steers a run.** Kinds, tags, widths, positions and the empty payload are recognised by content or header. Prices use widths and counts. The evidence that arguments were paid for goes by the paying event, not by the name. A hit pays in full, so finding an equal value never made anything cheaper.

**Four places need words when the rule changes.** None of them changes an event, a price or an end.

| Place | What depends on a name |
|---|---|
| Member `interned`, in E3-c and in `names` of the descriptor | It says whether an equal value was named before. |
| Descriptor A10: "Where an edition requires that flag, derive it only from exact logical identity with the admitted none" | The flag `builtin_none`. Edition 3 omits it. **The older profile `b8-pair` keeps it. There a formed `option.0(⟨⟩)` says `builtin_none: true` today, by its name (ran). Under the decided rule it would say `false`, so the rule can't be carried over to that profile without a change.** The price there does not use the flag (read). |
| `COMPARE.md`: equal widths may be decided by "a qualified identity proof where applicable" | The price is fixed, but the evidence may list fewer digits. Under the decided rule equal values often have different names, so the shortcut applies less often. The reference evaluator does not use it. |
| `MATCH.md`: a head without a subpattern "requires the empty tuple as its payload" | It means the content. A reader that compares with the *name* of the admitted empty tuple is right today and wrong under the decided rule. The reference reads the header. |

If the rule is adopted, these texts change with it: E3-c and `names`, A06 and A07 of the descriptor (and so its digest, which is bound), the two paragraphs on names in `PROGRAM-INPUT.md`, and "Equal contents share one node" in `TUPLE.md` with its echoes in `CASE.md` and `LENGTH.md`.

## 2. What is proved

`THEOREMS.md` states both rules in words, with the events that move the counter, and each theorem for a mathematician.

| Asked for | Theorem | File in `LoomE3/Names` |
|---|---|---|
| The two rules | `oldRule`, `newRule` | `Named.lean` |
| Same events, prices, balances, end, result up to names | `two_ways_one_run`, `same_state_after` | `Theorem.lean` |
| No naming rule steers a run | `run_erase`, `any_two_rules` | `Run.lean`, `Theorem.lean` |
| The translation gives the old record | `translation_gives_old_record` | `Translate.lean`, `Theorem.lean` |
| Which events move the counter | `counter_counts` | `Theorem.lean` |
| Names are good references | `new_names_denote`, `old_names_are_contents` | `Faithful.lean` |
| Nothing refers to a value without an owner | `core_decides`, `dead_stays_dead`, `dead_at_end` | `Memory.lean` |
| The rule of today can't do that | `Example.old_name_returns`, `Example.old_needs_the_dead` | `Memory.lean` |

The files of the earlier branch are taken over unchanged, except `lakefile.toml`, which names the new targets, and the build and audit scripts. The run with names stands beside the old one and is proved to be the same run once names are dropped.

`old_names_are_contents` and `new_names_denote` need the names of the document to be in order. `e3names` checks that for each document, and it held for every start that was run. The other theorems need no such condition.

## 3. What was run

| Check | Result |
|---|---|
| `AuditNames.lean`: axioms of all 1,082 theorems, the earlier ones included | only Lean's own three; a planted `sorry` is reported |
| `check_quotes.py`: 143 quotations looked up in their pages | all found |
| `compare_names.py`, the 4,159 starts of the earlier branch (`a3a-pair`) | 103,562 events, no difference |
| The same, 6,245 new starts with analysis, rules, failures and recursion (`a3b-pair`) | 367,102 events, no difference |
| The same, 286 starts: 246 that the repository holds for edition 3, and 40 made for two rare cases | 3,710 events, no difference |

For each start `compare_names.py` checks the old run against the reference with names, the contents for both observers, the translation against the old record, and the numbers of the new run. "Byte for byte" covers place, visit, price, balances after the event, names of the operands, and key, name and `interned` of the result. At the end it covers the kind and every name on every path. Fragments, digit reads, activations and structural lines are not in the model.

The earlier branch could not compare `a3b-pair`, because the reference did not accept it then. It does now, so that gap is closed.

**Planted faults** (`faults.py`, 978 starts: a sample of the two large sets and all 286 others). The control without a fault passes. Theorems that fail only because an earlier one did are not listed.

| Fault | Theorems that fail | Test: starts with a difference, and in what |
|---|---|---|
| Counter moves on a refused event | `pay_toOld`, `counted_commit` | 187: the counters |
| Counter stands still at a stop after commit | `pay_toOld`, `counted_commit` | 15: the counters |
| A rule reads a name: con0 wants the admitted empty tuple itself | `fit_erase`, `fit_rename` | 3: translation, events or prices |
| A formed zero keeps the name of the document's zero | `commit_toOld`, `fresh_step`, `counted_commit`, `new_step`, `event_silent`, `dead_step` | 247: numbers of the new run, the counters, translation |
| Two values get one number | `commit_toOld`, `fresh_step`, `new_step`, `event_silent`, `dead_step` | 333: translation, numbers of the new run |
| Translation forgets the values of the document | `start_toOld` | 361: translation |
| Translation keys a tuple by the new names of its fields | `commit_toOld` | 49: translation |
| Old counter moves on a hit too | `old_step` | 389: names against the reference, the counters, names at the end |

In the first two rows only the counters differ, which stand beside the record. The fault in which a rule reads a name first passed every test, and only the proof found it. The start family EMPTY was added for it.

## 4. The two drafts

**`claude/cloud-2026-12-22-edition-3-in-lean`.** I found no fault. Its statement that names never reach a price or a result is now a theorem about its evaluator.

**`dot/0288-names-by-order-of-forming`.** Its argument is right in substance, and its translation is the one proved here. Three remarks:
- *Fault.* `model.py` numbers a visit when the evaluation of a site begins. The reference numbers it when the event is ready. For a site that is reached again inside its own children, the model gives the visits 3, 2, 1 where the reference gives 1, 2, 3 (family NEST, run). Its 30 documents don't show it. Names and prices are not touched, but a scheduled stop would fall on another event.
- Its report says that no unconditional theorem is established, and lists assumptions. For the definitions here none of them is needed.
- It asks for exact typed values in the record. The digits of formed naturals, the tags, and the names of children are enough, together with the document.

Its claim that no map leads back from old names to new ones was not formalised.

## 5. The decimal text (`dot/0271-decimal-text-proved-in-lean`)

As delivered it does not compile: nine places fail. Seven use `by_contra`, which Lean has only with an added library. One rewriting step hit the wrong power, and one arithmetic step was too hard for `omega`. I mended them without touching a definition or a statement (`decimal-text/MENDING.diff`). It now compiles in 12 seconds and rests on Lean's own three axioms.

What its theorems cover, for a natural given as a list of 32-bit words, lowest first:
- `decimalReads`: reading the digits back gives the number.
- `decimalCanonical`: there is no leading zero, and zero is the one digit 0.
- `sameTextSameValue`: equal texts mean equal numbers.
- `tightLength`: for a number of width b, from 1 up to 2^64 − 1, the size computed from b by one multiplication and one division is the number of digits or one more.
- Further lemmas bound the words that the arithmetic needs.

It does not cover the C program: that the C code computes these functions is not stated. The definitions are Dot's reconstruction of an earlier card and were not compared with it.

## 6. Limits

- Lean 4.33.0 came from its official release on GitHub. The download site of elan was not reachable.
- The reference evaluator was built with OCaml 4.14 on Linux, from the locked sources. Two library functions that this version lacks were supplied in a separate module, so the executable is not the recorded image.
- The reader of documents, the installed names of a document and the printing are tested, not proved.
- NOT RUN: any compiled image, storage and delivery failures, the limits of machine counters, and full canonical records under the decided rule.

## To repeat it

~~~
lake build
lake env lean scripts/AuditNames.lean
python3 scripts/check_quotes.py
python3 scripts/build_reference.py REF
python3 scripts/generate.py REF/evaluator a3a.jsonl
python3 scripts/generate_rules.py REF/evaluator a3b.jsonl
python3 scripts/page_starts.py pages.jsonl
python3 scripts/compare_names.py REF/evaluator a3a.jsonl
python3 scripts/compare_names.py REF/evaluator a3b.jsonl --need rules
python3 scripts/compare_names.py REF/evaluator pages.jsonl --need none
(awk 'NR%12==0' a3a.jsonl; awk 'NR%18==0' a3b.jsonl; cat pages.jsonl) > mix.jsonl
python3 scripts/faults.py REF/evaluator mix.jsonl WORK
lean decimal-text/DecimalText.lean
~~~

Lessons: plant a fault in what the proof assumes silently, here that no rule reads a name; ten thousand starts missed it, and one written for it does not (`scripts/faults.py`, family EMPTY in `scripts/page_starts.py`).
New ideas: (PROPOSED) drop `interned` from the records of edition 3 and let the translation compute it for comparison with old records; use `core_decides` as the specification of what a compiled run may keep, and `dead_stays_dead` as that of release; in the reference evaluator make names a sort of their own without an equality test, so that no rule can come to depend on one; add NEST and EMPTY to the edition's start files.
