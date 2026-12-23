# Places read in two ways, or guessed

Numbers 1 to 3 concern the limit itself; only 1 changes a number. The rest concern the document or are harmless.

1. **A name bound inside a child that is run twice.** "what can be read after that operation, and what its later
   children read" with "A site *reads* a binding if a local of it stands at the site or below" and "So nothing that was
   bound outside it ends in its first run."
   - (a) A binding is one instance. The second run makes a new one, so the first run's inner binding ends at its own
     last read. ("Until it can't be read again in its activation"; "bound outside it".)
   - (b) Taken by name: the local of the inner name stands in the later child (the same child), so the inner name "can be
     read after", and its binding stays until the let or branch returns.
   - Chosen: (a). The text gives sets of bindings but never says whether two runs of one let make one binding or two.
   - Separating program: `main(x)`, x = 5, root `add(e,e)`, `e = let q = tuple(x) in length(tuple(length(q)))`.
     In the first run the inner tuple is checked with V = 1 under (a), V = 3 under (b). The largest amount alive is
     10 under (a), 11 under (b), so L = 10 returns 2 under (a) and refuses under (b).
     The same question arises for the binder of a branch or let that is deeper inside such a child.
   - A sentence that would settle it: "What is bound inside the child is bound anew in each run and isn't counted here."

2. **Parameters of a definition by rules.** Moment 1, "When it begins, if the root, body or branch that is its scope
   doesn't read it. For a parameter that is just after the Commit of the call or entry", against moment 4, "when a rule
   is selected and its variables have their holders". "A binding ends at the first of these moments", and such a
   parameter can never be read, so moment 1 could be claimed for it although matching still looks at it.
   - Chosen: moment 4 alone. No event lies between, so no program separates them in V, R or a check.

3. **A stop at "commit" and `largest_alive`.** "the largest V + R + g of a committed event that was checked", but also "An
   event refused by L or stopped at "hold" isn't in it". A stop at "commit" isn't mentioned.
   - Chosen: the event is committed, so it counts and it is in `events`. I see no serious second reading.

4. **`["natural",w,s]`**, "with s the w binary digits of the number, the lowest first". If s had zeros at the high end, the
   width could be w or bits(x) ("bits(x) is the binary length" and "a and b are the widths of the operands").
   - Chosen: bits of the number, taking such an entry to be refused before entry. Separating document, if it is admitted:
     input `["natural",3,"100"]`, root `tuple(x)`: W price 3 or 5. The text doesn't say whether s is a string or a
     list; both are accepted.

5. **"maps labels to a numeral"**. Taken as a bare JSON integer (from "Its members are numerals and not strings", said of the
   grant).

6. **"`offered` has one handle: the input."** A list with one handle, or the handle itself? Both are accepted.

7. **`builtin_pool`** is named in L-f but not described. I assume that no literal and no admission names a label that is only
   in it, and don't read it. A document that does this stops with a KeyError.

8. **Does a declaration list the built-in choices too?** "The choices option (2), order (3) and truth (2) are always
   there." Either is accepted; a written declaration of one of them is taken to agree.

9. **"If one or more are absent, that is one ground"**, but "Any other member of the grant is a document error, also where a
   grant is absent". A document with both faults isn't admissible, so only the absence is looked at.

Checked and found unambiguous: which calls are jumps, the room, V at a check with operands still held, the order of
W, C, L and the stops, an outside subject ("only what can be read after the analysis counts"), the end of a name that only
an untaken branch reads, and the place of the visit count.
