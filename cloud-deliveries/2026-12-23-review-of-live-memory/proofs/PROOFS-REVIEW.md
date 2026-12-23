# Review of PROOFS.md

INFERENCE throughout, unless a line says SOURCE or PROPOSED. Read against EDITION.md L-a to L-f. Not formalized; Lean NOT RUN. The scripts are in `scripts/`, their output is in `RESULTS.txt`.

**Verdict.** Statements 0, 1, 2, 3, 5 and 6 hold. Statement 4 needs one added premise. The corollary of 3 is false for one kind of ending, a stop at "hold". The bound in 1(c) is true but too large by a factor near two; the exact value is given below. `proofs.patch` corrects the wording.

## How it was checked

I wrote my own evaluator from the text (`own.py`). It keeps every holder of L-b in a list, and after each single acquire, release and move it checks four things: the amount alive did not grow, A ≤ L, V ≤ c, and holders against rooms.

- Random programs, one to three definitions, rules, jumps, stops, small limits. 40,000 programs with an earlier drawing of programs (output not kept; the terminal releases were added to the evaluator after it) and 25,000 with the final one: no check failed.
- Against the patched image: 3,169 random starts in the final run. Checks (V, R, g), prices, `largest_alive` and the kind of ending: 0 differences. 331 more starts were not admitted by the image, all for one reason: an analysis as an operand of a primitive.
- All 42,354 programs of a small grammar with at most 5 sites in `main` and three bodies of a rule: no check failed.
- Planted faults. Four wrong rooms (a let without its binder, operands that wait uncounted, a branch without its binder, no *one*): each was noticed.

## Statement by statement

**0. A doesn't grow between events. Holds.**
Precisely: from the end of one Commit to the quote of the next event, and through all releases after the last event, A never rises. Premises used: a new holder gets a value that is alive or a document value; the result gets its holder before anything is released; a jump keeps the same definition, so the same room.
Tried: selection with and without a binder, else, wrong kind, no-rule failure, jump with rules, return, terminal releases. The step of each case follows. The sentence "V grows by exactly the cost" needs that the operands are still held at the Commit, which L-b says.

**1(a) A ≤ L. Holds.** By 0 and the check.

**1(b) V ≤ c ≤ C. Holds.** Reached: `main(x) = ()` with C = 1 has V = c = 1. Nit: "At a Commit both sides grow by g" is right only for a formation. For a call g is the room, and neither V nor c changes.

**1(c) A ≤ C + ρ·W. Holds, not tight.** For W ≥ 1 the sharp form is

> A ≤ ρ·(W + 1)/2 + min(C, (W − 1)/2).

*Proof.* Take an instant with n open activations. The entry and n − 1 calls opened them, or opened the first of their chain of jumps. SOURCE, E3-b, row call.ordinary: a call has k ≥ 1 arguments. While an argument is evaluated, at least one event without children is paid: a read or an empty tuple. For the call that opened activation i + 1 this happened after activation i was opened, and before its own Commit. So these events are all different: w ≥ 2n − 1, and R ≤ ρ·n ≤ ρ·(w + 1)/2. With V ≤ c the first half follows. For the second half: every formation pays at least as much work as construction (the price table, row by row; equal only for the empty tuple), and it is none of the n opening events. So V ≤ w − n, and A ≤ w + (ρ − 1)·n ≤ ρ·(w + 1)/2 + (w − 1)/2. ∎

*It is reached* for every odd W, every C and every ρ ≥ 3. Take (W + 1)/2 definitions in a ring. Each calls the next, and ρ − 3 literals are written behind the call. The first C of them hand on a new empty tuple, the others hand on what they got. Run on the image: 128 starts (rooms 3, 4, 5, 10; W from 1 to 21), each gives exactly this value. Example: room 10, W = 21, C = 10 gives A = 120; the text's bound is 220. For even W it is a bound; whether it is reached after rounding was NOT RUN.

My first idea, c + ρ·(w − c + 1)/2, is false: an empty tuple is an argument and a formation at once. The random programs found that.

Hidden premise: k ≥ 1 stands in E3-b, not in L-f. The image refuses a call without arguments. A reader of L-f alone may allow it. Then `f() = g()`, `g() = f()` opens an activation for every 1 of work, and the bound ρ·W of the rooms is almost reached (derived, NOT RUN).

**1(d) A ≤ C is false. Holds** as a counterexample. Run: `main(x) = x`, C = 0, `largest_alive` 3.

**2. The observer changes nothing. Holds, with its premise "both enter".**
Run on the image, 623 starts in the final run with a drawn selection, also with too small limits and with selections that are never reached. The two records are equal except the observer's name and the two members of the sample, `selected_debit` and `available`. 146 starts with an unknown selected site: linked-exact doesn't enter, ordinary runs. So the premise is needed and is there.

**3. A larger limit doesn't change a run that fits. Holds.** The list of what the next step depends on should be read with the document, which holds the schedule of a stop.
Run on the image, 769 starts in the final run: under a sufficient smaller L the records are equal except `limit` and the grant.

**Corollary of 3. First half false for a stop at "hold".**
"Under L ≥ N it runs the same": `largest_alive` counts committed events only (L-e 5). An event stopped at "hold" has passed its LiveCheck and isn't committed. Its amount is needed and isn't in N.

