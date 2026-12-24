# E? · The limit on what is alive

**Draft for the edition after the seven operations. Nothing here is adopted.** DECIDED marks what the owner, the register of decisions or edition 3 (E3) has settled. SOURCE cites E3, INFERENCE follows from the rest. **◇ marks a lean, which nobody has decided.** Before a paragraph, a table or a numbered point it covers all of it, with the points under it. ◇Q1 to ◇Q3 wait for the owner (OWNER.md), the others for the team.

DECIDED · A run has a third limit, on what is alive at one time. It comes in the edition after the seven operations. The unit is the binary digit. Names of dead values are forgotten.

◇ This page adds to the edition before it, that of the seven operations (`a4-pair`). What it doesn't name stays: documents, admission, prices, order, names of values, matching, failures, planned stops.

◇ *Words.* A *formed value* is what a committed formation made. It is *alive* while something in A-b *owns* it. A *place* is one owner of the first six rows of A-b. An *open call* lasts from the Commit of the entry, or of a call that isn't a jump, to the return of its value. A *jump* is a call of the same definition in last place: the root or the body of a rule, and from there the body of a let, a branch or the else (E3-c). It stays in the same open call. A call in last place of *another* definition is no jump.

*Examples.* `⟨..⟩` is a tuple, `o(..)` is `option.1(..)`. Each entry is A+g (A-c) at one check, the first, 0+1, written 1. The largest is `largest_alive`. x is 7 unless given.

## A-a · Domain

◇ One new profile, **a4-live**: `a4-pair` with these changes. `grant` has W, C and L, each a natural, zero included. If any is missing, that is the one ground `missing-required-grant`. Under other profiles L stays a document error.

## A-b · Owners

◇ An owner takes its place whatever value it has, also one of the start. ◇Q2 A name keeps its value to the end given here, whether or not it is read again.

| ◇ Owner | Begins | Ends | Example |
|---|---|---|---|
| operand, field, payload or argument that waits | its child has given its value | after the Commit of its event, when the result has its owner. An argument becomes a parameter at the Commit of its call | `⟨⟨x⟩,⟨x⟩⟩`: 1, 1+2, 3+2, 5+3 |
| subject of an analysis | the same | at the choice: the payload has its owner first, and an else begins without the subject | `case o(x) of o(p) → ⟨p⟩ else 0`: 1, 1+2, 1+2 |
| parameter, also one that rules hide | Commit of the entry, call or jump | return or jump, not at a match | `k(⟨x⟩)`, `k(y) = ⟨⟩`: 1, 1+2, 3+2, 5+1 |
| variable of a rule, beside its parameter, also in a head that is only a variable | the match | return or jump | `k(x)`, `k(o(v)) = i(v)`, `i(y) = y`, x = o(7): 1, 1+2, 3+3 |
| binder of a let | the initializer has given its value | the body has given its value, or a jump | `⟨let a = ⟨x⟩ in 0, ⟨x⟩⟩`: 1, 1+2, 1+2, 3+3 |
| binder of a branch, also if nothing reads it | the choice | the branch has given its value, or a jump | the second row |
| result | Commit of its event, or the return, let, analysis or read that hands it on | when one of the owners above has it. The entry's stays to the end | – |
| slot of a formed value that is alive | the formation | that value dies | `⟨⟨x⟩,x⟩[0]`: 1, 1+2, 3+3 |
| argument of a call that no rule fits | that Commit | the end of the run | `k(⟨x⟩)`, `k(o(v)) = v`: 1, 1+2, 3+2 |

SOURCE · These ends are those of E3-b and E3-c: results are retained before operands go, a let discharges after its body, a jump lets go of binders, variables and parameters once its arguments wait.

## A-c · The amount

◇ The *live size* **A** is a sum of two: the cells of all formed values alive (*values*), and those of all open calls (*calls*). The *growth* **g** of an event is what it asks to add.

◇ **Values.** A formed value counts once, however many own it, its share of the construction paid: a natural its digits, a tuple 1 and 1 for each field, a case 2. Equal contents formed twice count twice.

- `let t = ⟨x,x⟩ in ⟨t,t⟩`: 1, 1+3, 4+3.
◇ What follows from that, and what is formed:

- A comparison forms a case: `x compare x`: 1, 1+2. A written `⟨⟩` is formed: 1, 1+1.
- A division by y > 0 forms three values, named in this order: the quotient, the remainder and a tuple of 3. `(x divmod 2)[0]`: 1, 1+6; afterwards only the 2 digits of the quotient stay.
- What wasn't formed counts 0: the start, literals, every none that isn't written, the empty tuple in a comparison, the zero in ⟨0,x⟩, the result of a division of x by zero. A `get` hands on the field itself. `⟨x divmod 0, x[0]⟩`: 1, 1+3, 4+3.

◇Q1 **Open calls.** An open call counts 1, and while it waits for another call 1 more for each place that it keeps. These include whatever waits in it for any unfinished event around the call. The arguments of that call have moved and aren't among them. The places of the running activation count 0.

