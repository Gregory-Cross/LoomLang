# Proofs by hand

INFERENCE, for the rules in EDITION.md. Not formalized; Lean NOT RUN. `compare.py` checks 1, 2, 3 and 5 on every record it sees, with the limits said there.

Words are those of the text. w and c are the sums that a run has paid in work and construction so far. V, R and A = V + R are taken between steps, unless "at the Commit" is said: there the result is already held and the operands still are. g is the growth of an event.

**0. Between two events A doesn't grow.** The steps between events are: a let binds, an analysis selects, a rule is chosen, a scope or activation ends, a jump releases, operands go. None forms a value, so V can only grow if a dead value came back. A new holder gets either a reference that a holder had, or a payload or field of a value that was held, or a value of the document. All of these were alive or count 0. R changes only at the Commit of a call and when an activation ends. So between events V and R only fall. At the Commit of a formation V grows by exactly the cost c = g of the new value: its name is new, and its parts were held. A `get` gives a part of a held value, a read gives a held one, both with g = 0. At the Commit of the entry or an ordinary call R grows by the room, which is g, and V doesn't change. At a jump R stays. ∎

So A at the Commit is A at the quote plus g, and the largest amount alive of a run is the largest V + R + g over its committed checked events.

**1. Heights.**
(a) *A ≤ L at every instant.* At the start A = 0. By 0, A grows only by the g of a checked event, and that commits only if A + g ≤ L. ∎
(b) *V ≤ c, so the values alive are never more than C.* Give each formed value alive the event that formed it. Different names have different events, since the k-th formation makes value k. That event paid exactly the cost of the value in construction. So V is a sum over some of the paid events, each once, and at most c ≤ C. At a Commit both sides grow by g. ∎ This is `held_cost_paid` of the Lean branch, whose statement I read as a claim and proved again here.
(c) *R ≤ ρ·w*, with ρ the largest room of a definition. Each open activation, or for jumps the first of its chain, was opened by a Commit of its own that paid 1 of work. So **A ≤ C + ρ·W**. ∎
(d) *A ≤ C is false.* `main(x) = x` with C = 0 has A = 3 after the entry.

**2. The observer changes nothing.** The observer appears in the rules in three places only: the name in each line, whether a fault of the selection is a ground before entry, and the sample in the last line. The checks read V, R, g, L, W and C, and none of these is defined with the observer or the selection. So by induction over the events two runs of one start that both enter have the same checks and the same `largest_alive`. ∎

**3. A larger limit doesn't change a run that fits.** Let two starts differ only in L ≤ L′. The next step is a function of the control, the holders, the balances, the visits and the number of formations. L is read in the check and nowhere else. By induction both runs are in the same state until a check fails. If A + g ≤ L then A + g ≤ L′. So the run under L is the run under L′ up to the first failed check of L. If none fails, all of it is: same events, names, prices, ending. In the record only `limit` and the grant shown in the context differ. ∎

*Corollary.* Let N be `largest_alive` of a run under an ample L. Under L ≥ N it runs the same. Under L < N it is refused by L, unless the run is refused by something else at the same or an earlier event. For a run that finished, exactly the grants with W ≥ w, C ≥ c and L ≥ N let it finish.

*The same with W and C.* A run that finishes also finishes, with the same events, under any larger W, C, L.

**4. Every reference has a place.** *Between two steps, the open activations with room sum R have at most R − n holders, n being their number.* Show for a site e: while e is evaluated, from its start until its result is held, its activation has at most r(e) holders more than before. For a read, 1. For a let, first those of the initializer, then the binding and those of the body. For an analysis, those of the subject, then the payload's binding, which takes over the subject's place, and those of the branch. For the other forms, while child i runs i − 1 results wait; at the end the result takes the place of the first operand, or the first place if there is none. An ordinary call that runs keeps its operands' places in the caller empty, while the parameters have places in the callee. Adding k parameters, and v rule variables, gives room(D) − 1. A jump moves its arguments into the parameters of the same room, after the old bindings have gone. ∎
Within one step one more holder can exist: result and operands at a Commit, payload and subject at a selection, the arguments of a jump and the old parameters. The first two need one extra place, and the *one* of the running activation gives it. At a jump of k arguments the arguments stand in their operand places until the old bindings have gone. So storage for all references never needs more than R.

**5. Every limit from N − 1 down refuses.** From 3: at the first event whose Commit reaches N, A + g = N > L, if the run comes there. ∎

**6. Last read is never more than scope.** Both definitions have the same run without a limit. At each instant the roots under R are the waiting operands and those bindings of open activations that can still be read: a part of the roots under S. What fewer roots reach is less. So V under R ≤ V under S at each instant, with the same rooms. A run that fits under S fits under R. ∎
