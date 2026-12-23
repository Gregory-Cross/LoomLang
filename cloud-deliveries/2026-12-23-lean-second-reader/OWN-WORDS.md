# What "this program computes the greatest common divisor" has to mean

Written 2026-12-23 16:31 UTC, before PROOFS.patch, MEANING.md or the report beside it was opened (this commit is the evidence of
the order). Read until then: the Lean text on main. All of it is PROPOSED: my reading of the English sentence, not a page's.

Fixed before anything is run: the program P, a set of inputs D (here all pairs of naturals, each written ⟨a, b⟩), and
for each input the set of right answers (here the one natural gcd(a, b), with gcd(0, 0) = 0).

1. **Entry.** For every a, b the document (P, ⟨a, b⟩) is admitted. "The program is admitted" isn't enough: the
   input and the schedule are looked at too.
2. **Never a wrong answer.** For every input in D, every grant and every schedule: if the run returns v, then v is the right answer.
3. **No other ending of the program's own.** It never fails at an unmatched call and never gets stuck. Whatever isn't
   an answer comes from outside: a grant that was too small, or an interruption that the schedule asked for.
4. **It does answer.** For every input in D there is a grant with which the uninterrupted run returns, and
   every larger grant (in both components) does too. Without this a program that never ends would pass 2 and 3.
5. **The grant can be named.** There is one price per input: with less in either component the run is cut, with
   that much or more it returns, and exactly that much is taken. A cut run has paid at most its grant.
6. **Interruption.** An interruption at a visit that the run doesn't reach changes nothing. One at a visit that it reaches ends the run
   without an answer, also when everything is already paid.
7. **Observers.** The observer (the ordinary one, or one that takes a sample at a selected event) only looks: end, value, events and
   price are the same for each. In the Lean text there is no observer in `Runs`, so there this must be a sentence of
   the text and a comparison, not a theorem. The linked-exact observer refuses more documents at entry, so 1 must be asked per observer.

What the sentence does not say: that the price is small, that the algorithm is a good one, that a compiled program does the same,
or that the reader turned the document into this P.

## Where I expect a definition to leak

- **The task, not the program.** D empty or the precondition false: everything solves it. A relation that allows every answer: likewise.
  A definition over an arbitrary task can't stop this; each task must be shown to have inputs, and its answer to be one that a reader can check.
- **Answers that are too weak**, such as "returns a common divisor" (1 always is one).
- **Codings.** If the task may choose how an input or an answer is written, the coding can carry the work (the answer beside the input).
- **A price that is only said to exist.** A program that first counts to 2^(a+b) solves the task. That is right for "computes", but the price must be stated beside it.
- **Too narrow:** a right program that answers "no solution" by failing at an unmatched call on purpose; one that takes the pair in another
  written form; one that is right only for inputs under a stated bound. Each solves another task, not this one, and that's fine if it is said.
