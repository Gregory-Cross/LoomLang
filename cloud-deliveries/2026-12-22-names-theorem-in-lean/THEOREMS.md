# The two naming rules and the theorems about them

Words. A *node* is a natural, a tuple or a case; a *name* is what a record writes for a node. A *formation* is a committed event that makes a node. The *key* of a node is its content with names for its children: the digits of a natural, the ordered names of the fields of a tuple, or choice, number and name of the payload of a case. The *names of the document* are pool labels, `["canonical","natural-zero"]`, `["builtin","empty-tuple"]` and `["builtin","none"]`. A *holder* is a place of the state from which a value is reached: a binding, an obtained operand, an argument on its way into a body, or the value being handed on. A value without a holder is *dead*.

## The two rules in words

**The rule of today** (`oldRule`, `LoomE3/Names/Named.lean`). It keeps a counter, first 1, and a table of keys with their names, first the keys of all values that came with the document. A formation looks its key up. If it is there, the value gets the name in the table, the record says `interned: true`, and the counter stands. If not, the value is `["formed",k]` with k the counter, the record says `interned: false`, the key goes into the table for good, and the counter moves by one.

**The decided rule** (`newRule`). It keeps a counter only, first 1. A formation gives its value the name `["formed",k]` and moves the counter by one. It looks at no key. The record has no member `interned`.

| Question | Rule of today | Decided rule |
|---|---|---|
| Which events move the counter? | formations with a new key | every formation: `add.natural`, `sub.natural`, `compare.same-width`, `compare.different-width`, `length.tuple`, `tuple.form`, `case.form` |
| Which events never do? | the same as on the right, and hits | entry, calls, reads of locals and literals, `get`, and all rows of a wrong kind, which select |
| A refused event | nothing moves, nothing is named | the same |
| A stop before the quote or after the hold | nothing moves | the same |
| A stop after the commit | the formation counts, and its name stands in the record | the same |
| A free step (let, analysis, matching, return) | nothing moves | the same |
| A value that comes with the document | has its document name; an equal value formed later gets that name back | has its document name; an equal value formed later gets the next number (PROPOSED) |
| The empty tuple, formed | `builtin`, or the label of the root that holds it | the next number. The empty tuple *inside* the answer of a comparison is still the admitted one, since no event forms it (PROPOSED) |
| None | selected by `get` outside, wrong kinds and analyses: the admitted none. Formed as `option.0(⟨⟩)`: the admitted name again | selected: the admitted none, no number. Formed: the next number (PROPOSED) |
| Zero, computed | the document's zero if it has one, else a new number the first time and that number ever after | the next number each time (PROPOSED) |

PROPOSED means here: the decision as given speaks of values formed before. I read "the k-th value formed is called value k" without exception, so equality with a value of the document does not matter either. An exception for the constants or for zero would bring back a comparison of contents at each formation.

## The theorems

Each is proved for every program, input, schedule, allowance and every assignment D of names to the values of the document, unless it says otherwise. There is no unproved step and no added axiom.

**1. Names do not steer a run** (`run_erase`, `any_two_rules`; `Run.lean`, `Theorem.lean`). Take any naming rule at all. If all names are dropped from its run, the run of the earlier evaluator remains, step for step.

**2. Two ways, one run** (`two_ways_one_run`, `Theorem.lean`). The run of today and the run of the decided rule have the same events in the same order, with the same sites, visits, rows and prices; the same balances after each event and at the end; and the same end up to names. "Up to names" is exact: one map of names, which leaves the names of the document alone, takes the new end to the old one, in every part of a returned value, of the arguments of a failure, and of the operands of a refusal. `same_state_after` says the same of the states after any number of steps.

**3. The translation** (`translate`, `translation_gives_old_record`; `Translate.lean`, `Theorem.lean`). The translation goes through the new record once, in order. It keeps the old table and, for each number given so far, the old name. At a formation it replaces the names in the key, asks the old rule, and notes the answer. Everywhere else it replaces names. It needs the record and the names of the document, not the program. Its result *is* the old record: names, `interned`, events, balances, end. It also gives the old counter and the old table (`translation_gives_old_table`).

**4. The counter** (`counter_counts`, `Theorem.lean`). At the end of a new run the counter is 1 plus the number of committed events of the seven forming rows. So the number of a value can be read off the rows, and the counter is at most 1 plus the number of events.

**5. Names are good references** (`new_names_denote`, `old_names_are_contents`; `Faithful.lean`). Hypothesis: the names of the document are in order (`Good`), that is, one name for one content, and everything that the program writes is installed. Then, in every state, equal names mean equal values, under both rules. Under the rule of today equal contents also have equal names. `Catalogue.good` checks the hypothesis for a document, and `good_sound` proves the check right.

**6. Memory** (`Memory.lean`), all under the decided rule.
- `core_decides`: the rest of a run depends only on the control, the waiting frames, the balances, the counter, and for each site its number of visits. Two states that agree in these have the same end and the same further events with the same names, however different their pasts were. Only the first two parts contain values, and these are the held ones.
- `dead_stays_dead`, `dead_at_end`: once a formed value has no holder, no later state holds it, no later event names it as operand, result or part of a key, and the end does not name it. So it may be forgotten at that moment.
- `Example.old_name_returns`, `Example.old_needs_the_dead`: the rule of today has neither property. In a three-line program the name `["formed",1]` is held by nothing after 17 steps and comes back after 23. On inputs 4 and 5 the same program reaches states that hold the same values, with the same frames, balances, counter and visits, and then gives the next tuple the names 1 and 2. So a run by the rule of today must remember something of dead values.

## What the theorems do not say

- They speak of the definitions in Lean. That these say what the pages say is an INFERENCE from the quotations and from the comparison with the reference evaluator.
- Theorem 1 holds because the evaluator in Lean nowhere reads a name. That the pages also need none is shown by reading them (REPORT.md), not proved. The fault "a rule reads a name" shows how the proof breaks if one did.
- The model writes a value as a tree with a name at each node. There is no store, no count of holders and no act of release. Theorem 6 says that a value may be given back when its last holder goes, not that an image does so.
- A binding is a holder until its body ends, even if no read of it is left. That is the page's rule as well.
