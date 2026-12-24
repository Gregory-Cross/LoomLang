# E? · The limit on what is alive

**Draft for the edition after edition 4 (E4), read against E4's page at commit 408fa500d0f7d923c0f21cb9d25a42f9e9c79484, `read/EDITION.md`. Nothing here is adopted.** DECIDED marks what the owner, the register of decisions or edition 3 (E3) has settled. SOURCE cites a page, INFERENCE follows from the rest. **◇ marks a lean, which nobody has decided.** Before a paragraph, a table or a numbered point it covers all of it, with the points under it. ◇Q1 to ◇Q3 wait for the owner (OWNER.md), the others for the team.

DECIDED · A run has a third limit, on what is alive at one time, and it comes after edition 3 (register, 2026-12-22). The unit is the binary digit. Names of dead values are forgotten. That it comes after E4, and not with it, still needs its row in the register.

◇ This page adds to E4 (`a4-pair`). What it doesn't name stays: reader, documents, admission, prices, order, names, matching, failures and planned stops. It is written for one answer to each question: the places really kept (Q1), names to the end of their part of the text (Q2), the answer as a list (Q3).

◇ *Words.*

- A *cell* is the unit of construction: one binary digit, one field, or one header.
- A *formed value* is what a committed formation made. It is *alive* while something in A-b *owns* it. A *place* is one owner of the first six rows of A-b.
- The *request* of a LiveCheck is the number A+g (A-c).
- A *jump* is a call of the same definition in last place: the root or the body of a rule, and from there the body of a let, a branch or the else (E3-c). A call by which the entry's definition calls itself there is a jump too.
- An *open call* lasts from the Commit of the entry, or of a call that isn't a jump, to the return of its value or the end of the run. A jump stays in the same open call. A call of *another* definition in last place opens a call of its own. A compiled program may reuse the caller's frame there (E4-a). The count is the same whether it does or not.

*Examples.* `⟨..⟩` is a tuple, `o(..)` is `option.1(..)`. `f(y) = ..` alone is a definition with a root. A definition by rules is written with several lines, or the example says so. Each entry is A+g (A-c) at one check. The first, 0+1, is written 1. x is 7 unless given.

## A-a · Domain

◇ One new profile, **a4-live**: `a4-pair` with these changes. `grant` has W, C and L, each a natural, zero included. If one or more are missing, that is the one ground `missing-required-grant`, counted with the other grounds as in E4-d. A member that isn't a natural, or one more member, is a document error. Under other profiles L stays a document error. With L = 0 the start is admitted, and no entry passes its LiveCheck. Wherever MEMBERS writes the profile `a4-pair`, a record of this one has `a4-live`. Its descriptor is that of `a4-pair` with the new name and the third member of the grant; its digest is written here when it exists.

## A-b · Owners

◇ An owner takes its place whatever value it has, also one of the start. ◇Q2 A name keeps its value to the end given here, whether or not it is read again.

| ◇ Owner | Begins | Ends | Example |
|---|---|---|---|
| operand, field, payload or argument that waits | its child has given its value | after the Commit of its event, when the result has its owner. An argument becomes a parameter at the Commit of its call | `⟨⟨x⟩,⟨x⟩⟩`: 1, 1+2, 3+2, 5+3 |
| subject of an analysis | the same | at the choice: the payload has its owner first, and an else begins without the subject. No event stands between, so it never shows | `case o(x) of o(p) → ⟨p⟩ else 0`: 1, 1+2, 1+2 |
| parameter, also one that rules hide | Commit of the entry, call or jump | return or jump, not at a match | `k(⟨x⟩)`, `k(y) = ⟨⟩`: 1, 1+2, 3+2, 5+1 |
| variable of a rule, beside its parameter, also in a head that is only a variable | the match | return or jump | `g(x)`, g by the one rule `g(y) = h(y)`, `h(z) = z`: 1, 1+2, 3+3 |
| binder of a let | the initializer has given its value | the body has given its value, or a jump | `⟨let a = ⟨x⟩ in 0, ⟨x⟩⟩`: 1, 1+2, 1+2, 3+3 |
| binder of a branch, also if nothing reads it | the choice | the branch has given its value, or a jump | `case x of o(v) → i(v) else 0`, `i(y) = y`, x = o(7): 1, 1+3 |
| result | Commit of its event, or the return, let, analysis or read that hands it on | when one of the owners above has it. The entry's stays to the end | – |
| slot of a formed value that is alive | the formation | that value dies | `⟨⟨x⟩,x⟩[0]`: 1, 1+2, 3+3 |
| argument of a call that no rule fits | that Commit | the end of the run | `k(⟨x⟩)`, by the one rule `k(o(v)) = v`: 1, 1+2, 3+2 |