| Start | L ample | L = N |
|---|---|---|
| `main(x) = x`, stop at "hold" at the entry | stopped by the cause, `largest_alive` 0 | L = 0: refused by L. Needs 3 |
| `main(x) = ()`, stop at "hold" at the tuple | stopped by the cause, `largest_alive` 3 | L = 3: refused by L. Needs 4 |

In the random starts 57 of 167 stops at "hold" broke it. No start with another ending did: result (181), no-rule failure (18), refused by W (102), refused by C (4), "before-quote" (143), "commit" (154).
Second half: true, but "unless the run is refused by something else at the same or an earlier event" never happens. The event that breaks L was committed under the ample limit, and so were all before it. So W, C and the schedule let them through. "Ample" isn't defined.

Corrected (PROPOSED): let N′ be the largest V + R + g of all LiveChecks under an ample limit. Under L ≥ N′ the run is the same. Under L < N′ it is refused by L, at the first event with V + R + g > L. N′ = N unless the run stops at "hold" at an event with growth.

**"The same with W and C". Holds.** 663 starts compared with my evaluator. The balances in the record differ, of course.

**4. Every reference has a place. Holds with an added premise: while the entry's activation is open.**
Smallest case: `main(x) = x`. When the entry returns, its room goes and R = 0. L-b holds the result until the run ends. So there is 1 holder and R − n = 0. Every run that returns has this moment. It costs nothing in practice: one place, where the entry's room was.

My own induction. Claim I(e): from the start of e until its result is held alone, the activation has at most r(e) holders more than before between steps, and at most one more within a step.
- local, literal: 1.
- let: at most r(i) during i. The result becomes the binding, 1. Then 1 + r(b) during b. At the end result and binding are 1 + 1 ≤ 1 + r(b).
- analysis: r(s). The payload takes the subject's place: 1 + r(bᵢ). At the end 2 ≤ 1 + r(bᵢ). For the else the subject goes first: r(d). For none: 1. Within the selection payload or none stands beside the subject: one more.
- other forms: child i has i − 1 results before it: (i − 1) + r(eᵢ). At the Commit there are n operands and a result. n ≤ r(e), because r(eₙ) ≥ 1: one more. A child in both positions is evaluated twice and counts in both positions.
- ordinary call: the arguments leave the caller's places and become parameters. The caller's place for the result stays empty until the return, so the return needs no extra place.
- rules: a rule that fails holds nothing. The chosen one adds v holders beside the k parameters: k + v + r(body). A failure holds only the k parameters.
- jump: nothing of the activation waits, by its position. The k arguments stand in operand places. The old bindings go, then the arguments move into the k parameter places. At a jump at least 1 place was always free, so a jump doesn't need the *one*. The text names it among the cases with an extra holder and then says why it needs no place; that reads as a contradiction.

The *one* is needed: no free place was left at some Commits, at some selections of none, and at the return of the entry.
Get, length, one shared child and calls inside every position were in the random programs. Calls with 0 arguments aren't admitted. A definition with an empty list of rules was NOT RUN.

**5. Every limit from N − 1 down refuses. Holds.** The exact reading: for every natural L < N the run is refused by L. If N = 0 there is no such L. Nit: the proof names "the first event whose Commit reaches N". That is right for L = N − 1. A smaller limit can refuse earlier: `main(x) = ()` has N = 4, and L = 2 refuses at the entry.

**6. Last read ≤ scope. Holds, with rooms and jumps,** if a binding counts under R only while its scope is open. DEFINITIONS says so ("as S, but"). PROOFS leaves it out, and it matters for one form: a child written in both positions of an operation is evaluated twice. After its first round an inner let has ended, and its body can still be reached.
The rooms are the same on both sides, and a jump ends all old bindings on both sides. Run with my evaluator: V under last read was never above V under scope at a check. In 769 starts the run under last read, with the limit N′, had the same events and the same ending; 17 had a smaller largest amount.

## Findings

1. **Fault.** Corollary of 3: false for a stop at "hold". Smallest case: `main(x) = x` stopped at "hold" at the entry, N = 0.
2. **Fault, small.** Statement 4 and "never needs more than R": false after the entry has returned. Smallest case `main(x) = x`: one holder, R = 0.
3. **Nit.** The "unless" in the corollary never applies; "ample" isn't defined.
4. **Nit.** 1(b) "At a Commit both sides grow by g" only for formations; 5 names the wrong event for smaller limits; 4 lists the jump among the steps that need an extra holder; 6 leaves out "while its scope is open".
5. **Nit for EDITION.md L-f** (not in my patch): say that a call has at least one argument.
6. **Idea.** Use the sharp bound of 1(c). The advice in DEFINITIONS section 4 ("C + ρ·W is enough") stays true; a smaller number is enough.
7. **Idea** (PROPOSED). If people should read the limit they need from the record, L-e could say: after a stop at "hold", the last LiveCheck can need more than `largest_alive`.

## NOT RUN

Lean. The author's scripts. The linked-exact record against my evaluator. Even W for the sharp bound. Empty rule lists. Large programs: my programs are small, and natural numbers in them stay small.
