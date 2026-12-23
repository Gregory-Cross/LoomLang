# E? · The limit on what is alive

**PROPOSED · Draft of the edition after the seven operations.** Nothing here is adopted. DECIDED marks what the register of decisions or edition 3 (E3) has settled. A sentence marked **[Q1]**, **[Q2]** or **[Q3]** follows my lean on a question for the owner (OWNER.md); its other text is in A-g. Everything else is PROPOSED, for the team. This page adds to the page of the edition before it. What it doesn't name stays as there: documents, admission, prices, order, names of values, matching, failures, planned stops.

A *formed value* is what a committed formation made. An *owner* is a thing listed in A-b. A formed value is *alive* while it has an owner. An *open call* begins at the Commit of the entry or of a call that isn't a jump, and lasts to the return of its value. A *jump* is a self tail call as E3-c defines it: a new activation takes the place of the old one in the same open call. A *place* is one entry of the first six rows of A-b, held by one activation. The *live size* A is a number of cells, the unit of construction. The *growth* g of an event is what it asks to add to A.

## A-a · Domain and document

DECIDED · A run has a third limit, on what is alive at one time, values and open calls together. It comes in the edition after edition 3 or later, and edition 3 doesn't change. The unit is the binary digit.

One new profile, here called **a4-live**. It is the full profile of the edition before with these changes. `grant` has the members W, C and L, each a natural. Zero is present. If one or more are missing, that is the one ground `missing-required-grant`, counted once. Under every other profile L stays a document error.

## A-b · Owners

| Owner | Begins | Ends |
|---|---|---|
| operand, field, payload or argument that waits | its child has given its value | after the Commit of its event, when the result has its owner. At the Commit of an ordinary call or a jump an argument becomes a parameter |
| subject of an analysis | its child has given its value | when the choice is made: the payload, or the none, gets its owner first. If the else is taken, the subject ends before the else begins |
| parameter, also the unreadable one of a definition by rules | Commit of the entry, call or jump | return or jump. A match doesn't end it |
| variable of a rule | the match | return or jump |
| binder of a let | the initializer has given its value | the body has given its value, or a jump |
| binder of a branch, also when nothing reads it | the choice | the branch has given its value, or a jump |
| result | Commit of its event, or the return, let, analysis or read that hands it on | it becomes one of the owners above. The result of the entry's body stays to the end |
| slot of a formed value that is alive | the formation | that value dies |
| argument of a call that no rule fits | that call's Commit | the end of the run |

An owner takes a place whatever value it has, also one of the start or an unformed none. **[Q2]** A name keeps its value to the end named here, whether or not it is read again.

SOURCE · E3-b: results are retained before operands are released, and a let discharges its binder after its body. E3-c: the subject goes after the acquisition; at a jump all arguments are staged, then binders and rule variables go, the innermost first, then the parameters from the last.

An event that forms several values has one owner for its result alone. The parts are alive through the slots of the result.

## A-c · What is counted

**Values.** A formed value counts its shallow size, which is its share of the construction paid: a natural its digits, a tuple 1 and 1 for each field, a case 2. It counts once, however many owners it has. Two formations of equal contents count twice. What wasn't formed counts 0: the input, written literals, the empty tuple inside a comparison, the none of a wrong kind, of an outside subject or of a position outside a tuple, and the zero in the result of a division by zero.

**Open calls. [Q1]** An open call counts 1. While it waits for another call it also counts 1 for each place that it keeps at that moment: its parameters, readable or not, its variables and binders, and all operands, fields, payloads and arguments that wait in it, also for an outer event. Two places with the same value count 2. The arguments of the call aren't among them; they have moved. The places of the activation that is running count 0.

INFERENCE · The number kept is the same at each run of a call, except below an operation that names one child for both positions: in the second run the first result waits as well.

A is the sum over the values alive and the open calls. Before the entry it is 0. Between two events A never grows.

| Event | Growth g |
|---|---|
| any event with construction c > 0 | c |
| the entry | 1 |
| a call that isn't a jump | 1 + the places that the caller keeps |
| any other: a jump, a read, get, a wrong kind | 0 |

A call that no rule fits is paid, opens its call and grows A like any other. Nothing else is asked for before the failure.

## A-d · The check

An event with g > 0 has a LiveCheck, and no other has one. It is the last check, after those of work and construction have passed and before the full hold. A is taken at that moment, with all operands and arguments still owned. The event passes if A + g ≤ L. Otherwise the run ends there. Nothing is paid or formed, no call opens, no name is given, and a work hold is released.

| Row | Phases to the check |
|---|---|
| entry, call | Quote, WorkCheck, LiveCheck |
| a row that checks both prices at once | Quote, PairCheck, LiveCheck |
| a row that measures its result under a work hold | Quote, WorkCheck, WorkHold, SizePass, the check of construction, LiveCheck |