◇ Two positions are two places, also if they name the same site or the same value. Handing a value from one owner to the next adds no place. Copies, borrowed references and working room of a build are no owners.

SOURCE · These ends are those of E3-b and E3-c: results are held before operands go, a let ends after its body, a jump lets go of binders, variables and parameters once its arguments wait.

## A-c · The amount

◇ The *live size* **A** is a sum of two: the cells of all formed values alive (*values*), and those of all open calls (*calls*). The *growth* **g** of an event is what it asks to add.

◇ **Values.** A formed value counts once, however many own it, with its share of the construction paid: a number its binary width (zero = one digit when formed), a tuple 1 and 1 for each field, a case 2. Equal contents formed twice count twice.

- `let t = ⟨x,x⟩ in ⟨t,t⟩`: 1, 1+3, 4+3.
- A comparison forms a case: `x compare x`: 1, 1+2. A written `⟨⟩` is formed: 1, 1+1. So is the 0 of 0 shifted left: 1, 1+1.
- A division by y > 0 forms three values: the quotient, the remainder and a tuple of 3 cells (E4-c), also if a number equals an operand or is zero. `(x divmod 2)[0]`: 1, 1+6; afterwards only the 2 digits of the quotient stay.
- A division of x by zero forms one tuple of 3 cells. Its first slot is the standing zero, which isn't formed. Its second slot owns x: if x was formed, x stays alive and goes on counting. `⟨x divmod 0, x[0]⟩`: 1, 1+3, 4+3. `let d = (x+1) divmod 0 in ⟨⟩`: 1, 1+4, 5+3, 8+1.
- What wasn't formed counts 0: the values of the start, literals, every none that isn't written, the empty tuple in a comparison, the standing zero. A `get` hands on the field itself and forms nothing.

◇Q1 **Open calls.** An open call counts 1, and while it waits for another call 1 more for each place that it keeps. That is whatever waits in it for an unfinished event around the call, its names and its parameters. The arguments of that call have moved and aren't among them. The places of the open call that is running count 0.

- `⟨g(x),g(x)⟩`, `g(y) = y+1`, x = 3: 1, 1+2, 3+3, 4+3, 7+3, 7+3.
- One site for both operands, `g(x)+g(x)`: 1, 1+2, 3+3, 4+3, 7+3, 7+4.
- Two unfinished tuples around a call, `⟨x,⟨x,i(x)⟩⟩`: 1, 1+4, 1+3, 4+3.
- INFERENCE · So the number of places of the running call doesn't show, and only the text of the program bounds it. `let a = x in let b = x in x`: 1. With `i(x)` as its last part: 1, 1+4.
- INFERENCE · Two definitions that call each other in last place open a call at each turn, so `calls` grows with the turns. In a loop by jumps `calls` doesn't grow; `values` can.

| ◇ Event | g |
|---|---|
| any with construction c > 0 | c |
| the entry | 1 |
| a call that isn't a jump, also one that no rule will fit | 1 + the places that the caller keeps |
| any other: a jump, a read, `get`, any wrong kind | 0 |

- A jump: `go(x,x)`, by the rules `go(o(v),w) = go(v,⟨v⟩)` and `go(a,z) = z`, x = o(o(7)): 1, 1+2, 3+2, 5+2.

## A-d · The check

◇ An event with g > 0 has a **LiveCheck**, no other has one. It passes if A + g ≤ L. A is taken then, with all operands and arguments still owned: the values of arguments are in A, but their places aren't in g. The check comes after those of work and construction and before the full hold:

| ◇ Row | Phases to the check |
|---|---|
| entry, call | Quote, WorkCheck, LiveCheck |
| paired (E4-b): `tuple.form`, `case.form`, both natural rows of `compare`, `length.tuple`, `divmod.zero`, `divmod.short`, `shl.zero` | Quote, PairCheck, LiveCheck |
| sized (E4-b): every other row that forms a value | Quote, WorkCheck, WorkHold, SizePass (not in the far row of `shr`), LiveCheck |

◇ If it fails, the run ends there. Nothing is paid or formed, no call opens, no name is given, and a WorkHold is released. Work is named first, then construction, then this limit, and a refusal by one of the first two says nothing of L. A stop planned "before-quote" wins over every check. Every refusal wins over one planned at "hold" or "commit".

- `length(⟨x⟩)`: 1, 1+2, 3+1. With L = 3 it is refused at the third, with L = 4 it returns.