- `⟨g(x),g(x)⟩`, `g(y) = y+1`, x = 3: 1, 1+2, 3+3, 4+3, 7+3, 7+3.
- One site for both operands, `g(x)+g(x)`: 1, 1+2, 3+3, 4+3, 7+3, 7+4.
- INFERENCE · So what the running call holds doesn't show, and only the text of the program bounds it. `let a = x in let b = x in x`: 1. With `i(x)` as its last part: 1, 1+4.

INFERENCE · At one written call the number kept is fixed, but for 1 more for each operation around it that names one child for both positions and is in its second run.

| ◇ Event | g |
|---|---|
| any with construction c > 0 | c |
| the entry | 1 |
| a call that isn't a jump, also one that no rule will fit | 1 + the places that the caller keeps |
| any other: a jump, a read, `get`, any wrong kind | 0 |

- A jump: `go(x,x)`, `go(o(v),w) = go(v,⟨v⟩)`, `go(a,z) = z`, x = o(o(7)): 1, 1+2, 3+2, 5+2.

## A-d · The check

◇ An event with g > 0 has a **LiveCheck**, no other has one. It passes if A + g ≤ L. A is taken then, with all operands and arguments still owned, so the values of arguments are in A, but their places aren't in g. It comes after the checks of work and construction have passed and before the full hold:

| ◇ Row | Phases to the check |
|---|---|
| entry, call | Quote, WorkCheck, LiveCheck |
| paired: tuple, case, `compare`, `length`, a division by 0 or of a shorter number | Quote, PairCheck, LiveCheck |
| sized: every other operation that forms a value | Quote, WorkCheck, WorkHold, SizePass (not in the far row of `shr`), LiveCheck |

◇ If it fails, the run ends there. Nothing is paid or formed, nothing of the size of the result has been stored, no call opens, no name is given, a work hold is released. So work is named first, then construction, then this limit, and a refusal by one of the first two says nothing of L. A stop planned "before-quote" wins over every check. Every refusal wins over one planned at "hold" or "commit".

- `length(⟨x⟩)`: 1, 1+2, 3+1. With L = 3 it is refused at the third, with L = 4 it returns.

## A-e · The record

1. ◇ Every LiveCheck, passed or not, is a fragment. It has `affordable`, `calls`, `deficit`, `growth`, `limit`, `phase`, `values`. `values` + `calls` is A, `growth` g, `limit` L, `deficit` max(0, A+g−L).
2. ◇ A refusal by L has `phase` "LiveCheck", `requested` [w,c], `deficits` [0,0], and in `terminal.stop` `axis` "live" and the same phase. A call by rules is followed by its rule-selection line "unreached", with this phase; E3's DECIDED lists have only "WorkCheck" there and only two axes, and this adds to both. The projection has `{"stop":{"axis":"live"}}`. A released work hold stands in `holds_reached` and `holds_released`.
3. ◇ The public-projection line has `largest_alive`, for both observers and every end: the largest A+g of the checks that passed, also if a stop at "hold" followed, else 0.
4. ◇ A planned stop has no member of its own for L.
5. ◇Q3 A result, or the arguments of a failure, are shown as a list, `projection.blocks`, also if it is small. **This replaces, for this profile only, the DECIDED paragraph "Size of the answer" of E3-e ("The projection writes every value in full, a shared part again at each place where it stands, and its accesses do the same"), and in the first DECIDED paragraph of E3-e what it says of repeated paths, of the text of tuples and cases and of their accesses.** The rules:
   - Entries are `["natural",n]`, n a JSON number in decimal of any length, `["tuple",[places]]`, and `["case",choice,count,j,place]`. A *place* counts entries from 0.
   - Each different content stands once. Walk from the result, or from the arguments in order, parts from left to right, and enter each content when its parts are finished.
   - `result` is a place, `arguments` a list of places over one list. No name of a formed value stands there.
   - The accesses go once to each value reached, by its name, so two values with equal contents have two sets.
   - `⟨⟨x⟩,⟨x⟩⟩`: `[["natural",7],["tuple",[0]],["tuple",[1,1]]]`, `result` 2. A none is `["case","option",2,0,p]`, p the place of `["tuple",[]]`.

## A-f · What follows

Each point is an INFERENCE.

1. For every L from `largest_alive` up, the end, the events and `largest_alive` are the same. With one less, if that is a natural, the run ends at the first check that asked for that much. This holds for every kind of end, at the same W and C and the same plan.
2. A return or a failure doesn't depend on the grants, so its `largest_alive` belongs to the program and its start.
3. Between two events A never grows.
4. Values alone never exceed the construction paid. Calls can: `main(x) = x` pays none and has 1.
5. L is no number of bytes, and doesn't bound the record.
6. The numbers are those of this page, not of a build: one that forms less or lets go earlier still counts what is said here.

◇ Not in this edition: counted loops, memo, changing sequences, handlers. The working space of an operation isn't counted.