So of the three limits work is named first, then construction, then this one. A refusal by work or construction says nothing about L. A stop planned "before-quote" comes before every check. One planned at "hold" or "commit" comes after them. So a refusal wins over these two.

## A-e · The record

1. A LiveCheck is a fragment with the members `affordable`, `calls`, `deficit`, `growth`, `limit`, `phase`, `values`. `values` + `calls` is A, `calls` being the part of the open calls, `growth` is g, `limit` is L and `deficit` is max(0, A + g − L).
2. A refusal by L has `phase` "LiveCheck", `requested` [w, c] and `deficits` [0, 0]. Its `terminal.stop` has `axis` "live" and `phase` "LiveCheck". A call by rules is followed by its rule-selection line "unreached", also with this phase. The projection has `{"stop":{"axis":"live"}}`. If a work hold was released, `holds_reached` and `holds_released` name it.
3. The public-projection line has the member `largest_alive`, for both observers and for every end. It is the largest A + g over the LiveChecks that passed, paid or not, and 0 if none did.
4. A planned stop shows no member of its own for L. A line with a passed LiveCheck has its fragment also when the stop comes at "hold" or "commit". No number is given for the moment after a Commit.
5. **[Q3]** A result, or the arguments of a failure, are shown as a list. `projection.blocks` has each different content once, the parts before the value that has them, in the order in which a walk of the slots from left to right finishes them. Its entries are `["natural",n]`, n a JSON number,, `["tuple",[positions…]]` and `["case",name,count,j,position]`. A position is a place in the list, from 0. `result`, and each entry of `arguments`, is a position. Several arguments share one list, in their order. Contents of the start are entries like any others. Names of formed values don't appear. The accesses of the projection go once to each value that the result reaches, by its name: two formed values with equal contents have accesses of their own and share one entry of the list.

## A-f · What follows

INFERENCE, proved in BOUND.md or by the argument named.

1. Same end, same events and same `largest_alive` for every L that isn't below it. With one less, if that is a natural, the run ends at the first LiveCheck that asked for that much. This holds for a return, a failure, a planned stop, and a refusal by work or construction at the same W and C.
2. A return or a failure doesn't depend on the grants. So its `largest_alive` belongs to the program and its start.
3. The values alone never exceed the construction paid. The open calls can: `main(x) = x` has C = 0 and `largest_alive` 1.
4. L is no number of bytes. It says nothing about the start, the records or the host.

Examples. `⟨..⟩` is a tuple. Each entry is A + g at a LiveCheck.

| Program | Checks | `largest_alive` |
|---|---|---:|
| `main(x) = x` | 0+1 | 1 |
| `main(x) = let t = ⟨x,x⟩ in ⟨t,t⟩` | 0+1, 1+3, 4+3 | 7 |
| `main(x) = ⟨g(x),g(x)⟩`, `g(y) = y+1`, x = 3 | 0+1, 1+2, 3+3, 4+3, 7+3, 7+3 | 10 |
| `main(x) = g(x)+g(x)`, one site for both positions, same g | 0+1, 1+2, 3+3, 4+3, 7+3, 7+4 | 11 |
| `main(x) = go(x,x)`; by rules `go(option.1(v),w) = go(v,⟨v⟩)`, `go(a,z) = z`; x = option.1(option.1(7)) | 0+1, 1+2, 3+2, 5+2 | 7 |
| `main(x) = length(⟨x⟩)`, L = 3, 4 | 0+1, 1+2, 3+1 | 3 and a refusal, 4 |

In the fifth, the first jump lets go of v, w and both old parameters; the second tuple is formed while the first is still a parameter.

## A-g · The other texts, if the owner says no

**[Q1]** An open call counts F of its definition from its Commit to its return, and nothing more while it waits. F = 1 + the parameters + B. B is r(body), or in a definition by rules the largest, over its rules, of the rule's variables + r(its body). r is 1 for a read; for a form with children e₁…eₙ the largest of 1 and (i−1) + r(eᵢ); for a let max(r(first), 1 + r(body)); for an analysis the largest of 1, r(subject), 1 + r(each branch) and r(else). All written branches count, and a child in both positions counts in both. The entry and a call ask for F of the definition that they open. The text is otherwise the same.

**[Q2]** A parameter, variable or binder ends as soon as no read of it can follow in its activation, read off the text, and at the latest where A-b says. An unreadable parameter ends once a rule is chosen. In the first run of a child that serves both positions, what the child reads can still be read. The full rule is `text-last-read.patch` of the delivery live-memory-both-rules. A place that has ended isn't kept.

**[Q3]** The result is printed whole, as in edition 3.

## A-h · Not settled here

Counted loops, memo, changing sequences and handlers aren't in this edition. The working space of a division isn't counted.
