# What I expect, before opening 0356, 0357 and 0358

Written after reading the draft, its review and the three repairs. Of 0356 to 0358 I had seen only the first lines of their handoffs (0356: "5 improve, 15 tie", a remark about a read inside an argument; 0357: "ten pairs match"; 0358: that it returns the proofs, from the card).

**The second rule, as I would write it.** Names that can be read after a site is done: K. The root of a body has K = ∅. A child of an operation has K and the names read in its later siblings. An initializer has K and what the body reads, without its own binder. A subject has K and what any branch or the else reads. Branches, else and the body of a let have K. A binding ends
1. at once, when it begins and nothing in its scope reads it;
2. just after the Commit of a read of it, once the result has its holder, if it isn't in K there;
3. at a selection, if neither the chosen body nor K reads it.

Consequences I expect:
- A child that both positions of one operation name is run twice. In the first run K has everything the child reads, so nothing from outside may end there. An implementation with one mark for each site gets this wrong.
- At a jump nothing is left to release: K is empty, so all bindings have ended before its Commit. The jump sentence can stay as it is.
- The parameters of a definition by rules can't be read by name. They end once the rule's variables have their holders. So the cells that a pattern takes apart die there.
- An analysis of something that is no case of the choice: what only the branches read ends too.
- Rooms, prices, events and names are the same under both rules. Only V differs.
- A list of releases for each branch is quadratic in the text if it is written out carelessly.

**0356.** I expect the same rule in other words. Weak places to look at: a child named twice, a parameter of a definition by rules, unread payloads, a binding read only in the initializer of a later let. The numbers should follow from my own evaluator.

**0357.** Results equal; the price of the one definition with a flag must be higher, since each turn pays a tuple or case, or one argument more, and an analysis. Expected weak place: "same price" can only be true against a prediction, not between the two forms.

**0358 and the proofs.** I read the repaired proofs line by line first. Claims 0, 1(a) to (c), the sharper bound, 2, 3 and 5 look right to me. I would look for faults here:
- *4*, where the number of places is claimed for every step: the return of an activation and of the entry.
- *1(b)*, "no other event changes V upward".
- *Sharper*, "every C, every ρ": it needs programs that exist. With a parameter that is not read it is true for the scope rule and not for the last read.
- The corollary of 3, when the run is refused by W or C at an event that never reached its LiveCheck.
- *6* is only a sketch: "can still be read" must be shown to be inside the open scope, and to be the same for the same step of both runs.

**Quadratic time.** Sites with two names for one child are measured once after the repair. What can remain: `List` walks in `room` or at each jump over all bindings, and sums over long argument lists.
