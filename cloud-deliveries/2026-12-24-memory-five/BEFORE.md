# 1. What is a limit on live memory good for? (written before reading)

Written before I opened DESIGN 15.13 or any of the three earlier branches. I had read only AGENTS.md and
docs/start/MODEL.md. Everything here is INFERENCE from general knowledge, or PROPOSED. Nothing here is decided.

**Words.** A *run* is the sequence of states from a start to an end. A *root* is a place from which the rest of the
run can still read a value directly. A value is *held* in a state if it can be reached from a root. The *peak* is the
largest amount held in any state of the run. A *limit* is a number L in the start; a run that would hold more is
*refused for room*.

## For whom

| Who | What they want | Does a limit give it, or only a measurement? |
|---|---|---|
| somebody proving something of a program | "for input n it never holds more than f(n)" | The definition of *held* gives it. The proof needs no L. L only adds a corollary: with L >= f(n) it is not refused |
| somebody running a compiled program | "it will not die halfway because the machine is full" | L gives it, if the runtime can turn L into a number of bytes *before* it begins |
| somebody running a stranger's program | "it can't take my machine down" | L gives it, and nothing else does. The limit on construction gives it as well, but only wastefully: a long loop that keeps nothing needs a huge allowance |
| somebody who must choose a number | "what do I write there?" | L is a burden. They need the peak of an earlier run, and a law that says what a slightly larger input does |
| somebody comparing two methods | "this one trades time for room" | The peak gives it. L doesn't matter |

So two things are being mixed: a **meaning** (what is held, a number belonging to each state) and an **enforcement**
(a run is ended). Four of five uses need the meaning. Two need the enforcement.

## The properties it must have

1. **One number per start.** The peak is fixed by the start alone, not by the evaluator, collector or day.
2. **A threshold.** There is one P for each start such that every L >= P gives the same run as no limit, and every
   L < P is refused. Without it nobody can choose a number by trying.
3. **It bounds a machine.** There are fixed a and b, not dependent on the program's run, such that a compiled run with
   limit L needs at most a*L + b bytes. Without this it is only a decorative number, and it would be a promise
   that sounds like more than it is. Everything a machine must store counts: values, waiting work (depth), big numbers
   by their size.
4. **Small harmless edits stay small.** Naming an intermediate result should not change the peak, or by a
   constant at most, never by a factor that grows with the input.
5. **A refusal says nothing about the answer.** It is a third kind of ending: not "no", not "wrong".
6. **It can be checked** from the record, at a cost not much above the run's own.

3 and 4 pull against each other. A count that is generous (what the rest of the run *will* read) is stable under edits
but no machine can compute it. A count that is easy for a machine (everything until its frame ends) punishes
naming a value. The usual middle is *reachable from what the remaining code mentions*.

## Three quite different ways

**A. Not at all, in the language.** Define *held* and *peak* as readings of a run. A tool prints them. Proofs use them.
A run is never ended for room. Good: no new ending, no change to old answers, the definition can be corrected later.
Bad: a stranger's program is held back by nothing but construction, and the compiler promises nothing.

**B. A limit on what is reachable, asked during the run.** L stands in the start beside the allowances for work
and construction. After each event the held amount is a function of the state; if it is above L the run ends. Good:
properties 1, 2 and 5 directly. Bad: the exact count costs a walk through everything held, or a clever count that must be
proved equal. A real collector doesn't collect at each event, so property 3 holds only with a factor.

**C. An allowance per part of the program, checked before running.** A definition states how much it holds as a
function of its inputs; a checker accepts a certificate; the run then needs no asking. Good: the strongest thing for a
proof and for a compiled program; nobody meets a refusal halfway. Bad: a stranger's program mostly has no certificate,
the bound language is a design of its own, and it needs the definition of *held* from A anyway.

A fourth, only to test the terms: **count by frames**, everything built belongs to the call that built it and
is given back when the call ends. Cheap and compositional, but a loop that hands its state on would keep it all: it
breaks property 4 badly.

## My view before reading

A is a part of B and of C. So the definition comes first and is worth its place by itself. B is worth a place only with a
theorem of kind 3. My question to the design is therefore not "which count is nicest" but "**for which count can a compiler
prove a factor, and does it count the waiting work?**" A count of values alone is broken by the smallest case: a
recursion that waits n times and holds only the number n is nearly free on paper and fills the machine.

What would change my mind towards A: if the factor can't be stated, or if measured peaks move a lot under
harmless edits.
