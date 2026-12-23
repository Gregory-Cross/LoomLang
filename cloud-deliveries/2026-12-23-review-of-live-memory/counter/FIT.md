# How the limit fits with the names, and with multiplication and division

Independent review, 2026-12-23. "The text" is `text/EDITION.md` on the limit (L-a to L-f). "E4" is the third text of the multiplication edition, `text/EDITION.md` of the delivery `2026-12-22-bitwise-in-the-evaluator`, profile a4-pair. SOURCE: what a page says. INFERENCE: derived or run here. PROPOSED: my suggestion. *Formed*: made by a paid event. *Construction*: the price of what is formed.

## Verdict

- L-a item 2 is a **change** of edition 3, and a needed one. It is not a restatement. It agrees with E4-c.
- The text **does not yet cover an event that forms several values**. It has one sentence for it, in L-c, and three others contradict that sentence. The numbers come out well once five sentences are changed. Proofs 0 and 1(b) need a new wording; the results survive.
- The two patches meet at ten places, and all are easy. **But joining them gives an evaluator that is wrong without any error**: a long division is never checked against L, and a quotient taken out of its tuple counts nothing. I built the join and saw both.

## 1. What edition 3 says about names

SOURCE, E3-c, first paragraph: "One counter from 1 advances only on committed misses." and "A hit keeps the name and records interned true." And: "any catalogue zero has only `["canonical","natural-zero"]`". A *hit* is a formation whose content exists already. So in edition 3 the number k belongs to the k-th **different** content. The keys are "durable": a value that died and is formed again gets its old name.

The rule "the k-th formed value is value k" is therefore **not edition 3's**. SOURCE: E4-a calls it a decision, "The k-th value formed in a run is value k, whether an equal one was formed before or not". The text lists it among its changes, which is right.

INFERENCE, run with `names.py`; x is 2, and 0, 1, 2 are in the pool. The images before and after the patch give the same under a3b-pair.

| Program | Names under a3b-pair | Names under a4-live |
|---|---|---|
| a = (x), b = (x), (a, b) | 1, 1 (`interned` true), 2 | 1, 2, 3 |
| length((x)), twice; the tuple is dead between | 1, "one", 1 (true), "one", 2 | 1, 2, 3, 4, 5 |
| (x − x) | natural-zero, 1 | 1, 2 |

What follows:

- Records of the two profiles differ from the first repeated content on, even with ample L. The number of events, prices and results stay. So old records can't serve as expected records for a4-live, but a translation of names can compare them.
- The limit needs this rule. With edition 3's names, a and b in the first row are one name. Counted by name the largest amount would be 11, not 13 (`examples-results.txt`, the way *share*).
- No name in a record then says "equal". Whoever wants to know compares contents.

*Nit.* L-a item 2 reads as if it spoke of one value for each event. Compare E4-c: "the **k-th value formed** in the run". That wording also fits section 2, so take it.

## 2. An event that forms several values

SOURCE, E4-b and E4-c. `divmod` of x by y > 0 forms three values: first the quotient q, then the remainder r, then the tuple ⟨q, r⟩, "and they take the next three numbers in this order". Its construction is 3 + bits(q) + bits(r). By zero it forms one, ⟨0, x⟩, for 3: the 0 is a standing constant and x is the operand itself.

Does the text say enough?

| Question | Now | Judgement |
|---|---|---|
| growth is the sum | L-c, Cost: "each has its own cost and their sum is the construction of the event" | Good. But the table of growth lists its rows by name, and no row of E4 is in it |
| names | L-a: "The k-th formation … gives its value the name k". One formation, one value | **Missing.** One division would have one name for three values. Order not said |
| definition of a formed value | top: "A *formed value* is what one formation made" | contradicts L-c |
| are the parts held while the tuple is formed? | no holder is named | **Missing.** They need none: they have a place only in the result |
| are the parts alive at the check? | not said | They don't exist yet. They are in g, not in V |
| a part dead at once | not said | Can't happen if all parts hang on the result. This should be a rule, else g and the amount alive differ |
| `get(divmod(x, y), 0)` | L-b, result and operand | Enough: at `get` q gets a holder, then the tuple goes, and r with it |
| the result equals an operand: 7 divided by 1 | L-a, "whether or not an equal value exists" | Enough: q is a new value |
| q = r: 3 divided by 2 | the same | Enough: two values, both counted |
| ⟨0, x⟩ | L-c has the empty tuple and none, not this 0 | **Missing** in the list of values of the document. x keeps its name and is not counted twice |
| phases and place of the check | L-d names add, sub, tuple, case, compare, length | **Missing.** The sized rows go like add, `divmod.zero` and `divmod.short` like a tuple |
| the room | table of r(e) lists the forms | the seven names are missing; the rule for them is that of `add` |
| `shl` stopped by a certificate | W refuses first | Enough: no LiveCheck |

