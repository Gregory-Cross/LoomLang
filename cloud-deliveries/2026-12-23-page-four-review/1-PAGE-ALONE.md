# Part 1 · What the page alone leaves wrong, double or open

Written from `page/` of eb2b8a77 and `compiler/m2/editions/E3/EDITION.md` alone, before any report, finding, reader's doubt, evaluator source or other page was opened. (The file names in the delivery's folder were seen in a listing, their contents not.) "Lean" is the reading I would take if nobody answered. Lines are those of page/EDITION.md unless a file is named.

SOURCE · The five SHA-256 of the table in E4-a fit the bytes of E3's page, MEMBERS, DIVISION, descriptor and today's PROGRAM-INPUT.md.

## A · Contradicts something or says something untrue

1. Line 82, "Else a committed event forms a new value, or three, also if one is 0 or equals an operand. Only the zero in ⟨0, x⟩ is never formed." The x in it isn't formed by this event either; E4-c line 198 says so ("Neither takes a number"). Lean: E4-c.
2. Line 65, "Each site has one parent, with one exception". A root and a rule's body have none. Wanted: "at most one place".
3. Line 65, "or one tree under each rule's body". Open: may two rules name the same body site, or may a body stand inside another rule's tree? "Each site has one parent" doesn't decide, for a body is no parent's child. Lean: no, since the trees are "one under each".
4. DIVISION line 30, "The second is carried out only if c ≤ C". Also not at a stop at `hold`. "Only if" is strictly right; line 15 is silent on `hold`.

## B · Needs a guess

5. Line 36: "This edition", "these two names" and "both names" include a4-pair. E3 has further phrases of this kind: "Neither E3 name has an unknown-profile ground. Dispatch all other names on their original routes" (E3-d), "both profiles' entire documents" (E3-a), "For each name". Read by the letter, a4-pair is one of "all other names" and gets the old route for unknown profiles. Lean: a4-pair is meant with all of them.
6. Line 43 quotes "Apply PI 15's reader rules **and preserve written member order**" and puts "What the reader takes" in its place. That paragraph never speaks of the written order. Does the order stay a rule? It fixes `declaration_position` when `declarations` is an object. Lean: yes, by E3-d ("The input's written order still governs all positions").
7. Lines 62, 63: the form of `builtin_pool` is nowhere given. E3-a says "a list of reserved catalogue labels" and also "Every label must resolve". May it name the label of a 7? And then line 190 counts that 7 as used. Lean: any label of the pool. Also not given: that the value of W and C is a natural, that a definition's `parameters` is a list (E3-a has the first).
8. Line 62: that the entry has exactly one parameter and is plain (with `root`) stands only in E3-a ("one plain unary entry", "an entry definition with other than one parameter"). E3-a's list of errors names the parameter count and not the rules. Is an entry with `rules` a document error? Lean: yes, "plain".
9. Line 64, "No site and no parameter is called `entry`", while a definition and a pattern variable may be. E3-a says "Preserve PI's name restrictions" and names no permission for either. Whether this only repeats PI can't be seen from the two pages. To be checked (part 3).
10. Line 206, "whose patterns are all variables, each with another name". "Another" than what? Meant: no two alike. The clause can never matter: a repeated variable is a ground, and the grounds come before the screen. E3-d has no such clause, so a reader looks for a difference that isn't there.
11. Line 206: "every site is live" but line 204: "at a live site the operand is an analysis" covers `length` and `get` only through "E3-d holds". Fine, but line 51 speaks of "each live event of the seven". An event is a *reached* site by line 10, while live sites include those never reached. Should be "at each live site".
12. Lines 224, 226: the place of a limit is fixed only for the length of a result and for the buffer. For a price that is too high to be written (`shl` with a great W) nothing is said: is a run whose w can't be held, and whose W is smaller, a refusal or incomplete? Lean: incomplete, for the line with w can't be made.
13. Line 224, "Its exit is neither 0 nor 2", line 234 for a build that lacks a row: "its exit isn't 0". So 2 is allowed there, which is the exit of a document error. Is that meant?
14. Line 230, "FREEZE.md names the frozen starts" and line 3 "(OWNER.patch)": neither stands in the table of files, and it isn't said which FREEZE.md. Line 3 goes at the freeze, line 230 stays.
15. Line 29, INPUT: "these bytes were frozen with E3". E3-a binds PROGRAM-INPUT.md "at commit 856dec422a1c". Are these the same bytes? (To be checked in part 3.)
16. Line 190: "The start uses a value if it is offered". A handle in `admissions` that isn't offered: "Nothing else counts as a use", so no. It is right, but is the case that a reader will ask about, and only a pattern and a written case are named.
17. Line 220: "a site that isn't there" must include `[d,"entry",1]` for a d that isn't the entry definition, and must not include it for the entry definition. The page doesn't say that the entry's event is chosen by the occurrence `entry`. E3-d and E3-e do.
18. MEMBERS line 13, "An analysis whose subject was supplied by the very Commit at which the run is stopped is one of them": clear. But whether a *let* between them gets its `let-extension` first isn't said. Lean: no, interruption is before any transfer (E3-e).
19. MEMBERS line 889: `reference` in `slot_origins` has no value. Lean: the same two names as in `slots`.

## C · Right, but easy to misread

20. Line 84: K and L are shown for `divmod.short` too (MEMBERS), where the formula makes K = 1. The words "For a division by a positive number" say so, but B is then defined and never used.
21. Line 111 calls three phases-lists "sized"; line 116 then widens the word to the far row. Until line 116 the bullet on line 119 and "sized" in E3's table (line 46, "all nine sized rows") differ in meaning. One order of the sentences would do.
22. Line 82: "This holds for `divmod` also if the divisor is 0": then the dividend is the wrong kind. Clear after a second look.
23. Line 125, "S for 1 shifted left is that for 0 shifted left": by the same amount width. Clear.

## What I checked by hand and found right

The sixteen new rows add up to 41. All worked numbers: 2·2 = [56,3], 3·3 = [56,4], 13 by 3 = [130,7], the certified stop at W = 3, 1 shifted by 4 at W = 1 and W = 2. γ for `and`, `or`, `xor` and both shifts from the sweeps. "Four sentences after it" in E3-e are four. "Nine sized rows" and "nine rows that aren't of a wrong kind" are nine each. The proof in DIVISION, line by line: no gap found; its fields 1 to 8 stay below 2^p, 6KB+2K+4B+1 is the sum, the least number carried out needs q = 0 and so K = 1.
