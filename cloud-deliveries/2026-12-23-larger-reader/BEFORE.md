<!-- Written by a subagent that saw only main with EXTENSION.patch and the page of the seven, not the three patches. The reader who
judges had by then seen parts of 1 to 3 by a mistaken diff command, so the reader's own prediction would not have been blind. -->
# BEFORE: predictions on names and construction once mul and divmod are in

PROPOSED throughout, except lines marked SOURCE (page7/EDITION.md or today's Lean text) and CHECKED (own enumeration, x, y < 256). No Lean was built.
Each entry: **(a)** what it should say, **(b)** the weakest tempting version that compiles, **(c)** an example that tells them apart.

## 0. Vocabulary assumed
```
NEvent.makes : NEvent → List (Key × Name)      -- oldest first; [] for reads, get, call, wrong kind
made  : List NEvent → List (Key × Name)        -- latest value first: made (x::t) = x.makes.reverse ++ made t
yields : Row → Nat                             -- replaces forms : Row → Bool. 0, 1, or 3 (divmodShort, divmodFunded)
costs (l : List (Key × Name)) := (l.map (·.1.cost)).sum
```
With counter k, y > 0: makes = [(nat q, k), (nat r, k+1), (tuple [formed k, formed (k+1)], k+2)], counter k+3.
With y = 0: makes = [(tuple [doc zero, name of x], k)], counter k+1. Wrong kind is tested first: ⟨⟩/0 is wrong-kind and makes nothing, not the zero row.

**Running example E.** Document {0, 1, 2, 3, 7}, first formation of the run is 7/2, balances ample. q = 3 (cost 2), r = 1 (cost 1), tuple (cost 3). Construction 6. Names 1, 2, 3; counter 4.
**Example Z.** Document {5}, no zero. 5/0 → ⟨canonical zero, 5⟩, construction 3, name 1, counter 2.

## 1. The price against the cost of what is made (`effect_cost`, `Books.priced`)
(a) `∀ x ∈ t, x.base.cons = costs x.makes`, for every event, also those that make nothing (then cons = 0). Arithmetic: 3 + bits q + bits r = Key.cost (tuple of 2) + bits q + bits r, so equality, no slack. It gives `paidC t = costs (made t)`: today's `made_cost` has only ≤, and equality costs nothing more, since no row without a formation costs construction.
The 3 for ⟨0,x⟩ is right: Key.cost (.tuple as) = as.length + 1 = 3. The standing zero is not in `makes`, so nothing is owed for it; x was paid where it was formed, or is of the document.
(b) `x.act = formed k a → x.base.cons = k.cost` kept, with divmod given another act constructor that no hypothesis meets; or `k.cost ≤ cons` for each made key. The first is silent on divmod, the second lets one digit pay for two numbers.
(c) E: ≤ for each made node also holds for a wrong price 3 + max(bits q, bits r) = 5; the sum demands 6. Read with only the tuple's key, "=" is false (3 ≠ 6). For Z a wrong price of 4 (a digit for the zero) is refused by "= costs" and passes "≥".

## 2. `kth_forming_event`
(a) The index runs over VALUES, and the event is found through its offset:
```
(1) ((made o.trace).reverse)[i]? = some (key, a) → a = .formed (i+1)
(2) o.trace = later ++ e :: earlier → e.makes[j]? = some (key, a) →
      a = .formed ((made earlier).length + j + 1)  ∧ e.base.cons = costs e.makes  ∧ e.makes.length = yields e.base.row
```
(2) is the link: number = values made by earlier events + place in the event + 1. Add for divmod the contents: the keys are nat (x/y), nat (x%y), tuple of exactly the two names before it, in this order. Also the converse: every i below (made o.trace).length is hit (otherwise (1) can be empty).
(b) Filter the forming events and keep `[i]`, claiming only `∃ key a, (key, a) ∈ e.makes`; or only "the i-th event forms something". Or (1) alone: numbers, with no event and no price.
(c) E followed by tuple.form ⟨7⟩: the second forming EVENT makes value 4, not 2. The old sentence is false there; the ∃-version is true and doesn't say 4. An implementation that names r first and q second differs only in the statement with contents.

## 3. `counter_counts`, `Counted`, act fits row
(a) `o.names = (o.trace.map fun x => yields x.base.row).sum + 1`, and `∀ x ∈ o.trace, x.makes.length = yields x.base.row`. The last must be stated to the outside; today `counter_counts` exports only the first half.
(b) `countP forms + 1` with the counter moved by one for each event (then the names k, k+1 are reused), or `countP forms + 1 ≤ o.names`; or act fits row only as "makes ≠ [] ↔ forms row", which says neither 1 nor 3.
(c) E: names = 4; countP + 1 = 2. Z: divmod.zero must have yields 1; "divmod forms 3" for all three rows gives 4 instead of 2.

## 4. `one_name_one_value`, `Good` and the standing zero
(a) Same conclusion, u = u' for equal names at any depth and two moments, from the same or a WEAKER demand on the document than now. `log` gets all of x.makes. Names inside the event refer to each other: when the tuple's node enters the log, the entries of q and r must be there already (or be added in one step whose lemma covers all three). Needed: the three names are pairwise different and not below the counter.
The standing zero needs the entry (nat 0, doc zero) in the log also if the pool has no 0. So: `standing D := (nat 0, .doc .zero) :: D.keys`, and Good demands OneKey of `standing D`, i.e. no value other than 0 is named `.zero`. Nothing else is demanded: a document without zero stays Good.
Its name must be the constant `.doc .zero`, not `D.nameOf (.nat 0)`, which for an absent zero falls to `.label ""` (SOURCE Named.lean, last case of nameOf).
OneName over `standing D` would demand that a pool zero has the name `.zero`; the page demands that too (SOURCE E4-c), but only the earlier rule uses oneName.
(b) Add a field `zero : (D.dress (.nat 0)).In D.keys` to Good. It compiles and proves, but Good is then false for every document without 0, and the theorem is empty just where the page says "also if the pool has no zero"; it also takes the theorem away from edition 3 programs that had it. Also weak: restrict u to parts with a formed name, or leave out the tuple of divmod.zero.
(c) Z: Good must hold and the tuple's first slot must be `doc zero`. Bad document: 5 under the name `.zero`, then 5/0 holds two values, 0 and 5, under one name; Good must fail here. Checks: `Catalogue.good` = true on Z and = false on the bad one, both by `decide`.
Side conditions: `installed` and the member `canonical_zero` depend on the pool alone (SOURCE). Putting 0 into `D.installed` repairs Good but changes the printed start and the earlier rule's table (section 8).

## 5. `made_number_paid`
(a) For nat (formed m) n inside a held value:
`∃ e ∈ t, (.nat n, .formed m) ∈ e.makes ∧ e.base.cons = costs e.makes`, `bits n ≤ paidC t`, `bits n ≤ k.C`. "One event paid exactly its digits" becomes "one event paid for it, and the price of that event is the sum over what it made". For divmod, sharper: bits n + 3 + bits (the other number) = cons.
(b) Keep `cons = bits n` but only for rows of one value, with nothing on q and r; or `bits n ≤ e.base.cons` alone, which charges the same digits to both numbers. Or range only over `v ∈ vs` instead of `v.parts`.
(c) E right after the commit: the only held new value is the tuple. q and r are held by nothing else and are reached only through parts. Statement "v ∈ vs" is empty for them; with parts it must yield for q the event with cons 6, not 2.

## 6. `held_cost_paid`
(a) Text unchanged: formed parts, each name once, Σ cost ≤ paidC t ≤ k.C. It now carries the real load: q, r and the tuple count separately, together exactly 6. It stays true if q and r never leave the tuple, if only one of them is projected out, and if the tuple is dead.
(b) Ask that `us` come from different EVENTS, or ask `us ⊆ vs`. Both compile and lose the shared event.
(c) E with us = [tuple, q, r]: Σ = 6 = paidC; at price 5 it would be false, so this instance also tests the price. 0/1: q = r = 0 with names k, k+1, both counted, Σ = 5 = 3+1+1. In Z the zero may not stand in us (no formed name); us = [tuple] gives 3.

## 7. Memory
**core_decides.** (a) Unchanged text: core = control, frames, balances, counter, visits. The new events agree with all three names. The core must not grow. (b) Put the zero or a list of pending names into the core, or compare only `base` of the new events. (c) Two states with one core and different pasts, next event 7/2 at counter 9: both write 9, 10, 11.
**dead_stays_dead, dead_at_end.** (a) Unchanged conclusion with a full `mentions`:
`mentions m x := formed m ∈ x.operands ∨ (∃ (k,a) ∈ x.makes, a = formed m ∨ formed m ∈ k.names) ∨ x.act = chose (formed m)`.
The hypothesis m < c.names stays and is needed: k, k+1, k+2 are dead in the state before the commit and yet named by it. `dead_at_end` covers the last event at After.commit.
(b) `mentions` with only the tuple's name, or with `False` for the new act. As it stands only under ¬, each omission weakens the theorem and no proof breaks.
(c) By `decide`: the event of E must mention 1, 2 and 3 and not 4. The one of Z mentions 1, and the formed name of x if x was formed. Program: let q = get(7/2, 0) in …; after the get 3 and 2 are dead and 1 is alive (with `let t = 7/2` the binding would keep t, and so all three, alive in the model's environment); a `Dead` that looks only at top names calls 1 dead while t is held.
**Interruption at commit.** (a) The event with its three makes is in the trace, 6 is paid, counter +3, holders of the end are [] (nothing held; the theorems on held values say nothing, kth and counter do). At beforeQuote and hold: no name taken, trace and counter as before. No end exists with one or two of the three names (SOURCE: "No stop is possible between them").
State it: `∀ o, o.names − c.names ∈ {0, yields q.row}` for one paid step. (b) The counter theorem only for finished runs, or only the `.go` branch right. (c) E with `After.commit` at the divmod site: names = 4, bal.C = C − 6, three makes; with `.hold`: names = 1, outstanding construction 6.

## 8. The earlier rule: `two_ways_one_run`, `translation_gives_old_record`, `…_old_table`, `same_state_after`
(a) Same text, for all programs. The rule is asked three times in order; the tuple's key uses the names it has just ANSWERED, not k and k+1. The translation must translate the slots of the third key with the map AFTER q and r. `interned` gets three members for one event. No price depends on hits: bases, ledger, balances and end stay equal.
The map of names is no longer one-to-one inside one event: q = r gives both one old name and the tuple ⟨a,a⟩.
(b) Restrict to `oldProgram P` (edition 3 has no divmod, so this is true and says nothing new); or let the earlier rule name the event's tuple only; or drop "one map takes one end to the other" and keep `erase`, which `any_two_rules` gives already.
(c) 0/1 and 3/2 (q = r = 1): old names equal, new names differ. E: q, r → `three`, `one`, both hits; the tuple is a miss and old value 1, with key ⟨three, one⟩. A translation with the map from before the event leaves ⟨formed 1, formed 2⟩, and formed 1 is then wrongly the tuple itself. 7/2 twice: the second tuple also reuses.
Zero: with (nat 0, zero) put into the earlier table for documents without 0, `4 − 4` gives canonical zero and not a formed one: the record of an old program under the earlier rule changes. Without it, 4 − 4 and then 5/0 hold two names for 0, and `old_names_are_contents` needs a hypothesis: 0 is in the document, or no divmod.zero was committed. The hypothesis is the better answer; it must be written down, not hidden in Good.

## 9. `run_erase`, `any_two_rules`
(a) Unchanged: for every rule, state, catalogue. After erasure the value is ⟨q, r⟩, or ⟨0, x⟩, exactly the result of `divmodEvent`. For ANY rule: also one that gives equal names to all three. (b) Specialise to newRule, or add `Good`; or let the rule answer with a triple, so that only rules made for divmod are covered; or let the plain and the named text share one wrong q/r order, since erasure compares the two with each other only. (c) A constant rule with state Unit must be covered. For the shared error an outside anchor is needed: 7/2 returns ⟨3,1⟩, and x = q·y + r with r < y as a theorem.

## 10. The four allowance theorems
`run_exactly_one`, `price_independent`, `larger_allowance` with `refused_agrees`, `finishes_iff_covers` with `finishes_iff`.
(a) Texts unchanged, all programs. Needed anew: work ≥ 1 on all six new rows, and lo ≤ cons ≤ hi for the new quotes (used in refused_agrees). Work depends on widths and the divisor's zero mark only; to be stated as a lemma: equal widths and equal (y = 0) give equal work, row, lo and hi. One pair pays for all three values; there is no balance between them.
(b) `Row.ifRefused` lists all three divmod rows, or hi := work. Then `e.row ∈ r.rows` and `r.lo ≤ e.cons ≤ r.hi` still hold and say less. The page settles the row before payment, zero mark included, so ifRefused r = [r]. (c) E refused for work: rows = [divmodFunded], operands [7,2], lo 5, hi 7; then paid with construction 6. y = 0 and y = 1 have the same width; the refusals must show different rows.

## 11. Refusal bounds
Table by the page's S. a, b widths, both ≥ 1. "Sharp" = each end occurs for each pair of widths.
| Row | lo, hi | sharp? CHECKED for widths ≤ 8 |
|---|---|---|
| mul, min(a,b) = 1 | 1, m | both ends; the set is {1, m}, with a gap if m ≥ 3 |
| mul, min(a,b) ≥ 2 | a+b−1, a+b | both |
| divmod.zero | 3, 3 | exact |
| divmod.short (0 < y, a < b) | a+4, a+4 | exact: q = 0, r = x |
| divmod.funded, b = 1 (y = 1) | a+4, a+4 | exact: q = x, r = 0 |
| divmod.funded, a ≥ b ≥ 2 | 5, a+4 | not sharp in general |
lo = 5 occurs iff a ≤ b+1; the true least width sum is max(5, a−b+4). hi = a+4 occurs for all a ≥ b ≥ 2 except (3,2), where the most is 6.
(a) `mul_range`, `divmod_range`; `mulLo_attained`, `mulHi_attained`; for funded an honest non-sharpness: ∃ a b, no x y of these widths has cons = lo (and one for hi). THEOREMS.md now says "true and sharp"; that must exclude divmod.funded.
(b) Use hi = a+b (the R of mul) also for min = 1: true, not sharp, not the page. Or "attained for some a, b" instead of for all; or lo = 1, hi = R; or silently use the tighter lo, a−b+4: true and better, but then it isn't the page's S and records differ.
(c) 1·7: hi must be 3, not 4; width 2 never occurs at (1,3). (4,2): lo of the page 5, least real value 6 (x = 9, y = 3: q = 3, r = 0). (3,2): 7/2 costs 6, page hi 7.

## 12. Edition 3: `same_runs`, `same_entry`, `same_record`, `up_onto`
(a) Texts unchanged. `Edition3/Text.lean` keeps its OLD act with one key and one name. SOURCE: it opens `Names.Act`, `Shape`, `Key`, `Catalogue` from today's text, so a changed `Act` silently changes edition 3's own text. Then either Text gets a copy of the old Act, with `Act.up (formed k a) = makes [(k,a)]`, proved injective, or the old constructor stays as it is and a new one is added beside it. No event of an old program has a makes list of length > 1. `oldOp mul = oldOp divmod = false`.
(b) Regenerate Edition3's text from the new one: same_record then compares the new text with itself. Or an `up` that forgets the key; or `oldProgram` true for less, which shrinks `up_onto`. Or same_entry only for documents with zero, if the zero became an entry check.
(c) Old program main(x) = tuple(x) with a document without 0: entry admitted as before, record: one makes entry, name 1, counter 2. 4 − 4 without 0 in the pool: name formed 1 under the edition's rule, `interned` false under the earlier one.

## 13. Hypotheses that may never hold, and theorems that may be empty
1. `Good` with "0 is in the pool": false for each document without 0. With (nat 0, zero) in `standing` and also a pool zero under another label, plus OneName: false too. Give two `good` witnesses, with and without 0, each with a run that commits divmod.zero.
2. `x.act = .formed k a → …` if divmod has another constructor: no divmod event ever meets it.
3. "q ∈ vs": never true directly after the commit; q and r are held only as parts.
4. `m < c.names` for m = k+1 between the names of one event: no such state exists. A lemma on "after two of three names" is empty.
5. `Dead m c` for q or r with the tuple alive: false, because names are read at every depth. The example must drop the tuple.
6. An upper bound `i < number of forming events` in kth cuts off the later values: in E, values 2 and 3 are not spoken of.
7. A hypothesis bits x ≥ bits y for funded without y ≠ 0: contains the zero row (a ≥ b = 1), and a+4 is false there. With y > 0 and a < b: short, never empty if b ≥ 2.
8. `old_names_are_contents` with "0 in the document or no division by zero": must be shown to be met by a program that divides by zero.
9. `translation…` restricted to `oldProgram`: true for all, empty for every program with divmod.
10. `lo ≤ cons ≤ hi` through a `quote_range` list of cases: if mulQuote or the divmod quotes are missing from the ∨, the theorem stands and doesn't speak of them.

Written before any solution was seen. UTC:
Wed Dec 23 20:11:25 UTC 2026