**The proofs.**

- *0.* The sentence "V grows by exactly the cost c = g of the new value: its name is new, and its parts were held" is false for a division: q and r were not held, they are new. The result survives if all new values hang on the result. Then V grows by the sum of their costs, and that is c.
- *1(b).* "Different names have different events" is false: three names have one event. The result V ≤ paid construction survives with another argument, given below. "That event paid exactly the cost of the value" becomes "the costs of all values it formed".
- *1(a), 3, 5* use only that A grows by g at a Commit. They stand. *4* stands: the seven operations have two children like `add`, and the parts take no place in a frame.

**PROPOSED sentences.**

> *Top.* A *formation* is a committed event that forms one or more values. A *formed value* is a value that a formation made.
>
> *L-a, 2.* Names. The k-th value formed in the run has the name `["formed",k]`, whether or not an equal value exists or existed, and also for zero, the empty tuple and none. If one event forms several values, parts come before the tuple that has them, and among the parts the written order of the slots decides. An event that doesn't commit uses no number.
>
> *L-b, after the table.* Every value that an event forms is its result or stands in its result, at any depth. The parts have no holder of their own: they are alive because the result is held. At the check they don't exist yet; their cost is in the growth, not in V.
>
> *L-c, Values, added to the list of values that count nothing.* the zero in the result ⟨0, x⟩ of a division by zero. In that tuple x is the operand's value under its old name; it is not formed again.
>
> *L-c, table of growth, first row.* every event whose construction is not 0: its construction c, which is the sum of the costs of all values it forms.
>
> *L-d, table of phases.* A row that measures its result under a hold on work (`add`, `sub`, `mul`, `divmod` with a ≥ b, `shl`, `shr`, `and`, `or`, `xor`): the LiveCheck comes after the size pass, or after the work hold if there is no size pass, and before the full hold. A row whose PairCheck covers both prices, also `divmod` with y = 0 or a < b: after the PairCheck.

The first row of growth then needs no list, and no later edition has to touch it. In the table of r(e), "any other form with children" should name no operations, or all.

> *Proof 0.* … At the Commit of a formation the new values are new names. All of them hang on the result, which is held, so all are alive. What was alive stays so. So V grows by the sum of the new costs, which is c = g.
>
> *Proof 1(b).* Every formed value has exactly one event that formed it. The construction that this event paid is the sum of the costs of all values it formed. V is the sum of the costs of some formed values, each once. Gather them by event: for each event that is at most what it paid. So V ≤ c. ∎

**A clash of letters** (nit). E4-b writes L for min(a, b), for the least shift, and `L` as a member of the price shown for a division; the grant now has L as well. No record gets ambiguous, since they stand in different objects. In a joined text the limit or these two should get another letter.

## 3. The smallest example, by hand

`main(x) = let q = get(divmod(x, 2), 0) in add(x, x)` with x = 7; 2 and 0 are literals.

Room: r(divmod) = 2, r(get) = max(1, 2, 1 + 1) = 2, r(add) = 2, so r(let) = max(2, 1 + 2) = 3 and the room is 1 + 1 + 3 = **5**.

| Event | V | R | g | V + R + g | after it |
|---|---:|---:|---:|---:|---|
| entry | 0 | 0 | 5 | 5 | R = 5 |
| reads of x and 2 | | | 0 | | values of the document |
| divmod: value 1 is q = 3 (cost 2), value 2 is r = 1 (cost 1), value 3 is ⟨q, r⟩ (cost 3) | 0 | 5 | 6 | **11** | V = 6 |
| read of 0; get gives value 1 | | | 0 | | the tuple dies (−3), r dies (−1): V = 2 |
| add: 14, width 4 | 2 | 5 | 4 | **11** | |

