# What is alive, what counts, when it is checked

Labels: SOURCE is a page of the repository, INFERENCE is what was proved or run here, PROPOSED is my choice. The numbers come from `examples/definitions.py`.

## 1. Five definitions

All of them speak of formed values. A value is alive if a root reaches it. They differ in the roots.

| | Alive is | Decided by program and start alone | A stranger can check it from the record | A compiled program can keep to it exactly | What following it costs |
|---|---|---|---|---|---|
| **S** scope | what a binding whose scope is open, or a waiting operand, reaches | yes | yes: scopes are in the text; bindings, selections and calls are in the record | yes. E3 already asks for these releases in this order | a count of owners per value. The evaluator and the runtime keep one now |
| **R** last read | as S, but a binding counts only while a site that can still be reached in its activation reads it | yes, if "can" is read off the text | yes, with one pass over the text for each definition | yes, with releases at every last read and at the start of every branch | the pass, and more points of release. Each of them must be the same in every build |
| **F** what the rest of the run will read, field by field | what a later step really reads | only by running ahead | only for a run that finished | no: it would need the future | a second run |
| **A** activation | formed by an activation that is open, or returned to one | yes | yes | yes: storage goes with the frame | almost nothing. But a value handed to a jump must be copied or counted on |
| **E** ever | formed at all | yes | yes | yes | nothing: this is C |

**The smallest programs that break them.**

- **S.** `f(n) = let t = (n, …, n) in add(length(t), f(n − 1))`. No waiting call needs t again, and S counts it in each. With 20 fields and n = 100 the largest V is 3,179 under S and 523 under R. The quotient grows with the size of t without bound. The programmer has a remedy: form t in a helper definition; its scope ends when the helper returns.
- **R.** Nothing breaks it as a definition. Its weak side is that a read no run comes to keeps a value: `let t = big in let u = g(1) in case x of 0 → t | 1 → u` holds t during g also when x is 1. And it changes when somebody adds a read.
- **F.** `let t = big in case g(x) of 0 → t | 1 → 0`. Is t alive while g runs? That depends on what g will answer. If g is refused for memory, there is no answer, and so no fact about which the refusal could be right or wrong. The same with `get((big, 1), 1)`: field 0 is never read.
- **A.** `f(n, s) = f(n − 1, s + n)`: after a jump s is no longer formed by an open activation, though it is needed. If one repairs this by "also what the arguments reach", one has the roots of S again for jumps and none of its precision elsewhere.
- **E.** The same loop with n = 1000 forms 32,399 digits and holds 61.

**PROPOSED: S.** Three reasons.
1. The text of E3 already names these releases, and evaluator and runtime make them. R would be a second set of rules beside them.
2. Going from S to R later only helps programs: at every instant R counts no more than S (PROOFS 6), so every run that fits still fits. The way back would break programs.
3. S can be read off a program by eye.

What speaks for R: it is the sharper measure, and it doesn't punish a program for a binding that is of no more use. The time to reconsider is when a real program must be rewritten into helpers only because of S. F, A and E are out.

**A difference between the page and the evaluator (INFERENCE).** E3-c asks for the release of the old bindings at a jump. The evaluator at the base commit doesn't do it: it treats a self call in last place like any call and keeps the old holders until everything returns. No record of E3 shows this. Under a limit it matters at once, so the patch adds the release, for the new profile only. A fault that leaves it out is noticed at once.

## 2. Shared parts

**PROPOSED: each formed value once.** Counted for each path, `t := (t, t)` repeated n times is 2ⁿ large. It would then break V ≤ C with the smallest program `let a = (1) in (a, a)`: 2 + 3 = 5 were paid, and the paths count 7. Counting once needs identity, and the rule for names gives it: one formation, one name, one value (SOURCE: the task; `one_name_one_value` on the branch lean-text).

Two formed values with equal content count twice. Otherwise a build would have to look for equal contents at each formation, and dropping one of two equal values would free nothing.

## 3. What counts

**Payload only** is broken by a definition that waits and forms nothing: `down(l) = keep(down(tail of l))` on a list of the document keeps 50 calls waiting at C = 0 and V = 0. SOURCE, DESIGN §15.13: "a definition that calls itself and builds nothing holds about W₀/2 live activations at C₀ = 0". SOURCE, DESIGN, list of later work: the third limit is one "on live logical storage, including values and stack frames", with "a frame size fixed by the reference".

| Way to count frames | What still is free | Judgement |
|---|---|---|
| nothing | the whole stack | breaks the purpose |
| 1 for each waiting call | a definition with 1,000 parameters keeps 1,000 references for 1 | wrong by a factor that the text chooses |
| every holder as it comes and goes | nothing | exact, but then every read and the choice of a rule can exceed L, and the latter has no event that could be refused |
| **the room: one, and the places that the text can need** | nothing: there are never more holders than places (PROOFS 4) | PROPOSED. One number for each definition, known before the run, and only calls need a check |

The price of the room: a frame counts places of a branch that it doesn't take. A definition with a rare, deep branch pays for it in each waiting call; a helper definition for that branch removes it.

**What stays uncounted.** Values of the document, the text itself, the record, and what a machine adds: headers, counts, spare capacity. The first two are fixed before the run and can be measured there. For a claim about bytes see RUNTIME.md.

## 4. When it is checked

**PROPOSED: before the value is formed, with the old operands still alive.** SOURCE, E3-b: "Retain results before releasing operands." So for an instant both exist, and the largest amount is that instant. If the operands counted as gone, `s := s + 1` with a number of w digits would pass at L = w while 2w digits exist. That rule would also need the release to be computed before the event is decided.

**Order W, C, L.** The size of a sum is known only after its work is held, so W must be first. C before L leaves every refusal of E3 as it is, and only runs that E3 would let go on can be refused by L.

**A missing limit.** Today the evaluator answers a missing W or C with the report `missing-required-grant`, once, without running. An unknown member of the grant is a document error. It never runs without a limit. PROPOSED: L is treated the same way. A stranger must see from the document which limit held. Who wants none can write a number that no run with this W and C reaches: C + ρ·W is enough, where ρ is the largest room of a definition (PROOFS 1).
