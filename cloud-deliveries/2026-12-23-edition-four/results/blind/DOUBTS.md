# Doubts of the blind reader

I found no sentence that contradicts another in a way that changes an answer, and none that led me to a final answer I had to correct. Five places needed a second look.

1. EDITION, E4-a, *Text*: "At most 64 arrays and objects are open at one place, a limit that E3 took over from its reader." (s29)
   Two readings: does the document's own object count, and does an empty `[]` at the innermost place count as open? I took yes for both, because both are arrays or objects that are open there. s29 then has 65 open and is refused. If either didn't count it would have 64, and would run. "The outermost object and an empty one count" would settle it. The program itself is otherwise good (13 and 6, then a call that the second rule matches).

2. E3-EDITION, E3-a (used by E4 unchanged): `["case_of",subject,name,[[j,body]…],elseOrNull]`. (s28, s48)
   "…" doesn't say whether the list of branches may be empty. I took it as allowed: E3-d speaks of "an analysis with no branch and no else", and with an else no coverage ground arises. EDITION's *Trees* and *Members* don't say it.

3. EDITION, E4-b: "`requested` in the event's line is [w,c]. For a refused WorkCheck of a sized row it is [w,s], where s is the number of S, below, if S has only one, else `null`." together with "[w−W, d], where d is the number of D, below, if D has only one, else `null`". (s39, s47)
   No contradiction, but surprising: s39 has requested [56,null] and deficits [9,0]; s47 has [30,null] and [30,0]. A reader expects the two nulls to go together. "The number of S/D" can also be misread as its count of elements; "if S has only one" clears that up.

4. EDITION, E4-b, table of prices, column Row: "`shr.natural`, far". (s15)
   Is "far" part of the name? I took the name to be `shr.natural`: MEMBERS says "the row is `shr.natural` far" and gives `route` as "the row's name", the descriptor lists 41 rows, and the count of sixteen new rows only works with one `shr.natural`.

5. EDITION, E4-a, *Trees*: "Each site is written at one place only, as a root, as the body of one rule or as the child of one site, with one exception: the two operands of one `prim` may be the same site." (s36, s20)
   Clear once read, but it is the only thing that refuses s36 (site `a` is a child of `and` and of the tuple), and it sits in the middle of a long paragraph.

Checked and found consistent: the sums of DIVISION-PRICE section 1 with table E4-b; the printed prices 13÷3, 2·2, 3·3, 1÷2, 13 and 6, 1+1; the hashes that EDITION names for E3, MEMBERS, DIVISION and descriptor match the four files. INPUT was not in the folder and no answer needed it.