SOURCE · Working room that an operation needs before the size of its result is known is paid as work (E4-b, T) and is no part of A. INFERENCE · It is at most a+b+8p for a product, a+2+8p for a funded division, 8p for one of a shorter number and 4p for the others. Here p is little more than the width of a+b, but for `shl` of a number above 0 it is little more than the wider of b and the width of a. Operands of the start count 0 in A, so this room can be far more than A. A build that has no room for it, or for the record, is incomplete (E4-e). That is no refusal by L, and L is never named for it.

## A-e · The record

1. ◇ Every LiveCheck, passed or not, is a fragment. It has `affordable`, `calls`, `deficit`, `growth`, `limit`, `phase`, `values`. `values` + `calls` is A, `growth` g, `limit` L, `deficit` max(0, A+g−L).
2. ◇ A refusal by L has `phase` "LiveCheck", `requested` [w,c] and `deficits` [0,0]. `terminal.stop` has `axis` "live", the same phase, and the other members as at every refusal. If there was a WorkHold, the fragment Release with the pair [w,0] follows the LiveCheck, and the pair stands in `holds_reached` and `holds_released`. Else both are `[]`. A call by rules is followed by its rule-selection line "unreached", with this phase. The projection has `"stop":{"axis":"live"}` beside its other members. E3's DECIDED lists have only "WorkCheck" there and only two axes; this adds to both.
3. ◇ All pairs stay [work, construction]. L stands in `start_context.grant` and in the LiveChecks alone.
4. ◇ The public-projection line has `largest_alive`, for both observers and every end: the largest A+g of the checks that passed, also if a stop at "hold" followed, else 0. A start refused before the entry has no such line.
5. ◇ A planned stop has no member of its own for L.
6. ◇Q3 A result, or the arguments of a failure, are shown as a list, `projection.blocks`, also if it is small. **This replaces, for this profile only, the DECIDED paragraph "Size of the answer" of E3-e ("The projection writes every value in full, a shared part again at each place where it stands, and its accesses do the same"), and in the first DECIDED paragraph of E3-e what it says of repeated paths, of the text of tuples and cases and of their accesses. In MEMBERS it replaces the text of a value, the rows `result` and `arguments`, and what is said of values met twice.** At a stop there is no member `blocks`. The rules:
   - Entries are `["natural",n]`, n a JSON number in decimal of any length, `["tuple",[places]]`, and `["case",choice,count,j,place]`. Here a *place* is the number of an entry, from 0.
   - Each different content stands once. Walk from the result, or from the arguments in order, parts from left to right, and enter each content when its parts are finished.
   - `result` is a place, `arguments` a list of places over one list. No name of a value stands there.
   - The accesses go by names and not by contents. The first time that a walk comes to a name, it writes the header, or the payload of a number. Then for each slot in written order it writes the slot, and at once all that is first reached through it. A name that was reached before gives nothing more, but the slot that leads to it is written. The arguments of a failure are walked in order, and what an earlier walk reached counts as reached. Each access has the position of the argument whose walk writes it, so an argument that was reached before has none.
   - `⟨⟨x⟩,⟨x⟩⟩`: `[["natural",7],["tuple",[0]],["tuple",[1,1]]]`, `result` 2. Its accesses: header, slot 1, header, slot 1, payload of x, slot 2, header, slot 1. A none is `["case","option",2,0,p]`, p the place of `["tuple",[]]`.

## A-f · What follows

Each point is an INFERENCE. "The same run" means the same events, payments, requests and end. L itself, `limit` and `deficit` differ in the record.

1. Fix all of the start but L, and let M be `largest_alive`. If the run wasn't refused by L, every L ≥ M gives the same run, and M−1, if M > 0, is refused at the first request of M.
2. If it was refused by L at a request of F, every L from M to F−1 gives the same refusal. From F on this check passes, and the run may end later, or at another check, also of L. **So a refused run says how much its next step needs, not how much the program needs.** One run with a large L says that.
3. As long as neither W nor C stops a run, its requests don't depend on them.
4. Between two events A never grows. A new name for a value that is alive adds no cell, since the places of the running call count 0.
5. `values` alone never exceeds the construction paid. `calls` can: `main(x) = x` pays none and has 1.
6. **L is no number of bytes, and it doesn't bound the memory of a build by itself.** Not in it are the input and the literals, the names of the running call, working room, the record, and the program. One field counts as much as one digit, though a build may need 64 times the room. `main(x) = x` runs with L = 1, however long x is.
7. The numbers are those of this page, not of a build: one that forms less or lets go earlier still counts what is said here.

◇ Not in this edition: counted loops, memo, changing sequences, handlers.
