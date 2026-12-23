# Notes on TEXT.md: sentences that can be read in two ways

Programs are bodies of an entry `main(x)`, x a natural of the document. `tup(..)`, `len`, `add`, `cmp` are the forms.

1. L-b, "what its later children read" / "the first time it is itself the later child".
   (a) For a shared child, the bindings made inside it count as read later, so they last to the end of the first run.
   (b) Only bindings made outside it do. Chosen: (b), since the text goes on "A binding made inside it is a new one in each run, and it ends in that run". So the text settles it, but only two sentences later.
   Separates: `cmp(s,s)`, s = `let l=tup(x) in add(len(l), len(tup()))`. At the check of `tup()` in the first run V = 1 under (b), 3 under (a) (test 6b).
2. L-b, "A site reads a binding if a local of it stands at the site or below".
   (a) A local with the binder's name. (b) A local that the binding is in scope for. Chosen: (b).
   They differ only if two binders with disjoint scopes share a name. The text refuses equal names only "in scope". A let at a site named `s.b0` and branch 0 of the analysis at `s` are both `main.s.b0`.
   Separates: `tup(case_of(some(tup(x)), [1 -> tup(len(y), tup())], else 0), let(1, y'))` with the let at site `s.b0`: at the inner `tup()` V = 1 under (b), 3 under (a) (test 12). If site names can't have a dot, there is no such program.
3. L-f, analysis: "its number has a branch, the branch's binder gets the payload".
   If two branches are written with one number, the text neither refuses the program nor says which is taken. Chosen: the first written.
   Separates: `case_of(none, option, [0 -> 1, 0 -> 2], else 3)`: 1 or 2. There is none if E3 refuses such a program.
4. L-f, `["con",name,j,[]]`: "whose payload is the empty tuple".
   (a) Any tuple without fields. (b) The one empty tuple of the document, since L-a 2 gives formed empty tuples names of their own. Chosen: (a).
   Separates: `h(some(tup()))` with the single rule `con option 1 []`: a match under (a), a failure under (b).
5. Table L-b against "How long a binding is held". The table alone keeps a let binder until the body has returned; the section ends it earlier. The section says it wins ("at the latest until the place that the table names").
   Separates: `let l=tup() in tup(1,1)`: V = 0 at the second tuple by the section, 1 by the table (test 3).
6. L-e 5, "every committed event that was checked": an event with a stop at "commit" is in `largest_alive`. The text says so; I name it only because IFACE gives that end no check.

No second reading found in: the four moments themselves, whole-result position, rooms, growth, the order of W, C, L and the stops, the prices.
The claim "before the event of a call in whole-result position all bindings of its activation have ended" is an assertion in second.py. It held in every test, as did "no binding is left when an activation returns".

Things the text leaves without a word, with no effect on the numbers: the order in which bindings end at one moment (no event lies between), and that an analysis visit is counted (it can't be scheduled and has no record in IFACE).
