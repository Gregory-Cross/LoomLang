# The counted loop: this can wait. Five answers, "yes to all" is possible (PROPOSED)

**What it is.** "Do this n times." It ends with one value (a sum), or with a row of all n results (the first n squares).
**What we have.** Edition 3 can repeat already: a program may call itself as its last step, without growing. So a sum works today, only dearer. A row whose length is known only during the run can't be made at all today; only pairs inside pairs can.

**1. Shall the loop wait until the seven operations and the limit on memory in use are done?** Lean: yes.
- Yes: the next edition stays as you decided it. The loop is then written once, with that limit in mind: an unfinished row grows while it is being paid.
- Yes costs: until then a repeat costs about 54 units of work per round for small numbers, where the loop would take 2. Long rows stay impossible.
- No: the next edition gets bigger and later, and the loop's page is likely to change again when the memory limit comes.

**2. When it comes, shall it also be able to give a row?** Lean: yes.
- Yes: this is the one new thing that programs can't do today. It costs one more rule for unfinished rows (questions 3 and 4).
- No: a much smaller addition, only cheaper repeating. Questions 3 and 4 fall away.

**3. Is a row paid piece by piece, as its results arrive?** Lean: yes.
- Yes: a row costs exactly what the same row costs when written out by hand, plus its rounds.
- Yes costs: a run that can't afford the whole row finds out late. What it paid until then is gone, and it gets no row.
- No (all places paid at the start): it finds out early, but every row costs a little more, an empty one 5 units instead of 3.

**4. Does a row get its number when it is begun?** You decided that the k-th value formed is value k. A row is begun before its parts and finished after them. Lean: yes.
- Yes: the number comes with the first payment, as for every other value. A row that is never finished has used up its number.
- Yes costs: a row has a smaller number than its parts. For everything else the parts come first.
- No (number at the end): parts come first everywhere, but the record needs a second kind of name for a row still in the making.

**5. Does every round pay for its round number, also if the program doesn't use it?** Lean: yes.
- Yes: one price for all rounds, 2 units of work and 1 of building at first, growing slowly with the length of the number.
- No: rounds that ignore the number are cheaper, but there are two prices, and a small change in a program changes its cost.

**Nothing to decide.** A loop for one value always has a start value, and "0 times" gives that value back. "Do this ⟨1,2⟩ times" gives none. Both are in the design already.
**Not claimed.** Nothing is built. Two small models agree on thousands of examples; no real run was made.
