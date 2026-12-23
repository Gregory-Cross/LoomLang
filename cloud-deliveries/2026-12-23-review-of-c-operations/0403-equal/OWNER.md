# Are two values equal? A page for the owner

**The question.** Edition 3 can compare two numbers. Shall it also get one operation that compares two whole values, such as pairs, lists or trees? What would it cost, and what may a program learn from it?

**An example.** Let t₀ = 7 and tₙ₊₁ = (tₙ, tₙ). The machine needs only 65 cells for t₆₄, because both halves of each pair are the same cell. Written out, t₆₄ has 2⁶⁴ sevens. Somebody else may have stored an equal value without sharing. A record of Loom must be the same for both.

**What the study proposes.** Compare from the outside inwards, left to right, and stop at the first difference. Pay for every place that is visited in the value *as written out*. The answer is either "equal" or the place of the first difference.

**Does the price give away the storage?** No. In 6,400 settings with equal values stored in different ways, the answer, the price and the point of refusal were always the same. The price does show where the first difference lies: (2,2) against (3,2) costs 20, against (2,3) it costs 33. That is a fact about the values, so it is allowed. Only the time on the clock can show the sharing.

**What such an operation costs.** Two small pairs: some 20 to 40 steps of work. The tree t₆₄ with itself: about 4.4·10²⁰, though forming it cost 320.

**My lean.** (PROPOSED)
1. The principle is right: equality and its price depend on the contents only, never on names or storage. Keep it for every later proposal.
2. Don't add the operation now. The study found no place in our library that needs it, and a program can compare values of a known shape today.
3. If it is wanted later, not in this form. Four things need repair first:
   - "Equal" is answered with `none`, which is also the answer of a failed reading. Whoever takes `none` as "equal" would accept a mistake. "Equal" needs an answer of its own.
   - The price depends on how many unrelated choices a program declares, and on their names: `none` against `none` costs 20, but 28 after thirty unused declarations.
   - For two numbers of 1,024 digits it costs half of the existing `compare` (2,076 against 4,152). There should be one principle for both.
   - The design already has an operation `same` for equal contents (§15.2, decided). The study should say why `same` with a price isn't enough.

**The best argument against waiting.** Checking is the purpose of Loom, and the most common check is "the claimed result equals the computed one". Without a common operation every author writes this comparison again for each shape, and each copy can be wrong. "They differ at place 3" also helps more than "no".

**The best argument against the principle itself.** Shared values stay cheap to build but become too dear to compare. t₆₄ would never be compared, although the machine sees at once that both are the same cell. A price for distinct contents, each counted once, would repair that and still say nothing about storage. But then somebody has to pay for finding out which parts are equal. This is the variant I would have worked out next.

**What you need to decide.** Nothing now. Later: is a value paid for as written out, or by its distinct parts?