`largest_alive` is 11. With L = 10 the division is refused with deficit 1.

INFERENCE. My own evaluator gives the same numbers, by counting and by walking (`joined-results.txt`). Neighbours: with `let d = divmod(x, 2)` V stays 6 and the largest is 15. 3 divided by 2 has q = r = 1: cost 1 + 1 + 3 = 5. 7 divided by 8 is ⟨0, 7⟩ with a new 7: 1 + 3 + 3 = 7. If y is a formed 7, y divided by zero has g = 3, and value 7 lives on in the tuple.

## 4. The two patches of `program.ml`

INFERENCE. Base is the same file for both. The multiplication delivery has two steps, taken together here. `patch` applies the limit on top of them with **9 of 45 pieces refused**. A three-way merge (`diff3`) finds ten places, by line of the base:

| Line | What | Kind |
|---:|---|---|
| 288 | `e3`, `e3_rules`; one adds `e4`, the other `live` | by hand: one function that takes both profiles |
| 387–388 | `rows` | by hand: the joint profile gets the long list |
| 2879, 4250, 4488, 4699, 4987 | `e3_rules` in place of the name a3b-pair | both made the same change |
| 5176–5178 | `formation` in `finish_binary` | by hand: `?edges` and `limited` |
| 5183–5185 | `interned`, and `tuple` with `?edges` | by hand |
| 5311 | `arithmetic_wrong_kind_field` | by hand |

The files with digests and site tables (`run.py`, both site tables, `stream_reference.py`) are changed by both pin patches. They must be made again from the joined file, not merged.

**What a merge does not show.** I joined them (`join.py`, `build_join.py`): one trial profile with the limit and the seven operations. Three things were wrong, and only the first gives an error:

1. *Noticed by the compiler.* `run_arithmetic`: the first number of `deficits` became optional in one patch; the refusal by L in the other passes a plain number.
2. ***Fault, silent.* A division with a ≥ b has no LiveCheck.** It has a size pass of its own inside `finish_binary` (the only row there that measures under a work hold), and the check of the limit was put only on the way of the PairCheck. In the example above the joined image writes checks for the entry and for `add` alone. With L = 10 it finishes with 14 instead of refusing.
3. ***Fault, silent.* Quotient and remainder have no body in the account of owners.** SOURCE: page FOR-THE-REVIEWER of that delivery, point 6: "they count as pool values". The tuple's body then has the whole cost, 6. After `get` the tuple dies and takes all 6 with it. The joined image writes `values` 0 at `add` where 2 is right, and `largest_alive` 9 where 11 is right. The second evaluator with this fault planted gives the same 0.

   The reason lies deeper: `prepare_owners` files one body for each payment under the number of the Commit, `Bodies.add w.count`. So one event can't have three. The joined version needs a key for each formed value, the name's own k, and an action that makes several bodies.

Also `stage_natural`, for q and r, still looks for an equal number and writes `interned`. SOURCE: the same page, point 2, lists it among the five places for the new names. The patch of the limit handles the other four. In my trial I switched the look-up off for the limited profile; without that, a quotient equal to a pool number would take that number's label (by reading, NOT RUN).

What went well: in 324 runs of edition 3's operations the joined image has the same checks, `largest_alive` and projection as the limit's image alone (`joined-old-results.txt`). `mul` goes through `run_arithmetic` and is checked: 7 · 7 with room 4 and g = 6 gives 10, and L = 9 refuses it.

**PROPOSED, for whoever joins them**

- Three starts for the kept set: the example above with L = 11, which finishes, and with L = 10, which is refused at the division; and 7 divided by 8 with `get(…, 1)`, where `add` must show `values` 3. The joined image shows 0 there.
- A guard in the code: at every event with construction > 0 the LiveCheck was made. It would have found point 2 at the first division.
- One joint profile, read as a4-pair with the changes of the limit. MEMBERS.md of E4 then needs: the fragment LiveCheck, the axis `live`, the phase in the event and in an "unreached" line, `largest_alive`, and the third member of `grant`.

## NOT RUN

The suites of the repository on the joined file; the probe build of the join; the two pin patches together; `linked-exact`; prices in work of the division in my own evaluator (it takes 1, and W was ample). No joined patch is offered here: the one in `join.py` is a trial with the two faults above still in it.
